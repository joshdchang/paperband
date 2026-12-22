"""She ran the whole way and the kettle is still warm. The line turns over once: I must have just missed you, all my life."""
from soundings.voice import mouth
from soundings.score import L, Score
mouth.SAID.update({"must": "uh", "have": "ae", "just": "uh", "missed": "ih", "you": "oo", "ket": "eh", "tle": "uh", "was": "uh", "still": "ih", "warm": "aw", "all": "aw", "my": "ai", "life": "ai", "i": "ai"})
FORM = [("open", 2), ("bare", 4), ("hook", 8), ("end", 2)]
CHORDS = {"Em": (28, [55, 59, 62, 64]), "C": (36, [55, 60, 62, 67]), "G": (31, [55, 59, 62, 67]), "D": (38, [57, 62, 67, 69])}
BARS = "Em C  Em C G D  Em C G D Em D C C  C Em".split()
SCORE = Score(156, FORM, BARS, CHORDS, lead=.25, tail=3.0)


def twice(up=0):
    return [
        L((-1, 62, "i"), (-.5, 67, "MUST"), (.5, 64, "have"), (1, 62, "just"), (1.5, 64, "MISSED"), (2.5, 59, "you"), 2.95,),
        L((3, 62, "i"), (3.5, 67, "MUST"), (4.5, 64, "have"), (5, 62, "just"), (5.5, 64, "MISSED"), (6.5, 62, "you"), 7.6),
        L((8, 62, "the"), (8.5, 67, "KET"), (9, 64, "tle"), (9.5, 62, "was"), (10, 64, "STILL"), (11.5, 67, "WARM"), 14.3),
    ]


HOW = {"bare": twice(), "hook": twice() + [
    L((15, 64, "i"), (15.5, 71, "MUST"), (16.5, 67, "have"), (17, 64, "just"), (17.5, 67, "MISSED"), (18.5, 62, "you"), 20.8),
    L((21.5, 69, "ALL"), (23, 67, "my"), (23.5, 71, "LIFE"), (25.5, 69, "~"), (26, 67, "~"), 30.5),
]}
TUNE = SCORE.tune(HOW)
