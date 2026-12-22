"""Continuous shoreline, sustained strings, and the high sliding harmonic."""

import numpy as np
from .model import (
    SR,
    N,
    at,
    zeros,
    modes,
    hz,
    timeline,
    controls,
    edge_env,
    filtered_noise,
    dbnorm,
    put,
    auto,
    band,
    room,
    trim,
)


def sustain(p, d, rng, warm=False):
    t = timeline(d)
    u = controls(len(t))
    drift = np.interp(
        u,
        np.arange(0, d + 0.41, 0.39),
        rng.normal(0, 2.8, len(np.arange(0, d + 0.41, 0.39))),
    )
    pitch = (
        drift
        + rng.normal(0, 4)
        + rng.uniform(2.2, 5.2) * np.sin(u * rng.uniform(25.0, 35.0) + p * 0.82)
    )
    k = np.arange(1, 15 if warm else 24)
    f = hz(p) * k
    weights = (
        0.29
        + 0.61 * np.exp(-(((f - 670) / 290) ** 2))
        + 0.36 * np.exp(-(((f - 1840) / 870) ** 2))
    ) / (k ** (0.96 if warm else 0.8))
    weights *= rng.uniform(0.67, 1.15, len(k))
    m = np.column_stack((f, weights, k * 0.004, rng.uniform(-np.pi, np.pi, len(k))))
    y = modes(len(t), m, np.exp2(pitch / 1200.0))
    pressure = np.interp(
        t,
        np.arange(0, d + 0.24, 0.22),
        rng.uniform(0.77, 1.05, len(np.arange(0, d + 0.24, 0.22))),
    )
    y += 0.023 * filtered_noise(rng, len(y), 760, 4470)
    y *= pressure
    return edge_env(y, min(d * 0.29, 1.64), min(d * 0.34, 1.75))


def cluster(pitches, d, rng, warm=False, players=3):
    out = zeros(round(SR * d))
    for j, p in enumerate(pitches):
        for k in range(players):
            start = rng.uniform(0, 0.24)
            y = sustain(p, d - start, rng, warm)
            put(
                out,
                y,
                start,
                rng.uniform(-2, 1) - 0.92 * j,
                (-0.65 + 0.67 * k if k < 3 else rng.uniform(-0.94, 0.94)),
            )
    return dbnorm(out, -22)


def sweep(notes, times, d, rng):
    t = timeline(d)
    u = controls(len(t))
    glide = np.interp(u, times, notes)
    wobble = np.sin(u * 29.4 + 0.4 * np.sin(u * 2.77))
    drift = 0.055 * wobble + 0.018 * np.sin(6.4 * u) + 0.013 * np.sin(17.4 * u)
    pitch = np.exp2((glide - notes[0] + drift) / 12)
    freq = hz(notes[0])
    over = np.arange(1, 10)
    table = np.column_stack(
        (
            freq * over * np.sqrt(1 + over**2 * 0.000024),
            [1, 0.321, 0.138, -0.056, -0.031, 0.032, 0.017, 0.009, 0.008],
            0.092 + over * 0.048,
            rng.uniform(-np.pi, np.pi, len(over)),
        )
    )
    return dbnorm(
        edge_env(modes(len(t), table, pitch), min(d * 0.32, 1.4), min(d * 0.39, 2.3)),
        -23,
    )


