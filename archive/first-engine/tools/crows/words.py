"""One continuous lyric clock. A bar index and a line's stressed syllables
in beats. The trailing number is where the lips close, before the next pickup."""

from dataclasses import dataclass

from .chart import Q, at


@dataclass(frozen=True)
class Phrase:
    bar: int
    words: str
    notes: tuple
    style: str

    def points(self):
        tokens = self.words.split()
        assert len(self.notes) == len(tokens) + 1, (self.bar, self.words, len(self.notes))
        out = []
        for (u, p, w), n, token in zip(self.notes, self.notes[1:], tokens):
            out.append((at(self.bar, u), p, (n[0] - u) * Q, w, token))
        return out

    def display(self):
        return self.words.replace("- ", "").replace(" ~", "")


def row(i, words, seq, stop, kind="close"):
    data = [(float(t), int(p), int(w)) for t, p, w in (n.split("/") for n in seq.split())]
    return Phrase(i, words, tuple(data + [(stop,)]), kind)


V1 = [
    row(4, "Six fif- teen.", "-.23/57/79 .52/57/53 1.04/61/96", 1.99),
    row(
        5,
        "All the crows on the pow- er line",
        "-.96/57/67 -.46/57/38 .02/61/97 .81/59/43 1.22/57/42 1.58/56/84 2.28/54/47 2.8/56/77",
        3.46,
    ),
    row(6, "turn their heads", "-.21/57/78 .52/57/43 1.07/61/93", 2.05),
    row(7, "at the same time.", "-1.18/57/40 -.81/57/44 -.43/56/76 .5/56/96", 1.64, "stop"),
    row(8, "One drops a ring", "-.16/57/86 .57/57/64 1.21/57/36 1.57/61/96", 2.39),
    row(
        9,
        "in the mouth of a park- ing me- ter.",
        "-.87/57/37 -.48/57/37 .02/61/91 .83/59/43 1.18/57/38 1.55/56/89 2.26/54/45 2.66/56/84 3.22/54/47",
        3.65,
    ),
    row(10, "One laughs twice.", ".06/57/81 .83/61/75 1.58/64/94", 2.55),
    row(11, "I know that laugh.", "-.74/61/42 -.33/59/84 .62/56/45 1.18/56/97", 2.38, "stop"),
]
V2 = [
    row(36, "There’s a black sun", "-.97/57/51 -.46/57/39 .06/61/92 .97/64/104", 2.34),
    row(37, "in the syc- a- more.", "-.94/59/42 -.52/57/38 -.01/61/96 .74/59/44 1.2/56/78", 2.23),
    row(38, "I clap once.", "-.45/57/39 .06/61/90 1.07/64/97", 1.78, "stop"),
    row(
        39,
        "Look at it come a- part.",
        "-1.08/61/82 -.63/59/49 -.26/57/37 .15/56/83 .88/57/41 1.37/56/93",
        2.18,
    ),
    row(40, "First it’s a hand,", "-.35/57/69 .31/57/48 .68/57/39 1.14/61/92", 2.04),
    row(
        41,
        "then a horse, then a spi- ral,",
        "-1/57/68 -.47/57/37 .04/61/92 1.07/59/68 1.45/57/42 1.93/56/90 2.67/54/55",
        3.013,
    ),
    row(42, "then it’s the shape", "-.82/57/52 -.35/57/42 .07/59/43 .52/64/103", 1.93),
    row(43, "of your o- pen mouth.", "-1.56/61/41 -1.17/59/48 -.69/61/83 .04/59/46 .58/56/95", 2.04),
]


def climb(b, two=False):
    return [
        row(
            b,
            "I shut my eyes," if not two else "A lit- tle flat,",
            "-.49/59/49 .07/62/88 1.04/59/46 1.55/66/108",
            3.32,
            "light",
        ),
        row(
            b + 1,
            "I count to five." if not two else "a lit- tle late.",
            "-.27/59/43 .21/62/92 1.06/59/48 1.53/64/99",
            3.24,
            "light",
        ),
        row(
            b + 2,
            "The air goes blue" if not two else "The way you say",
            "-.46/57/45 .06/61/89 1.01/57/49 1.53/64/107",
            2.996,
            "light",
        ),
        row(
            b + 3,
            "on the in- side." if not two else "my last name.",
            "-.73/59/41 -.26/57/41 .17/56/97 1.04/59/78" if not two else "-.43/59/51 .25/56/84 1.04/59/91",
            2.08,
            "close",
        ),
        row(
            b + 4,
            "There’s a beak at ev- ery win- dow," if not two else "There’s a hun- dred of you sit- ting,",
            "-1.05/57/57 -.58/57/39 -.03/61/92 .81/59/46 1.24/61/81 1.86/59/49 2.37/62/92 3.12/61/52"
            if not two
            else "-1.05/57/57 -.58/57/39 -.03/61/92 .67/59/46 1.09/61/39 1.63/59/72 2.37/62/92 3.12/61/52",
            3.62,
        ),
        row(
            b + 5,
            "tap- ping on the oth- er side." if not two else "heel to heel a- bove the gate.",
            "-.13/63/88 .53/61/48 1.01/60/69 1.52/57/43 2.03/60/82 2.56/61/47 3.02/63/94",
            3.91,
        ),
        row(
            b + 6,
            "Tap tap, tap tap tap." if not two else "Head cocked, head cocked, wait.",
            ".33/61/83 .89/61/78 1.98/61/88 2.49/61/71 3.04/56/97",
            3.65,
            "stop",
        ),
    ]


