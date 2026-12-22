"""A lopsided four, pushed pickups, deliberate holes and a small octave tune."""

import sys
from collections import defaultdict, deque

import numpy as np

from soundings import SR
from soundings.dsp import band, room, trim
from tools.band import keys, kit
from tools.halflight.desk import ease, note
from tools.tide.model import bell, comp, fx, shelf

from .chart import CH, SH, Q, at, frame, gate, ride, s


def VERSE(i):
    return 4 <= i < 12 or 36 <= i < 44


def LIFT(i):
    return 12 <= i < 20 or 44 <= i < 52 or 72 <= i < 76


def B(i):
    return i - 76 if i >= 76 else i - 52 if i >= 52 else i - 20


def CHORUS(i):
    return 20 <= i < 36 or 52 <= i < 68 or i >= 76


def kbeats(i):
    if i < 4:
        return [[0, 1.49, 2.76], [0, 0.75, 1.52, 2.54, 3.49], [0, 1.51, 2.25, 3.56], [0, 0.75, 1.48, 3.19]][i]
    if i < 12:
        return [[], [0, 1.5], [0, 2.5], [0], [0, 1.52, 2.75], [0, 2, 2.76], [0, 1.5, 2.5], [0, 0.75]][i - 4]
    if 36 <= i < 44:
        return [
            [0, 0.76, 1.52, 2.51],
            [0, 1.52, 2.72],
            [0, 0.74, 2.56, 3.48],
            [0, 0.75, 1.53],
            [0, 0.75, 1.53, 2.77],
            [0, 1.5, 2, 2.78],
            [0, 1.51, 2.27, 3.54],
            [0, 1.54],
        ][i - 36]
    if 68 <= i < 72:
        return [[], [0.81], [0.81], [0.81, 2.55, 3.3]][i - 68]
    if LIFT(i):
        if i in (19, 51, 75):
            return [0, 0.77]
        if i in (15, 47):
            return [0, 1, 2]
        if i in (18, 50):
            return [0, 1.5, 3.6]
        if i >= 72:
            return [0, 1.5, 2.49] if i == 72 else [0, 1, 2, 3]
        return (
            [0, 2.06] if i in (12, 13) else [0, 1.54, 2.51, 3.52] if i in (14, 16, 46, 48) else [0, 1, 2, 3]
        )
    k = B(i)
    if i == 76:
        return [2, 2.74, 3.5]
    if i == 91:
        return [0, 0.75, 1.29]
    if k < 8 and i < 52:
        return [
            [0, 1.51, 2.72],
            [0, 2.02, 2.76, 3.49],
            [0, 0.75, 2.53],
            [0, 1.52],
            [0, 1.5, 2.53, 3.52],
            [0, 0.73, 1.5, 2.52],
            [0, 1.49, 2.53, 3.52],
            [0, 0.78],
        ][k]
    if k in (3, 7, 11, 15):
        return {3: [0, 1, 1.73], 7: [0, 0.74], 11: [0, 1, 2.02], 15: [0, 0.75, 1.19]}[k]
    if k in (1, 5, 10, 13):
        return [0, 1, 2, 2.75, 3.49]
    return [0, 1, 2, 3]


