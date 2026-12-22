"""Una corda and open hammers on an old upright. No recorded keys."""

import numpy as np
import soundfile as sf
from soundings.dsp import db, band, put, room, trim
from tools.tide.model import hz, fx, comp, bell, shelf, controls, modes, filtered_noise
from .score import at, BEAT, SR, N, DIR, LAB
from .words import lead
from .hammers import MODEL, predict
from functools import lru_cache


@lru_cache(None)
def instrument():
    with np.load(MODEL) as data:
        return dict(zip(data["keys"], data["bank"]))


# Attacks in the vocal rhythm. Leave repeated syllables under the same hammer.
FIGURES = {
    "v1": (52, 0, 49, 52, 0, 54, 52, 49),
    "v2": (49, 52, 56, 54, 52, 0, 54),
    "v3": (49, 52, 57, 56, 54, 0, 56, 52),
    "v4": (49, 0, 54, 52, 0, 54),
    "v5": (52, 54, 0, 57, 54),
    "v6": (54, 57, 56, 59),
    "ja": (57, 56, 61, 59, 57, 0, 64, 59, 57),
    "jb": (57, 61, 59, 57),
    "jc": (52, 54, 57, 61, 59, 57),
    "jd": (54, 56, 57, 59, 64, 59),
    "f1": (49, 52, 49, 52, 0, 54, 52, 49),
    "f2": (52, 0, 56, 54, 52, 0, 54),
    "f3": (52, 54, 57, 56, 59, 57, 54),
    "f4": (49, 52, 0, 54, 52, 54),
    "f5": (52, 54, 0, 57, 54),
    "f6": (54, 57, 56, 57, 59),
    "ka": (57, 56, 61, 59, 57, 0, 64, 59, 57),
    "kb": (57, 61, 59, 57),
    "kc": (52, 54, 57, 61, 59, 57),
    "kd": (54, 56, 57, 59, 64, 61),
    "m1": (50, 52, 54),
    "m2": (50, 52, 54),
    "m3": (54, 56, 57, 0, 56, 57, 59),
    "m4": (56, 57, 59, 57, 59, 61),
    "m5": (59, 61, 62, 64, 61, 64),
    "m6": (61, 62, 64, 0, 66),
    "m7": (64, 62, 61),
    "za": (52, 54, 61, 59, 57),
    "zb": (57, 59, 64, 61, 59, 57, 61, 59, 0),
    "zc": (52, 54, 57, 61, 59, 57),
    "zd": (54, 57, 59, 61, 66, 64),
    "ze": (57, 56, 61, 59, 57, 0, 64, 59, 57),
    "zf": (50, 53, 52, 57),
}
# The peak note holds under a finger while this line moves below it.
FALLS = {
    "v2": [(10.46, 52)],
    "v4": [(26.36, 52)],
    "jb": [(8.07, 56), (8.99, 52)],
    "jd": [(24.9, 57), (25.45, 56)],
    "f2": [(10.43, 52)],
    "kb": [(8.04, 56), (8.99, 52)],
    "kd": [(24.71, 59), (25.77, 57)],
    "m6": [(32.39, 64)],
    "zb": [(9.43, 57), (10.01, 56), (10.69, 52)],
    "zd": [(25.83, 61), (26.29, 59), (27.18, 57)],
    "zf": [(10.14, 54), (10.68, 52)],
}


def notes():
    out = []
    for ln in lead():
        ns = FIGURES[ln.name]
        assert len(ns) == len(ln.hits) - 1
        events = [(u, p, False) for p, u in zip(ns, ln.hits) if p]
        events.extend((u, p, True) for u, p in FALLS.get(ln.name, ()))
        events.sort()
        for j, (u, p, ornament) in enumerate(events):
            stop = events[j + 1][0] if j + 1 < len(events) else ln.hits[-1]
            v = (
                0.5
                + 0.176 * min(1, (stop - u) / 0.9)
                + 0.149 * (u % 1 < 0.17 or u % 1 > 0.81)
                + 0.027 * (j == 0)
            )
            if ornament:
                v *= 0.74
            if ln.name in ("m1", "m2", "za", "zf"):
                v *= 0.91
            if ln.name[0] in "jkz" or ln.name in ("m5", "m6"):
                v *= 1.119
            out.append((ln.start + u, p, stop - u, min(0.997, v)))
    return sorted(out)


