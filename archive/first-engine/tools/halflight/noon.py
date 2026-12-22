"""Daymoon. One guitar picking on open top strings, near and reflected."""

import numpy as np

from soundings.dsp import band, put, room, spread, trim
from tools.tide.model import bell, comp, fx, shelf

from .colors import source, tuning
from .desk import SR, Reel, ease, note, shift

s = Reel(
    "noon",
    72,
    [
        (-3, 119),
        (0, 121),
        (8, 123),
        (14, 122),
        (16, 123),
        (25, 124),
        (30, 122),
        (32, 124),
        (45, 124),
        (48, 125),
        (60, 124),
        (63, 122),
        (68, 116),
        (76, 117),
    ],
    0.33,
    1.25,
)


def string(p, d, r, tip, slide=0, off=0):
    k = min(range(48, 79, 3), key=lambda n: abs(p - n))
    key = f"{k}_{r.integers(1, 3)}"
    a = source(f"electric/{key}.flac")
    t = np.arange(round(d * SR)) / SR
    freq = (p - k - 0.01 * tuning("electric")[key]) + off + r.normal(0, 0.015)
    y = np.full_like(t, freq)
    y += r.uniform(0.08, 0.16) * np.exp(-t / 0.045)
    y -= slide * ease(t, min(d * 0.43, 0.087), 0.0)
    y += 0.041 * np.sin(t * 28 + r.uniform(-3, 3)) * ease(t, 0.26, 0.76)
    ix = np.cumsum(np.exp2(y / 12))
    wave = np.interp(ix, np.arange(len(a)), a, right=0)
    wave = trim(wave, 0.004 + 0.016 * (1 - tip), min(0.194, d * 0.41))
    wave = band(wave, 58, 1840 + 1930 * tip)
    return wave


class Hand:
    def __init__(self, seed):
        self.y = s.empty()
        self.r = np.random.default_rng(seed)

    def finger(self, b, p, d, v, pan=0, tip=0.7, slide=0, off=0):
        start = s.at(b) + self.r.normal(0.0038, 0.0032)
        length = s.span(b, d)
        a = string(p, length, self.r, tip, slide, off)
        note(self.y, a, start, v + self.r.normal(0, 0.33), pan)

    def finish(self, amount=1):
        x = band(self.y, 90, 5690)
        x = fx(x, bell(381, -1.48), bell(1626, -2.43), shelf(2770, -2.56), comp(-24, 2.37, 18, 121))
        x = 0.28 * np.tanh(4.37 * x)
        motion = 0.00147 * amount
        z = shift(x, motion, 837)
        ghost = shift(x, motion * 1.47, 141)
        sides = s.empty()
        put(sides, ghost[:, ::-1], 0.022, -12.94, -0.83)
        put(sides, shift(x, motion * 0.91, 533), 0.036, -14.41, 0.92)
        wall = s.empty()
        put(wall, z[:, ::-1], 0.368, -16.84, -0.51)
        put(wall, ghost, 0.734, -19.58, 0.76)
        wall = band(wall, 345, 2310)
        dry = z + sides
        wet = spread(room(band(x + wall, 211, 3890), 2.87, 1.14, 3477), 1.38)
        return dry + amount * (wall + 1.31 * wet)