def current(n=N):
    # Independent narrow crests of moving air, with the pressure following
    # a slower common swell. The same bed is present at the end.
    rng = np.random.default_rng(191)
    y = zeros(n)
    dur = n / SR
    for lo, hi, v, cycle in [
        (67, 460, 0.55, 5.8),
        (347, 1330, 0.46, 3.72),
        (1270, 5100, 0.23, 2.34),
        (4460, 11700, 0.088, 1.7),
    ]:
        common = filtered_noise(rng, n, lo, hi)
        pos = np.arange(0, dur + cycle, cycle * 0.45)
        for k in range(2):
            x = 0.58 * common + 0.78 * filtered_noise(rng, n, lo, hi)
            auto(x, list(zip(pos, rng.uniform(-8, 1, len(pos)))))
            y[:, k] += x * v
    for j in range(int(22 * dur)):
        s = rng.uniform(0, dur)
        duration = rng.uniform(0.024, 0.127)
        t = timeline(duration)
        f = np.exp(rng.uniform(np.log(250), np.log(3310)))
        phase = 2 * np.pi * f * t * (1.0 + rng.uniform(0.022, 0.37) * t / duration)
        z = np.sin(phase) * np.exp(-t / duration * 5)
        put(
            y, trim(z, 0.0017, 0.008), s, rng.uniform(-21, -6), rng.uniform(-0.97, 0.97)
        )
    for when, d, v in [
        (0.12, 2.36, 1.05),
        (2.66, 2.71, 0.49),
        (6.5, 0.97, 0.35),
        (17.0, 1.9, 0.52),
        (69.0, 2.6, 0.94),
        (111.41, 3.1, 0.81),
        (116.0, 2.61, 0.81),
        (121.3, 2.5, 0.91),
        (148.3, 5.15, 0.92),
        (153.0, 4.29, 0.9),
    ]:
        if when >= dur:
            continue
        for j in range(3):
            t = timeline(d)
            env = np.sin(np.pi * t / d) ** (1.38 + j * 0.53)
            z = filtered_noise(rng, len(t), 190 + j * 310, 2660 + j * 2220) * env
            put(
                y,
                z,
                when + 0.26 * j,
                -4 + j * -4.8 + 20 * np.log10(v),
                -0.71 + 0.68 * j,
            )
    return trim(y, 0.19, 1.22)


def bend(n=N):
    rng = np.random.default_rng(921)
    x = zeros(n)
    for q, d, notes, g, p in [
        (-12.83, 5.9, [69, 69, 71.77, 72, 72, 71.88], -1, -0.17),
        (6.95, 6.41, [69, 69.17, 71.88, 72, 72, 71.84], -1.6, 0.14),
        (26.4, 5.22, [72, 72, 76.81, 77, 77, 76.74], -4, -0.31),
        (49.2, 6.15, [65, 65, 68.8, 69, 69, 68.93], -6, 0.19),
        (78.1, 5.89, [69, 69, 71.85, 72, 72, 71.64], -3.9, -0.23),
        (94.67, 6.89, [64, 65, 68.89, 69, 69, 68.83], 0.49, 0.34),
        (105.44, 4.33, [74, 74, 70.29, 70, 70, 70.14], -1, -0.28),
        (126.2, 5.14, [67, 67, 69.77, 70, 70, 69.74], -5, 0.24),
        (165.89, 6.38, [69, 69, 71.96, 72, 72, 71.84], -3.7, 0.13),
        (189.91, 5.9, [64, 65, 68.87, 69, 69, 68.67], -1.79, 0.31),
        (214.96, 4.19, [72, 72, 73.77, 74, 74, 73.92], -5, -0.26),
        (222.1, 6.33, [69, 69.14, 71.9, 72, 72, 71.82], -2.4, 0.26),
        (244.6, 6.42, [70, 70, 69.17, 69, 69, 68.83], -1.2, -0.24),
    ]:
        if at(q) >= n / SR:
            continue
        t = np.array([0, 0.2, 0.337, 0.48, 0.79, 1]) * d
        y = sweep(notes, t, d, rng)
        put(x, y, at(q), g, p)
        put(x, y, at(q) + 0.427, g - 13.2, -p)
    return band(0.72 * x + 1.08 * room(x, 4.9, 1.42, 5230), 200, 5800)


