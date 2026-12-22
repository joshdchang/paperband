"""Electric guitar and bass, recorded straight off the pickups (FreePats FSBS and Karoryfer Growlybass, CC0), and then an amplifier.

The strings have to be added together BEFORE the distortion. Distort each string alone and a chord never growls."""
import json
from functools import lru_cache

import numpy as np
import soxr
from scipy.signal import butter, fftconvolve, sosfilt

from .. import BANKS, ledger
from ..sound import SR


@lru_cache(None)
def index(kind):
    return json.loads((BANKS / kind / "index.json").read_text())


@lru_cache(None)
def roots(kind, tag):
    return sorted({int(k.split("_")[0]) for k in index(kind) if k.split("_")[1] == tag})


@lru_cache(600)
def note(kind, midi, tag, take, sec=3.2):
    near = min(roots(kind, tag), key=lambda m: (abs(m - midi), m))
    takes = [k for k in index(kind) if k.startswith(f"{near}_{tag}_")]
    k = takes[take % len(takes)]
    info = index(kind)[k]
    ratio = 2 ** ((midi - near - info["cents"] / 100) / 12)
    x = np.load(BANKS / kind / f"{k}.npy", mmap_mode="r")[: int((sec + .1) * SR * ratio)]
    return (soxr.resample(np.asarray(x), SR * ratio, SR) / info["level"] * .1).astype("f")


def lowpass(x, hz, order=1):
    return sosfilt(butter(order, hz, fs=SR, output="sos"), x).astype("f")


def strings(strokes, n, seed, kind="guitar", tag="hard", tune=2.0, who=None):
    """strokes: (seconds, [notes low to high], how hard 0-1, seconds long, palm on the strings 0-1, down?) -> one dry channel of n samples.

    One hand: a new stroke stops what it lands on. For strings that ring on through each other, play several one-string guitars and add them.
    kind "guitar" has tags hard and soft (soft is picked by itself under .45); kind "bass" has p, f, ff and staccato."""
    rng, out = np.random.default_rng(seed), np.zeros(n, "f")
    strokes = sorted(strokes, key=lambda s: s[0])
    drift = rng.normal(0, tune, 128)
    for i, (t, notes, v, d, palm, down) in enumerate(strokes):
        stop = min(t + d, strokes[i + 1][0] if i + 1 < len(strokes) else 1e9)
        order = notes if down else notes[::-1]
        gap = (.0032 if len(notes) < 4 else .0045) * rng.uniform(.7, 1.3)
        for j, m in enumerate(order):
            ledger.note(who or kind, t, m, stop - t)
            y = note(kind, m, tag if v > .45 or kind == "bass" else "soft", int(rng.integers(8)))
            a = t + j * gap
            k = min(len(y), max(200, round((stop - a) * SR) + 260))
            y = y[:k].copy()
            w = 2 ** (drift[m] / 1200 * rng.uniform(.4, 1.2))
            y = np.interp(np.arange(0, k - 1, w), np.arange(k), y).astype("f")
            u = np.arange(len(y)) / SR
            if palm:
                y = (1 - palm) * y * .55 + palm * lowpass(y, 1900 + 900 * v) * 1.5 * np.exp(-u / (.055 + .05 * (1 - palm))).astype("f")
            f = min(len(y), 300)
            y[-f:] *= np.linspace(1, 0, f, dtype="f") ** 1.5
            b = round(a * SR)
            if 0 <= b < n:
                y = y[: n - b]
                out[b: b + len(y)] += y * v * rng.uniform(.92, 1.06) * (1 if j == 0 or not down else .9)
    return out


