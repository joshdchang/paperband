"""The first synthesisers."""
from functools import partial

import numpy as np
from numba import njit

from .. import SR
from ..sound import add, db, fade, highpass, lowpass
from . import instrument
from .playing import FULL, RANGE, STEP, drawn, grid, smooth, wander

@njit(cache=True)
def saws(freq, width, phase, shape):
    """One oscillator, band-limited. shape: 0 a saw, 1 a pulse."""
    out = np.empty(len(freq), np.float32)
    for i in range(len(freq)):
        d = freq[i]
        phase += d
        phase -= np.floor(phase)

        def edge(p):
            if p < d:
                p = p / d
                return p + p - p * p - 1
            if p > 1 - d:
                p = (p - 1) / d
                return p * p + p + p + 1
            return 0.0
        y = 2 * phase - 1 - edge(phase)
        if shape:
            q = phase + width[i]
            q -= np.floor(q)
            y -= 2 * q - 1 - edge(q)
        out[i] = y
    return out


@njit(cache=True)
def ladder(x, cutoff, res, drive):
    """Four stages in a row, each one bending as a transistor does, and what comes out fed back to the start. Run twice a sample. cutoff in Hz."""
    out = np.empty(len(x), np.float32)
    a = b = c = d = last = 0.0
    for i in range(len(x)):
        g = 1 - np.exp(-2 * np.pi * min(cutoff[i], 15000.0) / 96000)
        for k in (0.5, 1.0):
            u = np.tanh(drive * (last + (x[i] - last) * k) - res * d)
            a += g * (u - np.tanh(a))
            b += g * (np.tanh(a) - np.tanh(b))
            c += g * (np.tanh(b) - np.tanh(c))
            d += g * (np.tanh(c) - np.tanh(d))
        last = x[i]
        out[i] = d * (1 + 0.5 * res)
    return out


