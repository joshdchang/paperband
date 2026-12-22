"""A bare foot on the floor, a pair of hands, a bass behind the beat."""

import numpy as np

from soundings.dsp import band, db, put, room, trim
from tools.band import keys, kit
from tools.tide.model import bell, comp, fx, shelf

from .chart import (
    CHORDS,
    PART,
    SECONDS,
    SHAPE,
    SR,
    Q,
    at,
    blank,
    ix,
    match,
    ride,
    write,
)


def beats(i):
    if i in (29, 41, 53, 71):
        return [0, 1] if i != 71 else [0, 1, 2]
    if 20 <= i < 30 or 42 <= i < 54 or 62 <= i < 72:
        if i in (21, 27, 43, 49, 63, 69):
            return [0, 1, 2, 2.75, 3.5] if i in (43, 63) else [0, 1, 2, 3]
        if i in (23, 45, 65):
            return [0, 1, 2, 3.5]
        if i == 62:
            return [0, 2, 2.75]
        return [0, 1, 2, 3]
    if 30 <= i < 38:
        return [0, 1.51, 2.49] if i in (30, 31, 33, 35) else [0, 1, 2, 3] if i != 37 else [0, 1, 2]
    if 38 <= i < 41:
        return [0, 1.5, 2.5] if i != 40 else [0, 1.5]
    return []


def pop(bar):
    return (
        1.3
        if 50 <= bar < 54 or 64 <= bar < 72
        else 0.6
        if 42 <= bar < 50
        else -2.4
        if 30 <= bar < 38
        else -4.9
        if 38 <= bar < 42
        else 0
    )


