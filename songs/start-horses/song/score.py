"""Every horse in the field starts running at once, for nothing. She finds she is running too. That is how it happened with you."""
from paperband.voice import mouth
from paperband.score import L, Score
mouth.SAID.update({"no": "oh", "bo": "uh", "dy": "ee", "told": "oh", "hor": "aw", "ses": "ih", "ran": "ae", "so": "oh", "did": "ih", "noth": "uh", "hind": "ai", "them": "eh", "head": "eh", "was": "uh", "be": "ee", "i": "ai", "there": "eh", "they": "ei", "just": "uh"})
FORM = [("open", 4), ("verse", 4), ("hook", 8), ("end", 1)]
CHORDS = {"E": (28, [56, 59, 64, 68]), "A": (33, [57, 61, 64, 69]), "C#m": (37, [56, 61, 64, 68]), "B": (35, [54, 59, 64, 66])}
BARS = "A A E E  C#m C#m A B  E A E A C#m B A A  A".split()
SCORE = Score(156, FORM, BARS, CHORDS, lead=.25, tail=3.0)
VERSE = [
    L((-1, 59, "there"), (-.5, 59, "was"), (0, 64, "NOTH"), (.5, 64, "ing"), (1, 61, "be"), (1.5, 64, "HIND"), (2.5, 61, "them"), 3.6),
    L((7, 59, "there"), (7.5, 61, "was"), (8, 64, "NOTH"), (8.5, 64, "ing"), (9, 66, "a"), (9.5, 68, "HEAD"), 12.4),
]
HOOK = [
    L((-1, 64, "NO"), (-.5, 64, "bo"), (0, 66, "dy"), (.5, 68, "TOLD"), (1.5, 66, "the"), (2, 64, "HOR"), (3, 61, "ses"), 4.6),
    L((7, 64, "NO"), (7.5, 64, "bo"), (8, 66, "dy"), (8.5, 68, "TOLD"), (9.5, 66, "the"), (10, 64, "HOR"), (11, 66, "ses"), 13.2),
    L((15, 64, "they"), (15.5, 66, "just"), (16, 71, "RAN"), (18, 68, "~"), 20.6),
    L((21, 66, "and"), (21.5, 68, "SO"), (22.5, 66, "did"), (23.5, 64, "I"), 28.4),
]
HOW = {"verse": VERSE, "hook": HOOK}
TUNE = SCORE.tune(HOW)
