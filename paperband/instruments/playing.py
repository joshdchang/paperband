"""What a hand, a foot or a pair of lungs does to an instrument, for the files here that need somebody playing."""
import numpy as np

from .. import SR
from ..recordings import read
from ..sound import db, render_voice
from .hold import contour, go_on

STEP = 240  # samples between two points of a control: 5 ms
STRIKE = 0.06  # notes starting closer together than this are one chord
FULL = -20.0  # dB RMS of one note played as hard as it goes, over its first 0.4 s: the level all instruments share
RANGE = 28.0  # dB for ten times as hard: 0.5 -> -8 dB, 0.25 -> -17 dB

def grid(seconds):
    return np.arange(int(seconds * SR) // STEP + 3) * STEP / SR


def wander(rng, n, seconds):
    """A slow drift with no pattern to it, about 1 either way, changing over roughly this many seconds."""
    k = max(3, int(seconds * SR / STEP))
    w = np.hanning(k + 2)[1:-1]
    return np.convolve(rng.normal(size=n + k), w / np.sqrt((w**2).sum()), "valid")[:n]


def chords(notes):
    """Notes that start together: [(start, end, how hard, [notes])]."""
    out = []
    for n in sorted(notes):
        if out and n[0] - out[-1][0][0] < STRIKE:
            out[-1].append(n)
        else:
            out.append([n])
    return [(c[0][0], max(t + d for t, _, d, _ in c), float(np.mean([v for *_, v in c])), c) for c in out]


def leaned(notes, t, rng, start=0.62, end=0.72, peak=0.55, real=0.0):
    """Pressure over time from somebody who phrases: soft into a phrase, leaning somewhere past the middle of its chords, easing before the next, gone when nothing is held.
    A chord that follows another without a gap starts from wherever the last one left off."""
    p, left = np.zeros(len(t)), None
    rows = chords(notes)
    for i, (a, z, v, _) in enumerate(rows):
        nxt = rows[i + 1][0] if i + 1 < len(rows) else 1e9
        z = min(z, nxt)
        long = z - a
        lean = np.clip((long - 0.25) / 1.2, 0, 1)  # a short chord is one push, a long one is a phrase
        top = a + long * (peak + rng.uniform(-0.25, 0.25))
        lo, hi = (1 - (1 - k) * lean * rng.uniform(0.4, 1.3) for k in (start, end))
        lo = lo if left is None else left
        left = hi if nxt - z < 0.12 else None
        on = (t >= a) & (t < z)
        p[on] = v * np.interp(t[on], [a, a + 0.6 * (top - a), top, z], [lo, 0.5 * (lo + 1) + 0.12 * lean, 1, hi])
        if real and long > 0.45:  # what somebody really did with a breath or a bellows that long
            course = 10 ** (contour("reed", long, rng, real)((t[on] - a) / long) / RANGE)
            p[on] = p[on] * (1 - real) + v * course * real
            hi = course[-1] if len(course) else hi
            left = hi if left is not None else None
        if nxt - z > 0.02:
            late = (t >= z) & (t < min(nxt, z + 0.35))
            p[late] = v * hi * np.exp(-(t[late] - z) / 0.09)
    k = np.hanning(15)
    return np.convolve(p, k / k.sum(), "same")


def drawn(points, t):
    a = np.array(sorted(points), float)
    return np.interp(t, a[:, 0], a[:, 1])


def nearest(rows, midi, turn=0):
    """The recordings of the closest note; when there is only one, a neighbour takes every other turn."""
    order = sorted(rows, key=lambda r: abs(r["midi"] - midi))
    best = [r for r in order if r["midi"] == order[0]["midi"]]
    if len(best) == 1:
        best += [r for r in order[1:3] if abs(r["midi"] - midi) <= 2][:1]
    return best[turn % len(best)]


def held(folder, row, midi, seconds, pre=0.03):
    """One recording at this pitch for as long as it is wanted, at the level all instruments share. A short one goes on by moving about inside itself (hold.py), never round a loop."""
    y, lead = read(folder, row, 2 ** ((midi - row["midi"] - row["cents"] / 100) / 12), min(seconds, 24.0), pre)
    ease = -3.0 * max(0.0, (midi - 72) / 12)
    n = int(seconds * SR)
    return go_on(y, n, np.random.default_rng([row["onset"], int(midi * 100) % 9973, n]), 440 * 2 ** ((midi - 69) / 12)) * np.float32(db(FULL + ease - row["level"])), lead


def bent(y, cents, gain):
    """The same sound with its pitch and its level drawn by hand, a point every STEP samples."""
    n = len(y) - 8
    ctl = np.stack([2 ** (cents / 1200), gain], 1).astype("f")
    k = n // STEP + 3
    ctl = np.concatenate([ctl[:k], np.repeat(ctl[-1:], max(0, k - len(ctl)), 0)])
    return np.stack([render_voice(np.ascontiguousarray(y[:, c]), ctl, STEP, n, 0.0) for c in (0, 1)], 1)


def smooth(x, n):
    """A control at one point every STEP samples, as one value a sample."""
    return np.interp(np.arange(n), np.arange(len(x)) * STEP, x).astype("f")[:, None]