def take(k):
    h = Hand(458 + k)
    f = h.finger
    # The low strings keep their own time. Let the two adjacent high
    # strings ring through one another as the little figure comes around.
    for j, b in enumerate(range(0, 68, 4)):
        end = j == 16
        base, mid, third = [
            (40, 47, 56),
            (40, 47, 56),
            (37, 47, 56),
            (37, 47, 56),
            (33, 47, 56),
            (33, 47, 56),
            (40, 47, 56),
            (40, 47, 56),
            (37, 47, 56),
            (37, 47, 56),
            (33, 47, 56),
            (33, 47, 56),
            (40, 47, 56),
            (40, 47, 56),
            (35, 47, 54),
            (35, 47, 54),
            (33, 47, 56),
        ][j]
        # E   C#m7    Amaj9   E
        if k == 2:
            base = [33, 33, 40, 40, 37, 37, 35, 35][j % 8]
        if j % 2 == 0:
            f(b, base + 12, 4.78 if not end else 5.9, -24.34, -0.09, 0.42)
            f(b + 0.016, third, 3.13, -32.21, 0.19, 0.41)
        elif j != 7:
            f(b, base + 12, 1.82, -28.73, -0.09, 0.46)
        if end:
            f(b + 0.049, 64, 5.68, -21.89, 0.09)
            continue
        if k == 0:
            if j % 2 == 0:
                pat = [
                    (0.044, 59, 1.36, -25.1),
                    (0.492, 64, 0.54, -21.92),
                    (0.99, 66, 0.58, -20.53),
                    (1.503, 68, 1.05, -19.72),
                    (2.52, 66, 0.58, -22.27),
                    (3.042, 64, 2.21, -20.91),
                ]
            else:
                pat = (
                    [
                        (0.011, 59, 1.74, -21.02),
                        (0.794, 56, 0.93, -28.94),
                        (1.53, 59, 1.36, -24.99),
                        (2.47, 61, 0.6, -24.56),
                        (3.01, 59, 0.91, -22.12),
                    ]
                    if j % 4 == 1
                    else [(0.017, 61, 1.43, -22.01), (1.48, 59, 2.16, -21.36), (2.99, 56, 0.87, -27.42)]
                )
        elif k == 1:
            if j % 2 == 0:
                pat = [
                    (0.026, 59, 1.12, -25.39),
                    (0.54, 64, 2.09, -23.85),
                    (1.04, 59, 0.88, -28.66),
                    (1.523, 68, 0.76, -19.89),
                    (2.04, 59, 0.99, -28.64),
                    (2.52, 66, 0.81, -21.05),
                    (3.04, 59, 1.04, -26.38),
                    (3.55, 64, 2.03, -20.47),
                ]
            else:
                pat = [
                    (0.01, 59, 1.19, -27.44),
                    (0.54, 64, 0.81, -25.25),
                    (1.04, 59, 0.81, -28.26),
                    (1.525, 61, 0.92, -21.16),
                    (2.57, 59, 1.24, -23.88),
                    (3.01, 56, 0.94, -27.25),
                    (3.55, 59, 0.53, -26.47),
                ]
                if j % 4 == 3:
                    pat = pat[:3] + [
                        (1.55, 59, 2.11, -21.58),
                        (2.59, 56, 1.21, -26.87),
                        (3.52, 54, 0.43, -28.04),
                    ]
        elif k == 2:
            if j % 2 == 0:
                pat = [
                    (0.045, 64, 1.56, -21.1),
                    (0.542, 59, 1.54, -27.33),
                    (1.021, 61, 0.93, -27.56),
                    (1.529, 71, 1.56, -20.53),
                    (2.004, 59, 1.32, -27.21),
                    (2.494, 68, 0.63, -23.4),
                    (3.056, 66, 0.92, -21.91),
                ]
            else:
                pat = [
                    (0.046, 64, 1.95, -21.86),
                    (0.54, 59, 1.33, -28.13),
                    (1.077, 61, 0.94, -25.34),
                    (1.517, 59, 2.06, -22.12),
                    (2.59, 56, 1.38, -26.66),
                    (3.522, 59, 0.67, -27.45),
                ]
        for u, p, d, v in pat:
            f(
                b + u,
                p,
                d,
                v,
                0.1 if p >= 64 else -0.16,
                0.74 if v > -23.8 else 0.41,
                1.07 if p == 68 and k == 0 and j in (2, 6, 12) else 0,
            )
    return h.finish()


if __name__ == "__main__":
    for k in range(3):
        x = take(k)
        s.write("Hand" + str(k), x)
