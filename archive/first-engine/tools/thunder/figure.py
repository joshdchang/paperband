"""Melody across open strings, plus the heel of the picking hand on the bridge."""

from soundings import SR
from soundings.dsp import band, put, room, trim
from tools.tide.model import comp, fx, shelf

from .chart import PART, RAW, at, blank, grip, read, ride, write
from .hands import play

# Thumb, B string, then leap to the same F# as the singer on 'thun'.
SPLASH = [
    (
        "000202 5:000232 9:000230 13:000202",
        "0:48:63 2:36:2 4:48:1 5:17:4 7:40:2 8:32:5 9:24:3 10:39:1 12:28:2 14:35:3",
    ),
    (
        "x20202 5:x20232 10:x20230 14:x20202",
        "0:42:53 2:32:2 4:42:1 6:31:4 7:37:2 9:18:3 10:31:1 12:38:2 14:28:3 15:24:2",
    ),
    (
        "5x0202 5:5x0032 8:5x0033 11:5x0032 13:5x0030",
        "0:47:63 2:37:2 4:46:1 6:28:4 7:39:2 9:33:1 11:35:1 13:30:1 14:33:2",
    ),
    ("x02230 5:x02220 10:x02230", "0:46:53 2:34:2 4:39:1 6:30:4 7:34:2 9:26:1 11:29:2 12:31:43"),
]
LILT = "0:39:654 2:27:3 4:37:1 6:23:4 7:32:2 9:20:3 10:33:1 12:31:2 14:25:3"
LIFT = "0:38:654 3:31:2 4:28:3 6:35:1 8:25:4 10:27:3 11:31:1 14:32:2"
PARTS = [
    "0:45:654 2:21:43 3:38:321 6:45:543 8:32:43 10:24:32 11:37:123 14:43:432",
    "0:43:654 2:22:43 3:34:12 6:40:543 9:34:234 10:30:43 12:36:4321 15:23:23",
    "0:44:6543 3:31:1234 5:21:23 6:42:543 8:19:43 10:36:4321 12:33:43 14:36:321",
    "0:46:654 2:26:32 4:35:4321 6:41:543 9:22:23 11:37:1234 14:35:43 15:21:23",
]


def fretting(s):
    first, *rest = s.split()
    return [(0, first)] + [(int(t.split(":")[0]), t.split(":")[1]) for t in rest]


def picked(i, h):
    which = {
        0: 0,
        1: 1,
        2: 2,
        3: 3,
        4: 0,
        6: 1,
        7: 2,
        8: 0,
        10: 1,
        11: 2,
        13: 3,
        16: 2,
        28: 0,
        29: 2,
        30: 0,
        32: 1,
        33: 2,
        38: 2,
        50: 2,
        51: 3,
        52: 1,
        53: 0,
        54: 1,
        55: 3,
        56: 2,
        62: 2,
        70: 2,
        72: 2,
        75: 0,
    }.get(i)
    if which is not None:
        left, right = SPLASH[which]
        if i in (3, 53, 56, 62, 72):
            right = " ".join(right.split()[:6])
        if i == 75:
            right = "0:41:63 2:32:2 4:40:1 7:36:2"
        return fretting(left), right
    return grip(i), (LILT if i % 2 else LIFT) if i not in (
        15,
        18,
        19,
        37,
        57,
        71,
    ) else "0:41:654 2:31:2 4:32:1 7:26:3"


def stopped(i, h):
    pats = PARTS[(i + int(i % 7 == 0)) % 4]
    if i in (23, 26, 35, 43, 46, 65):
        pats = "0:42:6543 3:31:123 6:46:543 10:33:432 11:36:123"
    if i in (27, 37, 41, 49, 69):
        pats = "0:46:654 3:35:123 6:43:543 8:33:432"
    return grip(i), pats


PICKS = [(0, 8), (8, 20), (28, 38), (50, 58), (70, 76)]
PALMS = [(20, 28), (30, 38), (42, 50), (62, 70)]


def record():
    for name, ranges, func, palm in [("Skip", PICKS, picked, False), ("Palm", PALMS, stopped, True)]:
        y = blank()
        for a, b in ranges:
            part = f"{name}-{a}"
            if not (RAW / (part + ".wav")).exists():
                write(RAW, part, play(a, b, 0, 1500 + a, func, palm))
            v = read(RAW, part)
            if b != 76:
                v = trim(v[: round((at(b) - at(a) + 0.52) * SR)], 0.02, 0.247)
            put(y, v, at(a) - 0.29, 0, 0.21 if not palm else -0.23)
        if palm:
            y = fx(band(y, 92, 10700), shelf(4270, -1.6), comp(-21, 1.7, 15, 107))
            ride(
                y,
                [
                    (20, -6.5),
                    (23, -7.6),
                    (24, -8),
                    (27, -9.2),
                    (30, -9.1),
                    (36, -8.9),
                    (38, -10),
                    (42, -7.81),
                    (46, -8.55),
                    (49, -9.2),
                    (62, -7.3),
                    (63.6, -7.45),
                    (64, -11.2),
                    (69, -13),
                ],
            )
        else:
            y = fx(y, shelf(3400, -1.3))
            ride(
                y,
                [
                    (0, -6.45),
                    (2, -6.8),
                    (3.28, -8.3),
                    (4, -11.1),
                    (7.67, -11.5),
                    (8, -8.37),
                    (11, -8.56),
                    (13, -9.94),
                    (16, -11.22),
                    (18, -12.04),
                    (19, -14),
                    (19.24, -18),
                    (19.48, -70),
                    (27, -70),
                    (27.85, -10.3),
                    (29, -10.8),
                    (30, -13.17),
                    (34, -12.04),
                    (37, -12.96),
                    (50, -11.71),
                    (53, -11.13),
                    (54, -13.6),
                    (57, -15.9),
                    (70, -12.61),
                    (72, -13.25),
                    (74.92, -10.5),
                    (75, -9.9),
                ],
            )
        y += (0.32 if palm else 0.67) * room(band(y, 175, 7100), 0.89 if palm else 1.92, 0.91, 5300)
        write(PART, name, y)


if __name__ == "__main__":
    record()