# Loudspeakers, drawn by hand: (Hz, dB)
CAB = dict(
    brit=[(30, -30), (70, -9), (95, 0), (130, 2.5), (220, 0), (420, -4), (800, -3), (1300, -1), (2000, 2.5), (2700, 5), (3500, 4), (4300, 1), (5200, -5), (6500, -14), (9000, -28), (20000, -60)],
    chime=[(30, -34), (80, -12), (120, -1), (200, 1.5), (350, -1), (650, -3.5), (1100, -1.5), (1800, 1), (2600, 3), (3600, 5.5), (4700, 3.5), (6000, -3), (7500, -11), (10000, -24), (20000, -55)],
    warm=[(30, -34), (80, -8), (120, 0), (200, 1.5), (350, 0), (650, -1.5), (1100, -1), (1800, -1), (2600, -2.5), (3600, -6), (4700, -11), (6000, -18), (8000, -30), (20000, -62)],
    small=[(30, -50), (120, -24), (220, -7), (400, 0), (800, 2), (1500, 3), (2600, 2), (3400, -4), (4500, -16), (8000, -40), (20000, -70)],
    fridge=[(25, -20), (45, -3), (70, 1.5), (120, 1), (250, -2), (500, -3), (900, 0), (1600, 1.5), (2600, 0), (3600, -6), (5000, -16), (9000, -36), (20000, -60)])


@lru_cache(None)
def speaker(kind, seed=0, size=2048):
    """A loudspeaker and one microphone: the drawn curve with small, uneven teeth in it, and no pre-echo."""
    f = np.fft.rfftfreq(size * 4, 1 / SR)
    hz, g = zip(*CAB[kind])
    rng = np.random.default_rng(seed + 77)
    x = np.log2(np.maximum(f, 20))
    teeth = sum(rng.uniform(.4, 1.3) * np.sin(2 * np.pi * (x * r + rng.random())) for r in (2.1, 3.7, 6.3, 9.1)) * np.clip((x - 7.5) / 2, 0, 1)
    lin = 10 ** ((np.interp(x, np.log2(hz), g) + teeth) / 20)
    c = np.fft.irfft(np.log(lin + 1e-6))
    w = np.zeros_like(c)
    w[0], w[1: len(c) // 2], w[len(c) // 2] = 1, 2, 1
    h = np.fft.irfft(np.exp(np.fft.rfft(c * w)))[:size]
    h[-600:] *= np.linspace(1, 0, 600)
    return (h / np.sqrt((np.abs(np.fft.rfft(h, 8192))[34:700] ** 2).mean())).astype("f")


def amp(di, drive, cab="brit", tight=130, push=6, bite=0.0, seed=0, sag=0.0):
    """One dry channel in, one amplified channel out, at a fixed level.

    drive in dB: 5 clean, 12 frays when you dig in, 18 a crunch, 26 a lot, 36 a wall (which reads as metal).
    tight: Hz under which the bass is held back before the distortion. push: dB of extra middle. bite: extra pick."""
    fast, out = SR * 4, np.zeros(len(di), "f")
    live = np.flatnonzero(np.abs(di[: len(di) // 512 * 512]).reshape(-1, 512).max(1) > 1e-5)
    if not len(live):
        return out
    a, z = live[0] * 512, min(len(di), (live[-1] + 60) * 512)
    x = soxr.resample(di[a:z].astype("f"), SR, fast)
    sos = lambda *q, **k: butter(*q, fs=fast, output="sos", **k)
    x = x * (.05 / (np.sqrt((di[a:z] ** 2).mean()) + 1e-9))
    x = sosfilt(sos(1, tight, btype="highpass"), x)
    x = x + (10 ** (push / 20) - 1) * sosfilt(sos(1, [650, 2600], btype="bandpass"), x) + bite * sosfilt(sos(1, 3200, btype="highpass"), x)
    if sag:
        x = x / (1 + sag * sosfilt(sos(1, 7), np.abs(x)) / .05)
    x = np.tanh(x * 10 ** (drive / 20) + .22) - np.tanh(.22)
    x = sosfilt(sos(1, [45, 7800], btype="bandpass"), x)
    x = sosfilt(sos(2, 11000), np.tanh(1.7 * x - .1) + np.tanh(.1))
    y = soxr.resample(x.astype("f"), fast, SR)[: z - a]
    y = fftconvolve(y, speaker(cab, seed))[: z - a].astype("f")
    out[a: a + len(y)] = y * (.1 / (np.sqrt((y ** 2).mean()) + 1e-9))
    return out
