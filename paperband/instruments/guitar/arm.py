"""Shoegaze guitars: whole chords strummed with the tremolo arm in the hand, so that every chord leans, and a reverb that runs backwards.

How it was done, from people who were there (Sound On Sound, Tape Op; links in songs/lower-when-you-leave/NOTES.md): one or two guitars, hardly ever more, because each one added
"sounded smaller"; the arm loose, held all the time by the hand that strums; a tuning made up for the song so that some strings drone through every chord; a reverse reverb with none of the
dry guitar in it; close, dry amps; no chorus pedal, the arm is the chorus. The common mistake is thirty tracks and a lot of fuzz.

The bend happens to the strings, before the amplifier, so the notes of a chord slide together and growl together."""
import numpy as np
from scipy.signal import fftconvolve

from ... import SR, ledger
from ...sound import band, bell, both, comp, fx, put, room, shelf
from . import solid
from . import electric

STEP = 96


def lean(s, strokes, seed, deep=.3, loose=.35):
    """Where the arm is, in semitones, every STEP samples: down between strokes and back as the hand comes through, never twice the same.
    strokes: [(seconds, how hard)], the ones the hand leans on."""
    rng, n = np.random.default_rng(seed), s.N // STEP + 2
    t, y = np.arange(n) * STEP / SR, np.zeros(s.N // STEP + 2)
    row = sorted(strokes)
    for (a, v), (b, _) in zip(row, [*row[1:], (row[-1][0] + 1.5, 0)]):
        long = min(b - a, 2.4)
        d = deep * rng.uniform(1 - loose, 1 + loose) * (.6 + .5 * v)
        i = (t >= a) & (t < a + long)
        u = (t[i] - a) / long
        y[i] -= d * np.sin(np.pi * np.clip((u - .12) / .88, 0, 1)) ** 1.5  # in tune where it is struck, sagging, and back up into the next
    slow = np.interp(t, np.arange(0, t[-1] + 2, .7), rng.normal(0, .035, len(np.arange(0, t[-1] + 2, .7))))
    return y + slow


def strings(s, play, seed, arm, tag="soft", tune=3.0, who="wall"):
    """play: [(seconds, [notes, low to high], how hard, seconds long, down?)]. arm: semitones every STEP samples, for all six strings at once. One dry channel."""
    rng, out = np.random.default_rng(seed), np.zeros(s.N, "f")
    play = sorted(play, key=lambda r: r[0])
    off = rng.normal(0, tune / 100, 128)
    for i, (t, notes, v, d, down) in enumerate(play):
        stop = min(t + d, play[i + 1][0] + .012 if i + 1 < len(play) else 1e9)
        order = notes if down else notes[::-1][:4]
        gap = rng.uniform(.004, .0075)
        for j, m in enumerate(order):
            a = t + j * gap
            size = round((stop - a) * SR)
            if size < 400:
                continue
            ledger.note(who, t, m, stop - t)
            raw = electric.note("guitar", int(m), tag, int(rng.integers(8)), min(6.0, (stop - a) * 1.15 + .2))
            c = arm[np.clip((round(a * SR) + np.arange(0, size + STEP, STEP)) // STEP, 0, len(arm) - 1)] + off[int(m)] + (m - int(m))
            rate = np.interp(np.arange(size), np.arange(len(c)) * STEP, 2 ** (c / 12))
            y = np.interp(np.cumsum(rate) - rate[0], np.arange(len(raw)), raw, right=0).astype("f")
            z = min(size, 500)
            y[-z:] *= np.linspace(1, 0, z, dtype="f") ** 1.3
            y[:48] *= np.linspace(0, 1, 48, dtype="f")
            b = round(a * SR)
            if 0 <= b < s.N:
                y = y[: s.N - b]
                out[b:b + len(y)] += y * v * rng.uniform(.9, 1.08)
    return out


def backwards(y, seconds=.26, seed=0, low=220, high=5200):
    """A reverse gate: every sound swells for a quarter of a second and is cut. All of it wet. (samples, 2) from one channel."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    u = np.linspace(0, 1, n)
    ir = rng.standard_normal((n, 2)) * (u ** 1.7 * np.clip((1 - u) / .06, 0, 1) ** .7)[:, None]
    ir = band(ir.astype("f"), low, high)
    ir /= np.sqrt((ir ** 2).sum(0, keepdims=True))
    return np.stack([fftconvolve(y, ir[:, q])[: len(y)] for q in (0, 1)], 1).astype("f")


def guitar(s, play, arm, seed=1, side=0.0, drive=7, cab="warm", wet=.6, dry=.7, long=.26, tag="soft", who="wall", bite=0.0):
    """One person. wet: the reverse gate, across both sides. dry: the amplifier, where the player stands. bite: a fuzz box beside it, without its bottom: what says guitar and not strings."""
    if not play:
        return np.zeros((s.N, 2), "f")
    di = strings(s, play, seed, arm, tag, who=who)
    y = electric.amp(di, drive, cab, 110, 2, .25, seed)
    w = backwards(y, long, seed)
    if bite:
        z = np.tanh(band(y, 420, 9000) / (y.std() + 1e-9) * 5)
        y = y + bite * y.std() * fx(band(z, 700, 7500), bell(3200, 4, .7))
    d = both(y) * np.sqrt([1 - side, 1 + side]).astype("f")
    w = w * np.sqrt([1 - .5 * side, 1 + .5 * side]).astype("f")
    return fx(dry * d + wet * w, bell(280, -2.5, .8), bell(2500, -1.5, .8), shelf(5200, 2), comp(-26, 2.5, 18, 200))


def far(y, seconds=3.2, dark=5200):
    """The room behind the wall."""
    return room(band(y, 260, 7000), seconds, 1.2, dark)


def swell(y, s, at, beats, gain=0.0):
    """The chord that starts at `at` seconds, heard backwards before it: a long run-up into a downbeat. Uses y's own first two beats."""
    a, long = round(at * SR), round(beats * s.U * SR)
    cut = y[a:a + round(1.6 * s.U * SR)].copy()
    tail = np.concatenate([cut, np.zeros((long, 2), "f")])
    w = room(tail, 2.6, 1.2, 6000)[:long][::-1].copy() * (np.linspace(0, 1, long, dtype="f") ** 2)[:, None]
    w *= cut.std() / (w[-long // 4:].std() + 1e-9)
    out = np.zeros_like(y)
    put(out, w, at - long / SR, gain)
    return out


# --- strummed hard, so that you hear the strum ---

def dips(s, strokes, seed, deep=.5, n=None):
    """The bar goes down with the stroke and the whole chord leans and comes back before the next: the hand that strums is holding it. strokes: [(seconds, how hard, seconds long)]."""
    rng, n = np.random.default_rng(seed), n or s.N // STEP + 2
    t, y = np.arange(n) * STEP / SR, np.zeros(n)
    for a, v, long in strokes:
        long, d = min(long, 1.6), deep * v * rng.uniform(.6, 1.25)
        i = slice(max(0, int(a * SR / STEP)), min(n, int((a + long) * SR / STEP) + 1))
        u = np.clip((t[i] - a) / long, 0, 1)
        y[i] -= d * np.sin(np.pi * u ** .62) ** 1.4  # quick down, slow back
    slow = np.arange(0, t[-1] + 2, .9)
    return y + np.interp(t, slow, rng.normal(0, .03, len(slow)))


def strummed(s, play, bar, tuning, seed, pickup="both", who="wall"):
    """Six strings, one hand, a pick. play: [(seconds, bar, beat, [a note for each string or None], how hard, seconds long, "D" "d" "U" "u" "x")]; x is the pick going through strings a hand lies on.
    One dry channel, from the string engine and the learned hand in instruments/guitar/solid.py."""
    play = sorted(play, key=lambda r: r[0])
    for r in play:
        assert all(m is None or m >= o for m, o in zip(r[3], tuning)), f"{r[3]} can't be played on {tuning}"
    ends = [min(r[5], (play[i + 1][0] if i + 1 < len(play) else 1e9) - r[0]) for i, r in enumerate(play)]
    for r, long in zip(play, ends):
        for m in r[3] if r[6] != "x" else ():
            if m is not None:
                ledger.note(who, r[0], m + float(np.round(bar[min(len(bar) - 1, int((r[0] + .02) * SR / STEP))] * 2) / 2), long)  # where the arm has it
    rows = solid.strummed([(t, b, q, notes, v, long, how in "Dd") for (t, b, q, notes, v, _, how), long in zip(play, ends) if how != "x"], seed, .8)
    rng, lean_, was = np.random.default_rng(seed + 9), 2.5, -1.
    for i, r in enumerate(rows):  # no two strokes dig into the same strings
        if r[0] - was > .05:
            lean_ = float(np.clip(.35 * lean_ + .65 * rng.uniform(-.5, 5.5), 0, 5))
        was = r[0]
        rows[i] = (*r[:3], r[3] * (.62 + .6 * np.exp(-((r[4] - lean_) / 1.5) ** 2)), *r[4:])
    for (t, _, _, notes, v, _, how) in play:
        if how == "x":
            rows += [(t + .006 * j, m, .05, v, k, "pick", .95) for j, (k, m) in enumerate((k, m) for k, m in enumerate(notes) if m is not None)]
    # a stretch at a time, from one silence to the next: it costs far less than one string five minutes long
    rows.sort(key=lambda r: r[0])
    out, i = np.zeros(s.N, "f"), 0
    while i < len(rows):
        j, end = i, 0.
        while j < len(rows) and (j == i or rows[j][0] < end + .9):
            end = max(end, rows[j][0] + rows[j][2])
            j += 1
        a = max(0, int((rows[i][0] - .1) * SR / STEP))
        n = min(s.N - a * STEP, round((end + .8) * SR) - a * STEP)
        y = solid.played(n, [(r[0] - a * STEP / SR, *r[1:]) for r in rows[i:j]], seed, tuning=tuning, pickup=pickup, bar=bar[a:a + n // STEP + 2], span=None, uneven=.6, late=.002)
        out[a * STEP:a * STEP + n] += y
        i = j
    return out


def howl(s, notes, seed, rate=5.2):
    """Feedback: a held note that the loudspeaker takes over and will not give back. notes: [(seconds, midi, seconds long, how loud)]. Grows out of the chord, wavers as the player leans, stops when a hand goes down."""
    rng, out = np.random.default_rng(seed), np.zeros(s.N, "f")
    for t, m, long, v in notes:
        n = round(long * SR)
        u = np.arange(n) / SR
        e = np.clip(u / (long * .75), 0, 1) ** 1.8 * np.clip((long - u) / .05, 0, 1)
        f = 440 * 2 ** ((m - 69 + .10 * np.sin(2 * np.pi * rate * rng.uniform(.9, 1.1) * u + rng.random()) * np.clip(u / long * 2 - .5, 0, 1) - .06 * np.exp(-u / .3)) / 12)
        p = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(p) + .28 * np.sin(2 * p + .4) + .12 * np.sin(3 * p + 1)
        a = round(t * SR)
        k = min(n, s.N - a)
        out[a:a + k] += (v * e * y)[:k].astype("f")
    return out


def stack(di, seed=1, side=0.0, drive=20, cab="fuzz", clean=.3, wet=.25, long=.24, extra=None):
    """The amplifiers. clean: how much of an amplifier that hardly breaks up stands beside the fuzz, .3 lets you hear the pick. wet: the backwards room. extra: something already loud (howl) that goes in after the fuzz."""
    a, b = electric.amp(di, drive, cab, 150, 3, .3, seed), electric.amp(di, 5, "chime", 150, 2, .6, seed + 1)
    e = np.sqrt(np.convolve(di ** 2, np.ones(2400) / 2400, "same"))
    a *= np.clip(e / (e.max() * .02), 0, 1).astype("f")  # its hiss and hum stop when the strings do
    y = (1 - clean) * a + clean * 1.5 * b + (0 if extra is None else extra * .1)
    w = backwards((1 - clean) * a + (0 if extra is None else extra * .1), long, seed)
    return fx(both(y) * np.sqrt([1 - side, 1 + side]).astype("f") + wet * w * np.sqrt([1 - .4 * side, 1 + .4 * side]).astype("f"), bell(280, -2, .8), comp(-22, 1.8, 30, 160))
