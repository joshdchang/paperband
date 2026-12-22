"""Right hand strokes are in sixteenths. Capitals here identify a single
measure of motion, never recorded loops. Unstruck strings can ring through."""

import sys

import numpy as np

from soundings import SR
from soundings.dsp import band, db, put, room, trim
from tools.ice.maple import Pluck
from tools.sketch.resonance import render
from tools.tide.model import bell, comp, fx, level, shelf

from .chart import PART, RAW, TUNE, Q, at, blank, frets, grip, read, ride, write

# Notice which eighth the wrist skips. On the arrival the second accent
# comes early, the next downstroke on the backbeat just touches two strings.
PATTERNS = {
    "L": "0:55:6543 1:13:34 2:31:432 3:14:23 4:39:4321 5:16:23 6:45:54321 8:14:54 9:23:234 10:32:432 11:21:12 12:42:4321 14:25:43 15:19:234",
    "M": "0:46:654 2:25:43 3:31:123 5:17:23 6:37:5432 7:18:234 8:27:43 10:36:4321 11:22:23 13:20:234 14:33:432 15:15:23",
    "T": "0:49:65432 2:25:43 3:17:23 4:35:4321 5:16:23 6:27:432 8:32:543 9:16:23 11:33:1234 12:26:432 14:36:4321 15:17:23",
    "V": "0:43:654 2:24:43 3:27:23 4:30:432 6:37:321 7:13:23 9:18:34 10:30:543 12:34:4321 13:13:23 15:23:234",
    "W": "0:44:6543 2:23:32 3:14:23 5:24:123 6:36:432 8:32:543 10:21:43 11:25:123 12:29:4321 14:26:43 15:15:23",
    "P": "0:43:654 2:29:3 3:28:2 5:19:3 6:38:421 8:25:3 10:32:43 12:28:21 13:21:3 15:22:2",
    "R": "0:51:6543 1:10:34 2:33:4321 4:19:43 5:22:234 6:43:54321 7:18:23 9:24:123 10:27:432 12:43:54321 13:15:23 14:28:4321 15:17:23",
    "B": "0:44:654 2:31:43 3:22:23 5:23:123 6:39:54321 8:23:43 9:23:23 10:34:4321 12:22:543 14:39:4321 15:20:234",
    "C": "0:53:65432 2:28:43 3:27:123 4:32:4321 6:44:54321 7:17:23 8:16:43 10:37:4321 11:19:23 12:40:54321 14:30:43 15:21:123",
    "J": "0:52:654 2:29:43 4:43:54321 6:33:4321 7:14:23 8:39:6543 9:18:23 10:36:4321 11:17:23 12:38:54321 14:24:43 15:25:234",
    "Q": "0:46:65432 3:24:123 5:18:23 6:35:4321 8:29:43 10:27:321",
    "I": "0:36:6432 3:27:1 5:19:3 7:21:2 8:32:43 11:24:21 14:18:3",
    "O": "0:36:65432 4:21:1 7:22:3 10:23:21",
    "S": "0:42:654321",
    "D": "0:43:6543 2:19:32 5:23:12 6:39:4321",
    "F": "0:37:6543 3:23:2 6:31:31 8:24:3 10:31:21 13:17:3",
    "H": "0:37:32 2:21:3 3:33:1 6:37:21 9:24:3 10:29:2 12:31:1 14:32:2",
    "A": "0:38:43 2:26:2 3:32:1 5:15:3 6:28:2 8:34:431 11:23:2 12:33:1 14:29:2 15:21:3",
    "K": "0:36:431 3:22:2 5:19:3 6:32:21 10:24:32 12:33:1 14:24:2",
    "Y": "0:32:43 6:26:32 9:21:1 12:25:2",
    "Z": "0:32:32 5:18:1 6:24:2 10:26:3 12:24:2 15:23:1",
    "U": "0:33:43 4:28:2 5:23:3 7:24:2 8:34:1 10:31:2 12:26:3 13:31:2 15:24:1",
    "N": "0:29:432 6:26:1",
    "-": "",
}
# Low drop-D hand, then the answering capo. Accents diverge over cadences.
MOTION = [
    (0, "----", "----"),
    (4, "LMRT", "HAKU"),
    (8, "VWPM VWTQ", "YZYU YKZN"),
    (16, "PVBD", "ZFKN"),
    (20, "RCMB LRTQ", "KAFU KHAT"),
    (28, "LM", "HA"),
    (30, "PWVV MWBQ", "ZYKU YKZN"),
    (38, "IIFD", "YNN-"),
    (42, "CLRB MJTQ", "RMAU TKAQ"),
    (50, "LRJD", "HAKH"),
    (54, "IPFO ONS-", "ZYKN N---"),
    (62, "SFCB JRLQ", "-NMB RKTD"),
    (70, "TQ", "HK"),
    (72, "IFIO", "NNY-"),
]


