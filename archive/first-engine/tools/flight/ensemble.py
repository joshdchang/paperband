"""Long counterlines change bow direction within the chord. A low pulse joins the last climb."""

import numpy as np
from soundings.dsp import rms, band, put, room
from tools.tide.model import (
    hz,
    zeros,
    at,
    modes,
    controls,
    timeline,
    filtered_noise,
    edge_env,
    dbnorm,
    fx,
    bell,
    comp,
)


def bow(p, d, rng, previous=None, horn=False):
    t = timeline(d)
    u = controls(len(t))
    f = hz(p)
    k = np.arange(1, min(int(11200 / f), 61))
    freq = k * f
    # Hair changes grip and bow speed. The prominent resonances follow the
    # cavity and bridge of the instrument independently of the pitch.
    delay = rng.uniform(0.061, 0.28)
    vib = np.sin(2 * np.pi * (u * rng.uniform(4.44, 6.08) + 0.085 * np.sin(u * 7.61)))
    knots = np.arange(0, d + 0.25, 0.16)
    drift = np.interp(u, knots, rng.normal(0, 2.86, len(knots)))
    trace = (
        rng.normal(0, 4.8)
        + drift
        + vib * rng.uniform(8.0, 19.0) * np.clip((u - delay) * 3.2, 0.0, 1.0)
    )
    trace += rng.normal(0, 1.17, len(u))
    if previous and 0 < abs(p - previous) <= 5 and not horn:
        trace += (
            np.sign(previous - p)
            * min(abs(previous - p) * 51, 144)
            * np.exp(-u / rng.uniform(0.022, 0.056))
        )
    low = f < 230
    if horn:
        weights = (
            k**-0.62
            * (
                0.28
                + np.exp(-(((freq - 440) / 460) ** 2))
                + 0.36 * np.exp(-(((freq - 1180) / 361) ** 2))
            )
            / (1 + (freq / 1370) ** 3.4)
        )
        trace *= 0.38
    else:
        shape = (
            0.53
            + np.exp(-(((freq - (295 if low else 488)) / 133) ** 2))
            + 0.88 * np.exp(-(((freq - 918) / 281) ** 2))
            + 1.32 * np.exp(-(((freq - 2670) / 711) ** 2))
        )
        weights = shape * k ** (-1.09) * np.sinc(k * rng.uniform(0.031, 0.057))
    weights *= rng.lognormal(0, 0.243, len(k))
    table = np.column_stack(
        (freq, weights, 0.006 * k, rng.uniform(-np.pi, np.pi, len(k)))
    )
    x = modes(len(t), table, np.exp2(trace / 1200.0))
    scrape = filtered_noise(rng, len(x), 1290, 7100)
    x += (
        rms(x)
        * (0.011 if horn else 0.054)
        * scrape
        * (0.71 + 1.34 * np.exp(-t / 0.095))
    )
    pressure = np.interp(t, knots, rng.uniform(0.76, 1.04, len(knots)))
    x *= pressure * (0.64 + 0.36 * np.sin(np.pi * t / d) ** 1.28)
    return edge_env(
        dbnorm(x, -20), min(0.32 * d, 0.19 if previous else 0.36), min(0.34 * d, 0.48)
    )


