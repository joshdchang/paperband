"""A synthesiser: oscillators, a filter, two envelopes, a hand on the knob, and what the sound goes through afterwards.

    instruments.play("synth", notes, seconds, patch="glitter", knob=[(0, .2), (30, 1)])       a patch below, by name
    instruments.play("synth", notes, seconds, patch="sequence", res=1.0, gate=steps(...))     the same with any of its settings turned

Notes are (start s, midi, seconds long, how hard 0-1), as everywhere. A patch with voices=1 plays one note at a time: notes that touch slide into each other over `glide` seconds
without starting again, notes that don't are struck afresh. Everything a page needs to drive it by the clock is here too:

    steps(s, "x.x.o.x-")          a row of sixteenths -> [(seconds, long, how hard)], for gate= and arp()
    arp(chords, steps(...))       held chords broken up in that rhythm: way="up" "down" "updown" "played" "0213", over how many octaves
    offbeats(roots, s, ...)       a bass between the kicks
    echo(sound, seconds)          repeats that go from side to side and get darker
    breathe(sound, kicks)         everything leaning back when the kick lands

Oscillators are read from tables that hold only the partials that fit, so nothing folds back. They run at 96 kHz through a four-stage filter whose stages each bend and whose
output is fed back to its start (after D'Angelo and Valimaki's model of the Moog ladder). Seven saws stand apart as they do in Roland's JP-8000 (measured by Adam Szabo, 2010), each starting where it
happens to be. No voice is quite like another: eight voice cards, each a little off in pitch, filter and timing for good, and every oscillator wandering on its own."""
from dataclasses import dataclass, fields, replace
from functools import lru_cache

import numpy as np
from numba import njit
from scipy.signal import firwin, upfirdn

from . import instrument
from .. import SR
from ..sound import add, db, fade, highpass, lowpass
from .playing import STEP, drawn, wander
from .sings import sings

FAST, HOP = 2 * SR, 32  # everything that bends runs at twice the rate; hands and envelopes move 3000 times a second
TICK = HOP / FAST
LONG = 8192  # one turn of a table
SEVEN = np.array([0, -.11002313, .10745242, -.06288439, .06216538, -.01952356, .01991221]) / .11002313  # Szabo: where the JP-8000's saws stand


@dataclass(frozen=True)
class Patch:
    """osc: (shape, semitones, dB, how many) each; saw, pulse, sine, tri. Everything else in the units it says."""
    osc: tuple
    voices: int = 8  # 1: one note at a time
    detune: float = 0.0  # cents, how far out the outermost of several stands
    wide: float = 0.0  # 0-1, how far apart they stand in the room
    drift: float = 2.0  # cents of wandering, each oscillator alone
    loose: float = 1.0  # how unlike each other the voice cards are; 0 is a machine with one clock
    width: tuple = (.5, 0, .3)  # a pulse: how wide, how much that moves, how fast in Hz
    noise: float = -90.0  # dB
    cutoff: float = 1200.0  # Hz for a middle C played at half strength with the knob in the middle
    track: float = .4  # how much the filter follows the note
    env: float = 2.0  # octaves the envelope opens it
    touch: float = 1.5  # octaves a hard note opens it more than a soft one
    res: float = .2  # 1 is where it begins to sing by itself
    drive: float = .5  # how hard the oscillators hit the filter
    poles: int = 4  # 4 dark and round, 2 more open
    low: float = 0.0  # Hz: nothing under this
    amp: tuple = (.004, .4, .7, .15)  # attack s, decay s, sustain 0-1, release s
    filt: tuple = (.002, .3, .3, .2)
    glide: float = 0.0  # seconds, for notes that touch
    shake: tuple = (0, 5.4, .35)  # vibrato: cents, Hz, seconds before it comes
    fall: tuple = (0, .02)  # a note that starts so many semitones high and drops in so many seconds
    feel: float = 14.0  # dB per tenfold of how hard
    after: str = ""  # "juno", "juno2", "strings": the chorus it goes through
    warm: float = 0.0  # drive after everything, 0-1


