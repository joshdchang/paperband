"""The lyric is the score. A space-delimited token is one sung attack."""

from .model import at

# The figure heard through the window is also the last run of the bridge.
FIGURE = [(0, 53), (0.33, 55), (0.68, 57), (1.49, 55), (1.98, 53)]


def vocals():
    sections = []

    def label(name, start):
        nonlocal beat
        sections.append(dict(label=name, lines=[]))
        beat = start

    def phrase(text, offsets, pitches, stop):
        parts = text.split()
        assert len(parts) == len(pitches) == len(offsets), text
        assert all(a < b for a, b in zip(offsets, offsets[1:] + [stop])), text
        notes = []
        for u, e, p, w in zip(
            offsets, offsets[1:] + [stop], pitches, parts, strict=True
        ):
            length = max(0.086, e - u - min(0.056, (e - u) * 0.099))
            notes.append([round(beat + u, 4), p, round(length, 4), w])
        sections[-1]["lines"].append(dict(words=text.replace("- ", ""), notes=notes))

    def figure(q):
        phrase(
            "by the inch and a half",
            [q + t for t, p in FIGURE] + [q + 2.32],
            [p for t, p in FIGURE] + [50],
            q + 3.62,
        )

    def chorus(name, start, last=False):
        label(name, start)
        phrase("You move", [-1.44, -1.02], [50, 53], 0.6)
        phrase(
            "and all the birds go white",
            [0.94, 1.26, 1.67, 2.0, 3.02, 3.51],
            [48, 53, 55, 57, 55, 52],
            5.16,
        )
        phrase("all at once.", [5.46, 5.93, 6.37], [52, 49, 50], 7.73)
        phrase(
            "I nev- er see the first one turn.",
            [8.45, 8.93, 9.22, 9.55, 10.18, 10.53, 11.46, 12.0],
            [53, 53, 52, 50, 52, 53, 55, 53 if last else 50],
            14.01,
        )
        phrase("You move", [14.55, 15.01], [50, 53], 16.5)
        phrase(
            "and the room goes on",
            [16.89, 17.16, 17.52, 18.98, 19.53],
            [53, 55, 57, 55, 52],
            21.04,
        )
        phrase("for a lit- tle,", [21.39, 21.67, 22.02, 22.53], [52, 53, 55, 52], 23.03)
        phrase(
            "a lit- tle while", [23.48, 23.97, 24.51, 25.04], [50, 53, 50, 55], 26.29
        )
        phrase(
            "af- ter the light goes out.",
            [26.47, 26.89, 27.22, 27.52, 28.46, 29.01],
            [55, 53, 50, 53, 50, 53 if last else 50],
            31.18,
        )

    beat = 0
    label("Verse 1", 16)
    phrase(
        "The kitch- en win- dow sticks.",
        [-0.4, 0.02, 0.49, 1.51, 1.97, 2.55],
        [48, 50, 50, 53, 50, 48],
        3.74,
    )
    phrase(
        "You get your shoul- der un- der it.",
        [5.04, 5.46, 5.8, 6.12, 7.4, 7.93, 8.44, 8.96],
        [48, 50, 52, 53, 52, 50, 48, 50],
        10.19,
    )
    phrase("Down on the flats", [12.0, 13.41, 13.73, 14.09], [53, 52, 50, 53], 15.62)
    phrase(
        "a man is walk- ing his bike",
        [16.49, 16.98, 17.49, 17.97, 18.47, 18.76, 19.28],
        [50, 53, 50, 53, 50, 48, 52],
        20.87,
    )
    phrase(
        "a quar- ter mile out to sea.",
        [21.53, 22, 22.44, 22.92, 24.0, 24.52, 24.98],
        [52, 55, 52, 50, 55, 53, 50],
        28.4,
    )
    label("Lift", 48)
    phrase(
        "I lose him when you breathe",
        [-0.49, 0.0, 1.45, 2.28, 2.67, 3.48],
        [50, 53, 50, 50, 53, 55],
        6.61,
    )
    phrase("on the glass.", [10.33, 10.76, 11.55], [53, 50, 49], 13.53)
    chorus("Chorus", 64)
    label("Verse 2", 112)
    phrase(
        "Some- bod- y down- stairs",
        [0, 0.47, 0.8, 1.06, 2.01],
        [50, 50, 50, 53, 48],
        3.57,
    )
    phrase(
        "is learn- ing to play.",
        [4.48, 4.97, 5.47, 5.86, 6.48],
        [50, 53, 52, 50, 52],
        8.58,
    )
    phrase(
        "They get as far as…", [9.56, 10, 10.5, 11, 11.88], [48, 50, 50, 53, 50], 12.45
    )
    phrase(
        "They get as far as that.",
        [18.96, 19.44, 19.76, 20.08, 21.43, 21.98],
        [48, 50, 50, 53, 50, 52],
        23.46,
    )
    phrase("You take a breath", [26.49, 27.01, 27.47, 28.0], [50, 55, 53, 50], 30.36)
    label("Lift 2", 144)
    phrase("like it’s your turn.", [0.53, 1.48, 2.01, 3.91], [53, 55, 50, 49], 5.77)
    chorus("Chorus 2", 152)
    sections[-1]["lines"][-1]["notes"][-1][1] = 49
    sections[-1]["lines"][-1]["notes"][-1][2] = 1.5
    label("Bridge", 184)
    phrase(
        "From the fer- ry I can see",
        [-0.67, -0.34, 0, 0.51, 1.0, 1.34, 1.68],
        [48, 51, 53, 51, 48, 51, 53],
        2.65,
    )
    phrase("the school, the pool,", [2.7, 3.02, 3.68, 4.04], [51, 56, 53, 55], 4.79)
    phrase(
        "the backs of all the hous- es.",
        [4.9, 5.22, 5.63, 5.98, 6.41, 6.79, 7.71],
        [51, 55, 53, 55, 53, 55, 53],
        8.22,
    )
    phrase(
        "I can pick ours out",
        [8.56, 8.92, 9.26, 9.99, 10.68],
        [48, 50, 53, 55, 53],
        11.76,
    )
    figure(12.04)
    figure(16.04)
    phrase(
        "the win- dow o- pens.",
        [19.79, 20.06, 20.57, 20.91, 21.78],
        [50, 53, 55, 57, 55],
        22.33,
    )
    chorus("Last chorus", 208, True)
    label("End", 240)
    phrase("All at once.", [6.07, 6.53, 7.02], [52, 49, 53], 10.83)
    return sections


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
