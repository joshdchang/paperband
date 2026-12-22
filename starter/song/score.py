"""@TITLE@. <The one idea, in a sentence. Everything else in the song should be able to point back at it.>

PLACEHOLDER: the words, tune, chords and form below only show how to write them down. Replace all of it.
Every syllable is placed by hand. Middle C is 60. soundings score checks it."""
from soundings.voice import mouth
from soundings.score import L, Score, moved  # noqa: F401

# Vowels of words the dictionary does not know yet, or that this song says differently: {"heron": "eh"}
SAY = {}
mouth.SAID.update(SAY)

FORM = [("open", 2), ("verse", 8), ("lift", 8), ("end", 2)]  # (section, bars); every section needs its own name
# name: (lowest note, as a bass plays it; [the chord, low to high])
CHORDS = {"C": (36, [55, 60, 64, 67]), "Am": (33, [57, 60, 64, 69]), "F": (29, [57, 60, 65, 69]), "G": (31, [55, 59, 62, 67])}
BARS = "C C  C C Am Am F F G G  F F C C Am Am G G  C C".split()
SCORE = Score(100, FORM, BARS, CHORDS)

VERSE = [
    L((0, 64, "THIS"), (1.5, 64, "is"), (2, 67, "WHERE"), (3, 64, "the"), (3.5, 64, "WORDS"), (5, 62, "go."), 7),
    L((7.5, 60, "say"), (8, 60, "it"), (8.5, 64, "LIKE"), (10, 64, "you'd"), (10.5, 67, "SAY"), (12, 64, "it."), 14),
    L((16, 65, "LEAVE"), (17.5, 65, "some"), (18, 69, "ROOM"), (19.5, 67, "to"), (20, 65, "BREATHE."), 22.5),
    L((24.5, 62, "and"), (25, 62, "then"), (25.5, 67, "STOP."), 28),
]
LIFT = [
    L((-.5, 69, "and"), (0, 72, "HOLD"), (2, 69, "the"), (2.5, 72, "LONG"), (4, 69, "ones."), 6.8),
    L((8, 67, "LET"), (9, 67, "the"), (9.5, 72, "SHORT"), (10.5, 71, "ones"), (11, 67, "RUN."), 14),
    moved(16, L((-.5, 69, "and"), (0, 72, "HOLD"), (2, 69, "the"), (2.5, 72, "LONG"), (4, 69, "ones."), 6.8)),
    L((24, 67, "LET"), (25, 67, "it"), (25.5, 74, "GO."), (28, 71, "~"), 31),
]
HOW = {"verse": VERSE, "lift": LIFT}
TUNE = SCORE.tune(HOW)
STOPS = []  # (bar, beat, beats of nothing), e.g. (SCORE.S("lift", 7), 2, 2)