def section(strings=True):
    y = zeros()
    rng = np.random.default_rng(627 if strings else 991)

    def motion(q, notes, beats, weight, pan=0.0):
        assert len(notes) == len(beats)
        for player in range(4 if strings else 2):
            prev = None
            cursor = q
            offset = rng.uniform(-0.081, 0.048)
            for p, length in zip(notes, beats):
                active = rng.uniform(0.118, 0.31)
                onset = at(cursor) + offset + rng.uniform(-0.029, 0.045) - active * 0.53
                d = at(cursor + length) - onset + active * 0.95
                if p:
                    z = bow(p, d, rng, prev, not strings)
                    put(
                        y,
                        z,
                        onset,
                        weight + rng.uniform(-2, 1.1),
                        np.clip(pan + [-0.53, 0.47, -0.13, 0.28][player], -0.96, 0.96),
                    )
                cursor += length
                prev = p

    if strings:
        motion(-12.5, [53, 55, 57, 60], [4.5, 3, 2.5, 2.55], -3.7, -0.23)
        motion(-6.6, [65, 64, 60], [3.3, 1.34, 2.68], -4.9, 0.23)
        motion(9.52, [48, 50, 53, 52], [3.44, 3.04, 4.0, 3.6], -7.1, -0.17)
        motion(25, [45, 50, 48, 46], [3, 4, 4, 4], -6.8, -0.32)
        motion(34, [69, 67, 62], [2, 3.51, 2.51], -8.4, 0.32)
        motion(
            40,
            [47, 50, 53, 55, 57, 60, 58, 53],
            [4, 4, 2, 2, 4, 2, 2, 1.1],
            -3.13,
            -0.29,
        )
        motion(51.5, [65, 69, 70, 68], [2.49, 2, 3.9, 1.41], -4.15, 0.3)
        motion(
            95.69,
            [50, 53, 52, 47, 49, 48],
            [2.3, 2, 2.51, 4.7, 1.92, 3.01],
            -2.66,
            -0.11,
        )
        motion(114.1, [53, 52, 50], [2.0, 4.0, 3.4], -6.61)
        motion(132, [48, 50, 47, 46, 53, 49], [2, 2, 4, 2, 5.89, 1.68], -3.78, -0.22)
        motion(143, [65, 67, 70, 68], [1.0, 1.98, 1.97, 1.9], -4.72, 0.33)
        motion(
            184,
            [41, 44, 46, 51, 53, 52, 53, 57, 58, 60],
            [2, 2, 2, 2, 2, 2, 2, 2, 2, 2.7],
            -2.12,
            -0.32,
        )
        motion(
            187.6,
            [60, 58, 55, 57, 60, 65, 67, 70, 72],
            [0.61, 2.78, 1.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.91],
            -3.71,
            0.31,
        )
        motion(195.8, [65, 69, 72, 74, 77], [2.17, 2.05, 2.51, 1.49, 1.55], -4.23, 0.13)
        for q, g in [(64, -1.91), (152, -1.06), (208, 0.67)]:
            j = 2 if q != 152 else 0
            motion(
                q + j,
                [53, 52, 49, 50, 53, 58, 57, 55, 53, 50, 46],
                [4 - j, 2, 2, 2, 2, 4, 4, 4, 2, 2, 2.67],
                g,
                -0.34,
            )
            motion(
                q + j,
                [69, 67, 64, 65, 69, 72, 70, 69, 67, 65, 62 if q != 152 else 61],
                [4 - j, 2.0, 2.0, 2.47, 2.56, 3.0, 1.97, 4.0, 4.0, 4.0, 2.27],
                g - 2.16,
                0.35,
            )
            if q == 208:
                motion(
                    210,
                    [72, 76, 73, 74, 72, 70, 69, 72, 76, 77, 74, 70],
                    [2, 2, 2, 4, 1.52, 2.48, 2, 4, 4, 2, 2, 2.5],
                    -3.14,
                    0.03,
                )
        motion(240, [50, 53, 49, 48, 45, 41], [2, 2, 2.23, 1.77, 2, 4.4], -1.1, -0.13)
    else:
        motion(-8, [41, 48, 53], [4, 2, 2.2], -3.3)
        motion(53, [38, 34, 37], [3.0, 4.0, 1.17], -3.17)
        for q in [66, 152, 210]:
            delay = 2 if q != 152 else 4
            motion(
                q,
                [41, 45, 38, 46, 45, 43, 41, 38],
                [delay, 4, 3.97, 4, 4, 4, 4, 2.18],
                -0.32 if q == 210 else -1.94,
            )
        motion(185, [37, 39, 41, 45, 46, 48], [3, 4, 4, 4, 4, 1.32], -1.27)
        motion(240, [38, 37, 41], [4, 2.57, 5.61], -1.1)
    x = band(y, 91 if strings else 48, 9040 if strings else 3240)
    x = fx(x, bell(584, -1.89), bell(2285, -1.05), comp(-14, 1.47, 42, 190))
    return 0.82 * x + 0.71 * room(x, 3.82 if strings else 3.27, 1.73, 4860)


def drums():
    x = zeros()
    rng = np.random.default_rng(29071)
    for q, g, tone in [
        (47.5, -9, 101),
        (51, -12, 125),
        (54.5, -8, 123),
        (56, -6, 91),
        (58, -8, 104),
        (59.5, -7, 123),
        (60, -3, 73),
        (66, 1, 62),
        (76, -5, 89),
        (91, -6, 108),
        (92, -3, 81),
        (96, 0.25, 74),
        (143, -9, 129),
        (145, -8, 115),
        (146.48, -7, 84),
        (147.42, -8, 114),
        (148, -4, 84),
        (152, 1.2, 62),
        (174, -3, 97),
        (181, -5, 143),
        (182, -3, 103),
        (184, -1, 71),
        (192, -4, 82),
        (196, -5, 99),
        (198, -6, 132),
        (199.47, -7, 104),
        (200, -3, 72),
        (201.46, -5, 103),
        (202, -4, 98),
        (202.98, -3, 138),
        (203.49, -2, 101),
        (204, 1, 73),
        (210, 2, 61),
        (214.48, -4, 95),
        (218, -2, 78),
        (224, -2, 81),
        (227, -5, 114),
        (231.5, -6, 121),
        (234, -3.25, 99),
        (237, -5, 139),
        (237.54, -3, 101),
        (238, -1.7, 72),
        (240, 1, 66),
        (244, -3.34, 92),
    ]:
        for j in (0, 1):
            t = timeline(1.78)
            m = controls(len(t))
            f = tone * (1 if not j else 1.58)
            over = np.array([1, 1.52, 1.99, 2.42, 2.96, 4.11, 5.84])
            table = np.column_stack(
                (
                    over * f,
                    [1, 0.62, 0.33, 0.16, 0.17, 0.115, 0.095],
                    over * 2.94,
                    rng.uniform(-3, 3, len(over)),
                )
            )
            y = modes(
                len(t), table, 1 + 0.31 * np.exp(-m / 0.021) + 0.13 * np.exp(-m / 0.11)
            )
            y += filtered_noise(rng, len(t), 120, 1540) * 0.56 * np.exp(-52 * t)
            put(
                x,
                edge_env(y, 0.003, 0.28),
                at(q) + rng.uniform(-0.014, 0.005) + 0.019 * j,
                g - 3.28 * j,
                -0.23 + 0.69 * j,
            )
    for q in [66, 96, 152, 184, 210, 240]:
        t = timeline(4.38)
        for side in [-0.84, 0.84]:
            wind = filtered_noise(rng, len(t), 790, 9210)
            env = np.exp(-1.56 * t)
            put(x, edge_env(wind * env, 0.048, 0.68), at(q) - 0.019, -15, side)
            put(
                x,
                edge_env(wind[::-1].copy(), 3.91, 0.048) * np.exp(-2.38 * (4.38 - t)),
                at(q) - 4.39,
                -21,
                side,
            )
    return band(x + 0.79 * room(x, 2.76, 1.76, 6280), 35, 12300)