def pattern(i, h):
    k, *hands = next(row for row in reversed(MOTION) if row[0] <= i)
    return hands[h].replace(" ", "")[i - k]


def changes(i, h):
    if h == 0:
        return grip(i)
    # The answering hand decorates the top two strings.
    decorations = {
        4: "0x32030 3x32013 6x32010 10x32030 12x32013 14x32010",
        5: "0x32000 3x32003 6x32000 8x32200 12x32203 14x32200",
        6: "0x02010 6x02013 10x02010 12x02030 14x02010",
        7: "0x33210 7x33213 10x33210 13x33230 15x33210",
        11: "0x33210 7x33213 10x33210 13x33230 15x33210",
        23: "0x02010 7x02013 10x02010 13x02030 15x02010",
        29: "0x33210 3x33213 6x33210 8x33213 12x33210 14x33230",
        33: "0x33210 7x33213 10x33210 13x33230 15x33210",
        45: "0020000 7020003 10020000 13020030 15020000",
        51: "0320000 3320003 6320013 8320003 12320000",
        53: "0x32013 3x32010 6x32011 10x32010 12x32030",
        70: "0x32010 3x32013 6x32010 10x32030 12x32013 14x32010",
    }
    if i in (28, 50, 70):
        if i == 28:
            return changes(4, h)
        if i == 50 or i == 70:
            return [
                (0, "x33210"),
                (3, "x33213"),
                (6, "x33210"),
                (10, "x33230"),
                (12, "x33213"),
                (14, "x33210"),
            ]
    if i in decorations:
        return [(int(tok[:-6]), tok[-6:]) for tok in decorations[i].split()]
    return grip(i, h)


def play(a, b, h, seed, part=None, palm=False):
    rng = np.random.default_rng(seed)
    start = at(a) - 0.29
    end = at(b) - start + (2.95 if b < 76 else 4.75)
    n = round(end * SR)
    holds = []
    strokes = []
    for i in range(a, b):
        ts = at(i) - start
        wind = rng.normal(0, 0.0027)
        moves, right = part(i, h) if part else (changes(i, h), PATTERNS[pattern(i, h)])
        holds.extend((ts + u * Q / 4, frets(s, h)) for u, s in moves)
        for tok in right.split():
            u, v, path = tok.split(":")
            u = int(u)
            v = int(v)
            t = ts + u * Q / 4
            shape = next(f for z, f in reversed(holds) if z < t + 0.00001)
            strings = [6 - int(k) for k in path if shape[6 - int(k)] is not None]
            assert strings, (i, u, path)
            down = strings[0] < strings[-1] if len(strings) > 1 else u % 2 == 0
            delay = [
                -0.003,
                0.009,
                0.006,
                0.013,
                0.014,
                0.003,
                -0.006,
                0.008,
                0.002,
                0.007,
                0.004,
                0.009,
                0.012,
                0.006,
                -0.003,
                0.002,
            ][u]
            rt = t + delay + rng.normal(0, 0.0027) + wind + (0.013 if h else 0)
            dt = (0.0055 if down else 0.0041) * rng.uniform(0.81, 1.27)
            for j, s in enumerate(strings):
                force = (
                    v
                    * 0.01
                    * (0.83 if j else 1)
                    * (0.83 if s in (3, 4) else 1.39 if s == 5 else 1)
                    * min(1, (v / 30) ** 0.68)
                )
                strokes.append((rt, s, shape[s], down, force * rng.uniform(0.91, 1.11), t))
                rt += dt * rng.uniform(0.61, 1.32)
    score = []
    for j, (t, s, m, d, v, z) in enumerate(strokes):
        lift = next((a - 0.02 for a, f in holds if a > z + 0.01 and f[s] != m), end)
        hit = next(
            (r + 0.009 + 0.255 * max(0, 1 - w / v) ** 1.5 for r, k, _, _, w, _ in strokes[j + 1 :] if k == s),
            end,
        )
        off = min(lift, hit, end, t + (3.8 if m == TUNE[h][s] else 2.65))
        if palm:
            off = min(off, t + (0.188 if s < 3 else 0.127) + rng.uniform(-0.012, 0.025))
        score.append(
            Pluck(s, m, d, v, t, off, 0.055 if palm else 0.076 if off == hit else 0.085, 0.73 if palm else 0)
        )
    print(a, b, h, len(score), flush=True)
    y = render(score, holds, [], TUNE[h], n, seed, round_pick=True)
    y = fx(
        band(y, 68 if not h else 116, 14500),
        bell(118, -1.9),
        bell(245, 1.2),
        bell(520, 1.17),
        bell(948, -5.4, 1.5),
        bell(1700, 1.45, 1.6),
        shelf(3450, 1.44),
    )
    y *= db(-17 - level(y))
    return fx(y, comp(-18, 2, 18, 108), bell(865, -2, 1.23), bell(206, 0.9))


