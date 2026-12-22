"""Try different spoken rhythms against the same right hand."""

from soundings.dsp import band, room
from tools.sketch.afterglow import close_lead, performance
from tools.tide.model import bell, comp, fx, shelf

from .daylight import s
from .desk import note

LOOSE = [
    ("All af- ter- noon,", [(31.52, 59, 77), (32.06, 61, 87), (32.71, 59, 52), (33.55, 64, 105), (35.47,)]),
    ("the moon’s been out.", [(35.68, 61, 41), (36.02, 59, 89), (37.03, 56, 53), (37.6, 59, 95), (39.52,)]),
    ("White as a pill", [(41.49, 64, 102), (42.52, 61, 57), (42.95, 59, 38), (43.52, 64, 96), (44.73,)]),
    (
        "in the back of your mouth.",
        [
            (44.9, 61, 44),
            (45.29, 59, 38),
            (45.91, 59, 83),
            (46.51, 56, 46),
            (46.91, 56, 51),
            (47.62, 61, 108),
            (50.47,),
        ],
    ),
    ("Let it dis- solve.", [(51.44, 64, 89), (52.02, 61, 51), (52.49, 59, 57), (53.06, 61, 98), (55.72,)]),
    ("Let it dis- solve.", [(57.51, 64, 95), (58.23, 61, 57), (58.94, 59, 55), (59.53, 59, 89), (62.56,)]),
]

HIGH = [
    (
        "All af- ter- noon,",
        [(31.03, 59, 78), (32.03, 64, 91), (32.72, 64, 48), (33.51, 68, 108), (35.12, 66, 68), (35.77,)],
    ),
    ("the moon’s been out.", [(35.97, 64, 42), (36.54, 61, 95), (37.53, 59, 55), (38.02, 59, 99), (40.32,)]),
    ("White as a pill", [(41.04, 59, 91), (41.79, 59, 51), (42.16, 61, 38), (42.61, 64, 106), (44.85,)]),
    (
        "in the back of your mouth.",
        [
            (45.06, 61, 43),
            (45.49, 59, 42),
            (46.06, 64, 92),
            (47.04, 61, 52),
            (47.51, 59, 48),
            (48.02, 61, 101),
            (50.81,),
        ],
    ),
    (
        "Let it dis- solve.",
        [(51.55, 64, 91), (52.05, 64, 45), (52.57, 66, 69), (53.14, 68, 109), (54.61, 66, 67), (55.23,)],
    ),
    ("Let it dis- solve.", [(55.52, 64, 82), (56.16, 61, 46), (56.53, 59, 59), (57.55, 59, 99), (60.59,)]),
]

SPEAK = [
    ("All af- ter- noon,", [(31.53, 56, 78), (32.08, 59, 86), (32.61, 56, 53), (33.56, 61, 104), (36.11,)]),
    ("the moon’s been out.", [(37.23, 56, 38), (37.62, 59, 86), (38.51, 56, 48), (39.56, 64, 107), (42.33,)]),
    ("White as a pill", [(43.52, 64, 91), (44.67, 61, 46), (45.03, 59, 38), (45.56, 64, 99), (47,)]),
    (
        "in the back of your mouth.",
        [
            (47.17, 61, 41),
            (47.58, 59, 43),
            (48.04, 61, 92),
            (49.01, 59, 49),
            (49.54, 56, 60),
            (50.09, 56, 95),
            (52.74,),
        ],
    ),
    (
        "Let it dis- solve.",
        [
            (55.55, 59, 93),
            (56.24, 56, 56),
            (57.05, 59, 63),
            (57.58, 66, 109),
            (59.57, 64, 78),
            (60.51, 59, 58),
            (62.28,),
        ],
    ),
]


def phrase(words, seq):
    txt = words.split()
    while len(txt) < len(seq) - 1:
        txt.append("")
    return [(s.at(u), p, s.span(u, v[0] - u), k) for (u, p, w), v, k in zip(seq, seq[1:], txt)]


def play(rows, k):
    lead = s.empty()
    for i, (words, seq) in enumerate(rows):
        pts = phrase(words, seq)
        begin = pts[0][0] - 0.16
        d = s.at(seq[-1][0]) - begin + 0.95
        path = performance(
            [pts],
            [[w for _, _, w in seq[:-1]]],
            [[0.52, 0.48, 0.53, 0.52, 0.57, 0.49][i]],
            begin,
            d,
            1472 + i,
        )
        dry = close_lead(path, low=0.244, opening=0.88, edge=0.12)
        note(lead, dry, begin, [-17.33, -17.8, -16.91, -16.68, -16.08, -17.37][i])
    x = fx(band(lead, 106, 6290), bell(385, -0.76), shelf(2034, 0.62), comp(-19, 2.24, 17, 133))
    return x + 0.45 * room(band(x, 224, 4530), 1.94, 1.12, 5100)


def backing():
    p = s.part("Line")
    for b in [0, 8, 16, 24]:
        s.ride(p, [(b, 0), (b + 1.34, 0), (b + 1.51, -2.61), (b + 1.98, -1.14), (b + 2.49, 0)])
    s.ride(
        p,
        [
            (0, -1.46),
            (5, -1.98),
            (8, -1.78),
            (13, -1.78),
            (16, -1.2),
            (20, -0.47),
            (25, -0.8),
            (27, -1.1),
            (29, -1.6),
            (32, -2.72),
            (47, -2.7),
            (54, -4.13),
            (59, -3.17),
            (63, -1.06),
        ],
    )
    p = fx(p, bell(1199, -1.78), shelf(2970, -1.57))
    return p + s.mix(
        {
            "Pulse": [
                (0, -0.24),
                (31, -0.24),
                (32, -1.81),
                (45, -1.19),
                (51, -1.11),
                (62, -1.77),
                (64, -0.44),
            ],
            "Slow": 3.94,
            "Foot": [(0, -0.84), (27, -0.84), (31, -1.42), (53, -1.68), (61, -1.47)],
        }
    )


if __name__ == "__main__":
    bandpass = backing()
    for i, rows in enumerate([LOOSE, HIGH, SPEAK]):
        voice = play(rows, i)
        s.write(f"Draft{i}", voice)
        s.demo("Sing" + str(i), bandpass + voice, -15.88)
