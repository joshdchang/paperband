"""How a note is held. One tool for every instrument that sustains: horns, harmonica, accordion, harmonium, tape, strings.

What gave our long notes away was that nothing happened in them. So nothing here is a rule for wobble: holds.npz keeps the movement of notes that real people held (banks/tools/holds_fit.py measured it, on CC0
recordings), and each of our notes borrows a stretch of one of them, never the same stretch twice:

    life(kind, midi, n, rng)      loudness, pitch, and each of the first sixteen partials on its own, from a player of that kind holding a note near this one
    contour(kind, long, rng)      what became of a whole note inside a piece of music. Most are loudest where they begin and leak away; a few grow; nobody swells in the middle every time
    go_on(y, need, rng)           a short recording made long by moving about inside it, not by going round a loop
    colour(y, hz, parts, ..)      those partials laid on a recording, top partials arriving after the low ones and leaving before them

Lend movement only to a recording that has none: one that is short, looped, or bent into a melody. A long recording of a real player has its own, and twice as much is seasick: string
sections and the harmonium were believed less (4 for 5, 7 for 8) when they were given some, where the accordion went from 3 to 7."""
from functools import lru_cache
from pathlib import Path

import numpy as np

from .. import SR
from ..sound import db

RATE, PARTS, STEP = 50, 16, 24  # holds.npz has fifty points a second; everybody moves in steps of 24 samples


@lru_cache(maxsize=1)
def _kept():
    z = np.load(Path(__file__).with_name("holds.npz"))
    return {k: z[k] for k in z.files}


def life(kind, midi, n, rng, much=1.0):
    """(dB, cents, dB of each partial [n, 16]), a point every STEP samples. Longer than anybody held it: another stretch follows, faded in."""
    d, want = _kept(), int(np.ceil(n * STEP / SR * RATE)) + 2
    ends = d[kind + ".ends"]
    begins, near = np.r_[0, ends[:-1]], np.abs(d[kind + ".midi"] - midi)
    rows, have, blend = np.zeros((want, 2 + PARTS)), 0, RATE // 2
    order = np.argsort(near + rng.uniform(0, 7, len(near)))
    turn = 0
    while have < want:
        i = order[turn % min(len(order), 8)]
        a, z = begins[i], ends[i]
        long = min(z - a, want - have + (blend if have else 0))
        at = a + int(rng.integers(0, z - a - long + 1))
        got = np.concatenate([d[kind + ".loud"][at: at + long, None] / 8, d[kind + ".cents"][at: at + long, None] / 2, d[kind + ".parts"][at: at + long] / 8], 1)
        if rng.uniform() < .5:
            got = got[::-1]  # a wander is as good backwards
        lap = min(blend, have, long)
        if lap:
            w = np.linspace(0, 1, lap)[:, None]
            rows[have - lap: have] = rows[have - lap: have] * np.sqrt(1 - w) + got[:lap] * np.sqrt(w)
        rows[have: have + long - lap] = got[lap: long][: want - have]
        have += max(1, long - lap)
        turn += 1
    x = np.arange(n) * STEP / SR * RATE
    k = np.arange(want)
    out = np.stack([np.interp(x, k, c) for c in rows.T], 1) * much
    return out[:, 0], out[:, 1], out[:, 2:]


def contour(kind, long, rng, much=1.0):
    """u (0-1 through the note) -> dB, 0 where it is loudest: the course of one real note about this long. kind: "reed" "blown" "bowed"."""
    d = _kept()
    seconds, curve = d[kind + ".seconds"], d[kind + ".curve"] / 4
    near = np.argsort(np.abs(np.log(seconds / max(.3, long))) + rng.uniform(0, .7, len(seconds)))[: 12]
    i = near[int(rng.integers(len(near)))]
    c = curve[i]
    k = int(np.clip(3 * long / seconds[i] - 3, 0, 5))  # a short note's bumps, stretched, would be surges nobody plays
    if k:
        w = np.hanning(2 * k + 3)[1:-1]
        c = np.convolve(np.pad(c, k, "edge"), w / w.sum(), "valid")
    c = np.maximum(c, -9) * much  # the last of a note is the instrument's own business
    grid = np.linspace(0, 1, len(c))
    return lambda u: np.interp(u, grid, c)