def hook(b, n):
    return [
        row(
            b,
            "What did you tell the crows a- bout me?",
            "-1.29/57/76 -.82/57/41 -.47/59/49 .04/61/102 .83/57/44 1.47/64/108 2.84/63/41 3.12/61/91 3.87/56/76",
            5.37,
            "hook",
        ),
        row(
            b + 2,
            "What did you tell the crows?",
            "-1.28/57/73 -.83/57/38 -.49/59/46 .07/61/101 .84/57/43 1.52/64/106"
            if n != 3
            else "-1.28/57/73 -.83/57/38 -.49/59/46 .07/61/101 .84/64/53 1.52/66/108",
            3.94,
            "hook",
        ),
        row(
            b + 4,
            "They got the two lit- tle notes",
            "-1.51/57/39 -1.04/61/83 -.47/59/42 .06/61/98 .83/59/74 1.28/57/36 1.74/61/91",
            2.69,
            "bounce",
        ),
        row(
            b + 5,
            "that you whis- tle through the gap",
            "-1.04/59/41 -.58/57/45 -.12/56/84 .64/56/41 1.06/61/75 1.57/59/43 2.08/56/95",
            2.89,
            "bounce",
        ),
        row(b + 6, "in your teeth", "-.76/56/43 -.41/57/52 .02/61/103", 1.66, "bounce"),
        row(b + 7, "down cold.", "-1.46/61/92 -.45/57/99", 1.48, "stop"),
        row(
            b + 8,
            "I change my hair." if n != 2 else "I change my face.",
            "-.55/59/42 .07/62/94 .94/59/41 1.51/66/108",
            3.02,
            "light",
        ),
        row(
            b + 9,
            "I change my coat." if n != 2 else "I change my clothes.",
            "-.54/59/39 .07/62/93 .94/59/43 1.52/64/103",
            3.08,
            "light",
        ),
        row(b + 10, "I cross the road.", "-.57/57/37 .02/61/89 1.07/57/38 1.56/64/106", 3.17, "light"),
        row(b + 11, "They cross the road.", "-.49/58/60 .06/61/88 1.03/58/46 1.53/61/95", 2.93, "echo"),
        row(
            b + 12,
            "I don’t know what you told them,",
            "-.51/59/52 -.01/62/87 .61/62/91 1.36/59/52 1.74/59/43 2.22/62/91 2.94/61/51",
            3.56,
            "bounce",
        ),
        row(b + 13, "but they know.", "-.05/59/43 .47/57/58 1.04/56/109", 2.59, "hook"),
        row(b + 14, "Oh, they know.", "-.56/61/88 .53/57/57 1.04/54/101", 3.21, "hook"),
    ]


MIDDLE = [
    row(
        68,
        "I can keep my mouth shut.",
        "-1.19/57/58 -.69/57/46 -.09/61/91 .68/59/51 1.2/61/97 2.1/57/84",
        2.83,
    ),
    row(69, "Can you?", ".13/57/57 .82/58/89", 2.06, "stop"),
    row(70, "Can you?", ".04/57/57 .84/61/99", 2.04, "stop"),
    row(71, "Can you?", ".08/58/61 .91/64/105", 2.65, "light"),
    row(
        72,
        "All those lit- tle black tongues",
        "-1.01/62/88 -.11/62/73 .57/62/82 1.03/61/48 1.51/59/89 2.54/62/99",
        3.54,
    ),
    row(73, "go- ing blue, blue, blue.", "-.11/60/77 .46/60/47 1.09/63/84 2.16/63/85 3.1/63/94", 3.86),
    row(74, "Blue.", ".55/68/106", 2.01, "light"),
]
BOOK = [
    ("Six fifteen", V1),
    ("Blue", climb(12)),
    ("Crows", hook(20, 1)),
    ("Black sun", V2),
    ("Last name", climb(44, True)),
    ("Crows", hook(52, 2)),
    ("Mouth shut", MIDDLE),
    ("Crows", hook(76, 3)),
]
ROWS = [r for _, section in BOOK for r in section]


def verify():
    last = 0
    for i, r in enumerate(ROWS):
        pts = r.points()
        a, p, d, w, t = pts[-1]
        gap = pts[0][0] - last
        assert gap >= 0.058, (i, r.bar, r.words, gap)
        assert min(x[2] for x in pts) > 0.094
        last = a + d
    print(len(ROWS), "lines", sum(len(r.points()) for r in ROWS), "notes, last release", round(last, 3))


if __name__ == "__main__":
    verify()