def arrangement(n=N):
    rng = np.random.default_rng(181)
    x = zeros(n)

    def add(q, d, ps, g):
        if at(q) >= n / SR:
            return
        y = cluster(ps, at(q + d) - at(q), rng, True, 2)
        put(x, y, at(q), g)

    for q in (16, 112):
        add(q - 0.7, 10, [53, 57, 64], -5.8)
        add(q + 7.2, 8.97, [53, 57, 62], -6.7)
        add(q + 15.4, 8.89, [53, 60, 62], -3.7)
        add(q + 23.7, 9.62, [50, 55, 62], -2.7)
    for q in (64, 152, 208):
        add(q + 0.6, 7.92, [53, 57, 64], -2)
        add(q + 7.16, 9.5, [53, 60, 62, 69], -1.1)
        add(q + 15.64, 9.75, [53, 60, 67, 72], -1.55)
        add(q + 23, 8.32, [50, 53, 62], -0.27)
    for q, d, ps, g in [
        (5.5, 10.9, [53, 60, 65], -6),
        (47.62, 9.81, [50, 53, 62], -2.5),
        (55.2, 6.61, [53, 58, 65], -1),
        (95.4, 10.3, [50, 57, 65], 1),
        (103.8, 7.22, [50, 55, 62], -1.7),
        (144, 6.3, [53, 58, 65], -0.67),
        (183.3, 9.6, [53, 60, 65, 68], -3),
        (191.54, 9.93, [53, 60, 65], -1.82),
        (199, 7.1, [53, 58, 62], 0.1),
        (239, 8.7, [53, 57, 65], 0.1),
        (247, 8.8, [53, 60, 65], -2.1),
    ]:
        add(q, d, ps, g)
    return band(x + 0.62 * room(x, 3.47, 1.21, 4310), 134, 5730)


def opening(acoustic):
    # The swell uses bridge force after radiation by the box. It grows
    # backwards from the first chord and turns into the dry hand at 8.36.
    rng = np.random.default_rng(740)
    dest = zeros(len(acoustic))
    n = round(at(0) * SR)
    core = zeros(n)
    for start, d, ps, g in [
        (0, 8.36, [53, 60, 65, 69], 0.34),
        (0.91, 5.89, [60, 65, 72], -3.7),
        (3.48, 4.88, [55, 60, 67, 72], -3.88),
        (5.46, 2.9, [57, 65, 69, 72], 1.55),
    ]:
        put(core, cluster(ps, d, rng), start, g)
    # Unstable playback speed is applied only to the halo.
    wet = room(core, 3.62, 1.51, 5630)
    z = band(0.57 * core + wet, 245, 3470)
    t = np.arange(n) / SR
    ind = (
        t * SR + 14 * np.sin(3.84 * t) + 4.0 * np.sin(15.33 * t) + 1.4 * np.sin(51 * t)
    )
    for ch in (0, 1):
        z[:, ch] = np.interp(ind, np.arange(n), z[:, ch])
    z = auto(
        z,
        [
            (0, -50),
            (0.64, -13),
            (1.6, -4.2),
            (2.42, -3.48),
            (3.6, -5.21),
            (4.64, -3.1),
            (5.49, -3.5),
            (6.39, -1.6),
            (7.2, -0.78),
            (7.8, 2.62),
            (8.36, 6.39),
        ],
    )
    rev = band(acoustic[n : n + round(SR * 4.1)].copy(), 336, 8300)
    rev = (0.31 * rev + 0.98 * room(rev, 3.1, 1.27, 6100))[::-1].copy()
    rev = auto(rev, [(0, -20), (2.7, -11), (3.4, -6), (4.04, 0.32)])
    put(z, trim(rev, 0.31, 0.023), at(0) - 4.1 - 0.007)
    z = trim(z, 0.43, 0.045)
    put(dest, z)
    # Let the first note cross the cut. Preserve the tonal fingerprint of
    # the first eight seconds wherever the opening comes back.
    tail = zeros(n + round(SR * 3.5))
    tail[:n] = z
    put(dest, room(tail, 2.61, 1.35, 4340), 0, -9.68)
    for q, g in [
        (14, -11.9),
        (31.95, -11.8),
        (47.92, -12.84),
        (63.96, -7.18),
        (81.8, -14.5),
        (96, -11.28),
        (113, -11.3),
        (128.6, -13.6),
        (151.95, -6.87),
        (168.4, -12.64),
        (184.0, -8.15),
        (199.41, -3.16),
        (207.68, -6.96),
        (226.0, -12.73),
        (240.0, -8.28),
        (248.0, -7.91),
    ]:
        if at(q) > len(dest) / SR + 8.36:
            continue
        put(dest, z, at(q) - at(0), g)
    put(dest, trim(z[::-1], 0.53, 1.01), at(248), -6.34)
    return dest
