"""Shoegaze guitars: whole chords strummed with the tremolo arm in the hand, so that every chord leans, and a reverb that runs backwards.

How it was done, from people who were there (Sound On Sound, Tape Op; links in songs/lower-when-you-leave/NOTES.md): one or two guitars, hardly ever more, because each one added
"sounded smaller"; the arm loose, held all the time by the hand that strums; a tuning made up for the song so that some strings drone through every chord; a reverse reverb with none of the
dry guitar in it; close, dry amps; no chorus pedal, the arm is the chorus. The common mistake is thirty tracks and a lot of fuzz.

The bend happens to the strings, before the amplifier, so the notes of a chord slide together and growl together."""
import numpy as np
from scipy.signal import fftconvolve

from ... import ledger
from ... import SR
from ...sound import band, bell, both, comp, fx, put, room, shelf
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