PATCHES = {
    # wide and bright: what big trance is made of
    "glitter": Patch((("saw", 0, 0, 7), ("saw", 12, -7, 7), ("saw", -12, -11, 1)), detune=19, wide=1, cutoff=3600, track=.35, env=1.1, touch=1.6, res=.12, drive=.35, poles=2, low=150, amp=(.006, .9, .82, .28), filt=(.004, .5, .45, .3), after="juno", drift=1.5),
    "beam": Patch((("saw", 0, 0, 7), ("saw", 12, -8, 5), ("pulse", -12, -13, 1)), voices=1, detune=15, wide=.8, cutoff=3000, track=.25, env=.8, touch=1.2, res=.15, drive=.45, poles=2, low=180, amp=(.008, .6, .88, .22), filt=(.005, .4, .6, .3), glide=.045, shake=(8, 5.2, .45), drift=1.5, warm=.15),
    "pluck": Patch((("saw", 0, 0, 5), ("pulse", 0, -5, 1), ("pulse", -12, -10, 1)), width=(.3, .1, .3), detune=13, wide=.7, cutoff=440, track=.4, env=3.7, touch=2.2, res=.28, drive=.9, low=140, amp=(.003, .42, .16, .3), filt=(.002, .19, .05, .25), drift=2, loose=1.6, warm=.2),
    "offbeat": Patch((("saw", 0, 0, 1), ("saw", .07, -2, 1), ("pulse", -12, -5, 1)), voices=1, cutoff=620, track=.45, env=3.3, touch=1.2, res=.3, drive=.9, low=32, amp=(.002, .22, .62, .035), filt=(.001, .11, .16, .05), warm=.4, drift=1),
    # cold: 1981
    "sequence": Patch((("saw", 0, 0, 1), ("pulse", 0, -3, 1), ("pulse", -12, -8, 1)), voices=1, width=(.42, .05, .21), cutoff=480, track=.5, env=3.2, touch=1.5, res=.5, drive=.8, low=30, amp=(.002, .3, .5, .05), filt=(.001, .13, .1, .06), warm=.25, drift=1.6),
    "glass": Patch((("pulse", 0, 0, 1), ("saw", .06, -5, 1), ("sine", 12, -8, 1), ("sine", 24, -19, 1)), voices=1, wide=.5, width=(.42, .06, .23), cutoff=1150, track=.45, env=1.5, touch=1.4, res=.22, drive=.6, low=200, amp=(.009, 1.3, .62, .4), filt=(.006, .55, .28, .4), glide=.045, shake=(5, 4.9, .55), after="juno", drift=2.2),
    # a lead with grain in it, for the tune everybody remembers
    "singing": Patch((("pulse", 0, 0, 2), ("saw", .05, -3, 2), ("pulse", -12, -9, 1), ("sine", 12, -10, 1)), voices=1, detune=7, wide=.8, width=(.42, .06, .23), cutoff=900, track=.38, env=2.3, touch=1.4, res=.3, drive=.9, low=200, amp=(.012, 1.3, .62, .4), filt=(.012, .9, .35, .4), glide=.045, shake=(9, 5.1, .4), after="juno", drift=2.2),
    "machine": Patch((("saw", 0, 0, 1), ("saw", 12, -4, 1)), voices=49, detune=0, cutoff=3000, track=.25, env=0, touch=.5, res=.05, drive=.2, poles=2, low=230, amp=(.12, .1, 1, .6), filt=(.1, .1, 1, .5), feel=8, loose=.1, drift=.8, after="strings"),
    # warm
    "warm": Patch((("saw", 0, 0, 1), ("pulse", 0, -2, 1), ("pulse", -12, -9, 1)), width=(.5, .16, .37), cutoff=760, track=.5, env=1.5, touch=1.6, res=.24, drive=.6, low=70, amp=(.05, 1.2, .75, .55), filt=(.18, 1.2, .5, .6), after="juno", drift=3, warm=.1),
    "growl": Patch((("saw", 0, 0, 1), ("saw", .06, -1, 1), ("pulse", -12, -4, 1)), voices=1, cutoff=380, track=.45, env=2.4, touch=2.4, res=.42, drive=1.3, low=28, amp=(.003, .5, .75, .08), filt=(.004, .28, .3, .1), glide=.03, warm=.4, drift=2.2),
    # underneath: long and sliding. Its warmth is what a small speaker hears of it
    "sub": Patch((("sine", 0, 0, 1), ("tri", 0, -9, 1)), voices=1, cutoff=900, track=.3, env=.6, touch=1, res=0, drive=.3, low=22, amp=(.006, 2.5, .8, .12), filt=(.003, .2, .4, .1), glide=.11, fall=(7, .018), warm=.55, drift=.6, loose=0, feel=18),
}


