"""Answers in the gaps. All the pitched figures come from the title or the whistle."""

import numpy as np

from soundings.dsp import band, put, room, spread, trim
from tools.band import kit
from tools.halflight.colors import bend, pick
from tools.halflight.desk import blank, note
from tools.tide.model import bell, comp, fx, shelf

from .air import whistle
from .chart import CH, SR, Q, at, gate, s


def hands():
    r = np.random.default_rng(325)
    taps = s.empty()
    for b, level in [(0, -10.4), (18, 0), (50, -3.74), (74, -6.5)]:
        for j, (u, n, pan, v) in enumerate(
            zip(
                [0.33, 0.89, 1.98, 2.49, 3.04],
                [73, 73, 73, 73, 68],
                [-0.33, -0.19, 0.18, 0.44, 0.04],
                [0, -1.73, -0.75, -1.84, 0.9],
            )
        ):
            if b == 74 and j >= 2:
                continue
            t = np.arange(round(SR * 0.13)) / SR
            f = 440 * 2 ** ((n - 69 + r.normal(0, 0.108)) / 12)
            x = sum(
                amp * np.sin(2 * np.pi * ratio * f * t + 2.31 * (1 - np.exp(-285 * t))) * np.exp(-dec * t)
                for ratio, amp, dec in [
                    (1, 0.69, 51.74),
                    (1.891, 0.69, 63),
                    (2.72, 1, 72),
                    (4.5, 0.41, 114),
                    (5.61, 0.27, 132),
                ]
            )
            note(taps, trim(x, 0.0013, 0.024), at(b, u) + 0.008, level + v - 28.38, pan)
            a = kit.hit("rim", 0.62 + 0.027 * j, r)
            note(taps, trim(a[:4620], 0.001, 0.056), at(b, u), level + v - 27.99, -pan)
    # A physical close clap between two otherwise empty beats. Its reflection
    # opens out as the other attacks disperse.
    clap = blank(1.64)
    for k, dt, g, pan in [
        ("clap", 0.004, -23.86, 0.07),
        ("clap_dry", 0, -25.8, -0.27),
        ("snap", 0.012, -31.5, 0.29),
    ]:
        a = kit.hit(k, 0.85, r)
        note(clap, trim(a[:14100], 0.0005, 0.193), dt, g, pan)
    clap = band(clap, 174, 9470)
    put(taps, clap + 0.81 * room(clap, 1.26, 0.89, 6270), at(38, 1.071))
    for b in [3, 27, 59, 83, 91]:
        for u, pan, g in [(1.038, 0.03, -26.07), (1.112, -0.79, -33.08), (1.21, 0.76, -35.07)]:
            note(taps, trim(kit.hit("snap", 0.85, r)[:9540], 0.0004, 0.135), at(b, u), g, pan)
    s.write("Knocks", taps + 0.36 * room(taps, 0.54, 0.65, 5990))


def flock():
    r = np.random.default_rng(708)
    y = s.empty()

    # Open out across the listener on 'come apart', then coalesce into
    # the little power-line lick. Two tiny, recognizably bent laughs.
    def pickout(b, mel, vol):
        for u, p, d, g, side in mel:
            x = pick(p, d * Q, r)
            note(y, x, at(b, u) + r.normal(0.002, 0.002), vol + g, side)

    for b in [6, 10, 42, 72]:
        v = {6: -33.71, 10: -30.38, 42: -30.79, 72: -32.57}[b]
        pickout(
            b, [(2.41, 73, 0.31, 0, -0.49), (2.84, 69, 0.43, -1.8, 0.39), (3.31, 61, 0.51, -3.1, 0.24)], v
        )
    for b, u, g, p in [(10, 2.54, -29.64, -0.33), (11, 0.08, -30.84, 0.49)]:
        a = bend([72.31, 74.25, 73.21, 72.46], [0, 0.059, 0.107, 0.19], r, 0.011, 0.081)
        note(y, a, at(b, u), g, p)
    for b, vol in [(38, -25.46), (78, -30.82)]:
        pickout(
            b,
            [
                (1.68, 61, 0.55, -1.17, 0.04),
                (1.95, 69, 0.47, -0.81, -0.31),
                (2.26, 73, 0.29, -2.56, 0.46),
                (2.49, 76, 0.44, -0.34, -0.71),
                (2.78, 78, 0.59, -2.63, 0.86),
                (3.05, 73, 0.36, -0.36, -0.87),
                (3.25, 69, 0.47, -1.7, 0.57),
                (3.42, 66, 0.61, -2.9, -0.4),
                (3.74, 64, 0.53, -4.37, 0.27),
                (4.01, 61, 0.96, -4.26, -0.65),
                (4.52, 56, 0.76, -4.41, 0.52),
            ],
            vol,
        )
    # The second and last time, something moves under the second half of
    # the question. Last chorus answers the question an octave too high.
    for b, v in [(52, -30.24), (76, -26.88)]:
        pickout(
            b,
            [
                (2.78, 69, 0.39, 0, -0.46),
                (3.33, 73, 0.54, -0.56, 0.32),
                (3.81, 76, 0.49, -1.24, -0.55),
                (4.24, 73, 0.66, -0.92, 0.31),
                (5.03, 68, 0.64, -1.87, -0.47),
                (5.66, 65, 0.72, -1.9, 0.21),
                (8.49, 69, 0.68, -0.91, -0.18),
                (8.98, 73, 0.59, -0.52, 0.42),
                (9.44, 76, 0.79, 0.14, -0.51),
                (10.43, 78, 0.38, -3.01, 0.39),
                (10.76, 76, 0.44, -2.78, 0.02),
                (11.34, 73, 0.73, -1.7, -0.64),
            ],
            v,
        )
    pickout(
        86,
        [
            (2.77, 76, 0.47, -0.35, -0.44),
            (3.14, 73, 0.57, -1.41, 0.25),
            (3.6, 69, 0.48, -0.92, 0.34),
            (4.08, 70, 0.81, 0, -0.44),
            (5.37, 73, 0.6, -1.48, 0.31),
            (5.96, 76, 0.59, -0.31, -0.54),
            (6.51, 78, 0.68, -0.74, 0.4),
        ],
        -27.2,
    )
    x = band(y, 318, 8190)
    x = fx(x + 0.06 * np.tanh(x * 17), bell(1620, -1.2), shelf(2840, -0.8))
    echo = s.empty()
    put(echo, x[:, ::-1], 0.75 * Q, -11.87, 0.13)
    put(echo, x, 1.5 * Q, -15.7, -0.21)
    x += band(echo, 461, 4620)
    x += 0.81 * room(band(x, 393, 5950), 1.07, 0.75, 5520)
    s.write("Scatter", x)