def kit_part():
    r = np.random.default_rng(181)
    bass = s.empty()
    sn = s.empty()
    clock = s.empty()
    rat = s.empty()
    recent = defaultdict(lambda: deque([], maxlen=3))

    def grab(k, v, n, fade):
        return trim(kit.hit(k, v, r, recent)[: round(n * SR)], 0.0004, fade)

    tt = np.arange(round(0.263 * SR)) / SR
    thump = trim(
        np.sin(2 * np.pi * (49 * tt + 1.76 * (1 - np.exp(-59 * tt)))) * np.exp(-14.68 * tt), 0.0025, 0.079
    )
    for i in range(len(CH)):
        fast = CHORUS(i)
        surge = fast and (B(i) >= 8 or i >= 52)
        for u in kbeats(i):
            t = at(i, u) + r.uniform(-0.0034, 0.003)
            v = 0.82 if u == 0 else 0.73 if u in (2, 1, 3) else 0.67
            g = -17.84 if surge else -18.46 if fast else -19.23 if i >= 36 else -20.71 if i >= 4 else -18.03
            g += (0.67 if i >= 76 else 0) + (
                0.2 if not u else -0.56 if u == 2 else -0.79 if u % 1 == 0 else -1.83
            )
            if 68 <= i < 72:
                g -= 2.4
            note(bass, grab("kick", v, 0.194, 0.081), t, g)
            note(bass, thump, t + 0.003, g - 5.44)
            if u == 0 or i in (1, 3, 19, 51, 75):
                note(bass, grab("kick_soft", v, 0.247, 0.16), t + 0.005, g - 10.57)
        # Backbeats: a dead cross-stick followed by a late, brighter clap.
        back = [1, 3]
        if i in (4, 7, 11, 18, 35, 51, 67, 68, 69, 70, 75):
            back = []
        elif i in (3, 15, 19, 23, 27, 39, 43, 47, 50, 55, 59, 71, 79, 83, 91):
            back = [1]
        elif i == 76:
            back = [3]
        for u in back:
            n = at(i, u) + r.normal(0.008 if i < 68 else 0.005, 0.0031)
            v = 0.73 + r.uniform(-0.033, 0.053)
            g = (
                -21.7
                if surge
                else -22.7
                if fast
                else -23.25
                if i < 4
                else -26.56
                if i < 12
                else -23.77
                if i >= 36
                else -24.46
            )
            g += r.uniform(-0.43, 0.27)
            tight = i < 4 or VERSE(i) or i < 16
            for kind, dt, amp, pan, d in [
                ("rim", -0.009, -5.57, 0.19, 0.058),
                ("clap_dry", -0.003, -2.7, -0.16, 0.084),
                ("clap_group", 0.012, -8.35 if tight else -6.11, 0.39, 0.135),
                ("snare", 0.001, -10.15 if tight else -6.53, 0.06, 0.103),
                ("snare_low", -0.004, -7.25 if tight else -4.86, -0.13, 0.161),
            ]:
                sound = grab(kind, v, d, d * 0.65)
                note(sn, sound, n + dt + r.normal(0, 0.0024), g + amp, pan)
        if i in [
            1,
            6,
            8,
            10,
            13,
            16,
            17,
            20,
            21,
            22,
            24,
            25,
            29,
            30,
            32,
            33,
            36,
            40,
            41,
            42,
            45,
            48,
            49,
            52,
            54,
            56,
            57,
            61,
            62,
            64,
            66,
            73,
            77,
            78,
            80,
            81,
            85,
            86,
            88,
            89,
        ]:
            for u in [1.75, 3.76] if i % 4 == 1 else [1.75]:
                note(
                    sn, grab("snap", 0.72, 0.071, 0.05), at(i, u) + 0.013, -33.72 if surge else -36.02, -0.51
                )
        # Short bright pitched tip against the upbeat. It has a definite
        # octave, no wash after it, and falls away wherever the lyric runs.
        for j in range(4):
            if i in [
                0,
                3,
                4,
                7,
                11,
                19,
                23,
                27,
                35,
                38,
                43,
                47,
                51,
                55,
                59,
                67,
                68,
                69,
                70,
                71,
                75,
                79,
                83,
                91,
            ]:
                continue
            if i < 12 and j % 2 == 0:
                continue
            t = np.arange(round(SR * 0.063)) / SR
            f = r.uniform(1640, 1890)
            wood = sum(
                v
                * np.sin(2 * np.pi * (k * f * t + 0.026 * (1 - np.exp(-207 * t))) + r.random() * 6)
                * np.exp(-t * d)
                for k, d, v in [
                    (1, 174, 0.4),
                    (1.87, 130, 0.79),
                    (2.63, 167, 0.93),
                    (3.8, 191, 0.88),
                    (5.41, 194, 0.66),
                ]
            )
            wood = trim(wood, 0.00135, 0.01)
            vol = (-35.64 if surge else -37.1 if i >= 28 else -39.22) + (1.22 if j % 2 else -0.86)
            note(clock, wood, at(i, j + 0.5) + r.normal(0.006, 0.004), vol, -0.39 if j % 2 else 0.32)
        if i in (0, 1, 2, 3, 15, 19, 26, 31, 34, 39, 47, 51, 58, 63, 66, 73, 74, 75, 82, 87, 90):
            if i < 4:
                pat = (
                    [(0, -29), (0.74, -31.2), (1.51, -25.54), (2.79, -26.86)]
                    if i % 2 == 0
                    else [(0, -30.1), (2.51, -29.61), (3.52, -28.6)]
                )
            elif i in (19, 51, 75):
                pat = [(0.04, -27), (0.46, -27.7), (0.71, -25.8), (1.24, -24.9)]
            else:
                pat = (
                    [(2.52, -28.21), (2.79, -29.69), (3.52, -26.4)]
                    if i % 2 == 0
                    else [(1.76, -29), (2.04, -28.7), (2.53, -29.12)]
                )
            for u, g in pat:
                a = grab("tom", 0.72, 0.207, 0.103)
                note(rat, a, at(i, u) + r.uniform(-0.004, 0.009), g, -0.32 if u < 2 else 0.38)
    sn = fx(
        band(sn, 141, 11600), bell(204, 1.21), bell(2490, -1.94), shelf(6440, -0.89), comp(-19, 2.41, 11, 69)
    )
    sn += 0.38 * room(sn, 0.42, 0.51, 6740)
    bass = fx(band(bass, 29, 6750), bell(264, -1.87), bell(2230, 1.27), comp(-14, 2.21, 12, 83))
    rat = fx(band(rat, 59, 4940), bell(225, -1.63))
    s.write("Kick", gate(bass))
    s.write("Backbeat", gate(sn + 0.85 * clock + rat))