TAKES = [(4, 20), (20, 30), (30, 42), (42, 54), (54, 62), (62, 76)]


def raw():
    for a, b in TAKES:
        for h in (0, 1):
            name = f"hand-{a}-{h}"
            if not (RAW / (name + ".wav")).exists():
                write(RAW, name, play(a, b, h, 590 + a * 31 + h * 103))


def mix(stop=76):
    for h, name in enumerate(("Strum", "Capo")):
        y = blank()
        for a, b in TAKES:
            if a >= stop:
                break
            part = read(RAW, f"hand-{a}-{h}")
            if b < 76:
                part = trim(part[: round((at(b) - at(a) + 0.52) * SR)], 0.014, 0.23)
            put(y, part, at(a) - 0.29, 0, 0.66 if h else -0.39)
        if h == 0:
            ride(
                y,
                [
                    (4, -6.35),
                    (7, -7.15),
                    (8, -8.9),
                    (12, -8.4),
                    (15, -8.7),
                    (16, -8.35),
                    (18, -7.5),
                    (19, -8.9),
                    (20, -7.3),
                    (25, -6.91),
                    (27, -7.6),
                    (28, -6.52),
                    (29.9, -8.3),
                    (30, -9.17),
                    (34, -8.5),
                    (37, -8.41),
                    (38, -10.53),
                    (40, -9.21),
                    (41, -10.7),
                    (42, -6.73),
                    (48, -7.03),
                    (50, -6.2),
                    (53, -7.1),
                    (54, -8.9),
                    (57, -9.71),
                    (60, -12.05),
                    (62, -13.5),
                    (63, -10.4),
                    (64, -6.3),
                    (68, -6.09),
                    (70, -7.01),
                    (71, -8.41),
                    (72, -10.4),
                    (74, -9.6),
                    (75, -10.44),
                ],
            )
        else:
            ride(
                y,
                [
                    (4, -11.55),
                    (7, -12),
                    (8, -16.3),
                    (10.82, -16.3),
                    (11, -13.22),
                    (11.83, -15.2),
                    (13, -16.3),
                    (15, -15.1),
                    (16, -15.1),
                    (18, -13.4),
                    (19, -15.1),
                    (20, -13.23),
                    (23, -13.31),
                    (25, -13.4),
                    (27, -13.95),
                    (28, -11.72),
                    (30, -16.75),
                    (33, -13.8),
                    (34, -15.5),
                    (37, -15.1),
                    (38, -17.4),
                    (40, -17.63),
                    (42, -12.81),
                    (45, -13.23),
                    (48, -13.16),
                    (50, -11.94),
                    (53, -12.7),
                    (54, -16.36),
                    (57, -16.17),
                    (59, -18.23),
                    (63, -17.1),
                    (64, -12.81),
                    (67, -12.36),
                    (70, -11.8),
                    (72, -15.83),
                    (75, -18),
                ],
            )
        y += 0.63 * room(band(y, 170, 7100), 1.46, 0.85, 5900)
        write(PART, name, y)


if __name__ == "__main__":
    if "play" in sys.argv:
        raw()
    mix()