def current():
    # A broad, low electric double stop. Alternating slow and double-time
    # pulses in the two channels, all under a single eccentric hand.
    r = np.random.default_rng(825)
    vo = {
        "F": (57, 64, 68),
        "E": (56, 64, 68),
        "D": (57, 61, 66),
        "C": (56, 59, 65),
        "A": (57, 61, 64),
        "K": (58, 61, 64),
        "B": (57, 62, 66),
        "M": (57, 62, 65),
        "G": (56, 60, 66),
        "L": (57, 60, 66),
        "S": (56, 61, 66),
    }
    y = s.empty()
    for i, k in enumerate(CH):
        if i < 12 or 18 <= i < 20 or 35 <= i < 44 or 50 <= i < 52 or 67 <= i < 69 or 75 <= i < 76 or i == 91:
            continue
        if i in (27, 59, 83):
            continue
        if i == 76:
            u = 1.92
        elif i in (12, 13, 44, 45, 69, 70, 71):
            u = 0.86
        elif i in (20, 28, 52, 60, 84):
            u = -0.12
        else:
            u = r.uniform(-0.27, 0.19)
        end = 1.34 if i in [23, 34, 55, 66, 79, 90] else 3.26 if i in (17, 49, 74) else 4.29
        duration = (end - u) * Q
        v = (
            -33.21
            if i < 20 or 44 <= i < 52
            else -31.41
            if i < 28 or 68 <= i < 74
            else -30.41
            if i < 76
            else -29.48
        )
        for j, (pitch, pan, rate, g) in enumerate(
            zip(vo[k], [-0.57, 0.57, -0.21], [1, 2, 1], [0.32, -1.64, -3.72])
        ):
            detune = r.normal(0, 0.034)
            attack = 0.064 if i in (20, 28, 52, 60, 76, 84) else 0.19
            b = bend(
                [pitch + r.uniform(-0.89, 0.21), pitch + detune, pitch + 0.03, pitch + detune - 0.14],
                [0, 0.112, duration - 0.124, duration],
                r,
                attack,
                0.214,
            )
            time = np.arange(len(b)) / SR
            beats = time / Q + u
            wobble = (
                0.5 + 0.5 * np.cos(2 * np.pi * (rate * beats - 0.49 + 0.076 * np.sin(beats * 3.4)))
            ) ** 1.25
            b = np.tanh((0.67 + j * 0.17) * b) * (0.37 + 0.63 * wobble)
            note(y, b, at(i, u) + 0.011 * j, v + g, pan)
    x = fx(band(y, 142, 6250), bell(412, -1.89), shelf(1480, 1.16), comp(-24, 2.1, 16, 119))
    space = spread(room(band(x, 241, 4770), 1.16, 0.87, 5120), 1.42)
    s.write(
        "Swing",
        gate(
            x,
            -13,
            [(19.21, 20), (27.34, 27.9), (51.41, 52), (59.32, 59.91), (75.17, 76.46), (83.31, 83.91)],
            0.076,
        )
        + 0.73 * space,
    )


def end():
    r = np.random.default_rng(715)
    echo = s.empty()
    for b, u, v, p in [
        (7, 2.37, -35.8, -0.62),
        (27, 1.75, -31.6, 0.45),
        (59, 1.79, -30.86, -0.38),
        (83, 1.78, -29.87, 0.51),
        (91, 2.21, -24.79, 0.19),
    ]:
        a = whistle([(0, 85), (0.51 * Q, 81)], Q * (1.69 if b == 91 else 1.14), r, -0.04)
        note(echo, a, at(b, u), v, p)
    wall = s.empty()
    put(wall, echo[:, ::-1], 0.75 * Q, -11.5, -0.58)
    put(wall, echo, 1.5 * Q, -15.77, 0.55)
    y = band(echo + wall, 464, 4380)
    s.write("LastCall", y + 0.99 * room(y, 1.47, 1, 4620))


if __name__ == "__main__":
    hands()
    flock()
    current()
    end()
