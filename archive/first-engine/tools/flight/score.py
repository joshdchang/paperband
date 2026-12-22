"""Replacement pitches, rests, stresses and phrasing. The lyric and chord clock survive."""

from tools.tide.lines import vocals as lyric
from tools.tide.model import at


def vocals():
    verses = lyric()

    def setline(s, i, beat, onsets, pitch, end, gate=None):
        line = verses[s]["lines"][i]
        assert len(line["notes"]) == len(pitch) == len(onsets)
        for j, (a, b, p, n) in enumerate(
            zip(onsets, onsets[1:] + [end], pitch, line["notes"])
        ):
            n[0] = round(a + beat, 4)
            n[1] = p
            n[2] = round(
                (b - a) * (gate or {}).get(j, 0.958 if b - a > 0.63 else 0.905), 4
            )

    # Start as if in conversation, then foreshadow the refrain at 'flats'.
    setline(
        0,
        0,
        16,
        [-0.43, 0.02, 0.54, 1.44, 1.91, 2.48],
        [48, 50, 50, 57, 53, 50],
        3.87,
        {1: 0.75},
    )
    setline(
        0,
        1,
        16,
        [4.93, 5.38, 5.69, 6.04, 7.19, 7.61, 8.02, 8.49],
        [48, 53, 52, 57, 53, 52, 50, 53],
        9.54,
    )
    setline(0, 2, 16, [11.49, 13.0, 13.26, 13.64], [60, 57, 55, 53], 15.49)
    setline(
        0,
        3,
        16,
        [16.52, 16.95, 17.57, 17.89, 18.52, 18.8, 19.53],
        [50, 57, 53, 57, 55, 53, 55],
        20.96,
    )
    setline(
        0,
        4,
        16,
        [21.35, 21.67, 22.04, 22.56, 23.94, 24.46, 25.01],
        [52, 55, 57, 60, 59, 55, 62],
        28.62,
    )
    setline(
        1, 0, 48, [-0.65, -0.16, 1.42, 2.2, 2.66, 3.55], [50, 58, 55, 53, 55, 57], 7.62
    )
    setline(1, 1, 48, [9.99, 10.48, 11.61], [53, 50, 49], 13.47)

    def chorus(s, q, last):
        def h(i, onsets, pitches, end, g=None):
            setline(s, i, q, onsets, pitches, end, g)

        h(0, [-1.47, -1.04], [53, 60], 0.54)
        h(
            1,
            [0.94, 1.27, 1.60, 2.0, 3.08, 3.59]
            if not last
            else [0.94, 1.27, 1.60, 2.0, 3.48, 4.04],
            [57, 55, 53, 62, 60, 64] if not last else [57, 55, 53, 65, 64, 61],
            5.94 if not last else 6.02,
        )
        h(2, [6.21, 6.56, 7.01], [61, 57, 62 if s != 2 else 53], 8.18)
        h(
            3,
            [8.61, 8.98, 9.25, 9.64, 10.25, 10.62, 11.51, 11.98],
            [53, 57, 57, 57, 55, 60, 57, 58]
            if not last
            else [62, 60, 57, 60, 57, 65, 62, 58],
            13.95,
            {2: 0.61},
        )
        h(4, [14.49, 14.98], [53, 60], 16.19)
        h(
            5,
            [16.69, 17.04, 17.42, 18.99, 19.53],
            [57, 53, 62, 60, 55] if not last else [57, 53, 65, 64, 60],
            21.22,
        )
        h(6, [21.44, 21.75, 22.03, 22.47], [55, 57, 60, 57], 22.94)
        h(7, [23.01, 23.39, 23.92, 24.43], [57, 60, 58, 62], 26.07)
        h(
            8,
            [26.19, 26.66, 27.01, 27.43, 28.51, 29.01],
            [
                62,
                60,
                58,
                65 if last else 62,
                60,
                61 if s == 5 else 58 if not last else 53,
            ],
            31.22 if s != 5 else 30.67,
        )

    chorus(2, 64, False)
    setline(3, 0, 112, [-0.38, 0.01, 0.3, 0.64, 1.59], [57, 57, 53, 50, 53], 3.66)
    setline(3, 1, 112, [4.48, 4.94, 5.31, 5.66, 6.17], [53, 57, 55, 53, 60], 8.4)
    setline(3, 2, 112, [9.38, 9.74, 10.13, 10.55, 11.58], [53, 55, 57, 60, 57], 12.12)
    setline(
        3,
        3,
        112,
        [18.78, 19.09, 19.51, 19.91, 21.0, 21.56],
        [53, 55, 57, 60, 57, 55],
        23.1,
    )
    setline(3, 4, 112, [26.46, 26.91, 27.45, 27.98], [50, 59, 55, 58], 30.54)
    setline(4, 0, 144, [0.48, 1.44, 2.06, 3.85], [58, 55, 53, 49], 5.48)
    chorus(5, 152, False)
    # The ferry sequence sweeps upwards in two waves. The first occurrence
    # of the borrowed piano figure still supplies the missing D.
    setline(
        6,
        0,
        184,
        [-0.7, -0.36, 0, 0.57, 0.96, 1.26, 1.58],
        [48, 51, 56, 53, 51, 53, 56],
        2.62,
    )
    setline(6, 1, 184, [2.65, 3.01, 3.7, 4.04], [56, 60, 56, 62], 4.84)
    setline(
        6,
        2,
        184,
        [4.88, 5.19, 5.62, 5.93, 6.41, 6.85, 7.46],
        [58, 62, 60, 58, 55, 58, 55],
        8.07,
    )
    setline(6, 3, 184, [8.49, 8.83, 9.23, 9.87, 10.55], [53, 57, 60, 57, 53], 11.74)
    setline(
        6,
        5,
        184,
        [16.0, 16.33, 16.68, 17.49, 17.98, 18.32],
        [58, 60, 62, 60, 58, 62],
        19.52,
    )
    setline(6, 6, 184, [19.79, 20.02, 20.45, 20.81, 21.74], [62, 65, 62, 67, 60], 22.19)
    chorus(7, 208, True)
    setline(8, 0, 240, [5.93, 6.43, 6.97], [60, 58, 57], 10.81)
    return verses


def notes():
    return [n for s in vocals() for line in s["lines"] for n in line["notes"]]


def cues():
    return [
        dict(
            section=s["label"],
            words=line["words"],
            notes=[[at(q), at(q + d), w, p] for q, p, d, w in line["notes"]],
        )
        for s in vocals()
        for line in s["lines"]
    ]
