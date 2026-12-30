"""One steel-string acoustic played across the strings, with pressure and travel time written for each stroke.

The four open chords in banks/acoustic are eqavox's Acoustic Guitar Chords (Freesound 683953, CC0).
Take them apart in memory. The hand can then fret, tune, catch and release strings independently.
A glancing return adds a little light to a string without killing the note that was already ringing.
With fingers=True the contact also uses flattop's measured bridge response (credits in banks/README.md).
"""

from bisect import bisect_right
from functools import lru_cache
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy import signal

from ... import BANKS, SR, ledger
from ...measure import level
from ...sound import band, comp, db, fade, fx, hz, modes, put, silence, through
from . import STANDARD, flattop


# (fundamental Hz, crossing time in ms) from low E to high E on each of the four sweeps.
TAKES = (
    ((82.75, 13), (110.3, 20), (164.8, 37), (221.5, 47), (262.25, 58), (331.75, 70)),
    ((82.75, 12), (131.75, 18), (164.75, 32), (195.75, 46), (262.5, 60), (331.8, 73)),
    ((82.5, 6), (124.25, 15), (165.25, 27), (195.75, 37), (246.4, 55), (331.5, 71)),
    ((98.25, 14), (124.0, 22), (146.5, 32), (196.0, 42), (246.0, 56), (394.0, 77)),
)
# The low E hardly speaks on those takes. For the bottom string take the clear, wound A down with it.
SOURCES = ((0,), (0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2, 2, 3), (0, 1, 2, 2, 3))
WEIGHT = (1.02, 1.14, 0.89, 0.90, 0.61, 0.54)
CENTS = (-1.7, 1.0, 0.3, 0.5, -1.6, 1.5)
BEFORE = 0.027


@lru_cache(maxsize=4)
def strings(take):
    """Split by the slightly sharp partials of each wire. Where pitches coincide, use when the hand got there."""
    y, rate = sf.read(BANKS / "acoustic" / f"chord{take}.flac", dtype="f")
    if rate != SR or y.ndim != 1:
        raise ValueError("Acoustic chord bank needs mono 48 kHz recordings")
    window = dict(fs=rate, nperseg=4096, noverlap=3072)
    freq, t, z = signal.stft(y[:140000], **window)
    freq, t = freq.astype("f"), t.astype("f")
    weights = []
    for (fund, start), stiffness in zip(TAKES[take], (5, 4, 3, 2, 4, 2)):
        k = np.maximum(1, np.round(freq / fund))
        partials = fund * k * np.sqrt(1 + stiffness * 1e-5 * (k * k - 1))
        sigma = np.hypot(rate / window["nperseg"], partials * 0.0045)
        harmonics = np.exp(-0.51 * ((freq - partials) / sigma) ** 2) * k**-0.55
        ringing = np.clip(0.16 + (t - start * 0.001) / 0.045, 0, 1)
        contact = np.exp(-(((t - start * 0.001) / 0.027) ** 2))
        # Give the brief, less pitched contact to the string being struck, once.
        edge = 0.011 + 0.022 * np.clip(freq / 3000, 0, 1) + 0.07 * harmonics**0.45
        weights.append(harmonics[:, None] * (0.04 + 0.96 * ringing)[None] + edge[:, None] * contact[None])
    w = np.array(weights)
    w /= np.maximum(w.sum(0), 0.004)
    return signal.istft(w * z, **window)[1]


class Hit(NamedTuple):
    time: float
    string: int
    note: int
    down: bool
    force: float


