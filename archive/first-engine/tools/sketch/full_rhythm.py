"""A walking electric bass and the two sizes of the original drum room."""

import numpy as np

from soundings import SR
from soundings.dsp import auto, band, db, put, room, trim
from tools.band import kit
from tools.tide.model import bell, comp, fx, level, shelf

from .arrange import Band, print_bus
from .full_song import DURATION, REC, empty, sec
from .static import SONG


class Players(Band):
    def __init__(self):
        super().__init__(SONG, SR * DURATION, 1748)
        self.drift = self.rng.normal(0, 0.003, 80)

    def at(self, bar, beat=0):
        return sec(bar, beat) + self.drift[bar]


KICKS = {
    22: (0.67, 0, 4.5),
    23: (0.59, 0),
    24: (0.63, 0, 4.5),
    25: (0.6, 0, 2.5),
    26: (0.64, 0, 4.5),
    27: (0.53, 0),
    28: (0.68, 0, 2.5, 4.5),
    29: (0.66, 0, 4),
    30: (0.72, 0, 2.5, 4.5),
    31: (0.58, 0),
    32: (0.48, 0),
    34: (0.67, 0, 3),
    35: (0.76, 0, 2, 3),
    36: (0.89, 0, 2.5, 4.5),
    37: (0.84, 0, 4, 5.5),
    38: (0.91, 0, 2.5, 4.5),
    39: (0.87, 0, 2),
    40: (0.92, 0, 2.5, 4.5),
    41: (0.94, 0, 1.5, 2.5, 4.5),
    42: (0.88, 0, 3),
    43: (0.85, 0, 4, 5),
    44: (0.96, 0, 2.5, 4.5),
    45: (0.91, 0, 2, 4.5, 5.5),
    46: (0.94, 0, 2.5, 4.5),
    47: (0.9, 0, 1.5, 3, 5),
    48: (0.96, 0, 2.5, 4.5),
    49: (0.91, 0, 2, 4.5),
    50: (0.93, 0, 2, 4),
    51: (0.9, 0, 3),
    52: (0.53, 0),
    54: (0.44, 0),
}


def section(y, i, j):
    return y[round(sec(i) * SR) : round(sec(j) * SR)]


def match(y, i, j, wanted):
    y *= db(wanted - level(section(y, i, j)))
    return y


def ride(y, pts):
    return auto(y, [(sec(i), v) for i, v in pts])


def score(b):
    for i, (v, *beats) in KICKS.items():
        for u in beats:
            vel = v * (1 if u == 0 else 0.91 if u == 3 else 0.63 if u > 5 else 0.8)
            b.strike(i, u, "kick", vel)
            if u == 0 and (i in (22, 32, 34, 52) or 36 <= i <= 51 and i != 37):
                b.strike(i, 0, "kick_soft", 0.67 * vel, 0.012)
        if i in (22, 25, 27, 29, 34, 35, 36, 37, 38, 39, 40, 41, 44, 45, 46, 47, 48, 49, 50):
            b.strike(i, 3, "rim", 0.41 if i < 34 else 0.69, 0.018)
            if i >= 35 and i != 39:
                b.strike(i, 3, "snare", 0.5 if i < 36 else 0.59 if i < 40 else 0.74, 0.025)
        if i in (36, 40, 44, 48):
            b.strike(i, 0, "mallet", 0.49)
    for i, u, v in [
        (23, 4.5, 0.31),
        (27, 5, 0.28),
        (30, 5, 0.35),
        (31, 0, 0.38),
        (34, 4.5, 0.36),
        (35, 3, 0.49),
        (35, 4.5, 0.45),
        (35, 5, 0.55),
        (39, 4.5, 0.53),
        (39, 5, 0.41),
        (41, 5, 0.54),
        (42, 3, 0.47),
        (43, 3, 0.38),
        (43, 4, 0.51),
        (43, 4.5, 0.39),
        (43, 5, 0.61),
        (45, 5.5, 0.46),
        (47, 3, 0.54),
        (47, 4, 0.43),
        (47, 5, 0.58),
        (49, 5.5, 0.42),
        (50, 2, 0.54),
        (50, 4, 0.66),
        (51, 0, 0.48),
        (51, 3, 0.56),
    ]:
        b.strike(i, u, "tom", v, 0.008)
    for i in [37, 40, 45, 48]:
        b.strike(i, 5.41, "snare", 0.34, 0.024)


