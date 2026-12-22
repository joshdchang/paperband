"""Three separate hands for the middle of the full take."""

import sys

import soundfile as sf

from soundings import SR
from soundings.dsp import auto, band, put, room
from tools.tide.model import bell, comp, fx, level

from .arrange import print_bus
from .full_song import BACK, CHART, RAW, REACH, REC, WALK, empty, sec
from .strum import ANSWER, FALL, FIGURE, LAND, LEAN, RELEASE, RISE, TURN, UNDER, take

# Capo six. The little answer up the neck comes back in reverse order.
step = [
    (0, 39, "432", 3),
    (3, 27, "1", 17),
    (5, 20, "23", 10),
    (6, 30, "32", 8),
    (9, 28, "12", 15),
    (10, 20, "3", -2),
]
skip = [(0, 31, "43", 4), (3, 25, "2", 23), (5, 18, "3", 4), (7, 27, "12", 14), (9, 21, "2", 18)]
plume = [
    (0, 38, "32", -7),
    (2, 28, "1", 18),
    (3, 37, "1", 9),
    (5, 24, "2", 3),
    (6, 29, "32", 5),
    (9, 36, "1", 11),
    (10, 27, "1", -3),
]


def bar(p, s, *moves):
    return p, [(0, s), *moves]


TOP = [
    FIGURE[0],
    FIGURE[1],
    bar(skip, "022030"),
    bar(step, "xx0232", (6, "xx0202")),
    bar(skip, "x32030"),
    FIGURE[5],
    bar(skip, "x02010", (7, "x02013")),
    bar(step, "022030"),
    bar(plume, "xx0233", (3, "xx0232"), (9, "xx0230"), (10, "xx0232")),
    bar([(0, 33, "32", 1), (3, 24, "1", 13), (6, 25, "32", 11)], "xx0232"),
    bar([(4, 25, "3", 13), (6, 33, "21", 9), (9, 23, "3", 20)], "x32030"),
    bar(
        [(2, 28, "32", 18), (4, 28, "2", 1), (5, 27, "2", 20), (6, 21, "3", 13), (9, 31, "1", 12)],
        "x31013",
        (5, "x31033"),
    ),
    bar(UNDER, "3x0033"),
    bar(RISE[:5], "xx0233", (6, "xx0232")),
    bar(LAND, "x32010", (8, "x32030")),
    bar(step, "x32030", (3, "x32033"), (6, "x32030")),
    bar(TURN, "x20033"),
    bar(plume, "320033", (2, "320035"), (3, "320033"), (9, "320032"), (10, "320030")),
    bar(UNDER, "x02010"),
    bar(RELEASE, "x32213", (6, "x32013")),
    bar(ANSWER, "x21202"),
    bar(RISE, "022030", (6, "022033")),
    bar(REACH, "x32033"),
    bar(step, "xx0232", (6, "xx0233"), (9, "xx0232")),
    bar(FALL, "022030"),
    bar(FIGURE[1][0], "x24433", (2, "x24432"), (3, "x24432"), (5, "x24432")),
    bar(plume, "x32030", (3, "x32033"), (9, "x32035"), (10, "x32033")),
    bar(FIGURE[1][0], "x20003", (2, "x20002"), (3, "x20000"), (5, "x20030")),
    bar(WALK, "x02010", (6, "x02013")),
    bar(FALL[:5], "xx0233", (6, "xx0232")),
    bar([(0, 30, "43", 7), (6, 23, "2", 16), (9, 21, "3", 21)], "022030"),
    bar([(3, 22, "21", 22), (9, 27, "2", 2)], "xx0030"),
    bar([(0, 28, "32", 10), (5, 21, "2", 4), (9, 25, "1", 8)], "x32030"),
    bar(
        [(0, 29, "32", 15), (6, 19, "1", 8), (8, 23, "1", 13), (9, 24, "1", 24)],
        "x20003",
        (8, "x20002"),
        (9, "x20000"),
    ),
]
# The second close strum sits down at the start of the bridge.
BROAD = [
    bar(p, changes[0][1], *changes[1:])
    for (_, changes), p in zip(
        CHART[14:30],
        [
            RISE,
            BACK,
            WALK,
            ANSWER,
            FALL,
            LAND,
            RELEASE,
            TURN,
            REACH,
            RISE,
            BACK,
            WALK,
            LAND,
            TURN,
            LEAN,
            FALL[:5],
        ],
        strict=True,
    )
]


def play():
    for name, chart, capo, seed in [
        ("hand", CHART, 1, 3811),
        ("high", TOP, 6, 4006),
        ("broad", BROAD, 1, 2124),
    ]:
        f = RAW / (name + ".wav")
        if f.exists():
            continue
        y = take(chart, capo, seed, tail=3.3)
        print_bus(RAW, name, fx(y, bell(865, -2.3, 1.2), bell(111, -1.2), bell(206, 1.3)))


def mix():
    def draw(name, start, pan, points, late=0):
        y = sf.read(RAW / (name + ".wav"), dtype="float32")[0]
        x = empty()
        put(x, y, sec(start) - 0.35 + late, 0, pan)
        auto(x, [(sec(b), v) for b, v in points])
        return x

    lo = draw(
        "hand",
        22,
        -0.44,
        [
            (22, -7.6),
            (23, -8.1),
            (24, -9.0),
            (26, -9.4),
            (28, -8.4),
            (30, -8.3),
            (31.6, -10),
            (32, -7.6),
            (34, -8.3),
            (35.8, -9.55),
            (36, -10.1),
            (39, -10.6),
            (41, -9.9),
            (43.84, -10.3),
            (44, -9.1),
            (49, -9.6),
            (51.8, -9.6),
            (52, -8.8),
            (54, -8.26),
            (56, -9.9),
            (58, -10.6),
            (60, -11.7),
            (61, -12.6),
            (62, -22),
        ],
    )
    lo += draw(
        "broad",
        36,
        0.53,
        [
            (36, -13.1),
            (38, -13.6),
            (40, -13),
            (42, -14),
            (43.9, -13),
            (44, -11.5),
            (49, -12.4),
            (51.7, -13.1),
            (52, -20),
        ],
        0.013,
    )
    hi = draw(
        "high",
        22,
        0.67,
        [
            (22, -12.7),
            (23, -13.1),
            (23.97, -17.1),
            (26, -17),
            (27, -13.1),
            (27.9, -16.2),
            (29, -15.8),
            (30, -14.5),
            (31, -16),
            (32, -17),
            (33, -15.4),
            (34, -15),
            (35, -15.9),
            (36, -14.3),
            (38, -15.6),
            (39, -14.2),
            (40, -15),
            (42, -15.1),
            (43.75, -14.1),
            (44, -12.85),
            (47, -13.4),
            (48, -12.6),
            (50, -14.2),
            (52, -17.4),
            (54, -16.1),
        ],
        0.017,
    )
    hi = fx(hi, comp(-26, 2, 9, 129))
    for name, y in [("Acoustic", lo), ("High", hi)]:
        y += 0.54 * room(band(y, 195, 6900), 1.44, 0.82, 5700)
        print_bus(REC, name, y)
        for i, j in [(22, 24), (24, 32), (32, 36), (36, 44), (44, 52), (52, 56), (56, 62)]:
            print(i, round(level(y[round(sec(i) * SR) : round(sec(j) * SR)]), 1), end=" ")
        print(flush=True)


if __name__ == "__main__":
    if "play" in sys.argv:
        play()
    mix()
