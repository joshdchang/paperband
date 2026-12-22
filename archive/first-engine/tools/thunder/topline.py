"""Vowels are placed against the backbeat. Every phrase gets a real release.
A hyphen joins syllables. A bar's first quarter is zero. Pitches are concert.
"""

from dataclasses import dataclass

from .chart import Q, at


@dataclass(frozen=True)
class Line:
    bar: int
    words: str
    times: list
    pitch: list
    lean: list
    colour: float

    def group(self):
        words = self.words.split() if self.words else [""] * len(self.pitch)
        assert len(self.lean) == len(words) == len(self.pitch) == len(self.times) - 1, (self.bar, self.words)
        return [
            (at(self.bar, t), p, Q * (u - t), s)
            for t, u, p, s in zip(self.times, self.times[1:], self.pitch, words)
        ]


L = Line

VERSE = [
    L(8, "You clear the pool", [-0.52, 0.06, 1.09, 1.62, 2.65], [57, 62, 61, 57], [40, 84, 38, 89], 0.56),
    L(
        9,
        "with a sin- gle breath.",
        [-0.84, -0.44, 0.09, 0.88, 1.63, 3.08],
        [57, 59, 62, 61, 57],
        [38, 41, 85, 43, 81],
        0.52,
    ),
    L(10, "A beach ball turns", [-0.44, 0.05, 0.87, 1.61, 2.94], [54, 59, 61, 62], [37, 83, 61, 85], 0.57),
    L(
        11,
        "in the shal- low end.",
        [-0.79, -0.38, 0.03, 0.98, 1.74, 2.99],
        [59, 61, 62, 59, 57],
        [37, 43, 88, 56, 67],
        0.45,
    ),
    L(
        12,
        "You leave your whis- tle",
        [-0.59, 0.04, 0.98, 1.51, 2.29, 2.77],
        [57, 62, 61, 64, 62],
        [45, 76, 46, 89, 46],
        0.63,
    ),
    L(
        13,
        "on the win- dow- sill",
        [-0.82, -0.46, 0.09, 0.92, 1.65, 2.93],
        [59, 61, 64, 62, 61],
        [40, 39, 85, 48, 76],
        0.54,
    ),
    L(
        14,
        "and wind the kitch- en ti- mer",
        [-0.47, 0.05, 0.92, 1.44, 2.1, 2.56, 3.24, 3.64],
        [57, 59, 62, 64, 62, 66, 64],
        [36, 81, 37, 76, 39, 95, 48],
        0.69,
    ),
    L(
        15,
        "back to thir- ty a- gain.",
        [-0.07, 0.57, 1.08, 1.87, 2.32, 2.73, 3.48],
        [62, 59, 62, 61, 59, 57],
        [85, 34, 89, 44, 38, 72],
        0.53,
    ),
    L(16, "It takes a storm", [-0.09, 0.46, 1.17, 1.87, 3.93], [59, 62, 64, 66], [46, 81, 38, 99], 0.71),
    L(17, "to get us both", [0.44, 0.99, 1.58, 2.09, 3.24], [62, 64, 62, 57], [36, 73, 39, 87], 0.58),
    L(
        18,
        "on break to- geth- er.",
        [-0.43, 0.07, 1.39, 1.99, 3.18, 4.53],
        [59, 64, 62, 64, 61],
        [42, 96, 43, 93, 58],
        0.75,
    ),
]