# by the clock

def steps(s, way, first=0, last=None, hold=.92):
    """A row of sixteenths ("x..x..o-", bars split by |, going round) from bar `first` to bar `last` of a score -> [(seconds, long, how hard)]. x hard, o softer, 1-9, - holds, . nothing."""
    out, ways = [], way.split("|")
    for bar in range(first, s.total if last is None else last):
        row = ways[(bar - first) % len(ways)]
        one = s.meter(bar) / len(row)
        for i, c in enumerate(row):
            if c not in ".- ":
                more = len(row[i + 1:]) - len(row[i + 1:].lstrip("-"))
                out.append((s.at(bar, i * one), s.long(bar, i * one, (1 + more) * one) * hold, dict(x=.85, o=.55).get(c) or int(c) / 9))
    return out


def arp(held, when, way="up", octaves=1, seed=0):
    """held: chords as notes. when: from steps(). Which note of what is held at that moment comes next: up, down, updown, played, or "0213" by number from the lowest."""
    out, rng, k, was = [], np.random.default_rng(seed), 0, None
    for t, long, v in when:
        now = [n for n in held if n[0] <= t + .02 < n[0] + n[2]]
        if not now:
            continue
        chord = [n[1] for n in now] if way == "played" else sorted({n[1] for n in now})
        if chord != was:
            k, was = 0 if way != "updown" else k, chord
        ladder = [m + 12 * o for o in range(octaves) for m in chord]
        turn = ladder[::-1] if way == "down" else ladder + ladder[-2:0:-1] if way == "updown" else ladder
        i = int(way[k % len(way)]) if way.isdigit() else k
        m = turn[i % len(turn)] + (12 * (i // len(turn)) if way.isdigit() else 0)
        out.append((t + rng.normal(0, .0008), m, long, float(np.clip(v * np.mean([n[3] for n in now]) / .7, 0, 1))))
        k += 1
    return out


def offbeats(s, roots, first=0, last=None, way="..x...x...x...x.", up=(0, 0, 0, 0)):
    """The bass that answers the kick. roots: bar -> midi. up: semitones for each note in turn."""
    return [(t, roots(s.where(t + .01)[0]) + up[i % len(up)], long, v) for i, (t, long, v) in enumerate(steps(s, way, first, last, hold=1.15))]


# the machine

def roam(rng, n, seconds, tick=TICK):
    """Wandering, about 1 either way, a new direction every so many seconds."""
    return wander(rng, n, seconds / tick * STEP / SR)

@lru_cache(maxsize=4)
def tables(shape):
    """One turn of each shape, for every third of an octave, with as many partials as fit under 21 kHz."""
    rows = []
    for k in range(34):
        top = min(LONG // 5, max(1, int(21000 / (16 * 2 ** ((k + 1) / 3)))))
        h = np.arange(1, top + 1)
        soft = np.cos(np.clip((h / top - .8) / .2, 0, 1) * np.pi / 2) if top > 8 else np.ones(top)
        a = dict(saw=2 / np.pi / h, tri=np.where(h % 2, 8 / np.pi**2 / h**2, 0), sine=(h == 1) * 1.0)[shape] * soft
        spec = np.zeros(LONG // 2 + 1, complex)
        spec[1: top + 1] = a * (1 if shape == "tri" else -1j) * LONG / 2
        y = np.fft.irfft(spec, LONG)
        rows.append(np.append(y, y[0]))
    return np.array(rows, "f")


@njit(cache=True, fastmath=True)
def _bend(x):
    x = min(3.0, max(-3.0, x))
    return x * (27 + x * x) / (27 + 9 * x * x)


@njit(cache=True, fastmath=True)
def _voice(tabs, kind, hz, width, left, right, phase, hiss, cut, res, drive, amp, four, n, two):
    """All the oscillators of one voice into one filter (two of them if they stand apart). hz, width: a row for each oscillator, or one, at the control rate."""
    out = np.zeros((n, 2), np.float32)
    v, d, w = np.zeros((2, 4)), np.zeros((2, 4)), np.zeros((2, 4))
    P, vt = len(kind), .312
    y, full = np.zeros(2), np.zeros(P, np.int64)
    seed = 12345 + int(phase[0] * 1e6)
    for i in range(n):
        c, f = i // HOP, (i % HOP) / HOP
        y[0] = y[1] = 0.0
        for j in range(P):
            h = hz[j, c] + (hz[j, c + 1] - hz[j, c]) * f
            if i % HOP == 0:
                full[j] = max(0, min(33, int(np.log2(max(h, 16.0) / 16) * 3)))
            k = full[j]
            p = phase[j] + h / FAST
            p -= np.floor(p)
            phase[j] = p
            q = p * LONG
            a = int(q)
            q -= a
            z = tabs[kind[j], k, a] * (1 - q) + tabs[kind[j], k, a + 1] * q
            if width[j, c] > 0:  # a pulse is one saw less another a little later
                q = p + width[j, c] + (width[j, c + 1] - width[j, c]) * f
                q = (q - np.floor(q)) * LONG
                a = int(q)
                q -= a
                z -= tabs[kind[j], k, a] * (1 - q) + tabs[kind[j], k, a + 1] * q
            y[0] += z * left[j]
            y[1] += z * right[j]
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        z = hiss * (seed / 1073741824.0 - 1)
        cu = cut[c] + (cut[c + 1] - cut[c]) * f
        x = np.pi * cu / FAST
        g = 4 * np.pi * vt * cu * (1 - x) / (1 + x)
        am = amp[c] + (amp[c + 1] - amp[c]) * f
        for s in range(2 if two else 1):
            u = (drive * (y[s] + z) * (1 + .6 * res) + 4 * res * v[s, 3]) / (2 * vt)
            e = -g * (_bend(u) + w[s, 0])
            v[s, 0] += (e + d[s, 0]) / (2 * FAST)
            d[s, 0] = e
            w[s, 0] = _bend(v[s, 0] / (2 * vt))
            for m in (1, 2, 3):
                e = g * (w[s, m - 1] - w[s, m])
                v[s, m] += (e + d[s, m]) / (2 * FAST)
                d[s, m] = e
                w[s, m] = _bend(v[s, m] / (2 * vt))
            out[i, s] = (v[s, 3] if four else v[s, 1]) * am
        if not two:
            out[i, 1] = out[i, 0]
    return out


@njit(cache=True)
def _envelope(on, off, again, n, a, d, s, r):
    """Curves as a charging capacitor draws them. on, off: ticks. again: whether that note starts it afresh."""
    out, y, k, stage = np.zeros(n), 0.0, -1, 0
    up, down, away = 1 - np.exp(-1.6 * TICK / max(a, 1e-4)), 1 - np.exp(-3 * TICK / max(d, 1e-4)), 1 - np.exp(-4 * TICK / max(r, 1e-4))
    for i in range(n):
        while k + 1 < len(on) and i >= on[k + 1]:
            k += 1
            if again[k] or stage == 0:
                stage = 1
        held = k >= 0 and i < off[k]
        if not held:
            y -= y * away
            stage = 0
        elif stage == 1:
            y += (1.25 - y) * up
            if y >= 1:
                y, stage = 1.0, 2
        else:
            y += (s - y) * down
        out[i] = y
    return out


@lru_cache(maxsize=1)
def _halver():
    return (firwin(95, 21500, fs=FAST, window=("kaiser", 8.5))).astype("f")


def _slower(x):
    h = _halver()
    y = np.stack([upfirdn(h, c, 1, 2) for c in x.T], 1)
    return y[len(h) // 4:]


@njit(cache=True)
def _warm(x, k):
    """A soft bend with its own fold-back taken out (first-order antiderivative)."""
    out = np.empty_like(x)
    for c in range(x.shape[1]):
        was = 0.0
        F = 0.0
        for i in range(len(x)):
            u = k * x[i, c] + .12 * k
            G = abs(u) + np.log1p(np.exp(-2 * abs(u))) - .6931471805599453
            out[i, c] = (G - F) / (u - was) if abs(u - was) > 1e-4 else np.tanh((u + was) / 2)
            was, F = u, G
    return out


def warm(x, much):
    """0-1: a valve stage after everything, leaning a little to one side. Loudness is kept about where it was."""
    if not much:
        return x
    peak = np.percentile(np.abs(x), 99.5) + 1e-9
    k = .4 + 2.6 * much
    y = _warm((x / peak).astype("d"), k) / np.tanh(k) * peak
    return highpass(y.astype("f"), 18)


@njit(cache=True)
def _taps(x, at):
    out = np.zeros(len(at))
    for i in range(len(at)):
        p = i - at[i]
        k = int(np.floor(p))
        f = p - k
        if 1 <= k < len(x) - 2:
            a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]
            out[i] = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
    return out


def chorus(x, kind="juno", seed=0):
    """Short delays that never stand still, one for each side. juno, juno2: Roland's, a slow triangle and a quicker one, the sides opposite. strings: three lines a third of a turn apart, slow and fast at once, as the string machines had."""
    if not kind:
        return x
    t = np.arange(len(x)) / SR + np.random.default_rng(seed).uniform(0, 9)
    y = lowpass(x, 9500 if kind != "strings" else 7500, 1)
    if kind == "strings":
        three = [_taps(y.mean(1), (8.5 + 2.1 * np.sin(2 * np.pi * (.62 * t + k / 3)) + .28 * np.sin(2 * np.pi * (5.9 * t + k / 3))) * SR / 1000) for k in range(3)]
        return (.62 * np.stack([three[0] + .55 * three[1] - .35 * three[2], three[2] + .55 * three[1] - .35 * three[0]], 1)).astype("f")
    tri = 2 * np.abs(2 * ((dict(juno=.513, juno2=.863)[kind] * t) % 1) - 1) - 1
    wet = np.stack([_taps(y[:, c], (3.5 + (1, -1)[c] * 1.85 * tri) * SR / 1000) for c in (0, 1)], 1)
    return (.76 * (x + .83 * wet)).astype("f")


def echo(x, seconds, again=.45, level=-8.0, dark=3200, low=300, wide=1.0):
    """Repeats only, to add under what made them: one side, then the other, each time darker. seconds: one number, s.long(0, 0, .75) for a dotted eighth."""
    n, y, out, g = round(seconds * SR), lowpass(highpass(x.mean(1, keepdims=True), low), dark), np.zeros((len(x), 2), "f"), db(level)
    side = 1
    for k in range(1, 40):
        if k * n >= len(x) or g < db(-60):
            break
        out[k * n:] += y[: len(x) - k * n] * np.array([1 + side * wide * .8, 1 - side * wide * .8], "f") * .7 * g
        y, g, side = lowpass(y, dark, 1), g * again, -side
    return out


def breathe(x, kicks, deep=9.0, back=.22):
    """kicks: seconds. Down by so many dB when one lands and back over so long, in the shape of an ear getting over it."""
    t, y = np.arange(len(x)) / SR, np.zeros(len(x), "f")
    for k in sorted(kicks):
        a, z = max(0, int((k - .006) * SR)), min(len(x), int((k + back) * SR))
        u = np.clip((t[a:z] - k) / back, 0, 1)
        y[a:z] = np.maximum(y[a:z], np.where(t[a:z] < k, np.clip((t[a:z] - k + .006) / .006, 0, 1), (1 - u) ** 2 * (1 + 2 * u)))
    return x * db(-deep * y).astype("f")[:, None]


def _lines(notes, one):
    """Who plays what: each note a voice of its own, or one voice that goes on for as long as notes touch each other."""
    if not one:
        return [[n] for n in notes]
    out = []
    for n in notes:
        if out and n[0] < out[-1][-1][0] + out[-1][-1][2] + .4:
            w = out[-1][-1]
            out[-1][-1] = (w[0], w[1], min(w[2], n[0] - w[0] + .004), w[3])
            out[-1].append(n)
        else:
            out.append([n])
    return out


def _line(p, line, seed, card, knob, heat, given=None):
    """One voice from its first note to its last breath."""
    rng = np.random.default_rng([seed, card, round(line[0][0] * 1000), int(line[0][1] * 100)])
    own = np.random.default_rng([seed, 77, card])  # what is wrong with this card is always wrong with it
    off_pitch, off_cut, off_time = own.normal(0, 2.2) * p.loose, own.normal(0, .11) * p.loose, 1 + own.normal(0, .09) * p.loose
    start = line[0][0]
    m = int((line[-1][0] + line[-1][2] - start + 1.8 * p.amp[3] + .03) / TICK)
    n = m * HOP
    u = np.arange(m + 2) * TICK
    on = np.array([round((t - start) / TICK) for t, *_ in line])
    off = np.array([round((t + d - start) / TICK) for t, _, d, _ in line])
    touch = np.r_[False, off[:-1] >= on[1:] - 2]
    a, d, s, r = p.amp
    amp = _envelope(on, off, ~touch if p.voices == 1 else np.ones(len(on), bool), m + 2, a, d * off_time, s, r)
    a, d, s, r = p.filt
    env = _envelope(on, off, ~touch, m + 2, a, d * off_time, s, r)
    which = np.clip(np.searchsorted(on, np.arange(m + 2), "right") - 1, 0, len(line) - 1)
    hard = np.array([q[3] for q in line])[which]
    pitch = np.array([float(q[1]) for q in line])
    move = pitch[which].copy()
    if p.glide:
        for k in np.nonzero(touch)[0]:
            far = p.glide * (.75 + .035 * min(12, abs(pitch[k] - pitch[k - 1]))) * np.exp(rng.normal(0, .22))  # a finger is never as quick twice, and a leap takes longer
            w = np.exp(-np.maximum(0, u - u[on[k]]) * 3.2 / far)
            move += (pitch[k - 1] - pitch[k]) * np.where(which == k, w, 0)
    since = u - u[on[which]]
    if p.fall[0]:
        move += p.fall[0] * np.exp(-since / p.fall[1]) * ~touch[which]
    if p.shake[0]:
        cents, rate, late = p.shake
        turning = np.cumsum(rate * (1 + .07 * roam(rng, m + 2, .7))) * TICK
        each = rng.uniform(.35, 1.25, len(line))[which]  # a hand on a wheel: only where a note lasts, later on some than on others, and growing
        move += cents / 100 * each * np.clip((since - late * (.8 + .5 * each)) / .7, 0, 1) ** 1.5 * np.sin(2 * np.pi * turning) * (1 + .25 * roam(rng, m + 2, 1))
    base = 440 * 2 ** ((move + (off_pitch + heat[0](start)) / 100 - 69) / 12)
    hz, kind, wid, left, right = [], [], [], [], []
    lfo = p.width[1] * np.sin(2 * np.pi * (p.width[2] * (start + u) + own.uniform()))
    for shape, semi, level, many in p.osc:
        where = SEVEN[:many] if many > 1 else np.zeros(1)
        g = db(level) * (np.r_[1.0, np.full(many - 1, .8)] if many > 1 else np.ones(1))
        g = g / np.sqrt((g**2).sum()) * db(level)
        for j in range(many):
            cents = where[j] * p.detune + rng.normal(0, .4) * p.loose + p.drift * roam(rng, m + 2, 1.5)
            hz.append(base * 2 ** (semi / 12 + cents / 1200))
            kind.append(dict(saw=0, pulse=0, tri=1, sine=2)[shape])
            wid.append(np.clip(p.width[0] + lfo, .06, .94) if shape == "pulse" else np.zeros(m + 2))
            at = float(np.clip(p.wide * (0 if j == 0 and many > 1 else (1 if j % 2 else -1) * (.45 + .55 * (j + 1) // 2 / max(1, many // 2)) if many > 1 else 0) + p.wide * .25 * own.normal(), -1, 1))
            left.append(g[j] * np.sqrt(1 - at))
            right.append(g[j] * np.sqrt(1 + at))
    k = round(start / TICK)
    hand = np.interp(start + u, *knob) if knob is not None else .5
    cut = p.cutoff * 2 ** (p.track * (move - 60) / 12 + p.env * env * (.55 + .75 * hard) + p.touch * (hard - .5) + 5 * (hand - .5) + off_cut + p.loose * rng.normal(0, .14, len(line))[which] + .07 * p.loose * roam(rng, m + 2, 1.2) + heat[1](start))
    tabs = np.stack([tables("saw"), tables("tri"), tables("sine")])
    # how hard, as loudness: gliding from one note to the next
    loud = db(p.feel * np.log10(np.maximum(hard, .05)) - (4.0 if p.voices == 1 else 2.0) * np.maximum(0, (move - 69) / 12))
    if len(line) > 1:
        q = np.exp(-TICK / .006)
        loud = _follow(loud, q)
    y = _voice(tabs, np.array(kind), np.array(hz), np.array(wid), np.array(left), np.array(right), rng.uniform(size=len(kind)), db(p.noise) if p.noise > -80 else 0.0,
               np.clip(cut, 18, 19000), p.res, .3 + 1.1 * p.drive, amp * loud, p.poles == 4, n, bool(np.abs(np.array(left) - right).max() > 1e-6))
    assert k >= 0
    return _slower(y)


@njit(cache=True)
def _follow(x, q):
    y = x.copy()
    for i in range(1, len(x)):
        y[i] = x[i] + (y[i - 1] - x[i]) * q
    return y


FULL = -20.0


@lru_cache(maxsize=64)
def _calm(p):
    """dB that brings this patch, a middle note of its own at full strength, to the loudness every other instrument in keys has."""
    m = 36 if p.voices == 1 and p.cutoff < 1000 else 60
    y = _line(p, [(0.0, m, .5, 1.0)], 0, 0, None, (lambda t: 0.0, lambda t: 0.0))[: int(.4 * SR)]
    return FULL - 10 * np.log10((y**2).mean() + 1e-12)


@instrument("synth")
def play(notes, seconds, seed=0, patch="warm", knob=None, gate=None, **turned):
    """knob: [(seconds, 0-1)], a hand on the filter, half way is where the patch leaves it; the whole way is five octaves. gate: [(seconds, long, 0-1)], open only then.
    turned: any setting of Patch, for this once."""
    p = PATCHES[patch] if isinstance(patch, str) else patch
    odd = set(turned) - {f.name for f in fields(Patch)}
    if odd:
        raise TypeError(f"a synth has no {', '.join(sorted(odd))}; it has {', '.join(f.name for f in fields(Patch))}")
    p = replace(p, **turned)
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    t = np.arange(0, seconds + 1, .02)
    pitch, filt = 2.5 * p.loose * roam(rng, len(t), 3, .02), .06 * p.loose * roam(rng, len(t), 5, .02)
    heat = (lambda q: float(np.interp(q, t, pitch)), lambda q: float(np.interp(q, t, filt)))  # the whole box warming up
    turn = (t, drawn(knob, t)) if knob else None
    lines = _lines(sorted((max(0.0, a), m, d, float(np.clip(v, .02, 1))) for a, m, d, v in notes), p.voices == 1)
    out, gain = np.zeros((n, 2), "f"), np.float32(db(_calm(p)))
    for i, line in enumerate(lines):
        add(out, fade((_line(p, line, seed, 0 if p.voices == 1 else i % min(8, p.voices), turn, heat) * gain).astype("f"), 0, .004), line[0][0])
    if gate is not None:
        g = np.zeros(n + 1, "f")
        for a, long, v in gate:
            g[max(0, round(a * SR)): max(0, round((a + long) * SR))] = v / .85
        k = np.hanning(round(.007 * SR) + 2)[1:-1]
        out *= np.convolve(g[:n], k / k.sum(), "same").astype("f")[:, None]
    if p.low:
        out = highpass(out, p.low)
    return fade(chorus(warm(out, p.warm), p.after, seed).astype("f"), 0, .02)


@sings("synth", up=12)
def lead(lines, seconds, seed=0, **how):
    """The tune, sung: breath, mouth and hand are in breathing.py, which says what can be told."""
    from .breathing import singing
    return singing(lines, seconds, seed, **how)