def drums(b):
    k, s, m = b.drums()
    assert not np.any(m)
    s = fx(s, shelf(3900, -4.7), comp(-20, 2.5, 4, 95))
    ride(
        s,
        [(22, -7), (30, -6.5), (34, -6), (36, -3.5), (40, -3), (43, -3.3), (44, -2.9), (51, -2.8), (52, -8)],
    )
    kitbus = k * db(0.4) + s
    wood = empty()
    clap = empty()
    heart = empty()
    r = np.random.default_rng(643)
    for i in range(22, 57):
        if i in KICKS or i in (53, 55):
            for u, v in [(0, 0), (1, -8.4)]:
                t = np.arange(round(0.51 * SR)) / SR
                phase = 2 * np.pi * (52.2 * t + 1.4 * (1 - np.exp(-t * 27)))
                body = np.tanh(1.32 * np.sin(phase) + 0.21 * np.sin(2 * phase)) * np.exp(-10.4 * t)
                amp = -17.8 if 36 <= i <= 51 else -24.5 if i < 32 else -26 if i < 36 else -32
                put(heart, trim(body, 0.004, 0.14), b.at(i, u) + 0.006 + r.normal(0, 0.0015), amp + v)
        if i not in (31, 32, 33, 42, 51, 52, 53, 54, 55, 56):
            for u in [3, 4.5] if i in (22, 25, 29, 34, 38, 44, 49) else [3]:
                t = np.arange(round(0.19 * SR)) / SR
                rate = r.uniform(0.978, 1.024) * (1.2 if u > 3 else 1)
                wave = sum(
                    amp * np.sin(2 * np.pi * f * t * rate) * np.exp(-d * t)
                    for f, amp, d in [
                        (176, 0.84, 29),
                        (323, 0.56, 42),
                        (487, 0.73, 51),
                        (771, 0.4, 64),
                        (1138, 0.35, 83),
                        (1853, 0.22, 122),
                    ]
                )
                v = (-23.7 if i >= 35 else -27.4) - (6.7 if u > 3 else 0)
                put(
                    wood,
                    trim(wave, 0.0015, 0.05),
                    b.at(i, u) + 0.021 + r.normal(0, 0.002),
                    v,
                    0.17 if u == 3 else -0.35,
                )
        if i in (28, 29, 30, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50):
            big = i >= 40 and i != 43
            for key, v, lag, pan in [
                ("snare_low", 0.81 if big else 0.65, 0.027, -0.095),
                ("clap_dry", 0.59 if big else 0.43, 0.013, 0.28),
            ]:
                y = kit.hit(key, v, r)[: round(0.172 * SR)]
                put(
                    clap,
                    trim(y, 0.001, 0.12),
                    b.at(i, 3) + lag,
                    -6.4 if i >= 36 else -9 if i == 35 else -14,
                    pan,
                )
    wood += 0.51 * room(wood, 1.03, 0.83, 4400)
    clap = band(clap, 119, 7100)
    clap += 0.62 * room(band(clap, 485, 5650), 1.61, 1.04, 5400)
    air = room(band(kitbus, 620, 13400) + wood * 0.54, 2.02, 1.03, 6650)
    ride(air, [(22, -6), (30, -5), (35, -2), (36, 0), (41, 0.7), (42, -1), (44, 1.5), (51, 0.6), (52, -6)])
    x = fx(kitbus, bell(126, 1.1), bell(890, -1.5), shelf(6400, 1.1)) + 0.48 * air + 0.91 * heart
    x = fx(x, bell(165, 1.55), bell(1300, 0.74), shelf(6800, -2))
    match(x, 36, 40, -19.6)
    ride(
        x,
        [
            (22, -1.1),
            (24, -1.36),
            (28, -1),
            (30, -0.35),
            (31, -1.9),
            (32, -2.2),
            (34, -1.1),
            (35.9, -0.15),
            (36, 0),
            (40, 0.18),
            (42, -0.42),
            (44, 0.13),
            (48, 0.12),
            (51, -0.52),
            (52, -2.6),
            (54, -5),
        ],
    )
    for key, y in [("Drums", x), ("Body", wood), ("Pulse", clap)]:
        print_bus(REC, key, y)


