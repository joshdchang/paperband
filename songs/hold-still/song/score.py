"""Hold Still. The chart, the tune and the words.

One idea runs everything. Someone always held the camera, so they are never in
the picture. "Hold still" is what they say to you; by the end you say it to them.

Rules the whole record keeps, so that breaking one means something:
  * Two notes (D and G, the top two strings) ring over every chord in the song.
    Eight chords, including the three borrowed ones, were chosen because they hold both.
  * One picking figure, 3+3+2, never changes. The sprinkler, the kick and the reversed
    swells all sit on the same 3+3+2.
  * When the singer finishes a chorus the picture stops: the band is caught mid-chord.
    The last time she asks, it does not stop.

Written in G, played with every string tuned down a half step.
"""
from soundings.instruments.guitar import STANDARD
from soundings.score import L, Score

DOWN = -1  # everything below is written in G and sounds a half step lower
SHAPES = {
    "C": "x32033",    # C E G D G    the hook's first chord: B over it aches
    "G": "320033",
    "G/B": "x20033",
    "Em": "022033",
    "Am": "x02033",   # A E A D G
    "D": "xx0233",    # D A D G
    "D/F#": "2x0233",
    "Eb": "x65333",   # Eb G Bb D G  borrowed
    "Bb": "x13333",   # Bb F Bb D G  borrowed
    "Cm": "x35333",   # C G Bb D G   the strings supply the Eb
}
FIG = "b3 2 1 3 2 1 3 2"
FIG2 = "b 2 1 3 2 1 4 2"
# The bass note of each chord, and what the six strings hold over it.
ROOT = {"C": 36, "G": 31, "G/B": 35, "Em": 28, "Am": 33, "D": 38, "D/F#": 30, "Eb": 39, "Bb": 34, "Cm": 36}
CHORD = {name: (ROOT[name] + DOWN, sorted(p + int(f) + DOWN for p, f in zip(STANDARD, shape) if f != "x")[1:]) for name, shape in SHAPES.items()}
FORM = [("haze", 5), ("figure", 4), ("v1", 8), ("p1", 6), ("h1", 8), ("post", 8), ("v2", 8), ("p2", 6),
        ("h2", 8), ("bridge", 10), ("h3", 8), ("h4", 8), ("out", 7)]
BARS = ("C C G G C C C G G "
        "C C G G C C G G Em Em Am Am D/F# D "
        "C C G/B G/B Em Em C D C C G/B G/B Em Em C D "
        "C C G G C C G G Em Em Am Am D/F# D "
        "C C G/B G/B Em Em C D Eb Eb Bb Bb Cm Cm D D D/F# D "
        "C C G/B G/B Em Em C D C C G/B G/B Em Em C D "
        "C C G G C G G").split()
SCORE = Score(144, FORM, BARS, CHORD, lead=.35, tail=5.0)


def hook(*tail):
    """Each reach is smaller than the last: a sixth, a fifth, a fourth. Then the line climbs back."""
    return [L((-1.5, 62, "Hold"), (-.5, 71, "still,"), 5), L((6.5, 62, "hold"), (7.5, 69, "still,"), 13), L((14.5, 62, "hold"), (15.5, 67, "still,"), 19), *tail]


