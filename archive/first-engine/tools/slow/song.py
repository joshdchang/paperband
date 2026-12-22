"""A dark walking song. All timing is written for the open D tuning."""

from .score import Note

LEX = """
they DH EY
cut K AH T
down D AW N
the DH AH
syc S IH K
a AH
more M AO R
look L UH K
at AE T
all AO L
that DH AE T
sky S K AY
where W EH R
your Y AO R
win W IH N
dow D OW
used Y UW S
to T AH
hide HH AY D
ev EH
ry V R IY
time T AY M
i AY
pass P AE S
house HH AW S
don't D OW N T
but B AH T
slow S L OW
you Y UW
e IY
ven V AH N
live L IH V
there DH EH R
now N AW
oh OW
ooh UW
ah AA
saw S AO
broth B R AH
er DH ER
in IH N
rain R EY N
he HH IY
had HH AE D
his HH IH Z
hands HH AE N D Z
round R AW N D
match M AE CH
back B AE K
for F ER
half HH AE F
sec S EH
ond K AH N D
then DH EH N
shook SH UH K
it IH T
out AW T
get G EH T
old OW L
der D ER
"""
sounds = {x.split()[0]: " ".join(x.split()[1:]) for x in LEX.strip().splitlines()}


def book():
    rows = []
    words = []

    def line(b, text, syllables, beats, pitches, v):
        tokens = syllables.split()
        assert len(tokens) == len(beats) - 1 == len(pitches) == len(v), (
            text,
            syllables,
        )
        row = [
            Note(w, sounds[w], b * 4 + t, b * 4 + end, p, intensity / 100, len(rows))
            for w, t, end, p, intensity in zip(tokens, beats, beats[1:], pitches, v)
        ]
        if rows:
            assert row[0].q > rows[-1][-1].end, (text, b)
        rows.append(row)
        words.append(text)

    line(
        2,
        "They cut down the sycamore.",
        "they cut down the syc a more",
        [0.5, 0.92, 1.4, 2.36, 2.81, 3.28, 3.93, 5.33],
        [50, 53, 53, 52, 53, 52, 50],
        [44, 69, 80, 40, 72, 40, 66],
    )
    line(
        4,
        "Look at all that sky",
        "look at all that sky",
        [1.69, 2.02, 2.52, 3.4, 3.96, 5.16],
        [57, 53, 53, 52, 50],
        [61, 38, 78, 54, 77],
    )
    line(
        6,
        "where your window used to hide.",
        "where your win dow used to hide",
        [0.81, 1.15, 1.67, 2.33, 2.96, 3.38, 3.94, 5.38],
        [48, 50, 55, 53, 52, 50, 50],
        [48, 41, 70, 55, 64, 42, 74],
    )

    def refrain(b, r):
        line(
            b,
            "Every time I pass your house",
            "ev ry time i pass your house",
            [0.56, 0.92, 1.37, 2.12, 2.56, 3.33, 3.98, 5.71]
            if r < 2
            else [0.42, 0.82, 1.31, 2.06, 2.55, 3.29, 3.97, 5.88],
            [55, 57, 57, 55, 57, 60, 57] if r < 2 else [55, 57, 57, 57, 60, 62, 60],
            [70, 57, 83, 38, 87, 60, 91],
        )
        line(
            b + 2,
            "I don't look, but I slow down.",
            "i don't look but i slow down",
            [0.58, 1.02, 1.54, 2.49, 2.8, 3.22, 3.97, 5.34]
            if not r
            else [0.55, 0.96, 1.42, 2.39, 2.71, 3.14, 3.97, 5.69],
            [53, 53, 57, 53, 52, 55, 52] if r < 2 else [53, 53, 57, 55, 55, 60, 55],
            [50, 73, 88, 46, 51, 94, 82],
        )
        line(
            b + 4,
            "You don't even live there now.",
            "you don't e ven live there now",
            [0.44, 0.84, 1.38, 1.77, 2.51, 3.34, 3.97, 5.56],
            [57, 57, 60, 57, 57, 55, 53] if r != 1 else [57, 57, 60, 57, 62, 60, 57],
            [68, 78, 86, 41, 91, 57, 83],
        )
        line(
            b + 6,
            "I don't look, but I slow down.",
            "i don't look but i slow down",
            [0.53, 0.95, 1.47, 2.58, 2.87, 3.24, 4.02, 5.92]
            if r != 2
            else [0.56, 1.0, 1.48, 2.79, 3.08, 3.62, 4.54, 6.36],
            [53, 53, 55, 53, 52, 53, 50] if r != 1 else [53, 53, 55, 55, 57, 60, 57],
            [47, 73, 86, 45, 49, 82, 71],
        )

    def echo(b, r):
        line(b, "Ooh", "ooh", [-0.25, 3.69], [65], [68])
        line(b + 1, "Oh", "oh", [0.73, 3.02], [60], [54])
        line(b + 2, "Ooh", "ooh", [-0.35, 3.65], [64], [63])
        if r < 2:
            line(b + 3, "Oh", "oh", [0.23, 2.98], [57], [48])

    refrain(8, 0)
    echo(16, 0)
    line(
        20,
        "I saw your brother in the rain.",
        "i saw your broth er in the rain",
        [0.16, 0.57, 1.04, 1.5, 2.19, 2.67, 3.06, 3.77, 5.16],
        [50, 53, 52, 53, 50, 50, 48, 50],
        [49, 68, 49, 77, 48, 52, 40, 78],
    )
    line(
        22,
        "He had his hands around a match.",
        "he had his hands a round a match",
        [0.25, 0.65, 1.04, 1.52, 2.3, 2.74, 3.42, 3.96, 5.04],
        [50, 53, 50, 57, 55, 53, 52, 50],
        [46, 64, 51, 80, 39, 68, 45, 72],
    )
    line(
        24,
        "I had you back for half a second.",
        "i had you back for half a sec ond",
        [-0.01, 0.36, 0.74, 1.42, 2.36, 2.87, 3.49, 4.13, 4.71, 5.73],
        [55, 55, 55, 60, 55, 57, 55, 53, 50],
        [55, 60, 63, 90, 50, 78, 44, 74, 50],
    )
    line(
        26,
        "Then he shook it out.",
        "then he shook it out",
        [0.88, 1.31, 1.98, 2.72, 3.32, 4.48],
        [50, 50, 55, 53, 52],
        [51, 42, 81, 56, 61],
    )
    refrain(28, 1)
    echo(36, 1)

    def older(b, h, n):
        line(
            b,
            "I get older every time",
            "i get old der ev ry time",
            [
                [0.48, 0.87, 1.49, 2.15, 2.76, 3.19, 3.89, 5.41],
                [-0.69, -0.32, 0.12, 0.77, 1.3, 1.76, 2.38, 4.44],
                [-1.63, -1.21, -0.75, -0.03, 0.43, 0.86, 1.58, 4.6],
            ][n],
            h,
            [54 + n * 6, 70, 82 + n * 6, 61, 69, 50, 86 + n * 7],
        )

    older(40, [50, 50, 55, 53, 50, 48, 50], 0)
    older(42, [50, 53, 55, 55, 55, 57, 57], 1)
    older(44, [53, 55, 57, 57, 57, 60, 62], 2)
    line(46, "You don't.", "you don't", [2.49, 3.21, 4.5], [53, 52], [50, 66])
    refrain(48, 2)
    echo(56, 2)
    line(
        59,
        "You don't even live there now.",
        "you don't e ven live there now",
        [0.47, 0.86, 1.43, 1.8, 2.51, 3.35, 4.04, 5.48],
        [53, 53, 55, 53, 53, 52, 50],
        [48, 56, 74, 42, 74, 46, 60],
    )
    return rows, words


if __name__ == "__main__":
    print(list(enumerate(book()[1])))