def hammer(p, d, v, rng):
    # Voicing, tuning and where each hammer hits are properties of the key.
    key = np.random.default_rng(6499 + p)
    f = hz(p) * np.exp2((key.normal(0.0, 1.28) + 2.93 * ((p - 62) / 21) ** 3) / 1200)
    n = int(round(SR * (d + 0.206)))
    t = np.arange(n) / SR
    rate = controls(n)
    model = predict(instrument(), p, v)
    k = np.arange(1, len(model) + 1)
    freq = f * k * np.sqrt(1 + model[:, 4] * (k * k - 1))
    gain = model[:, :2] / max(0.001, np.linalg.norm(model[:, :2].sum(1)))
    gain *= (
        key.lognormal(0, 0.066, len(k))[:, None]
        * rng.uniform(0.965, 1.03, len(k))[:, None]
    )
    # Two-stage decay. Detuned unisons arrive slightly after the near string.
    bank = []
    for weight, tune in [(1, -0.84), (0.59, 0.68), (0.32, 2.35)]:
        pitch = freq * np.exp2(key.uniform(0.8, 1.19) * tune / 1200)
        lag = key.uniform(0.0, 0.38) + 0.59 * k + key.normal(0.0, 0.54, len(k))
        for j in [0, 1]:
            bank.append(
                np.column_stack(
                    (pitch, gain[:, j] * weight, model[:, 2 + j], lag + 0.16 * j)
                )
            )
    # Short longitudinal shimmer of the struck wire.
    bank.append(
        np.column_stack(
            (freq * 1.003, gain.sum(1) * v * 0.44, 25.2 + 0.31 * k, 0.57 * k)
        )
    )
    x = modes(n, np.vstack(bank), np.exp2((2.37 * v * np.exp(-rate / 0.028)) / 1200))
    x *= np.minimum(1.0, t / (0.0058 - 0.0032 * v)) ** 2
    hammer = filtered_noise(rng, n, 319, 2938) * np.exp(-t / 0.0113)
    slap = filtered_noise(rng, n, 2790, 9986) * np.exp(-t / 0.0038)
    x += 0.051 * hammer + 0.051 * v**1.76 * slap
    x += modes(
        n,
        np.array(
            [
                [134, 0.098, 35, 1.0],
                [307, 0.12, 64, 0.5],
                [672, 0.071, 78, 1.2],
                [1099, 0.051, 90, 2.4],
            ]
        ),
    )
    x *= np.exp(-np.maximum(0, t - d) * 21)
    return trim(x, 0.001, 0.047).astype("f") * v**1.38


def piano():
    y = np.zeros((N, 2), "f")
    rng = np.random.default_rng(109)

    def play(q, p, d, v, mute=False):
        t = at(q) + rng.normal(0.009, 0.004)
        sustain = min(
            2.12, d * BEAT * (0.76 if mute else 0.98) + (0.07 if mute else 0.193)
        )
        x = hammer(p, sustain, v, rng)
        put(y, x, t, -2.3 if mute else 0, (p - 66) * 0.016)

    for q, p, d, v in notes():
        play(q, p + 12, d, v)
        if q > 144 and q < 191 or 206 < q < 229 or 235 < q < 277:
            if v > 0.88 or d > 1.25:
                play(q + 0.032, p, d, 0.57 * v, True)
    # Empty space between chords at the break and at the last turn.
    for q, p, d, v in [
        (191.95, 47, 2.81, 0.58),
        (195.96, 50, 3.07, 0.53),
        (200, 54, 2.75, 0.54),
        (204.0, 52, 2, 0.51),
        (231.995, 50, 2.62, 0.57),
        (231.984, 57, 2.05, 0.49),
        (284.12, 52, 1.91, 0.51),
        (287.97, 45, 3.61, 0.54),
    ]:
        play(q, p, d, v, True)
    y = fx(
        band(y, 83, 10500),
        bell(1375, -1.94),
        bell(490, -1.48),
        shelf(3660, -1.97),
        comp(-15, 1.97, 21, 163),
    )
    dry = y / np.std(y[SR * 8 : SR * 40]) * db(-21.5)
    diff = np.zeros_like(y)
    for d, g, pan in [
        (0.0097, -13, -0.74),
        (0.028, -13.5, 0.85),
        (0.749 * BEAT, -21, -0.45),
        (1.5 * BEAT, -26, 0.67),
    ]:
        put(diff, band(dry[:, ::-1], 236, 3750), d, g, pan)
    wet = room(band(dry + diff, 188, 5550), 2.76, 1.12, 4965)
    return dry + diff + 0.874 * wet


if __name__ == "__main__":
    y = piano()
    np.save(DIR / "felt.npy", y)
    sf.write(LAB / "felt.wav", y, SR, "FLOAT")
    print(len(notes()), y.shape, y.std(), abs(y).max())
