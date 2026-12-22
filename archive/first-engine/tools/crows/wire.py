"""The little lick is the opening whistle played at three different speeds."""

import json

import numpy as np

from soundings import ASSETS, SR
from soundings.dsp import band, put, room, trim
from tools.halflight.colors import pick, source
from tools.halflight.desk import ease, note
from tools.tide.model import bell, comp, fx, shelf

from .chart import CH, SH, Q, at, cut, gate, s

EDGE = json.loads((ASSETS / "edge" / "takes.json").read_text())


class Amp:
    def __init__(self, seed):
        self.x = s.empty()
        self.r = np.random.default_rng(seed)

    def fire(self, b, u, n, d, v, pan=0, h=0, slide=0, dead=False):
        r = self.r
        edge = "f" if v >= -28 else "mf"
        key = min(
            (k for k in EDGE if k.endswith(f"_{edge}_rr{1 + int(u * 16 + b + n) % 2}")),
            key=lambda k: abs(EDGE[k]["note"] - n),
        )
        a = source("edge/" + key + ".flac")
        info = EDGE[key]
        dur = d * Q
        t = np.arange(round(SR * dur)) / SR
        pitch = np.full_like(t, n + r.normal(0, 0.033))
        if slide:
            pitch -= slide * (1 - ease(t, 0, min(0.088, dur * 0.65)))
        if h:
            pitch += h * ease(t, dur * 0.36, dur * 0.72)
        pitch += 0.086 * np.exp(-t / 0.021) + 0.084 * np.sin(2 * np.pi * 5.71 * t + 0.9) * ease(t, 0.11, 0.45)
        j = np.cumsum(np.exp2((pitch - info["note"] - info["cents"] / 100) / 12))
        a = np.interp(j, np.arange(len(a)), a, right=0)
        a = trim(a, 0.0021 if dead else 0.0048, min(0.058 if dead else 0.125, dur * 0.41))
        if dead:
            a *= np.exp(-7.82 * t)
        note(self.x, a, at(b, u) + r.uniform(-0.001, 0.011), v, pan)

    def driven(self, spark=1):
        y = fx(band(self.x, 94, 12400), bell(950, -1.7), shelf(1710, 2.75), comp(-22, 3.6, 9, 68))
        a = band(np.tanh(10.7 * y), 105, 5670) * 0.139
        x = fx((y + 0.81 * a) * 0.74, bell(343, -1.83), bell(1630, 1.41), shelf(3520, 1.56 * spark))
        x += 0.42 * room(band(x, 220, 5100), 0.51, 0.53, 5400)
        return x


def dirt():
    # One dead string percussive answers, bent tag on the low course.
    a = Amp(411)
    for i, vol in [
        (0, 0.1),
        (1, 0.1),
        (2, -1.03),
        (3, -2.1),
        (8, -6.3),
        (10, -6.5),
        (12, -6.4),
        (14, -5.5),
        (22, -5.6),
        (26, -5.7),
        (34, -1.48),
        (35, -0.56),
        (36, -4.1),
        (38, -6.72),
        (40, -4.1),
        (42, -5.2),
        (44, -4.72),
        (46, -4.42),
        (52, -4.2),
        (54, -3.5),
        (56, -4.5),
        (58, -4.7),
        (66, -0.36),
        (67, -0.58),
        (78, -2.8),
        (82, -3.1),
        (90, 0.2),
        (91, 0.3),
    ]:
        r = SH[CH[i]][1] + 12
        a.fire(i, 0, r, 0.61, -24.6 + vol, -0.24, dead=True)
        a.fire(i, 0.026, r + 7, 0.54, -29.41 + vol, -0.06, dead=True)
        if i in (35, 67, 91):
            a.fire(i, 0.75, 54, 0.57, -24.68 + vol, 0.14, slide=1.79)
            continue
        if i == 1:
            a.fire(i, 0.75, 49, 0.39, -29.64, 0.33, dead=True)
            a.fire(i, 1.54, 54, 0.41, -26.4, -0.3, dead=True)
            a.fire(i, 2.48, 45, 0.41, -26.36, -0.31, dead=True)
            a.fire(i, 3, 47, 0.37, -26.51, -0.14, slide=1.6)
            a.fire(i, 3.4, 48, 0.51, -25.9, 0.01, h=0.61)
        elif i == 3:
            a.fire(i, 0.74, 44, 0.53, -29.2, 0.11, dead=True)
            a.fire(i, 1.44, 49, 0.47, -23.4, -0.34, h=-0.16)
        else:
            a.fire(i, 1.48, r + 12, 0.58, -26.21 + vol, -0.16, slide=1.89)
            a.fire(i, 2.27, r + 15, 0.36, -27.11 + vol, 0.27, dead=True)
            a.fire(i, 2.75, r + 14, 0.59, -25.16 + vol, 0.21, h=-0.41)
            a.fire(i, 3.48, r + 7, 0.42, -27.19 + vol, -0.14, dead=True)
    out = a.driven()
    for i in (19, 35, 51, 67, 75, 91):
        y = np.copy(cut(out, 0.689, 0.911))
        if i != 91:
            put(out, y, at(i, 1.43), -5.12, -0.39)
    s.write("Dirty", gate(out))


