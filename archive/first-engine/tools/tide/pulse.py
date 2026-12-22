"""A low string, a physical drum membrane and a single recurring brushed accent."""

import numpy as np
from .model import (
    SR,
    N,
    bars,
    at,
    zeros,
    put,
    timeline,
    controls,
    modes,
    edge_env,
    room,
    fx,
    comp,
    bell,
    band,
    filtered_noise,
    hz,
    reflections,
)
from .strings import string_note


def membrane(rng, kind):
    if kind == "kick":
        t = timeline(0.71)
        k = controls(len(t))
        curve = 1 + 0.96 * np.exp(-k / 0.024) + 0.82 * np.exp(-k / 0.0041)
        z = modes(
            len(t),
            [
                [51.6, 1.0, 7.8, -1.52],
                [81.5, 0.31, 14, 0.27],
                [134.6, 0.29, 19, 0.4],
                [182.7, 0.21, 34.0, -1.29],
                [307.4, 0.18, 67, 0.4],
            ],
            curve,
        )
        z += 0.26 * filtered_noise(rng, len(t), 281, 2530) * np.exp(-t * 104)
        z += 0.16 * filtered_noise(rng, len(t), 1885, 7210) * np.exp(-t * 247)
        return edge_env(np.tanh(1.32 * z), 0.00064, 0.087)
    if kind == "skin":
        t = timeline(0.525)
        k = controls(len(t))
        m = np.array(
            [
                [188, 0.91, 21, -0.41],
                [231, 0.68, 18, 0.36],
                [294, 0.33, 23, 0.3],
                [362, 0.43, 26, -1.82],
                [545, 0.32, 29, 0.43],
                [937, 0.17, 42, -0.6],
            ]
        )
        z = modes(len(t), m, 1 + 0.31 * np.exp(-k / 0.009))
        # Short bursts from a second, loosely tensioned head.
        a = filtered_noise(rng, len(t), 890, 11100)
        b = filtered_noise(rng, len(t), 330, 2380)
        env = 1 + 0.53 * np.sin(140 * t) * np.exp(-34 * t)
        z += 0.8 * b * np.exp(-31 * t) + 0.53 * a * np.exp(-15 * t) * env
        return edge_env(np.tanh(z * 0.93), 0.00053, 0.028)
    if kind == "wood":
        t = timeline(0.201)
        z = modes(
            len(t),
            [
                [511, 0.52, 53, 0],
                [1040, 0.63, 92, 1.27],
                [1296, 0.36, 48, 1.1],
                [3576, 0.17, 168, 0.18],
            ],
        )
        z += filtered_noise(rng, len(t), 930, 8510) * np.exp(-57 * t) * 0.58
        return edge_env(z, 0.00024, 0.029)
    t = timeline(0.257)
    x = filtered_noise(rng, len(t), 3891, 13811)
    # Fine wire strainer hush.
    return edge_env(
        x * np.exp(-t * rng.uniform(18, 32)), rng.uniform(0.002, 0.012), 0.051
    )


def strikes(i):
    kick = []
    snare = []
    hat = []
    if i in (15, 27, 37, 46, 47, 48, 49, 51, 62, 63):
        return [], [], []
    if i in (16, 52):
        return [2], [3], [2, 2.5, 3, 3.5]
    if 8 <= i <= 11 or 29 <= i <= 35:
        kick = [0, 2.5] if i % 2 == 0 else [0, 3.54]
        snare = [2]
        hat = [0.5, 1.5, 3, 3.5] if i % 2 else [1, 1.5, 3, 3.5]
    if i in (12, 13, 14, 36, 50):
        kick = [0, 2.5] if i in (12, 13) else [0, 1.52, 2.5]
        snare = [1, 3]
        hat = [0.5, 1.5, 2.0, 2.5, 3.5]
    if bars[i]["section"] in ("flood", "crest"):
        kick = [[0, 1.5, 2.5], [0, 2, 2.5], [0, 1.5, 2.5, 3.52], [0, 1.5]][i % 4]
        if i in (24, 26, 60):
            kick = [0, 2.47]
        snare = [1, 3]
        hat = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
        if i % 4 == 1:
            hat.pop(2)
    return kick, snare, hat