V1 = [
    L((-.5, 59, "The"), (0, 62, "date's"), (1, 62, "wrong"), (2, 62, "in"), (2.5, 64, "the"), (3, 62, "cor"), (4, 59, "ner,"), 6),
    L((7.5, 59, "it"), (8, 62, "says"), (9, 62, "nine"), (9.5, 62, "teen"), (10, 62, "nine"), (10.5, 64, "ty"), (11, 62, "four."), 14),
    L((15, 59, "There's"), (15.5, 59, "a"), (16, 62, "sprink"), (17, 62, "ler,"), (17.5, 62, "there's"), (18, 64, "a"), (18.5, 67, "cou"), (20, 64, "sin,"), 22),
    L((23, 59, "there's"), (23.5, 59, "a"), (24, 62, "dog"), (25, 62, "at"), (25.5, 62, "the"), (26, 64, "screen"), (27, 62, "door."), (28.5, 59, "~"), 30),
]
P1 = [
    L((-.5, 62, "And"), (0, 64, "some"), (.5, 64, "bod"), (1, 62, "y"), (1.5, 64, "laugh"), (3, 67, "ing"), 5),
    L((7.5, 62, "too"), (8, 64, "close"), (9.5, 64, "to"), (10, 62, "the"), (10.5, 69, "sound."), 13),
    L((15.5, 64, "You"), (16, 67, "nev"), (16.5, 67, "er"), (17, 67, "once"), (18, 69, "turned"), (19, 67, "it"), (19.5, 64, "a"), (20, 69, "round."), 22),
]
V2 = [
    L((-.5, 59, "You"), (0, 62, "left"), (.5, 62, "it"), (1, 62, "run"), (1.5, 62, "ning"), (2, 62, "on"), (2.5, 64, "the"), (3, 62, "coun"), (4, 59, "ter,"), 6),
    L((7.5, 59, "there's"), (8, 62, "an"), (8.5, 62, "ho"), (9.5, 62, "ur"), (10, 62, "of"), (10.5, 64, "the"), (11, 62, "floor."), 14),
    L((15.5, 59, "And"), (16, 59, "your"), (16.5, 62, "shoes"), (17.5, 62, "go"), (18, 64, "by"), (19, 67, "at"), (19.5, 67, "one"), (20, 64, "point."), 22),
    L((23.5, 59, "That's"), (24, 62, "the"), (24.5, 62, "part"), (25.5, 62, "I'm"), (26, 64, "look"), (26.5, 62, "ing"), (27, 59, "for."), 30),
]
P2 = [
    L((-.5, 62, "And"), (0, 64, "some"), (.5, 64, "bod"), (1, 62, "y's"), (1.5, 64, "call"), (2.5, 67, "ing"), (3.5, 64, "you"), 5),
    L((7.5, 62, "from"), (8, 64, "out"), (9.5, 64, "on"), (10, 62, "the"), (10.5, 69, "lawn."), 13),
    L((15.5, 64, "You"), (16, 67, "say,"), (17.5, 64, "hang"), (18, 69, "on,"), (19.5, 64, "hang"), (20, 69, "on."), 22),
]
H1 = hook(L((19.5, 62, "I've"), (20, 67, "al"), (21, 67, "most"), (22.5, 69, "got"), (24, 69, "you."), 30))
H2 = hook(L((19.5, 62, "the"), (20, 67, "light's"), (21, 67, "a"), (21.5, 67, "bout"), (22.5, 69, "to"), (24, 71, "go."), 31))
BR = [
    L((1, 58, "Some"), (1.5, 58, "bod"), (2, 58, "y"), (2.5, 62, "should"), (3, 62, "have"), (4, 62, "said,"), 6.5),
    L((9.5, 58, "give"), (10.5, 62, "it"), (12, 62, "here,"), 13.9),
    L((14.5, 62, "get"), (15.5, 67, "in,"), 18.1),
    L((18.5, 62, "get"), (19.5, 70, "in,"), 22.1),
    L((22.5, 62, "get"), (23.5, 74, "in."), (31, 72, "~"), (32.5, 69, "~"), 35),
]
H3 = hook(L((19.5, 62, "I've"), (20, 67, "al"), (21, 67, "most"), (22.5, 71, "got"), (24, 74, "you."), 29.5))
H4 = [
    L((-1.5, 62, "Hold"), (-.5, 71, "still,"), 5),
    L((6.5, 62, "hold"), (7.5, 69, "still,"), 13),
    L((14.5, 67, "hold"), (15.5, 74, "still."), 19),
    L((20, 71, "I've"), (21, 71, "al"), (22.5, 69, "most"), 26),
]

HOW = {name: [(*((q, p + DOWN, w) for q, p, w in row), stop) for *row, stop in rows]
       for name, rows in dict(v1=V1, p1=P1, h1=H1, v2=V2, p2=P2, h2=H2, bridge=BR, h3=H3, h4=H4).items()}
TUNE = SCORE.tune(HOW)
WORDS = False  # nobody says them: two hums and a bowed guitar carry the tune, and the words only shape how each note starts
