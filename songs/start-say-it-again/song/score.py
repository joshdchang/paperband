"""Someone is on the boat and it has left. They shout something and all she gets is her own name. She has until the water is too wide."""
from soundings.voice import mouth
from soundings.score import L, Score
mouth.SAID.update({"rea": "eh", "size": "ai", "ter's": "er", "get": "eh", "ting": "ih", "lea": "ee", "ly": "ee", "heard": "er", "name": "ei", "gulls": "uh", "are": "er", "gain": "eh", "say": "ei", "wide": "ai", "side": "ai", "loud": "au", "mov": "oo", "al": "aw", "lean": "ee", "o": "oh"})
FORM = [("open", 4), ("verse", 4), ("hook", 8), ("end", 1)]
CHORDS = {"G": (31, [55, 59, 62, 66]), "D": (38, [57, 62, 66, 69]), "Bm": (35, [54, 59, 62, 66]), "A": (33, [57, 61, 64, 69])}
BARS = "G G D D  G D Bm A  G G D D Bm A G G  G".split()
SCORE = Score(148, FORM, BARS, CHORDS, lead=.25, tail=3.0)
VERSE = [
    L((-1, 57, "you're"), (-.5, 59, "al"), (0, 62, "REA"), (.5, 62, "dy"), (1, 59, "the"), (1.5, 64, "SIZE"), (2.5, 62, "of"), (3, 59, "my"), (3.5, 62, "THUMB"), 5.9),
    L((7.5, 59, "your"), (8, 66, "MOUTH"), (9, 64, "is"), (9.5, 62, "MOV"), (10.5, 59, "ing"), 11.2),
    L((11.5, 57, "and"), (12, 59, "the"), (12.5, 64, "GULLS"), (13.5, 62, "are"), (14, 61, "LOUD"), 15.1),
]
HOOK = [
    L((-.5, 66, "SAY"), (.5, 64, "it"), (1, 62, "a"), (1.5, 69, "GAIN"), 3.2),
    L((3.5, 62, "the"), (4, 66, "WA"), (4.5, 64, "ter's"), (5, 62, "GET"), (5.5, 59, "ting"), (6, 62, "WIDE"), 7.2),
    L((7.5, 66, "SAY"), (8.5, 64, "it"), (9, 62, "a"), (9.5, 69, "GAIN"), 11.2),
    L((11.5, 62, "i'm"), (12, 66, "LEAN"), (12.5, 64, "ing"), (13, 62, "O"), (13.5, 59, "ver"), (14, 57, "the"), (14.5, 62, "SIDE"), 15.25),
    L((15.5, 66, "SAY"), (16.5, 64, "it"), (17, 62, "a"), (17.5, 71, "GAIN"), (19, 69, "~"), 20.2),
    L((20.5, 64, "i"), (21, 66, "ON"), (21.5, 64, "ly"), (22, 61, "HEARD"), (23, 62, "my"), (23.5, 66, "NAME"), (25.5, 64, "~"), (26, 62, "~"), 29),
]
HOW = {"verse": VERSE, "hook": HOOK}
TUNE = SCORE.tune(HOW)