def crossing(score, hands, play, tuning, rng, *, fingers=False):
    """An unplayed string can still change frets. Time the left hand separately from the six contacts."""
    hits, grips = [], []
    for bar, chord in enumerate(score.bars):
        shapes = hands.get(bar, hands.get(chord, ()))
        strokes = play(bar) or ()
        if not shapes:
            if strokes:
                raise ValueError(f"bar {bar + 1} has strokes but no fretting")
            grips.append((score.at(bar), (None,) * 6))
            continue
        positions = {}
        for slot, shape in shapes:
            if len(shape) != 6 or any(c not in "0123456789x" for c in shape):
                raise ValueError(f"bar {bar + 1} needs six frets, got {shape!r}")
            notes = tuple(None if c == "x" else m + int(c) for c, m in zip(shape, tuning))
            positions[slot] = notes
            grips.append((score.at(bar, slot / 4) - 0.056, notes))
        for slot, strength, path, late, across in strokes:
            if not isinstance(path, str) or not path or any(c not in "123456" for c in path) or len(set(path)) != len(path):
                raise ValueError(f"bar {bar + 1} needs distinct string numbers, got {path!r}")
            if not 0 < strength <= 1 or across < 0:
                raise ValueError("stroke strength must be above 0 and at most 1, travel time must be nonnegative")
            grip = max((q for q in positions if q <= slot), default=None)
            if grip is None:
                raise ValueError(f"bar {bar + 1} needs a grip before its first stroke")
            t = score.at(bar, slot / 4) + late * 0.001
            order = [6 - int(c) for c in path]
            gaps = (0.5 + 0.5 * np.abs(np.diff(order))) * rng.lognormal(0, 0.21, len(order) - 1)
            ms = np.cumsum(np.r_[0, gaps]) / max(0.1, gaps.sum()) * across
            for j, (u, delay) in enumerate(zip(order, ms)):
                note = positions[grip][u]
                if note is None:
                    raise ValueError(f"bar {bar + 1} strikes muted string {6 - u}")
                force = strength * rng.lognormal(0, 0.17) * (0.87 if j == len(order) - 1 else 1.0)
                if fingers and across and len(order) > 1:
                    # The hand lifts away from the top as it rolls through a long stroke.
                    depth = min(1, across / 20) * (0.24 + 0.54 * strength)
                    force *= 1 + depth * (0.085 - 0.85 * (delay / across) ** 1.6)
                hits.append(Hit(t + delay * 0.001, u, note, order[-1] >= order[0], force))
    return sorted(hits), sorted(grips, key=lambda g: g[0])


def ringing(hits, grips, end, sustain, *, fingers=False):
    """Yield each hit, when it stops, and how much of it survives each subsequent pass."""
    changes = [[] for _ in range(6)]
    last = [None] * 6
    for t, notes in grips:
        for u, note in enumerate(notes):
            if note != last[u]:
                changes[u].append(t)
                last[u] = note
    for i, hit in enumerate(hits):
        t, u, _, _, v = hit
        if t >= end:
            break
        moves = changes[u]
        at = bisect_right(moves, t)
        until = min(t + 2.5, moves[at] - 0.024 if at < len(moves) else end, end)
        damp = []
        for j in range(i + 1, len(hits)):
            other = hits[j]
            if other.time >= until:
                break
            if other.string == u:
                if fingers:
                    # A glancing fingertip barely damps a moving wire. A deep pass takes it over.
                    depth = min(1, other.force / max(0.36, v))
                    drag = (0.48 if other.down else 0.17) * depth
                    left = ((1 - depth**1.75) ** 0.88 * (1 - drag)) ** (1 / sustain)
                else:
                    left = max(0, 1 - other.force / max(v, 0.3)) ** 0.88
                    left = (left * (0.52 if other.down else 0.83)) ** (1 / sustain)
                damp.append((other.time, left))
                if left < 0.12:
                    until = min(until, other.time + 0.04)
                    break
        yield hit, max(0, until - t), damp


def _pad(x, hit, time):
    """Replace part of the recorded pick attack with the first wave released by a broad fingertip."""
    _, u, note, down, v = hit
    pressure = np.clip((v - 0.25) / 0.36, 0, 1)
    if not pressure:
        return
    period = SR / hz(note)
    point = 0.215 + 0.02 * (pressure - 0.5) + 0.012 * (u - 3) / 3
    width = SR * (0.000076 + 0.00010 * pressure)
    # Two slopes of the displaced string, rounded where the finger lets go.
    lead = 32
    q = np.arange(-lead, period + lead)
    edges = np.tanh((q[None, :] - np.array([0, period * point, period])[:, None]) / width)
    wave = (1 - point) * edges[0] - edges[1] + point * edges[2]
    body = flattop.body()[0][flattop.STEEL.across[u]].mean(0)
    head = signal.fftconvolve(body, wave)[: round(SR * 0.078)]
    head *= np.cos(np.linspace(0, np.pi / 2, len(head))) ** 2 / max(1e-5, head[: round(0.024 * SR)].std())
    start = round(BEFORE * SR) - lead
    roll = np.cos(0.5 * np.pi * np.clip((time[: start + len(head)] - 0.016) / 0.062, 0, 1)) ** 2
    x[: len(roll)] *= 1 - 0.48 * roll * pressure
    x[start : start + len(head)] += head * pressure * (0.73 if u < 3 else 0.46) * (1 if down else -0.7)