def refrain(i, which):
    # The fourth on 'thunder' and the delayed second 'half' come back as
    # the slide. The final pass trades register with the harmony.
    last = which == 3
    high = which > 1
    return [
        L(
            i,
            "Come on, thun- der.",
            [-1.16, -0.61, -0.02, 1.71, 2.48] if last else [-1.03, -0.53, 0.045, 1.53, 2.49],
            [57, 59, 66, 62],
            [66, 52, 107, 58],
            0.83 if not last else 0.61,
        ),
        L(
            i + 1,
            "Roll on through.",
            [-1.05, -0.45, 0.04, 2.53] if not last else [-0.86, -0.38, 0.11, 2.32],
            [59, 62, 64],
            [73, 52, 99],
            0.75 if not last else 0.68,
        ),
        L(
            i + 2,
            "Buy me half an hour,",
            [-1.04, -0.56, 0.02, 0.74, 1.13, 2.24],
            [66, 64, 62, 59, 57],
            [78, 45, 97, 47, 83],
            0.77,
        ),
        L(
            i + 2,
            "half an hour with you.",
            [2.55, 3.23, 3.65, 4.66, 5.16, 6.57] if not high else [2.69, 3.25, 3.68, 4.77, 5.34, 6.61],
            [62, 64, 66, 64, 62] if not last else [66, 67, 69, 66, 62],
            [92, 49, 107, 43, 82],
            0.87,
        ),
        L(
            i + 4,
            "Ev- ery kid in town",
            [-0.99, -0.56, 0.08, 0.96, 1.5, 2.69],
            [59, 62, 64, 62, 67],
            [71, 39, 89, 39, 102],
            0.82,
        ),
        L(
            i + 5,
            "wants the sun to come out.",
            [-0.9, -0.43, 0.045, 0.91, 1.39, 1.95, 2.81],
            [66, 64, 62, 59, 62, 67] if not high else [66, 64, 67, 66, 64, 67],
            [72, 36, 92, 44, 64, 93],
            0.83,
        ),
        L(
            i + 6,
            "Come on, thun- der.",
            [-0.78, -0.37, 0.07, 1.68, 2.5],
            [64, 66, 69, 66],
            [71, 55, 111, 66],
            0.93,
        ),
        L(
            i + 7,
            "Don’t let me down.",
            [-1.12, -0.48, 0.06, 0.64, 2.54 if high else 3.35],
            [64, 62, 59, 61] if not last else [66, 64, 62, 64],
            [82, 73, 43, 91],
            0.7,
        ),
    ]


CHORUS = refrain(20, 1)