def drums():
    kick, palms, toms = blank(), blank(), blank()
    r = np.random.default_rng(508)
    z = np.arange(round(SR * 0.32)) / SR
    w = trim(np.sin(2 * np.pi * (51 * z + 1.61 * (1 - np.exp(-49 * z)))) * np.exp(-16 * z), 0.003, 0.07)
    for i in range(20, 72):
        if i == 41:
            continue
        loud = pop(i)
        if not beats(i):
            continue
        for u in beats(i):
            v = (0.84 if not u else 0.74 if u == 2 else 0.68 if u % 1 == 0 else 0.61) * r.uniform(
                0.964, 1.023
            )
            t = at(i, u) + r.normal(0, 0.0021)
            y = trim(kit.hit("kick", v, r)[: round(0.245 * SR)], 0.0004, 0.112)
            put(kick, y, t, loud)
            put(kick, w, t + 0.006, loud + 20 * np.log10(v) - 16.1)
        if i == 62:
            continue
        back = [1, 3]
        if i in (23, 29, 37, 39, 40, 45, 53, 65, 71):
            back = [1]
        if i in (38, 40):
            back = []
        for u in back:
            t = at(i, u) + 0.015 + r.normal(0, 0.005)
            vel = (0.77 if u == 1 else 0.82) * r.uniform(0.93, 1.01)
            deep = i >= 24 and i not in (30, 31, 32, 33, 38, 39, 63)
            for sound, time, vol, pan, tail in [
                ("clap_dry", 0.002, 1.4, -0.27, 0.101),
                ("rim", -0.009, -3.4, 0.17, 0.083),
                ("clap_group", 0.009, -5.8 if deep else -10.1, 0.32, 0.161),
                ("snare_low", -0.004, -7 if deep else -14.9, 0.02, 0.146),
            ]:
                y = trim(kit.hit(sound, vel, r)[: round(tail * SR)], 0.00045, tail * 0.65)
                put(palms, y, t + time + r.normal(0, 0.0027), vol + loud, pan)
        if i in (22, 25, 30, 32, 35, 44, 47, 51, 64, 67, 70):
            for u in (1.75, 3.51) if i in (25, 30, 44, 67) else (1.75,):
                y = trim(kit.hit("snap", 0.63, r)[:3800], 0.001, 0.048)
                put(palms, y, at(i, u) + 0.006, loud + 3.3, -0.52)
    kick = fx(band(kick, 31, 5400), bell(218, -2.6), shelf(1800, -3.2), comp(-14, 2.5, 16, 90))
    match(kick, 20, 23, -21.0)
    write(PART, "Kick", kick)
    palms = fx(
        band(palms, 143, 9500), bell(240, 0.6), bell(2760, -1.9), shelf(5390, -1.75), comp(-21, 2.65, 9, 85)
    )
    palms += 0.48 * room(palms, 0.58, 0.67, 5180)
    match(palms, 24, 27, -28.13)
    write(PART, "Hands", palms)
    # The same low skin rolls in from a distance and comes into focus.
    for i, u, v in [
        (1, 2.54, 0.41),
        (1, 3.02, 0.33),
        (1, 3.37, 0.38),
        (2, 0, 0.5),
        (2, 0.71, 0.28),
        (3, 3.48, 0.54),
        (4, 0, 0.8),
        (7, 2.53, 0.5),
        (12, 0, 0.52),
        (14, 0, 0.51),
        (16, 0, 0.67),
        (16, 3.49, 0.42),
        (17, 0, 0.49),
        (18, 0, 0.66),
        (18, 2.5, 0.42),
        (18, 3.03, 0.55),
        (18, 3.48, 0.61),
        (23, 2.61, 0.65),
        (23, 3.03, 0.72),
        (23, 3.54, 0.8),
        (24, 0, 0.86),
        (27, 3.46, 0.72),
        (28, 0, 0.81),
        (37, 2.53, 0.56),
        (38, 0, 0.72),
        (39, 3.55, 0.48),
        (40, 0, 0.69),
        (40, 2.57, 0.59),
        (40, 3.07, 0.68),
        (45, 2.5, 0.66),
        (45, 3.01, 0.68),
        (45, 3.52, 0.78),
        (46, 0, 0.86),
        (49, 2.42, 0.63),
        (49, 2.68, 0.53),
        (49, 3.5, 0.77),
        (50, 0, 0.97),
        (51, 2.51, 0.64),
        (51, 3.45, 0.68),
        (52, 0, 0.86),
        (53, 0, 0.75),
        (64, 0, 0.86),
        (65, 3, 0.72),
        (65, 3.53, 0.81),
        (66, 0, 0.95),
        (69, 2.5, 0.69),
        (69, 2.76, 0.55),
        (69, 3.24, 0.69),
        (69, 3.52, 0.8),
        (70, 0, 0.93),
        (71, 0, 0.81),
    ]:
        y = kit.hit("tom", v, r)
        if i < 4:
            y = trim(band(y, 41, 195), 0.084, 0.18)
        put(toms, y, at(i, u) + r.uniform(-0.007, 0.012), 0, r.uniform(-0.26, 0.39))
    toms = fx(band(toms, 42, 2520), bell(190, -2.4), comp(-19, 2, 22, 137))
    toms += room(band(toms, 66, 2000), 2.55, 1.21, 2370)
    match(toms, 23, 25, -30.9)
    ride(
        toms,
        [
            (0, 6),
            (3.11, 5),
            (3.79, 0),
            (7, -0.5),
            (12, -0.9),
            (16, 1),
            (18.55, 1),
            (19, 0.1),
            (19.42, -25),
            (22, 0),
            (40.75, -0.5),
            (41.51, -27),
            (43, 0),
            (49, 0.3),
            (53, 0.1),
            (53.85, -16.5),
            (62, 0),
        ],
    )
    write(PART, "Roll", toms)