def drums(n=N):
    rng = np.random.default_rng(883)
    low = zeros(n)
    high = zeros(n)
    touch = zeros(n)
    for i, b in enumerate(bars):
        q = i * 4
        if at(q) >= n / SR:
            break
        big = b["section"] in ("flood", "crest")
        verse = i < 12 or 28 <= i <= 35
        cut = b["cut"]
        k, s, h = strikes(i)
        if i in (4, 5, 6, 7, 28):
            for x in [2] if i != 7 else [2, 3.51]:
                put(touch, membrane(rng, "wood"), at(q + x) + 0.016, -16, 0.12)
        amount = (0.89 if i >= 52 else 0) if big else -6.8 if verse else -3.64
        for j, x in enumerate(k):
            if x >= cut:
                continue
            accent = i in (16, 38, 52) and j == 0
            gain = amount + (1.65 if accent else 0) - (2.16 if j else 0)
            when = at(q + x) + (rng.uniform(-0.005, 0.004) if j else -0.001)
            put(low, membrane(rng, "kick"), when, gain)
            if accent:
                t = timeline(0.93)
                hit = np.sin(
                    2 * np.pi * (43.65 * t + 1.41 * (1 - np.exp(-31 * t)))
                ) * np.exp(-5.42 * t)
                put(low, edge_env(hit, 0.005, 0.23), when + 0.018, gain - 1.89)
        for j, x in enumerate(s):
            if x >= cut:
                continue
            when = at(q + x) + rng.uniform(0.009, 0.022)
            put(
                high,
                membrane(rng, "skin"),
                when,
                amount + (-7.08 if verse else -4.6) + rng.uniform(-0.63, 0.37),
            )
            put(high, membrane(rng, "wood"), when - 0.009, amount - 7.4, 0.13)
            if big:
                put(high, membrane(rng, "skin"), when + 0.013, amount - 12.8, -0.48)
                put(high, membrane(rng, "wood"), when + 0.023, amount - 9.8, 0.73)
            if i in (22, 36, 44, 58) and j:
                put(high, membrane(rng, "skin"), when + 0.263, amount - 9.8, -0.31)
        for j, x in enumerate(h):
            if x >= cut:
                continue
            vel = amount - 16.4 + rng.uniform(-1.3, 0.39) + (1.41 if x % 1 else -2.11)
            put(
                touch,
                membrane(rng, "wire"),
                at(q + x) + rng.uniform(-0.015, 0.009),
                vel,
                0.27 if j % 2 else -0.31,
            )
        if i in (16, 38, 52):
            t = timeline(1.71)
            for j in [-1, 1]:
                y = filtered_noise(rng, len(t), 2930, 14600) * np.exp(-t * 3.61)
                put(
                    touch,
                    edge_env(y, 0.027, 0.3),
                    at(q + (0 if i == 38 else 2)),
                    -24.61,
                    j * 0.84,
                )
    x = (
        low
        + high
        + 0.46 * room(high, 1.04, 0.94, 6250)
        + touch
        + 0.64 * reflections(high + touch)
    )
    return fx(x * 0.13, comp(-17.6, 1.86, 17, 114), bell(485, -1.56))


def bottom(n=N):
    rng = np.random.default_rng(537)
    bass = zeros(n)
    for i, b in enumerate(bars):
        q = i * 4
        if at(q) >= n / SR:
            break
        if i < 4 or i in (46, 47, 62, 63):
            continue
        p = b["root"]
        cut = b["cut"]
        main = b["section"] in ("crest", "flood")
        notes = [(0, p, 0.83)]
        if i in (16, 52):
            notes = [(2, p, 1.11)]
        elif main and cut >= 3.5:
            notes = [(0, p, 1.0), (2.5, p, 0.79)]
            if i in (18, 22, 38, 40, 42, 54, 56, 58):
                notes.insert(1, (1.51, p + 12, 0.6))
            if i in (17, 41, 57):
                notes = [(0, p, 0.95), (2, p, 0.77), (3.5, p + 1, 0.59)]
            if i in (21, 55):
                notes = [(0, p, 1.04), (1.49, p + 7, 0.67), (2.5, p, 0.82)]
        elif i in (8, 10, 12, 13, 31, 33, 35, 36, 50):
            notes.append((2.51, p, 0.66))
        lev = (
            0
            if main
            else -8.1
            if i < 8 or i in (28, 29, 48, 49)
            else -4.37
            if i < 12 or 28 < i < 36
            else -2.61
        )
        for j, (beat, pitch, v) in enumerate(notes):
            if beat >= cut:
                continue
            start = at(q + beat) + rng.uniform(-0.008, 0.006)
            stop = at(q + (notes[j + 1][0] if j + 1 < len(notes) else cut))
            d = stop - start - (0.038 if j + 1 < len(notes) else 0.061)
            if d < 0.08:
                continue
            x = string_note(pitch, 0, d, v, 0.24, rng, stop=0.097, bass=True)
            t = timeline(d)
            f = hz(pitch)
            # Keep a sustained fundamental under the short bass attacks.
            sub = np.sin(2 * np.pi * f * t + 0.01) * np.exp(-0.32 * t)
            low = edge_env(sub, 0.055, 0.085) * v
            y = 0.68 * band(x, 32, 2440) + 0.84 * low
            put(bass, np.tanh(y * 0.99), start, lev)
    return fx(0.15 * bass, bell(127, 1.15), bell(313, -1.1), comp(-19, 1.8, 27, 119))