def go_on(y, need, rng, hz=220.0, start=None):
    """As long as it is wanted, by stepping from place to place inside the steady part, each step landing where the wave fits."""
    if len(y) >= need:
        return y[:need]
    m = y.mean(1)
    hop = SR // 50
    e = np.sqrt(np.array([np.mean(m[i: i + hop] ** 2) for i in range(0, len(m) - hop, hop)]) + 1e-12)
    good = np.nonzero(e > .6 * np.median(e[len(e) // 5: max(len(e) // 5 + 1, 4 * len(e) // 5)]))[0]
    a = int((start if start is not None else min(.35, .25 * len(y) / SR)) * SR)
    z = int(good[-1]) * hop - hop
    lap = int(min(.09 * SR, max(.03 * SR, 6 * SR / hz), (z - a) / 4))
    if z - a < 4 * lap or z - a < .12 * SR:
        return np.pad(y, ((0, need - len(y)), (0, 0)))
    level = np.interp(np.arange(len(y)), np.arange(len(e)) * hop + hop / 2, np.convolve(np.pad(e, 4, "edge"), np.ones(9) / 9, "valid"))
    flat = y * (np.median(e[a // hop: z // hop]) / np.maximum(level, 1e-9)).astype("f")[:, None]
    flat[:a] = y[:a] + (flat[:a] - y[:a]) * np.linspace(0, 1, a, dtype="f")[:, None]
    out = np.zeros((need + SR, 2), "f")
    at = z - lap - int(rng.uniform(0, .25) * (z - a))
    out[: at + lap] = flat[: at + lap]
    have, here, w = at, at, np.linspace(0, np.pi / 2, lap, dtype="f")
    reach = int(SR / hz) + 1
    while have < need:
        seg = m[here: here + lap]
        there = int(rng.integers(a, max(a + 1, z - 2 * lap - reach)))
        for _ in range(6):
            if abs(there - here) > .2 * (z - a):
                break
            there = int(rng.integers(a, max(a + 1, z - 2 * lap - reach)))
        look = np.lib.stride_tricks.sliding_window_view(m[there: there + lap + reach], lap)[: reach]
        score = look @ seg / (np.linalg.norm(look, axis=1) * np.linalg.norm(seg) + 1e-9)
        k = int(np.argmax(score))
        there, r = there + k, float(np.clip(score[k], 0, 1))
        long = int(np.clip(rng.uniform(.25, .9) * (z - a), 2 * lap, z - there - lap))
        norm = 1 / np.sqrt(1 + 2 * r * np.cos(w) * np.sin(w))
        out[have: have + lap] = out[have: have + lap][: len(w)] * (np.cos(w) * norm)[: len(out) - have, None] + flat[there: there + lap][: len(out) - have] * (np.sin(w) * norm)[: len(out) - have, None]
        stop = min(len(out), have + lap + long)
        out[have + lap: stop] = flat[there + lap: there + lap + long][: max(0, stop - have - lap)]
        have, here = have + long, there + long
        if have + lap >= len(out):
            break
    return out[:need]


def colour(y, hz, parts, loud=None, lean=.12, begin=0.0, lead=0.0, stop=None, gone=6.0):
    """y (n, 2) at pitch hz, its partials each following `parts` (dB, a row every STEP samples). loud: dB, the same clock; every dB softer takes `lean` dB more from each octave above the first partial.
    begin: seconds the sixteenth partial comes after the first, counted from `lead`. stop: seconds where it is let go; from there the top goes first, `gone` dB an octave in a tenth of a second."""
    size = 4096 if hz < 170 else 2048
    hop, n = size // 4, len(y)
    x = np.pad(y, ((size, size + hop), (0, 0)))
    frames = np.arange(0, n + size, hop)
    t = (frames - size / 2) / SR
    row = np.clip(np.round(t * SR / STEP).astype(int), 0, len(parts) - 1)
    oct_ = np.log2(np.arange(1, PARTS + 1))
    g = parts[row].copy()
    if loud is not None:
        g += lean * loud[row][:, None] * oct_[None]
    if begin:
        late = begin * (oct_ / 4)
        g -= 26 * np.exp(-np.maximum(0, t[:, None] - lead) / np.maximum(late / 2, 1e-3)[None]) * (late > 0)
    if stop is not None:
        g -= gone * np.clip((t[:, None] - stop) / .1, 0, 3) * oct_[None]
    k = np.fft.rfftfreq(size, 1 / SR) / hz
    fold = np.where(k <= PARTS, k, PARTS - 4 + np.abs((k - PARTS) % 8 - 4))  # above the sixteenth nobody measured: the same kind of movement
    pos = np.clip(fold - 1, 0, PARTS - 1.001)
    i = pos.astype(int)
    f = pos - i
    curve = db(np.clip(g[:, i] * (1 - f) + g[:, i + 1] * f, -60, 15)).astype("f")
    win = np.sqrt(np.hanning(size + 1)[:-1]).astype("f")
    out = np.zeros_like(x)
    cut = frames[:, None] + np.arange(size)[None]
    for c in (0, 1):
        z = np.fft.irfft(np.fft.rfft(x[:, c][cut] * win, axis=1) * curve, size, axis=1).astype("f") * win
        for a, q in zip(frames, z):
            out[a: a + size, c] += q
    return out[size: size + n] / 2