def bass(b):
    # A single player anticipates the next grip. A much lower double only
    # holds the body of the louder notes, short enough to miss those pickups.
    roots = [
        30,
        29,
        34,
        32,
        30,
        29,
        39,
        34,
        32,
        32,
        30,
        33,
        32,
        32,
        30,
        30,
        29,
        37,
        39,
        30,
        29,
        34,
        30,
        32,
        34,
        32,
        30,
        29,
        39,
        32,
        34,
        32,
        30,
        29,
    ]
    lengths = [
        3.7,
        3,
        3.6,
        2.5,
        4,
        3.5,
        2.9,
        3.6,
        4,
        2.5,
        4.6,
        4.8,
        2.8,
        2.7,
        4.2,
        3.87,
        4.3,
        3.6,
        4.28,
        3.7,
        2.74,
        3.7,
        4.15,
        3.87,
        4.18,
        2.7,
        4,
        3.74,
        1.76,
        2.7,
        4.5,
        4.4,
        4.6,
        3.66,
    ]
    for i, (p, d) in enumerate(zip(roots, lengths, strict=True), 22):
        v = 0.8 if 36 <= i <= 51 else 0.53 if i < 31 or 34 <= i < 36 else 0.42 if i < 52 else 0.39
        b.add("bass_electric", i, 0, p, d, v, 0.019)
        if 36 <= i <= 51:
            b.add("sub_synth", i, 0, p, d * 0.94, v * 0.82, 0.033)
    for i, line in {
        22: [(4.5, 37, 0.97)],
        23: [(5, 32, 0.75)],
        24: [(4.5, 41, 0.76)],
        25: [(4, 36, 0.6), (5, 32, 0.5)],
        26: [(4.52, 37, 0.96)],
        27: [(4.5, 41, 0.66)],
        28: [(3, 46, 0.81), (4.53, 39, 0.67)],
        29: [(4, 41, 0.87)],
        30: [(4.5, 44, 0.74)],
        31: [(3.1, 32, 0.76)],
        34: [(3, 37, 1.52), (5, 36, 0.78)],
        35: [(3, 32, 1.56), (5, 29, 0.62)],
        36: [(4.5, 37, 0.89)],
        37: [(4, 42, 0.8), (5.46, 30, 0.35)],
        38: [(4.5, 36, 1.12)],
        39: [(4, 44, 0.65), (5.41, 41, 0.44)],
        40: [(4.5, 46, 0.85)],
        41: [(4, 37, 0.44), (4.72, 32, 0.4), (5.37, 30, 0.42)],
        42: [(3, 41, 1.64)],
        43: [(4, 41, 0.74), (5, 44, 0.72)],
        44: [(4.5, 37, 0.94)],
        45: [(4.5, 44, 0.63), (5.5, 32, 0.31)],
        46: [(4.5, 41, 0.81)],
        47: [(3, 41, 1.2), (5, 36, 0.77)],
        48: [(4.5, 37, 0.86)],
        49: [(4, 36, 1), (5.45, 37, 0.32)],
        50: [(2, 46, 1.52), (4, 39, 1.65)],
        51: [(3, 32, 2.02)],
        52: [(5, 36, 0.71)],
    }.items():
        for u, p, d in line:
            b.add(
                "bass_electric",
                i,
                u,
                p,
                d,
                (0.69 if 36 <= i <= 51 else 0.47) * (0.84 if d < 0.6 else 1),
                0.014,
            )
    x = fx(b.rhythm(), bell(108, -1.1), bell(660, 1.4), comp(-18, 1.32, 28, 136))
    match(x, 36, 40, -21)
    ride(
        x,
        [
            (22, 1.2),
            (27, 0.75),
            (29, 1.2),
            (30, 1.5),
            (31, 0.55),
            (34, 0.86),
            (35, 1.1),
            (36, 0),
            (41, 0.15),
            (44, 0.53),
            (50, 0.28),
            (51, 0),
            (52, -1),
            (55, -2.5),
        ],
    )
    print_bus(REC, "Bass", x)


if __name__ == "__main__":
    bandleader = Players()
    score(bandleader)
    drums(bandleader)
    bass(bandleader)