def groove(i, m):
    # root, fifth, neighbours, upper root. A lot of each bar is silence.
    if i == 0:
        return [
            (0, 30, 1.17, 0.86),
            (1.54, 42, 0.39, 0.68),
            (2.27, 45, 0.33, 0.71),
            (2.79, 44, 0.47, 0.69),
            (3.49, 37, 0.31, 0.71),
        ]
    if i == 1:
        return [
            (0, 30, 0.55, 0.83),
            (0.76, 37, 0.42, 0.66),
            (1.53, 42, 0.43, 0.7),
            (2.51, 33, 0.29, 0.73),
            (3.03, 35, 0.33, 0.68),
            (3.55, 36, 0.25, 0.61),
        ]
    if i == 2:
        return [
            (0, 35, 1.19, 0.8),
            (1.48, 47, 0.54, 0.67),
            (2.35, 42, 0.36, 0.68),
            (2.91, 37, 0.48, 0.78),
            (3.56, 36, 0.31, 0.65),
        ]
    if i == 3:
        return [(0, 37, 0.53, 0.78), (0.79, 32, 0.44, 0.68), (1.47, 37, 0.42, 0.79), (3.18, 49, 0.37, 0.6)]
    if i in (4, 7, 11, 68, 75):
        return []
    if i in (5, 6):
        return [(0, m, 0.67, 0.64), (1.49, m, 0.42, 0.5), (2.72, m + 7, 0.42, 0.54)]
    if i in (15, 39, 43, 47):
        return [(0, m, 0.86, 0.81), (1.49, m, 0.69, 0.72)]
    if i in (19, 27, 51, 59, 83):
        return [(0, m, 0.41, 0.81), (0.74, m, 0.26, 0.64)]
    if i in (69, 70, 71):
        return [(0.83, m, 0.61, 0.77)]
    if i in (23, 55, 79):
        return [(0, m, 0.74, 0.82), (1.07, m + 7, 0.37, 0.67), (1.53, m + 12, 0.41, 0.76)]
    if i in (35, 67, 91):
        return [(0, m, 0.33, 0.83), (0.72, m + 12, 0.48, 0.71)]
    if i == 76:
        return [(2, 38, 0.67, 0.82), (2.77, 45, 0.34, 0.68), (3.49, 38, 0.35, 0.69)]
    if i in (18, 50, 74):
        return [(0, m, 0.69, 0.81), (1.51, m, 0.39, 0.69), (3.44, 32, 0.38, 0.66)]
    if i in (12, 13, 44, 45):
        return [
            (0, m, 1.54, 0.76),
            (2.06, m + 7, 0.65, 0.66),
            (3.49, m + 10 if i % 2 == 0 else m + 2, 0.38, 0.68),
        ]
    if i in (31, 63, 87):
        return [(0, 34, 0.68, 0.82), (1, 41, 0.39, 0.78), (1.54, 46, 0.69, 0.74), (2.48, 41, 0.28, 0.66)]
    if i in (34, 66, 90):
        return groove(0, 30)
    if i in (8, 36, 40):
        return [
            (0, 30, 0.57, 0.77),
            (0.76, 37, 0.47, 0.64),
            (1.54, 42, 0.55, 0.72),
            (2.73, 33, 0.53, 0.74),
            (3.48, 35, 0.36, 0.67),
        ]
    if i in (9, 37, 41):
        return [
            (0, 40, 1.3, 0.79),
            (1.55, 35, 0.44, 0.68),
            (2.39, 40, 0.56, 0.75),
            (3.07, 28, 0.37, 0.67),
            (3.71, 37, 0.2, 0.69),
        ]
    if i in (10, 38, 42):
        return [(0, 38, 1.26, 0.78), (1.51, 45, 0.38, 0.62), (2.28, 38, 0.58, 0.66), (3.48, 36, 0.37, 0.63)]
    if i in (28, 32, 60, 64, 84, 88):
        return [
            (0, 35, 1.27, 0.83),
            (1.51, 42, 0.43, 0.73),
            (2.03, 47, 0.56, 0.75),
            (2.77, 42, 0.51, 0.65),
            (3.56, 39, 0.33, 0.65),
        ]
    if i in (29, 61, 85):
        return [
            (0, 40, 0.73, 0.81),
            (1, 35, 0.43, 0.68),
            (1.53, 40, 0.36, 0.7),
            (2.05, 28, 0.85, 0.77),
            (3.05, 40, 0.37, 0.68),
            (3.49, 35, 0.33, 0.64),
        ]
    if i in (30, 62, 86):
        return [
            (0, 33, 1.3, 0.86),
            (1.49, 40, 0.69, 0.72),
            (2.28, 45, 0.57, 0.72),
            (3.07, 40, 0.38, 0.64),
            (3.55, 33, 0.38, 0.72),
        ]
    if i in (33, 65, 89):
        return [
            (0, 37, 0.75, 0.84),
            (0.89, 37, 0.34, 0.64),
            (1.52, 44, 0.37, 0.68),
            (2.04, 49, 0.63, 0.76),
            (3.13, 37, 0.73, 0.74),
        ]
    if i % 2:
        return [
            (0, m, 0.51, 0.81),
            (0.74, m + 7, 0.39, 0.66),
            (1.51, m, 0.48, 0.76),
            (2.61, m + 12, 0.42, 0.72),
            (3.48, m - 1, 0.37, 0.64),
        ]
    return [(0, m, 1.28, 0.83), (1.53, m, 0.64, 0.72), (2.49, m + 7, 0.59, 0.72), (3.51, m, 0.29, 0.64)]


