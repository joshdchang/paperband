"""Room, guitar swells and the distant high answer."""

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator

from soundings import SR
from soundings.dsp import band, put, room, spread, trim
from tools.tide.model import bell, fx, shelf

from .arrange import print_bus
from .first_light_space import target
from .full_rhythm import match, ride
from .full_song import REC, U, empty, sec


def electric():
    rng = np.random.default_rng(1736)
    dry = empty()

    def bend(i, knots, volume, pan, start=0.57, release=0.64):
        u, p = zip(*knots)
        t = np.arange(round(u[-1] * U * SR)) / SR
        pitch = PchipInterpolator(u, p)(t / U)
        pitch += (
            0.081
            * np.sin(2 * np.pi * (4.5 * t + 0.118 * np.sin(3.61 * t)) + rng.uniform(-2, 2))
            * (0.15 + 0.85 * np.minimum(t / 0.96, 1))
        )
        pitch += 0.024 * np.sin(4.18 * t)
        phase = np.cumsum(2 * np.pi * 440 / SR * np.exp2((pitch - 69) / 12))
        y = sum(
            g
            * np.sin((j + 1) * phase * (1 + 0.000009 * j * j) + rng.random() * 3)
            * np.exp(-t * (0.12 + 0.24 * j))
            for j, g in enumerate([0.86, 0.34, 0.12, 0.085, 0.051, 0.009, 0.024, 0.011])
        )
        y = np.tanh(1.14 * y) * (1 - 0.13 * np.sin(3.81 * t + 0.27))
        y *= (
            np.sin(0.5 * np.pi * np.clip(t / start, 0, 1)) ** 1.65
            * np.sin(0.5 * np.pi * np.clip((t[-1] - t) / release, 0, 1)) ** 2
        )
        put(dry, trim(y, 0.022, 0.04), sec(i), volume, pan)

    bend(21.75, [(0, 68), (0.95, 72.9), (1.93, 73.06), (2.56, 70), (4.66, 69.93)], -27, 0.43)
    bend(22.84, [(0, 64.76), (1.4, 65), (2.02, 68.01), (4.52, 68.03), (6.08, 67.98)], -28, -0.39, 0.78)
    bend(26.97, [(0, 65), (1.8, 68.06), (3.1, 67.95), (5.32, 65)], -29, 0.55)
    bend(30.44, [(0, 63), (0.89, 67.85), (1.62, 68.09), (4.64, 68)], -31, -0.34)
    bend(32.95, [(0, 61.02), (1.84, 64.12), (3, 64.03), (4.49, 61.11), (6.38, 61.03)], -28, 0.39)
    bend(35.06, [(0, 63), (1.42, 68.07), (3.07, 67.98), (5.17, 67.93)], -27, -0.41, 0.71)
    bend(37.04, [(0, 68), (1.39, 70), (3.26, 69.94), (5.06, 68)], -29, -0.38)
    bend(38.95, [(0, 68), (1.52, 73.05), (2.86, 73.12), (3.23, 70.02), (5.34, 70)], -26, 0.47)
    bend(41.17, [(0, 68), (1.98, 70.03), (3.45, 69.9), (4.57, 69.01)], -30, -0.44)
    bend(42.95, [(0, 65.02), (1.33, 68), (2.86, 68.09), (3.51, 65.02), (5.54, 64.97)], -27, 0.37)
    bend(44.12, [(0, 64.9), (1.37, 68.04), (2.81, 68), (4.16, 70), (6.73, 68.01)], -26, -0.44, 0.65)
    bend(
        45.53,
        [(0, 68), (1.05, 70.07), (2.43, 70), (3.01, 72.97), (6.26, 73), (8.61, 72.95)],
        -25,
        0.44,
        0.66,
        0.96,
    )
    bend(
        47.45,
        [(0, 68), (1.52, 72.07), (2.81, 72.04), (3.55, 73.07), (5.47, 73.12), (7.6, 73.01)],
        -26,
        -0.45,
        0.81,
    )
    bend(
        49.26, [(0, 73), (1.41, 75.02), (2.37, 75.09), (2.99, 73.01), (5.51, 70.02), (7.39, 69.98)], -26, 0.34
    )
    bend(
        50.98,
        [(0, 61), (1.64, 63.11), (3.25, 63.02), (4.63, 65.12), (7.21, 65), (10.51, 64.88)],
        -26,
        -0.42,
        1.13,
        1.31,
    )
    bend(54.92, [(0, 65), (1.58, 68.03), (3.17, 68), (5.06, 67.96)], -33, 0.31, 0.72, 0.78)
    bend(59.26, [(0, 65), (1.52, 68), (2.42, 68.01), (4.5, 65.04)], -34, -0.4)
    wet = empty()
    put(wet, dry[:, ::-1], U * 1.5, -12.5)
    put(wet, dry, 3 * U, -18)
    blend = band(dry + wet, 180, 4220)
    return blend + 0.97 * room(blend, 3.27, 1.17, 4900)


def track(s):
    return sf.read(REC / (s + ".wav"), dtype="float32")[0]


def record():
    el = electric()
    print_bus(REC, "Electric", el)
    a, h = track("Acoustic"), track("High") + track("lights")
    # Swell into a new grip with its own reflected sound. Avoid the pick
    # at the end of each backward tail. No noise, cymbals or breath loops.
    rev = empty()
    for i, d, g in [
        (22, 1.62, -33.3),
        (28, 1.28, -36),
        (32, 1.85, -33),
        (34, 1.31, -36),
        (36, 2.34, -27.8),
        (40, 1.23, -35),
        (44, 2.17, -28.4),
        (48, 1.71, -32),
        (52, 1.19, -36),
        (56, 1.02, -39),
    ]:
        n = round(d * SR)
        j = round(sec(i) * SR) + round(0.07 * SR)
        swell = (a[j : j + n] + 0.81 * h[j : j + n])[:, ::-1].copy()
        swell = band(room(swell, 1.92, 1.16, 3950)[::-1], 172, 2840)
        y = trim(swell, d * 0.78, 0.091)
        put(rev, target(y, g), sec(i) - d - 0.031)
    print_bus(REC, "Reverse", rev + 0.54 * room(rev, 2.56, 0.94, 4540))
    ensemble = a + h + 0.64 * track("Strings") + 0.48 * track("Cello") + 0.62 * el + 0.34 * track("Drums")
    space = spread(room(band(ensemble, 271, 7280), 2.94, 1.18, 6040), 1.22)
    space = fx(space, bell(311, -3.2), shelf(1150, 1.09))
    match(space, 36, 40, -30.1)
    ride(
        space,
        [
            (22, -1.7),
            (24, -3.52),
            (28, -2),
            (31, -2),
            (33, -0.37),
            (36, 0),
            (41, 0.8),
            (44, 0.55),
            (48, 0.85),
            (51, -0.5),
            (52, -0.8),
            (55, -1.46),
            (56, -1.8),
            (58, -0.4),
            (60, -1.4),
            (61, -1.6),
            (62, -5.3),
        ],
    )
    for i in range(22, 53):
        j = round((sec(i) - 0.024) * SR)
        t = np.arange(round(0.36 * SR)) / SR
        space[j : j + len(t)] *= np.interp(t, [0, 0.024, 0.092, 0.24, 0.36], [1, 0.59, 0.67, 0.94, 1])[
            :, None
        ]
    print_bus(REC, "Air", space)


if __name__ == "__main__":
    record()
