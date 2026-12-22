"""Driving west with the sun coming up behind. As long as you stay asleep and she stays ahead of it, it isn't tomorrow and you haven't left."""
from soundings.voice import mouth
from soundings.score import L, Score
mouth.SAID.update({"don't": "oh", "wake": "ei", "up": "uh", "still": "ih", "head": "eh", "of": "uh", "mor": "aw", "ning": "ih", "on": "ah", "ly": "ee", "mir": "ih", "ror": "er", "feet": "ee", "are": "er", "dash": "ae", "board": "aw", "breath": "eh", "glass": "ae", "it's": "ih", "in": "ih"})
FORM = [("open", 4), ("verse", 4), ("hook", 8), ("end", 1)]
CHORDS = {"Eb": (39, [58, 62, 65, 67]), "Bb/D": (38, [58, 62, 65, 70]), "Cm": (36, [58, 60, 63, 67]), "Ebm": (39, [58, 61, 63, 66]), "F": (41, [57, 60, 65, 69])}
BARS = "Eb Eb Bb/D Bb/D  Eb Bb/D Cm F  Eb Eb Bb/D Bb/D Cm Cm Ebm Ebm  Bb/D".split()
SCORE = Score(140, FORM, BARS, CHORDS, lead=.25, tail=3.0)
VERSE = [
    L((-.5, 58, "your"), (0, 62, "FEET"), (.5, 62, "are"), (1, 60, "ON"), (1.5, 58, "the"), (2, 62, "DASH"), (3, 58, "board"), 4.4),
    L((7.5, 58, "your"), (8, 63, "BREATH"), (9, 62, "is"), (9.5, 60, "ON"), (10, 58, "the"), (10.5, 60, "GLASS"), 13.4),
]
HOOK = [
    L((-.5, 65, "DON'T"), (1.5, 67, "WAKE"), (3.5, 62, "UP"), 6.4),
    L((7.5, 65, "DON'T"), (9.5, 67, "WAKE"), (11.5, 70, "UP"), 14.6),
    L((15.5, 62, "i'm"), (16, 70, "STILL"), (17, 67, "a"), (17.5, 65, "HEAD"), (19.5, 63, "of"), (20, 62, "the"), (20.5, 63, "MOR"), (22, 60, "ning"), 23.2),
    L((23.5, 58, "it's"), (24, 66, "ON"), (25, 65, "ly"), (25.5, 63, "in"), (26, 61, "the"), (26.5, 65, "MIR"), (28, 58, "ror"), 30.8),
]
HOW = {"verse": VERSE, "hook": HOOK}
TUNE = SCORE.tune(HOW)