def _glance(x, hit):
    """The narrow edge catches the higher modes of the same wire, particularly on the way back."""
    _, u, note, down, v = hit
    light = np.clip(1 - v / 0.46, 0, 1)
    if not light:
        return
    f0 = hz(note)
    k = np.arange(2, min(60, int(6500 / f0) + 1))
    if not len(k):
        return
    f = f0 * k * np.sqrt(1 + flattop.STEEL.stiff[u] * (k * k - 1))
    point = 0.156 + 0.015 * (u - 3) + 0.05 * v
    phase = np.pi * k * point
    a = np.sin(phase) * np.interp(f, [1000, 2100, 3150, 4100, 6100], [0, 0.82, 1, 0.69, 0])
    partials = np.column_stack([f, a, 10 + 0.0022 * f, -phase + (0 if down else np.pi)])
    edge = fade(modes(round(0.206 * SR), partials), 0.009, 0.036)
    edge *= 0.324 * light * (0.29 if down else 1) / max(1e-4, edge[: round(0.027 * SR)].std())
    start = round(BEFORE * SR)
    x[start : start + len(edge)] += edge


def sound(hit, duration, damp, lift, rng, *, fingers=False):
    """A wound string pulls a little sharp on release. A light brush has a short bright attack and very little sustain."""
    t, u, note, down, v = hit
    take = int(rng.choice(SOURCES[u]))
    source = max(1, u)
    fund, start = TAKES[take][source]
    voice = strings(take)[source]
    cents = CENTS[u] + rng.normal(0, 1.1)
    rate = hz(note + cents * 0.01) / fund
    n = round((max(duration, 0.12) + 0.115) * SR) + round(BEFORE * SR)
    speed = rate * (1 + 0.002 * v * np.exp(-np.arange(n) / (SR * 0.018)))
    at = start * 0.001 * SR + np.cumsum(speed) - BEFORE * SR * rate
    x = np.interp(at, np.arange(len(voice)), voice, left=0, right=0).astype("f")
    x[: round(0.026 * SR)] *= np.linspace(0, 1, round(0.026 * SR)) ** 1.3
    x /= np.sqrt(np.mean(x[: round(0.275 * SR)] ** 2)) + 0.0013
    brush = np.clip(1 - v / 0.50, 0, 1) * (0.73 if down else 1) * lift
    time = np.maximum(0, np.arange(n) / SR - BEFORE)
    decay = np.exp(-time * (6.3 * brush**2 + 0.37 * (u < 3) + 0.12))
    if fingers:
        # The contact has its own decay, but the same fret changes and stops as the recorded note.
        x *= decay
        _pad(x, hit, time)
        _glance(x, hit)
    count = round(0.119 * SR)
    x[-count:] *= np.cos(np.linspace(0, np.pi / 2, count)) ** 2
    for when, left in damp:
        q = round((when - t + BEFORE - 0.006) * SR)
        x[q:] *= np.interp(np.arange(len(x) - q), [0, 0.05 * SR], [1, left])
    if not fingers:
        x *= decay
    x = band(x, 61, min(17000, 3200 + v * 1250 + 135 * u + 3100 * brush))
    gain = v**0.97 * (0.78 + 0.22 * (v / 0.72) ** 0.5) * (1 if down else 1.21) * WEIGHT[u]
    return x * gain


def play(score, hands, strokes, *, tuning=STANDARD, capo=0, seed=0, who="sweep", space=1.25, lift=1.15, sustain=1.25, fingers=False, squeeze=1.61):
    """strokes(bar) gives (sixteenth, weight 0..1, string numbers in order, ms late, ms across).
    hands keys are chord names or bar indices. lift shortens glancing strokes. sustain controls how much of an old note a new stroke lets through.
    fingers rolls off the far strings, with a soft pad on deep strokes and a clear edge on light returns.
    squeeze is the compression ratio. Use 1 to keep the full distance between accents and brushes.
    """
    if len(tuning) != 6 or sustain <= 0 or lift < 0 or space < 0:
        raise ValueError("need six open strings, positive sustain, nonnegative lift and space")
    if not np.isfinite(squeeze) or squeeze < 1:
        raise ValueError("squeeze must be a finite compression ratio of at least 1")
    hits, grips = crossing(score, hands, strokes, tuple(n + capo for n in tuning), np.random.default_rng(seed + 3), fingers=fingers)
    out = silence(score.N)
    if not hits:
        return out
    rng = np.random.default_rng(seed)
    for hit, duration, damp in ringing(hits, grips, score.N / SR, sustain, fingers=fingers):
        y = sound(hit, duration, damp, lift, rng, fingers=fingers)
        spread = 0.045 * (hit.string - 2)
        put(out, y[:, None] * np.array([1 - spread, 1 + spread]), hit.time - BEFORE)
        ledger.note(who, hit.time, hit.note, duration)
    if space:
        out += space * 0.84 * through(out, flattop.walls(**flattop.ROOMS["place"]))[: score.N]
    out = band(out, 55, 13700)
    if not np.any(out):
        return out
    out = out * db(-20 - level(out))
    if squeeze > 1:
        out = fx(out, comp(-26, squeeze, 16, 209))
    return out * db(-20 - level(out))