def offbeats():
    shapes = {
        "F": (54, 57, 61, 64, 68),
        "B": (54, 57, 62, 66, 69),
        "D": (54, 57, 61, 64, 69),
        "E": (52, 56, 59, 64, 68),
        "C": (53, 56, 59, 61, 68),
        "K": (54, 58, 61, 64, 66),
        "A": (52, 57, 61, 64, 69),
        "M": (53, 57, 62, 65, 69),
        "G": (51, 56, 60, 63, 68),
        "L": (54, 57, 60, 63, 69),
        "S": (54, 56, 59, 61, 66),
    }
    r = np.random.default_rng(527)
    x = s.empty()
    for i, code in enumerate(CH):
        chord = shapes[code]
        if i < 2 or 3 <= i < 8 or i in (11, 19, 27, 35, 43, 51, 59, 67, 68, 69, 70, 71, 75, 83, 91):
            continue
        if i in (2, 8, 9, 10, 36, 37, 38, 39, 40, 41, 42):
            pat = [(0.74, 2), (1.78, 0), (2.49, 1), (3.5, 1)]
        elif i in (15, 23, 47, 55, 76, 79):
            pat = [(0.51, 0), (1.5, 1)]
        elif i % 4 == 0:
            pat = [(0.49, 1), (1.5, 2), (2.46, 1), (3.52, 1)]
        elif i % 4 == 1:
            pat = [(0.52, 1), (1.52, 0), (2.76, 2), (3.51, 1)]
        elif i % 4 == 2:
            pat = [(0.5, 2), (1.56, 1), (2.5, 1), (3.54, 0)]
        else:
            pat = [(0.52, 1), (1.5, 0), (2.5, 2)]
        for j, (u, p) in enumerate(pat):
            hand = chord[p : p + 3]
            vol = -32.8 if i < 16 else -30.77 if i < 28 else -29.84
            if i in (29, 30, 33, 61, 62, 65, 85, 86, 89):
                vol += 1.15
            dur = Q * r.uniform(0.264, 0.57)
            for k, n in enumerate(hand if j % 2 == 0 else hand[::-1]):
                y = pick(n, dur, r, 0.008)
                note(
                    x,
                    y,
                    at(i, u) + 0.004 * k + r.normal(0.003, 0.003),
                    vol + r.uniform(-0.9, 0.67) + (0.75 if k == 0 else -0.42),
                    0.44,
                )
    x = fx(band(x, 207, 9400), bell(535, -2.37), shelf(1870, 2.71), comp(-24, 2.4, 11, 89))
    x = np.tanh(3.27 * x) / 2.82
    e = s.empty()
    put(e, x[:, ::-1], 0.018, -8.13, -0.62)
    put(e, x[:, ::-1], Q * 0.75, -14.72, 0.1)
    x += band(e, 367, 5080) + 0.49 * room(x, 0.62, 0.82, 6120)
    s.write("Upbeats", gate(x))


