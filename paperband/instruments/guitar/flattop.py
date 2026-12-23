"""A steel-string guitar: six strings that never stop being the same six strings, one bridge, a measured body, two microphones, a small room.

    y = play(touches, grips, tuning, n, seed)        # (n, 2) float32

A touch is a finger or a pick on a string: it lands, pulls the string aside and lets it slip. A grip is the left hand, (seconds, (midi or None for each string, low to high)).

What each part comes from:
strings   native/src/string.rs. How long every overtone rings, and how sharp the overtones run, is fitted to 375 single notes of a real guitar (Meta Steel Guitar, CC0).
body      body.npz. A small hammer struck a real guitar's bridge at three places while two microphones listened 20 cm apart and a sensor felt the bridge move (R. Mores, guitar 19 of
          his archive, CC BY 4.0). It was a nylon-string guitar, so its balance, not its detail, was brought to that of the 375 steel notes.
No recording is played. Forces are in newtons, places are shares of the open string from the bridge."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal

from . import STANDARD
from ... import SR, engine
from ...sound import band, filtered_noise

MODES, ROW = 128, 4


@dataclass(frozen=True)
class Kind:
    """What makes one plucked instrument another. One entry a string, low to high."""
    mass: tuple        # kg between nut and bridge
    stiff: tuple       # how fast the overtones run sharp, open
    loss: tuple        # (a, b, p): an overtone dies at a + b kHz^p, a second
    stretch: tuple     # what tension does to pitch
    across: tuple      # which of the three struck places a string stands beside. Mixing two of them cancels whole notes: 14 dB gone at 720 Hz
    drain: tuple = ((190, 45, .9), (108, 20, .5))  # where the top moves easily and takes a string's movement away: (Hz, how wide, how much)
    twin: tuple = ()   # semitones from each string to a second one the same finger and pick take with it
    size: float = 1.   # of the box: 1 is the guitar that was struck, .5 one that sounds an octave higher
    ring: float = 9.   # seconds the box may go on for, as a limit on what was struck
    colour: tuple = ()  # (Hz, dB), ...: what is left between the struck box and this instrument


STEEL = Kind(mass=tuple(m * .648e-3 for m in (10.6, 6.8, 3.9, 2.15, 1.02, .573)),  # an ordinary light set
             stiff=(5.3e-5, 4.6e-5, 3.6e-5, 1.9e-5, 5.0e-5, 2.4e-5),
             loss=((.6, 1.1, 1.8), (.55, .9, 1.85), (.55, .55, 2.05), (.5, .42, 1.45), (.6, .55, 1.35), (.75, .6, 1.1)),
             stretch=(880., 860., 830., 720., 620., 590.), across=(0, 0, 1, 1, 2, 2))


@dataclass(frozen=True)
class Touch:
    string: int
    start: float       # when the string is let go, which is when it is heard
    force: float       # newtons at that moment. 1 is soft, 3 a good pluck, 6 hard. 0 only quietens
    place: float = .19  # from the bridge; .19 is the near edge of the hole
    slip: float = .0004  # seconds the letting go takes: a pick .00015, a nail .0003, flesh .0012
    width: float = .004  # of what touches it, share of the open string
    angle: float = .5  # 0 straight out of the top, 1.5 along it
    rest: float = .012  # how long the finger is on the string before it goes
    damp: float = 1.   # how much it quietens what is ringing
    rub: float = .15   # how rough it is


@lru_cache(None)
def body(kind=STEEL):
    with np.load(Path(__file__).with_name("body.npz")) as f:
        air, give = f["air"], f["give"] * .18  # steel strings stand on a stiffer top: with the whole of it a string would die seven times faster than they do
    if kind.size != 1:
        at = np.arange(air.shape[2]) / kind.size
        air = np.apply_along_axis(lambda z: np.interp(at, np.arange(len(z)), z, right=0), 2, air).astype("f")
        give = np.interp(at, np.arange(len(give)), give, right=0).astype("f")
    if kind.ring < 1:
        air = air * np.exp(-np.arange(air.shape[2]) / (kind.ring * SR)).astype("f")
    if kind.colour:
        hz, gain = np.array(kind.colour).T
        size = 16384
        f = np.maximum(np.fft.rfftfreq(size, 1 / SR), 20)
        fold = np.r_[1, np.full(size // 2 - 1, 2), 1, np.zeros(size // 2 - 1)]
        h = np.fft.irfft(np.exp(np.fft.rfft(np.fft.irfft(np.interp(np.log(f), np.log(hz), gain) / 20 * np.log(10)) * fold)))[:4096]
        air = signal.oaconvolve(air, h[None, None], axes=2)[..., :air.shape[2]].astype("f")
    return air, give


def least(size, gain):
    """The shortest filter with these dB at size // 2 + 1 even steps of frequency: (size // 4,)"""
    fold = np.r_[1, np.full(size // 2 - 1, 2), 1, np.zeros(size // 2 - 1)]
    return np.fft.irfft(np.exp(np.fft.rfft(np.fft.irfft(gain / 20 * np.log(10)) * fold)))[: size // 4]


@lru_cache(16)
def evened(kind, where, space, even, lo=170, hi=2200):
    """The body with its narrow holes and lumps evened out, heard in this room. One guitar held still in one place has notes that are nearly missing: this one and its room lose 17 dB at 440 Hz, which is the open top
    string at the fifth fret, and it was missing from every chord. A player moves, and chooses a guitar and a chair where it isn't so. even: how much of that is put right, 0-1."""
    air, give = body(kind)
    size = 1 << 16
    f = np.maximum(np.fft.rfftfreq(size, 1 / SR), 20)
    heard = 1 + space * np.fft.rfft(walls(**ROOMS[where]), size, axis=0).T if space else np.ones((2, 1))
    grid = np.geomspace(60, 6000, 1600)  # 240 to the octave
    both_of = lambda h: (np.abs(h.mean(0)) ** 2 + (np.abs(h) ** 2).mean(0)) / 2  # the two together, and each
    out = []
    for own in air:
        power = np.interp(grid, f, np.convolve(both_of(np.fft.rfft(own, size) * heard), np.ones(5) / 5, "same"))
        wide = lambda w: 10 * np.log10(np.convolve(np.pad(power, w, "edge"), np.hanning(2 * w + 1) / w, "same")[w:-w] + 1e-12)
        gain = even * np.clip(wide(240) - wide(9), -8, 15) * np.clip(np.log2(grid / lo) * 2 + .5, 0, 1) * np.clip(np.log2(hi / grid) * 1.5 + .5, 0, 1)
        h = least(size, np.interp(f, grid, gain, 0, 0))
        out.append(signal.oaconvolve(own, h[None], axes=1)[:, : own.shape[1]])
    return np.array(out, "f"), give


def modes(s, midi, open_, damp, worn, odd, kind=STEEL):
    """What a string at this fret does: [Hz, loss across, loss along, out of tune], how many, its length. damp: a hand on it. worn: 1 is new strings, 2 a year old."""
    fret, k = midi - open_, np.arange(1, MODES + 1)
    b = kind.stiff[s] * 2 ** (fret / 6)
    f = 440 * 2 ** ((midi - 69) / 12) * k * np.sqrt((1 + b * k * k) / (1 + b))
    many = max(8, int((f < 13500).sum()))
    lo, hi, p = kind.loss[s]
    q = f / 1000
    slow = lo + worn * hi * q ** p + (.15 + .3 * q if fret else 0)
    # Where the top moves easily it takes the string's movement away faster: that is also why some notes are louder and shorter.
    fast = slow * 1.15
    for at, wide, much in kind.drain:
        fast = fast + much * np.exp(-((f - at) / wide) ** 2)
    fast = fast + .15
    slow = slow * (1 + .18 * odd[0])
    return np.stack([np.minimum(f, 22000), fast * (1 + .1 * odd[1]) + damp * (1 + q), slow + damp * (1 + q), odd[2] * 9e-4 * (.4 + 1 / k ** .5)], 1), many, 2 ** (-fret / 12)


def bend(n, s, spans, touches, base, open_, worn, rng, kind=STEEL):
    """One string from beginning to end: forces on the bridge (n, 3)."""
    odd = rng.normal(0, 1, (3, MODES))
    rows = [modes(s, m, open_, d, worn, odd, kind) for _, m, d in spans]
    at = np.array([[max(0, t * SR), long, many] for (t, _, _), (_, many, long) in zip(spans, rows)])
    table = np.ascontiguousarray(np.stack([r[0] for r in rows]))
    what = [[max(0, e.start - e.rest), max(0, e.start - .75 * e.rest), e.start, e.slip, e.place, e.width, np.cos(e.angle), np.sin(e.angle), e.force, e.damp, e.rub, rng.integers(1, 2 ** 31)] for e in touches]
    for a, b in zip(what, what[1:]):  # one thing at a time on a string
        b[0] = max(b[0], a[2] + a[3] + 1e-4)
        b[1] = max(b[1], b[0])
        b[2] = max(b[2], b[1] + 5e-4)
    what = np.array(what, float).reshape(-1, 12)
    out = np.zeros((n, 3), "f")
    base = None if base is None else np.ascontiguousarray(base, "f")
    engine.call("snd_string", n, at, len(at), table, what, len(what), kind.mass[s] / 2, kind.stretch[s], base, out)
    return out


def left(s, grips, stops, hammered, open_, end):
    """The left hand on one string as spans of (seconds, midi, how much is resting on it). A finger eases before it moves, unless what it does is to be heard."""
    out, now = [], None
    for t, g in grips:
        m = g[s]
        if m == now and out:
            continue
        if not out:
            out.append((0., open_ if m is None else m, 60. if m is None else 0.))
        elif any(abs(t - h) < .03 for h in hammered):
            out.append((t, open_ if m is None else m, 0.))
        else:
            was = out[-1][1]
            out.append((t - .055, was, 26.))
            out.append((t - .028, open_ if m is None else m, 70.))
            out.append((t - .008, open_ if m is None else m, 55. if m is None else 0.))
        now = m
    out = out or [(0., open_, 0.)]
    for a, b, how in stops:  # a palm, or a finger lying down on it
        inside = [q for q in out if a < q[0] < b]
        before = [q for q in out if q[0] <= a][-1]
        after = [q for q in out if q[0] <= b][-1]
        out = [q for q in out if not a < q[0] <= b] + [(a, before[1], how)] + [(t, m, max(d, how)) for t, m, d in inside] + [(b, after[1], after[2])]
        out.sort(key=lambda q: q[0])
    clean = [out[0]]
    for q in out[1:]:
        if q[0] < end and q[1:] != clean[-1][1:]:
            clean.append((max(q[0], clean[-1][0] + .0004), *q[1:]))
    return clean


def doubled(touches, grips, tuning, stops, hammered, kind, rng):
    """Strings that stand in pairs: one finger holds both, the pick meets one just before the other, and they are never quite in tune."""
    off = rng.normal(0, .022, 2 * len(tuning))
    pair = lambda row: tuple(None if m is None else m + up + off[2 * s + k] for s, m in enumerate(row) for k, up in enumerate((0, kind.twin[s])))
    out = []
    for e in touches:
        first = int(np.sin(e.angle) > 0) if e.force else 0  # the way the pick is going
        late, lean = rng.uniform(.0008, .0032), rng.uniform(.6, 1.05)
        out += [replace(e, string=2 * e.string + first), replace(e, string=2 * e.string + 1 - first, start=e.start + late, force=e.force * lean, place=e.place + rng.normal(0, .004))]
    twice = lambda v: tuple(x for x in v for _ in (0, 1))
    return (sorted(out, key=lambda e: e.start), [(t, pair(g)) for t, g in grips], pair(tuning), [(a, b, tuple(2 * s + k for s in who for k in (0, 1)), how) for a, b, who, how in stops],
            [(t, 2 * s + k) for t, s in hammered for k in (0, 1)], replace(kind, twin=(), across=twice(kind.across)))


@lru_cache(4)
def walls(size=(4.6, 3.7, 2.5), soak=.42, seconds=.5, reach=.12, tail=(.062, .012, .012, 3200), bright=1500):
    """A small furnished room heard by the two microphones: every bounce up to the sixth from where it really comes from. (n, 2), without the direct sound.
    reach: metres of each microphone from the middle. tail: what is left after the bounces, (seconds to fall 9 dB, how loud, when it starts, how high it goes). bright: Hz a wall gives back however often it is struck."""
    rng = np.random.default_rng(9)
    size, me = np.array(size), np.array([1.9, 1.5, .75])
    ears = me + np.array([[-reach, .42, .1], [reach, .42, .1]])
    n = round(seconds * SR)
    out = np.zeros((n, 2))
    direct = np.linalg.norm(ears - me, axis=1).mean()
    for i in range(-3, 4):
        for j in range(-3, 4):
            for k in range(-3, 4):
                hit = abs(i) + abs(j) + abs(k)
                if not 0 < hit <= 6:
                    continue
                cell = np.array([i, j, k])
                at = cell * size + np.where(cell % 2, size - me, me) + rng.normal(0, .05, 3)
                far = np.linalg.norm(ears - at, axis=1)
                w = 1200 * 1.7 ** -hit + bright  # a wall gives back less of the top each time
                for e in (0, 1):
                    d = (far[e] - direct) / 343 * SR
                    m = np.arange(max(0, int(d)), min(n, int(d) + 90))
                    out[m, e] += direct / far[e] * (1 - soak) ** (hit * .5) * np.exp(-(m - d) * 2 * np.pi * w / SR) * (2 * np.pi * w / SR)
    t = np.arange(n) / SR
    late = rng.standard_normal((n, 2)) * np.exp(-t / tail[0])[:, None] * np.clip((t - tail[2]) / .02, 0, 1)[:, None]
    late = signal.sosfilt(signal.butter(1, [160, tail[3]], "bandpass", fs=SR, output="sos"), late, axis=0)
    return (out + late * tail[1]).astype("f")


# Where the guitar is. booth: furnished, close, nothing left of it between the notes. place: bare boards and a high ceiling, a second pair of microphones a step away, so that a guitar alone is somebody sitting somewhere.
ROOMS = dict(booth={}, place=dict(size=(7.4, 5.6, 3.3), soak=.24, seconds=1.4, reach=.55, tail=(.26, .012, .02, 7000), bright=4200))


def squeak(n, grips, tuning, rng):
    """Skin on windings, only when the hand really travels with a finger down, and never twice alike."""
    y = np.zeros(n, "f")
    for (_, a), (t, b) in zip(grips, grips[1:]):
        for s in range(3):
            if a[s] and b[s] and a[s] > tuning[s] and b[s] > tuning[s] and abs(b[s] - a[s]) > 1 and rng.random() < .5:
                long = rng.uniform(.05, .11)
                m = round(long * SR)
                u = np.linspace(0, 1, m)
                pace = np.sin(np.pi * u) ** .8
                wire = np.sin(2 * np.pi * np.cumsum((500 + 1500 * pace) * (1 + .2 * rng.standard_normal(m))) / SR)
                z = (.5 * filtered_noise(rng, m, 900, 4200) + .5 * wire) * np.sin(np.pi * u) ** 2 * abs(b[s] - a[s]) ** .5 * rng.uniform(.3, 1)
                i = round((t - long * .8) * SR)
                if 0 <= i < n - m:
                    y[i: i + m] += z.astype("f")
                break
    return y


def play(touches, grips, tuning=STANDARD, n=None, seed=0, stops=(), hammered=(), worn=.9, near=1., space=.9, hand=1., parts=False, kind=STEEL, where="booth", even=0.):
    """where: a name from ROOMS. even: evened(), for new songs .8. stops: (seconds, until, strings, how much). hammered: when a left finger sounds a string by itself. worn: see modes(). space: how much of the room. hand: how much of the
    noise a hand makes. parts: also return every string's own force. kind: which instrument."""
    rng = np.random.default_rng(seed + 811)
    if kind.twin:
        touches, grips, tuning, stops, hammered, kind = doubled(touches, grips, tuning, stops, hammered, kind, np.random.default_rng(seed + 77))
    six = range(len(tuning))
    air, give = evened(kind, where, space, even) if even else body(kind)
    end = n / SR
    lanes = [sorted((e for e in touches if e.string == s and e.start < end - .01), key=lambda e: e.start) for s in six]
    spans = [left(s, grips, [(a, b, how) for a, b, who, how in stops if s in who], [t for t, k in hammered if k == s], tuning[s], end) for s in six]
    seeds = rng.integers(1, 2 ** 31, len(tuning))
    run = lambda s, base: bend(n, s, spans[s], lanes[s], base, tuning[s], worn, np.random.default_rng(seeds[s]), kind)
    with ThreadPoolExecutor(3) as crew:
        alone = list(crew.map(lambda s: run(s, None), six))
        # The bridge moves with every string, and moves the others. Strings nobody plucked answer.
        moved = list(crew.map(lambda f: signal.oaconvolve(f[:, 0], give)[:n].astype("f"), alone))
        whole = np.sum(moved, axis=0)
        pull = list(crew.map(lambda s: run(s, whole - moved[s]), six))

        def out(s):
            f = pull[s]
            h = air[kind.across[s]]
            x = f[:, 0] + .35 * f[:, 1] + .012 * band(f[:, 2], 120, 9000)
            return np.stack([signal.oaconvolve(x, h[e])[:n] for e in (0, 1)], 1)
        y = np.sum(list(crew.map(out, six)), axis=0)
    if hand:
        rub = squeak(n, grips, tuning, rng) * .012 * hand
        y = y + np.stack([signal.oaconvolve(rub, air[1][e])[:n] for e in (0, 1)], 1)
        # Fingertips are never silent: skin settles on a string before it pulls, and the hand brushes the top.
        skin = np.zeros(n, "f")
        for e in touches:
            i, m = round((e.start - e.rest - .012) * SR), round((e.rest + .03) * SR)
            if 0 <= i < n - m and e.rub and rng.random() < .4:
                skin[i: i + m] += (filtered_noise(rng, m, 500, 3400) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2 * (.4 + .6 * (e.string < 3)) * min(1, e.force) ** .5).astype("f")
        # A finger put down is a small knock, on the string and through it on the box.
        knock = np.zeros(n, "f")
        for e in touches:
            i, m = round((e.start - e.rest) * SR), round(.03 * SR)
            if 0 <= i < n - m and e.rest > .03 and rng.random() < .5:
                knock[i: i + m] += (filtered_noise(rng, m, 90, 900) * np.minimum(1, np.arange(m) / 96) * np.exp(-np.arange(m) / (.005 * SR)) * rng.uniform(.4, 1.4)).astype("f")
        rub = (skin * .005 + knock * .012 + band(rng.standard_normal(n).astype("f"), 90, 2600) * .0006) * hand
        y = y + np.stack([signal.oaconvolve(rub, air[1][e])[:n] for e in (0, 1)], 1)
    mid, side = y.mean(1, keepdims=True), (y[:, :1] - y[:, 1:]) / 2
    y = mid + near * side * np.array([[1, -1]])
    if space:
        r = walls(**ROOMS[where])
        y = y + space * np.stack([signal.oaconvolve(y[:, e], r[:, e])[:n] for e in (0, 1)], 1)
    y = y.astype("f")
    return (y, pull) if parts else y


@lru_cache(None)
def beside():
    """What the second microphone hears differently from the first, as a filter on what they hear together."""
    air, _ = body()
    a, b = np.fft.rfft(air.mean(0), 16384)
    both_, apart_ = a + b, a - b
    f = apart_ * both_.conj() / (np.abs(both_) ** 2 + .25 * np.convolve(np.abs(both_) ** 2, np.ones(81) / 81, "same") + 1e-12)
    y = np.roll(np.fft.irfft(f), 480)[:3360]
    return y * np.hanning(6720)[3360:] ** .5 * np.minimum(1, np.arange(3360) / 240)


def apart(y, wide=1.0):
    """One guitar, (n,), as the two microphones 20 cm apart have it. Added together again they give back exactly what went in."""
    side = wide * signal.fftconvolve(y, beside())[480:480 + len(y)]
    return np.stack([y + side, y - side], 1).astype("f")