MAP = [
    L(
        30,
        "On the back of my time card",
        [-0.89, -0.49, 0.06, 0.82, 1.2, 1.71, 2.49, 3.26],
        [54, 57, 62, 61, 59, 57, 54],
        [44, 37, 89, 39, 46, 83, 64],
        0.54,
    ),
    L(
        31,
        "you draw me a map",
        [-0.36, 0.18, 1.16, 1.57, 2.06, 2.82],
        [57, 62, 61, 59, 57],
        [41, 88, 39, 41, 86],
        0.52,
    ),
    L(
        32,
        "to the school you’re off to",
        [-0.74, -0.35, 0.12, 1.22, 1.87, 2.56, 2.99],
        [57, 59, 62, 61, 59, 57],
        [36, 42, 91, 45, 74, 38],
        0.56,
    ),
    L(33, "in the fall.", [-0.64, -0.27, 0.28, 2.88], [59, 62, 66], [42, 43, 95], 0.6),
    L(34, "You get as far", [-0.48, 0.08, 0.96, 1.6, 2.85], [57, 62, 61, 64], [41, 75, 41, 95], 0.64),
    L(
        35,
        "as the coun- ty line",
        [-0.81, -0.38, 0.11, 1.02, 1.74, 2.89],
        [59, 61, 64, 62, 61],
        [37, 44, 93, 51, 84],
        0.58,
    ),
    L(
        36,
        "when the pen runs off",
        [-0.72, -0.33, 0.08, 0.99, 1.6, 3.08],
        [57, 59, 62, 64, 67],
        [39, 42, 90, 64, 94],
        0.68,
    ),
    L(37, "the edge.", [-0.36, 0.09, 2.54], [64, 62], [45, 89], 0.44),
    L(
        38,
        "So I lay my hand",
        [-0.99, -0.55, 0.13, 0.99, 1.93, 3.94],
        [57, 59, 62, 64, 66],
        [49, 35, 82, 45, 99],
        0.72,
    ),
    L(39, "be- side the card,", [0.54, 1.06, 1.69, 2.1, 3.19], [62, 64, 62, 57], [41, 83, 44, 77], 0.56),
    L(40, "you keep draw- ing.", [-0.41, 0.08, 1.91, 3.29, 4.65], [59, 64, 68, 64], [48, 86, 102, 62], 0.72),
]
SECOND = refrain(42, 2)
TIDE = [
    L(
        50,
        "",
        [-1.01, -0.48, 0.06, 1.69, 2.42, 3.32, 4.16, 6.54],
        [57, 59, 66, 62, 64, 66, 69],
        [58, 61, 98, 77, 62, 71, 101],
        0.78,
    ),
    L(
        52,
        "",
        [-0.91, -0.37, 0.09, 1.53, 2.47, 3.31, 4.04, 5.32, 6.33],
        [66, 69, 71, 69, 66, 64, 62, 57],
        [57, 74, 105, 79, 83, 63, 83, 63],
        0.8,
    ),
]
BRIDGE = [
    L(
        54,
        "A min- ute to go.",
        [-0.49, 0.14, 0.99, 1.42, 2.02, 3.36],
        [54, 59, 57, 54, 57],
        [42, 82, 38, 44, 73],
        0.43,
    ),
    L(55, "The rain lets up.", [-0.34, 0.11, 1.61, 2.16, 3.18], [57, 61, 62, 61], [38, 82, 48, 74], 0.51),
    L(56, "The high dive throws", [-0.39, 0.09, 1.11, 1.92, 3.08], [59, 62, 64, 66], [41, 87, 68, 83], 0.65),
    L(
        57,
        "a shad- ow a- gain.",
        [-0.43, 0.095, 1.14, 1.74, 2.32, 3.41],
        [64, 62, 61, 59, 57],
        [42, 84, 47, 34, 86],
        0.49,
    ),
    L(
        58,
        "You say, “Did you hear that?”",
        [-0.09, 0.43, 1.65, 2.04, 2.54, 3.41, 4.08],
        [57, 59, 62, 64, 67, 64],
        [45, 74, 69, 46, 99, 55],
        0.69,
    ),
    L(59, "I say, “I did.”", [0.63, 1.06, 1.94, 2.48, 3.56], [62, 64, 62, 60], [41, 75, 49, 82], 0.51),
    L(
        60,
        "I did- n’t hear a thing.",
        [-0.035, 0.44, 1.18, 1.94, 3.09, 3.69, 5.97],
        [59, 62, 59, 57, 55, 57],
        [52, 88, 44, 90, 36, 67],
        0.42,
    ),
]
LAST = refrain(62, 3) + [
    L(
        70,
        "Come on, thun- der.",
        [-0.91, -0.38, 0.075, 1.72, 2.48],
        [66, 69, 71, 69],
        [67, 62, 106, 74],
        0.92,
    ),
    L(71, "Roll on through.", [-1.13, -0.49, 0.08, 3.14], [66, 62, 64], [85, 58, 86], 0.72),
]
END = [
    L(72, "I kept that hand", [-0.42, 0.11, 1.08, 1.76, 3.23], [57, 62, 64, 66], [42, 78, 41, 89], 0.53),
    L(
        73,
        "out of the wa- ter",
        [-0.22, 1.02, 1.41, 1.96, 2.97, 3.57],
        [64, 62, 61, 57, 54],
        [81, 37, 39, 86, 48],
        0.41,
    ),
    L(74, "all af- ter- noon.", [0.03, 1.41, 2.29, 3.86, 6.78], [59, 64, 61, 62], [67, 79, 43, 73], 0.39),
]
BOOK = [
    ("Verse 1", VERSE),
    ("Chorus 1", CHORUS),
    ("Verse 2", MAP),
    ("Chorus 2", SECOND),
    ("Bridge", BRIDGE),
    ("Last chorus", LAST),
    ("Coda", END),
]
LYRICS = [r for _, group in BOOK for r in group]


def text(r):
    return r.words.replace("- ", "")


def check():
    prev = 0
    for r in sorted(LYRICS + TIDE, key=lambda s: s.group()[0][0]):
        row = r.group()
        gap = row[0][0] - prev
        assert gap > 0.07, (r.words, gap)
        assert min(d for _, _, d, _ in row) > 0.16
        prev = row[-1][0] + row[-1][2]
        if gap < 0.18:
            print("link", r.words, round(gap, 3))
    print(len(LYRICS), sum(len(r.pitch) for r in LYRICS))


if __name__ == "__main__":
    check()