def high():
    wire = Amp(415)

    def call(b, u, root, v, pp, k):
        wire.fire(b, u, root, 0.52, v, pp, slide=1.83)
        wire.fire(b, u + 0.49, root - 4, 0.72, v - 0.27, pp, h=-0.49)
        if k:
            wire.fire(b, u + 1.32, root - 4, 0.33, v - 3.9, -pp, dead=True)
            wire.fire(b, u + 1.76, root - 2, 0.39, v - 2, -pp, slide=1.44)

    for b, u, root, vol, pp, k in [
        (0, 0.23, 73, -27, -0.43, 0),
        (1, 1.46, 73, -28, 0.26, 0),
        (3, -0.55, 73, -26, -0.16, 0),
        (6, 2.6, 73, -32, 0.41, 0),
        (10, 2.63, 73, -31, 0.42, 0),
        (14, 2.5, 73, -29, 0.32, 0),
        (23, -0.15, 73, -27, 0.38, 0),
        (26, 1.39, 73, -25.73, 0.41, 0),
        (28, 2.5, 78, -29, -0.49, 0),
        (29, 2.48, 76, -30, 0.43, 0),
        (30, 2.49, 76, -29, -0.46, 0),
        (32, 3.33, 74, -30, -0.5, 0),
        (33, 3.44, 73, -29, -0.47, 1),
        (35, -0.54, 73, -25.61, 0.33, 0),
        (38, 2.49, 73, -30, 0.31, 0),
        (42, 2.53, 73, -29.1, 0.32, 0),
        (46, 2.47, 73, -29, 0.31, 0),
        (55, -0.29, 73, -26, -0.47, 0),
        (58, 1.41, 73, -26.12, 0.38, 0),
        (60, 2.54, 78, -28, -0.46, 0),
        (61, 2.5, 76, -28, -0.43, 0),
        (62, 2.5, 76, -28, -0.42, 0),
        (65, 3.44, 73, -28.63, -0.34, 1),
        (67, -0.57, 73, -25, 0.46, 0),
        (72, 2.47, 78, -31, -0.54, 0),
        (74, 1.9, 73, -28.2, 0.2, 1),
        (79, -0.18, 73, -24.55, -0.39, 0),
        (82, 1.43, 73, -25, 0.43, 0),
        (84, 2.48, 78, -27.15, 0.35, 0),
        (85, 2.51, 76, -27.37, -0.45, 0),
        (86, 2.53, 76, -27, 0.41, 0),
        (89, 3.44, 73, -26.56, -0.31, 1),
        (91, -0.49, 73, -24.56, -0.43, 0),
    ]:
        call(b, u, root, vol, pp, k)
    for b, u, n, d, h in [
        (13, 2, 66, 1.7, 2),
        (15, 0.1, 64, 1.87, -1.1),
        (16, 2.51, 66, 1.36, 1.42),
        (17, 2.17, 69, 1.31, -2),
        (21, 0.47, 68, 1.92, 1.03),
        (24, 2.43, 69, 1.57, -1.99),
        (25, 2.36, 68, 1.6, -0.64),
        (33, 0.77, 68, 1.69, -1.72),
        (45, 2.11, 66, 1.64, 2),
        (47, 0.19, 64, 1.9, -1.32),
        (48, 2.37, 66, 1.53, 1.51),
        (49, 2.12, 69, 1.52, -2.1),
        (53, 0.46, 68, 1.82, 1),
        (56, 2.41, 69, 1.71, -2.13),
        (57, 2.38, 68, 1.53, -0.76),
        (64, 2.31, 69, 1.39, -1.33),
        (65, 0.74, 68, 1.92, -1.88),
        (77, 0.48, 68, 1.88, 1),
        (80, 2.33, 69, 1.61, -2.1),
        (81, 2.24, 68, 1.68, -0.74),
        (88, 2.34, 69, 1.52, -1.17),
        (89, 0.82, 68, 2.02, -1.87),
    ]:
        wire.fire(b, u, n, d, -29.12 if b < 52 else -28.58, 0.41 if b % 2 else -0.41, h=h, slide=1.51)
    x = wire.driven()
    echoes = s.empty()
    put(echoes, x[:, ::-1], Q * 0.766, -12.6, -0.15)
    put(echoes, x, Q * 1.51, -17.57, 0.19)
    x += band(echoes, 321, 4110) + 0.74 * room(band(x, 331, 7400), 1.46, 1, 5580)
    s.write("Highwire", gate(x, -33))


if __name__ == "__main__":
    dirt()
    offbeats()
    high()