def synth(name, notes, seconds, seed=0, filter=None):
    """Nothing holds still: every oscillator drifts, no two notes get the same filter, and the filter follows how hard and how long a note is held.
    filter: [(seconds, 0-1)], a hand on the knob; half way is where the player would leave it."""
    rng, n, bass = np.random.default_rng(seed), int(seconds * SR), name == "synth_bass"
    t = grid(seconds + 4)
    hand = drawn(filter, t) if filter else np.full(len(t), 0.5) + 0.05 * wander(rng, len(t), 2.5)
    heat = 3 * wander(rng, len(t), 3.0)  # the whole box, in cents
    out, before, notes = np.zeros((n, 2), "f"), None, sorted(notes)
    for i, (when, midi, long, v) in enumerate(notes):
        if bass and i + 1 < len(notes):
            long = min(long, notes[i + 1][0] - when + 0.01)  # one voice
        fall = 0.09 if bass else 0.55
        m = int((long + fall * 2.2) * SR)
        u = np.arange(m // STEP + 3) * STEP / SR
        k = max(0, round(when * SR / STEP))
        knob, warm = (np.interp(np.arange(len(u)) + k, np.arange(len(t)), z) for z in (hand, heat))
        slide = 100 * (before - midi) * np.exp(-u / 0.022) if bass and before is not None and when - notes[i - 1][0] - notes[i - 1][2] < 0.04 else 0
        before = midi
        f0 = 440 * 2 ** ((midi - 69) / 12)
        y = np.zeros(m, "f")
        side = np.zeros(m, "f")
        for j, (octave, level, shape) in enumerate([(0, 0.75, 0), (0, 0.55, 1), (-1, 0.7, 1)] if bass else [(0, 0.6, 0), (0, 0.6, 0), (0, 0.35, 1), (-1, 0.3, 1)]):
            apart = (rng.normal(0, 3) if bass else (-6.5, 6.5, 0, 0)[j] + rng.normal(0, 2)) + (2.5 if bass else 5.5) * wander(rng, len(u), 1.7 if bass else .8) + warm + slide
            hz = np.interp(np.arange(m), np.arange(len(u)) * STEP, f0 * 2 ** octave * 2 ** (apart / 1200)) / SR
            width = 0.5 + 0.17 * np.sin(2 * np.pi * rng.uniform(0.2, 0.5) * np.arange(m) / SR + rng.uniform(0, 6))
            z = level * saws(hz, width, rng.uniform(), shape)
            y += z
            if not bass:
                side += z * (1, -1, 0.3, 0)[j]
        noise = lowpass(rng.normal(size=m).astype("f"), 5000, 1) * 0.02
        rise, sink, keep = (0.004, 0.24 + 0.2 * rng.uniform(), 0.32) if bass else (0.05 + 0.25 * (1 - v), 1.4, 0.6)
        env = np.minimum(1 - np.exp(-u * 3 / rise), 1) * (keep + (1 - keep) * np.exp(-np.maximum(0, u - rise) / sink))
        env = np.where(u < long, env, np.interp(long, u, env) * np.exp(-(u - long) / (fall / 3)))
        open_ = (np.log2(170 / 55) + 2.1 * v + 1.6 * v * env / max(env.max(), 1e-3)) if bass else (np.log2(260 / 55) + 1.7 * v + 1.5 * v * env + 0.12 * wander(rng, len(u), 0.8))
        cutoff = 55 * 2 ** (open_ + (0 if bass else .5) + 0.45 * np.log2(f0 / (65 if bass else 262)) + 3.6 * (knob - 0.5) + rng.normal(0, 0.09))
        cut = np.interp(np.arange(m), np.arange(len(u)) * STEP, cutoff)
        amp = np.minimum(1 - np.exp(-u * 4 / (0.005 if bass else rise)), 1) * ((0.72 + 0.28 * np.exp(-u / 0.5)) if bass else 1.0)
        amp = np.where(u < long, amp, np.interp(long, u, amp) * np.exp(-(u - long) / (fall / 3)))
        amp = smooth(np.convolve(np.pad(amp, 1, "edge"), [0.25, 0.5, 0.25], "valid"), m)[:, 0]
        res, drive = (0.9, 1.5) if bass else (0.55, 0.8)
        mid = ladder((y + noise).astype("f"), cut, res, drive) * amp
        both = np.stack([mid, mid], 1)
        if not bass:
            edge = ladder(side.astype("f"), cut * 0.9, res, drive) * amp * 0.95
            both = both + np.stack([edge, -edge], 1)
        ref = np.sqrt((mid[int(0.02 * SR) : int(0.5 * SR)] ** 2).mean()) + 1e-9
        both *= np.float32(db(FULL + RANGE * np.log10(max(v, 0.05)) - 1.5 * max(0, (midi - 72) / 12)) / ref) if bass else np.float32(0.9 * db(FULL + RANGE * np.log10(max(v, 0.05))) / (np.sqrt((mid**2).max()) / 2.2 + 1e-9))
        add(out, fade(both.astype("f"), 0, 0.02), when + rng.normal(0, 0.002 if bass else 0.004))
    if not bass:
        out = _ensemble(out, rng)
    return fade(highpass(out, 28), 0, .02)


def _ensemble(x, rng):
    """Two short delays that never stop moving, as the old string machines had."""
    n = len(x)
    s = np.arange(n) / SR
    y = 0.62 * x
    for c in (0, 1):
        for rate, deep in ((0.45, 1.7), (5.1, 0.13)):
            at = np.arange(n) - (9 + 3 * c + deep * np.sin(2 * np.pi * rate * s + rng.uniform(0, 6))) * SR / 1000
            y[:, c] += (0.38, -0.38)[c] * np.interp(at, np.arange(n), x.mean(1), left=0)
    return y.astype("f")


for name in ("synth_bass", "synth_poly"):
    instrument(name)(partial(synth, name))