def low_end():
    r = np.random.default_rng(412)
    x = s.empty()
    sub = s.empty()
    for i, c in enumerate(CH):
        root = SH[c][1]
        for j, (u, n, d, v) in enumerate(groove(i, root)):
            n = int(n)
            t = at(i, u) + r.normal(0.009, 0.003)
            a, pre = keys.note("bass_electric", n, d * Q, v, (i + j) % 4)
            a = trim(a[: round((d * Q + 0.092) * SR)], 0.002, 0.086)
            y = band(a, 39, 2350)
            target = -19.46 + 22 * np.log10(v / 0.79)
            note(x, y, t - pre, target)
            if n >= 44:
                continue
            f = 440 * 2 ** ((n - 69) / 12)
            if f >= 83:
                f /= 2
            z = np.arange(round((d * Q + 0.062) * SR)) / SR
            pitch = 1 + 0.046 * np.exp(-z / 0.028)
            phase = 2 * np.pi * np.cumsum(f * pitch / SR)
            a = np.tanh(1.8 * np.sin(phase) + 0.23 * np.sin(phase * 2))
            a *= ease(z, 0, 0.008) * ease(z, z[-1], z[-1] - 0.089) * np.exp(-z * 0.71)
            note(sub, a, t + 0.002, target - 5.58)
    x = fx(band(x, 38, 2480), bell(175, -1.4), bell(660, 2.34), shelf(1280, -1.11), comp(-18, 2.1, 14, 62))
    # Busy upper harmonics follow the left hand, not a free-running oscillator.
    edge = band(np.tanh(x * 9.5), 245, 2400)
    y = x + edge * 0.049 + sub
    for i in range(len(CH)):
        for u in kbeats(i):
            a = frame(i, u) - 316
            z = np.arange(7650) / SR
            y[a : a + len(z)] *= (1 - 0.48 * np.minimum(1, z / 0.008) * np.exp(-z * 19.4))[:, None]
    ride(
        y,
        [
            (0, 0.38),
            (3, 0.09),
            (4, -3.5),
            (7.9, -2.18),
            (8, -1.12),
            (12, -0.85),
            (16, -0.05),
            (20, 0.16),
            (28, 1.31),
            (35, 0.73),
            (36, 0.38),
            (43, 0.73),
            (48, 0.72),
            (52, 0.97),
            (59, 0.69),
            (60, 1.76),
            (67, 0.82),
            (68, -2),
            (72, 0),
            (74, 0.84),
            (76, 1.44),
            (84, 1.69),
            (91, 0.66),
        ],
    )
    s.write("Bass", gate(y))


if __name__ == "__main__":
    if "kit" in sys.argv:
        kit_part()
    if "bass" in sys.argv:
        low_end()
