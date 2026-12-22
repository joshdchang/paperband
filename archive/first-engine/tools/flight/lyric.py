"""A continuous pressure curve and oscillator across legato runs, with separate attacks."""

import numpy as np
from tools.tide.model import (
    at,
    SR,
    hz,
    zeros,
    modes,
    controls,
    put,
    band,
    room,
    fx,
    bell,
    comp,
    filtered_noise,
    setlevel,
)
from tools.tide.answer import felt
from .score import vocals


def phrase(line, rng, harmony=False):
    notes = line["notes"]
    start = at(notes[0][0])
    last = notes[-1]
    end = at(last[0] + last[2])
    n = round((end - start + 0.208) * SR)
    x = zeros(n)
    ts = controls(n, 48)
    pts = []
    power = []
    vibrato = np.zeros_like(ts)
    for j, (q, p, d, w) in enumerate(notes):
        a, b = at(q) - start, at(q + d) - start
        length = b - a
        if harmony:
            p = {
                48: 45,
                49: 45,
                50: 46,
                51: 48,
                52: 48,
                53: 50,
                55: 52,
                56: 53,
                57: 53,
                58: 55,
                59: 55,
                60: 57,
                61: 57,
                62: 58,
                64: 60,
                65: 62,
                67: 64,
            }[p]
            if w == "white" and p == 60:
                p = 61
            if w == "birds" and p == 58:
                p = 57
        next_t = at(notes[j + 1][0]) - start if j + 1 < len(notes) else b + 0.22
        delta = p - pts[-1][1] if pts else 0.0
        move = 0.044 if abs(delta) < 3 else 0.072 if abs(delta) < 6 else 0.102
        gap = next_t - b
        if j == 0:
            pts.extend([(0, p - (0.47 if length > 0.29 else 0.15)), (0.056, p)])
        else:
            prev = pts[-1][1]
            pts.extend(
                [
                    (a - move * 0.66, prev),
                    (a - 0.011, prev + delta * 0.21),
                    (a + 0.014, p - delta * 0.19),
                    (a + 0.044, p + min(0.14, max(-0.13, delta * 0.024))),
                    (a + 0.068, p),
                ]
            )
        if length > 0.41:
            v = ts - a
            vibrato += (
                np.sin(
                    2 * np.pi * (v * rng.uniform(4.65, 5.86) + 0.043 * np.cos(v * 4.1))
                )
                * np.clip((v - 0.16) * 3.14, 0, 1)
                * 0.13
                * np.clip((length - v) * 10.0, 0, 1)
            )
        if j == len(notes) - 1:
            pts.extend([(max(a + 0.075, b - 0.059), p), (b + 0.185, p - 0.67)])
        emphasis = 1 if d > 0.83 else 0.84 if d > 0.38 else 0.68
        if w.lower() in ("the", "a", "and", "for", "at", "as", "on", "i"):
            emphasis *= 0.76
        if w in ("birds", "white", "move", "room", "sea.", "light", "half", "breathe"):
            emphasis *= 1.18
        if j == 0:
            power.append((0, 0))
        else:
            power.append((a, emphasis * (0.16 if abs(delta) < 0.11 else 0.55)))
        power.extend(
            [
                (a + min(length * 0.4, 0.062), emphasis * 0.92),
                (a + length * 0.64, emphasis),
                (b, emphasis * (0.83 if gap < 0.092 else 0.57)),
            ]
        )
        if j == len(notes) - 1:
            power.append((b + 0.179, 0))
        if not harmony:
            initial = felt(
                p, min(1.75, length + 0.141), rng, strength=0.63 + emphasis * 0.11
            )
            put(x, initial, a, -11.78 + 20 * np.log10(emphasis), 0.04)
            if d > 0.8:
                put(
                    x,
                    felt(p + 12, 0.86, rng),
                    a + 0.009,
                    -26.38 + 20 * np.log10(emphasis),
                    -0.17,
                )
    u, values = zip(*pts)
    assert np.all(np.diff(u) >= 0)
    curve = np.interp(ts, u, values) + vibrato + 0.019 * np.sin(ts * 25 + 1.23)
    if harmony:
        curve += 0.037 * np.sin(ts * 18.1 + 1.16) - 0.045
    vectors = np.arange(1, 19)
    partial = vectors**-1.61 * np.array(
        [
            1.0,
            1.19,
            0.68,
            0.52,
            0.68,
            0.59,
            0.41,
            0.63,
            0.47,
            0.51,
            0.47,
            0.36,
            0.39,
            0.36,
            0.31,
            0.34,
            0.32,
            0.31,
        ]
    )
    osc = np.column_stack(
        (
            vectors * hz(57),
            partial,
            vectors * 0.0016,
            rng.uniform(-np.pi, np.pi, len(vectors)),
        )
    )
    y = modes(n, osc, 2 ** ((curve - 57) / 12), 48)
    y += 0.023 * filtered_noise(rng, len(y), 2170, 5380)
    strength = np.interp(np.arange(n) / SR, *zip(*power)).astype("f")
    y *= strength
    put(x, y, 0.006, -12.46 if not harmony else -13.51, -0.05)
    return x


def lead():
    rng = np.random.default_rng(1128)
    x = zeros()
    wide = zeros()
    for i, s in enumerate(vocals()):
        for j, line in enumerate(s["lines"]):
            q = line["notes"][0][0]
            y = phrase(line, rng)
            g = [-0.77, 0.5, 2.6, -0.81, 0.21, 3.11, 1.2, 3.65, -0.3][i]
            if i in (2, 7) and j == 0:
                g -= 2.34
            if i in (2, 5, 7) and j == 1:
                g += 0.8
            put(x, y, at(q), g)
            if (
                (i == 2 and j in (1, 8))
                or (i == 5 and j in (0, 1, 4, 5, 8))
                or (i == 6 and j >= 5)
                or (i == 7 and j in (0, 1, 2, 4, 5, 7, 8))
            ):
                for pan in (-0.89, 0.89):
                    z = phrase(line, rng, True)
                    put(wide, z, at(q) + rng.uniform(0.018, 0.048), g - 4.9, pan)
    x = fx(x, bell(280, -1.71), bell(1450, 1.44), comp(-14, 1.67, 27, 139))
    y = x + 0.32 * room(band(x, 312, 6180), 1.91, 1.28, 5490)
    wide = band(wide, 181, 5150)
    wide = 0.64 * wide + 0.71 * room(wide, 3.58, 1.49, 5040)
    return setlevel(y, at(66), at(91), -14.42), setlevel(wide, at(210), at(237), -25.1)
