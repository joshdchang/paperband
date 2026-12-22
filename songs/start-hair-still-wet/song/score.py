"""Straight out of the lake, brave for about as long as it takes to dry off. Ask her now."""
from soundings.voice import mouth
from soundings.score import L, Score
mouth.SAID.update({"ask": "ae", "me": "ee", "now": "au", "while": "ai", "my": "ai", "hair's": "eh", "still": "ih", "wet": "eh", "fore": "aw", "be": "ee", "i'm": "ai", "dry": "ai", "i'd": "ai", "say": "ei", "yes": "eh", "to": "oo", "a": "eh", "ny": "ee", "thing": "ih",
                   "there's": "eh", "leaf": "ee", "on": "ah", "your": "aw", "shoul": "oh", "der": "er", "lake": "ei", "in": "ih", "ear": "ih"})
FORM = [("open", 4), ("verse", 4), ("hook", 8), ("end", 1)]
CHORDS = {"Bb": (34, [58, 62, 65, 69]), "F": (29, [57, 60, 65, 69]), "Dm": (38, [57, 60, 62, 65]), "C": (36, [55, 60, 62, 67])}
BARS = "Bb Bb F F  Bb F Dm C  Bb F Bb F Dm C Bb Bb  F".split()
SCORE = Score(134, FORM, BARS, CHORDS, lead=.25, tail=3.0)
VERSE = [
    L((-1, 57, "there's"), (-.5, 57, "a"), (0, 62, "LEAF"), (1, 60, "on"), (1.5, 60, "your"), (2, 62, "SHOUL"), (3, 57, "der"), 4.4),
    L((7, 57, "there's"), (7.5, 57, "a"), (8, 65, "LAKE"), (9, 62, "in"), (9.5, 60, "my"), (10, 62, "EAR"), 13),
]
HOOK = [
    L((-.5, 60, "ASK"), (.5, 62, "me"), (1, 65, "NOW"), (2, 62, "~"), 3.1),
    L((3.5, 60, "ASK"), (4.5, 62, "me"), (5, 67, "NOW"), (6, 65, "~"), 7.1),
    L((7.5, 69, "while"), (8, 67, "my"), (8.5, 65, "HAIR'S"), (10, 62, "still"), (10.5, 60, "WET"), 13.4),
    L((15.5, 65, "ASK"), (16, 65, "me"), (16.5, 65, "be"), (17, 69, "FORE"), (18, 67, "i'm"), (18.5, 65, "DRY"), 20.6),
    L((21, 65, "i'd"), (21.5, 67, "say"), (22, 69, "YES"), (23, 67, "to"), (23.5, 65, "A"), (24.5, 62, "ny"), (25, 65, "THING"), 29.6),
]
HOW = {"verse": VERSE, "hook": HOOK}
TUNE = SCORE.tune(HOW)