def bass():
    r = np.random.default_rng(923)
    moves = []
    low = []
    for i, c in enumerate(CHORDS):
        p = SHAPE[c][3]
        if i < 4 or 8 <= i < 12 or i in (19, 41, 60, 61, 72, 73, 74, 75):
            continue
        # A small bass tune leads the next chord in, with short pick-ups.
        approach = {
            5: 37,
            6: 33,
            13: 38,
            15: 33,
            17: 31,
            21: 37,
            22: 37,
            23: 38,
            24: 30,
            25: 35,
            31: 37,
            32: 33,
            33: 31,
            35: 38,
            36: 35,
            39: 31,
            43: 37,
            45: 38,
            46: 30,
            47: 35,
            49: 33,
            50: 31,
            51: 37,
            55: 33,
            63: 37,
            64: 37,
            65: 38,
            66: 30,
            67: 35,
            69: 33,
        }
        if 4 <= i < 19 or 38 <= i <= 40 or 54 <= i < 60:
            a = [(0, p, 3.42, 0.57)]
            if i in (13, 17, 39, 55):
                a = [(0, p, 2.16, 0.58), (2.52, p + 7 if i == 13 else p, 0.68, 0.5)]
            if i in (18, 40, 59):
                a = [(0, p, 3.56, 0.62)]
            if i in (56, 57, 58):
                a = [(0, p, 3.82, 0.49)]
        elif i in (29, 53, 71):
            a = [(0, p, 1.78 if i != 71 else 2.87, 0.71)]
        elif i in (27, 37, 49, 69):
            a = [
                (0, p, 1.18, 0.71),
                (1.52, p, 0.33, 0.55),
                (2, p + 12 if i != 37 else p, 0.48, 0.64),
                (2.79, p, 1.04, 0.69),
            ]
        elif i == 62:
            a = [(0, 31, 1.73, 0.65), (2.73, 38, 0.44, 0.52)]
        elif i in (20, 21, 23, 30, 31, 33, 42, 43, 45, 63, 65):
            a = [
                (0, p, 1.2, 0.72),
                (1.54, p, 0.59, 0.64),
                (2.51, p + 12 if i not in (21, 31, 42, 63) else p, 0.6, 0.59),
            ]
        elif i in (32, 34, 35, 36):
            a = [(0, p, 1.38, 0.68), (1.76, p, 0.37, 0.58), (2.48, p, 0.91, 0.62)]
        else:
            a = [(0, p, 1.43, 0.75), (1.74, p, 0.45, 0.59), (2.51, p, 0.96, 0.71)]
            if i in (24, 46, 66):
                a = [(0, p, 1.65, 0.72), (1.98, 35, 0.47, 0.61), (2.74, 28, 0.62, 0.72)]
            if i in (25, 47, 67):
                a = [(0, 31, 1.33, 0.75), (1.54, 38, 0.68, 0.64), (2.74, 31, 0.57, 0.68)]
            if i in (26, 48, 68):
                a = [(0, 33, 2.14, 0.72), (2.51, 38, 0.43, 0.63), (3.48, 37, 0.38, 0.64)]
        if i in approach and i not in (49, 69):
            a.append((3.54, approach[i], 0.326, 0.54))
        for u, m, d, v in a:
            t = at(i, u) + r.uniform(0.009, 0.024)
            moves.append((t, m, d * Q, v * r.uniform(0.973, 1.026)))
            if i >= 20 and i not in (54, 55, 56, 57, 58, 59) and not u:
                low.append((t + 0.006, p, min(d + 0.21, 2.06) * Q, 0.62))
    y = keys.play("bass_electric", moves, SECONDS, seed=903)
    y = fx(band(y, 34, 2650), bell(177, -1.67), bell(680, 1.1), shelf(930, -4.81), comp(-21, 3, 19, 135))
    match(y, 20, 23, -21.8)
    z = keys.play("sub_synth", low, SECONDS)
    z *= db(-29.4 - 20 * np.log10(z[ix(20) : ix(23)].std()))
    y += z
    ride(
        y,
        [
            (4, -6.4),
            (7, -7.72),
            (12, -7.16),
            (16, -4.31),
            (18, -3.23),
            (19, -5.3),
            (19.64, -24),
            (19.93, 0),
            (23, -0.44),
            (24, 0.4),
            (28, 0.62),
            (29.4, -0.1),
            (30, -2.53),
            (36, -2.15),
            (38, -3.69),
            (40, -4.21),
            (41.49, -21),
            (41.95, 0.31),
            (45, 0),
            (46, 0.52),
            (50, 1.07),
            (53, 0.4),
            (53.75, -13),
            (54, -11.83),
            (55, -10.1),
            (58, -7.35),
            (59.55, -9.81),
            (60, -28),
            (61.85, -3.35),
            (62, -3.35),
            (63, -1.9),
            (64, 0.51),
            (66, 0.93),
            (70, 1.2),
            (71, 0.49),
            (71.75, -3.74),
            (72, -31),
        ],
    )
    for i in range(20, 72):
        if i == 41:
            continue
        for u in beats(i):
            a = ix(i, u) - 360
            t = np.arange(11200) / SR
            y[a : a + len(t)] *= (1 - 0.39 * np.minimum(1, t / 0.008) * np.exp(-t * 14.5))[:, None]
    write(PART, "Bass", y)


if __name__ == "__main__":
    drums()
    bass()
