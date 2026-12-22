"""Whale in the Pool.

THE IDEA: somebody climbs the high board at night. Every rung rings a note, the jump is a hole in the music, the splash is the downbeat,
and there is a real humpback in the deep end who finishes her lines.

The hook: four quick rungs up, a note that hangs in the air, a fall on to the beat.
The opening is only that, acted out. Four rungs say "I, swear, there's, a", the board goes, and the word "whale" is the splash and the whale at once.
From there on we are under water with it and the band is already playing. Nothing stops again until the end of the first lift.
The ending: rungs, board, air, and where the splash should be, the whale, with the whole line to itself.
"""
from soundings.voice import mouth
from soundings.score import L, Score, moved

SAY = {"af": "ae", "that's": "ae", "bot": "ah", "cans": "ae", "comes": "uh", "da": "uh", "dy's": "ee", "fog": "ah", "gets": "eh", "hums": "uh", "lean": "ee", "moth": "uh", "moths": "aw", "o": "oh",
       "rules": "oo", "tom": "uh", "whale": "ei", "shal": "ae", "low": "oh", "friend": "eh", "talk": "aw", "se": "eh", "cond": "uh", "towels": "au"}
mouth.SAID.update(SAY)

FORM = [("open", 2), ("dive", 4), ("verse", 12), ("lift", 6), ("chorus", 16), ("verse2", 8), ("lift2", 6), ("chorus2", 16), ("floor", 12), ("chorus3", 16), ("flood", 8), ("end", 6)]
# D and A ring on top of nearly everything, like light on a ceiling
CHORDS = {
    "D": (38, [57, 62, 66, 69]), "Bm": (35, [59, 62, 66, 69]), "G": (31, [55, 59, 62, 66]), "Em": (28, [55, 59, 62, 64]), "A": (33, [57, 62, 64, 69]),
    "D/F#": (30, [57, 62, 66, 69]), "Amaj": (33, [57, 61, 64, 69]), "Gm": (31, [55, 58, 62, 67])}
AIR = "A A"
LIFT = f"Em D/F# G A {AIR}"
CH = "G G D D/F# Bm Bm Amaj Amaj Em G D A {} {} D D"
BARS = " ".join([
    "D D", "D A G A",
    "D D Bm Bm G G Em A D Bm G A", LIFT, CH.format("Em", "Em"),
    "D D Bm Bm G G Em A", LIFT, CH.format("Gm", "Gm"),
    f"Bm Bm G G Gm Gm D D/F# G A {AIR}", CH.format("Gm", "Gm"),
    "G G D D/F# Bm Bm Gm Gm", "D D D D D D"]).split()
SCORE = Score(148, FORM, BARS, CHORDS, tail=5.0)

VERSE = [  # close, quick, hardly a breath: somebody telling you this in the dark
    L((0, 62, "SOME"), (.5, 62, "bo"), (1, 62, "dy"), (1.5, 64, "LEFT"), (2, 62, "the"), (2.5, 66, "MOON"), (4, 64, "on"), (4.5, 62, "in"), (5, 62, "the"), (5.5, 64, "SHAL"), (6, 62, "low"), (6.5, 59, "END"), 8.2),
    L((9, 57, "the"), (9.5, 62, "GATE"), (10, 62, "was"), (10.5, 62, "ON"), (11, 62, "ly"), (11.5, 66, "LEAN"), (12.5, 64, "ing"), (13, 62, "like"), (13.5, 62, "it's"), (14, 64, "TALK"), (14.5, 62, "ing"), (15, 62, "to"), (15.5, 59, "a"), (16, 62, "FRIEND"), 17.7),
    L((18.5, 66, "MOTHS"), (19.5, 64, "are"), (20, 64, "READ"), (20.5, 62, "ing"), (21, 62, "out"), (21.5, 62, "the"), (22, 64, "RULES"), (23, 62, "to"), (23.5, 59, "NO"), (25, 62, "bo"), (25.5, 59, "dy"), 26.9),
    L((27.5, 57, "it"), (28, 64, "SAYS"), (28.5, 62, "it's"), (29, 62, "ON"), (29.5, 62, "ly"), (30, 66, "NINE"), (31, 64, "feet"), (31.5, 62, "DEEP"), 33.4),
    L((34.5, 59, "the"), (35, 62, "PAINT"), (35.5, 62, "is"), (36, 64, "BE"), (36.5, 62, "ing"), (37, 66, "KIND"), (39.5, 64, "~"), 40.5),
    L((41, 62, "and"), (41.5, 62, "my"), (42, 66, "HAIR"), (43, 64, "comes"), (43.5, 64, "DOWN"), (44, 62, "a"), (44.5, 64, "SE"), (45, 62, "cond"), (45.5, 62, "AF"), (46, 61, "ter"), (46.5, 57, "ME"), 47.6),
]
HANDS = lambda b=0: L((b, 59, "HAND"), (b + .5, 59, "o"), (b + 1, 59, "ver"), (b + 1.5, 62, "HAND"), (b + 2, 62, "o"), (b + 2.5, 62, "ver"), (b + 3, 64, "HAND"), (b + 3.5, 64, "o"), (b + 4, 64, "ver"), (b + 4.5, 66, "HAND"), b + 6.6)
# the hook, counted from the beat it lands on: climb, hang, fall
HOOK = lambda b, top=69, land=62, rest=3.6, slide=None: L(
    (b - 7, 57, "I"), (b - 6.5, 59, "SWEAR"), (b - 5.5, 62, "there's"), (b - 5, 64, "a"), (b - 4.5, top, "WHALE"), *([(b - 2.5, slide, "~")] if slide else []),
    (b - 1, 66, "in"), (b - .5, 64, "the"), (b, land, "POOL"), b + rest)
LIFT1 = [HANDS(.0), L((7.5, 62, "the"), (8, 64, "TOWN"), (9.5, 62, "gets"), (10, 66, "SMALL"), 12.6)]
LIFT2 = [HANDS(), L((7.5, 62, "the"), (8, 64, "STARS"), (9.5, 62, "get"), (10, 66, "LOUD"), 12.6)]
OHS = lambda b=0: L((b - .5, 71, "OH"), (b + 1, 69, "oh"), (b + 1.5, 74, "OH"), (b + 4, 71, "~"), b + 6.6)


def chorus(small, long, last=66):
    a, b, c, d = small
    return [
        HOOK(0),
        L((4.5, 66, a), (6, 64, b), (6.5, 62, c), (7, 59, d), 8.4),
        HOOK(16, 71, 66, 3.3, slide=69),
        L((20, 62, long[0]), (20.5, 64, long[1]), (21.5, 62, long[2]), (22, 62, long[3]), (22.5, 66, long[4]), (23.5, 64, long[5]), (24, 64, long[6]), (24.5, 64, long[7]), (26, 61, long[8]), 27.6),
        OHS(32),
        HOOK(48, rest=4),
        *([L((53, 64, "TURN"), (53.5, 62, "ing"), (54, last, "O"), (55.5, 62, "ver"), 58)] if last else []),
    ]


VERSE2 = [  # threes against the fours, like the hands on the ladder, and no time to breathe
    L((0, 66, "BEES"), (.5, 64, "are"), (1, 62, "a"), (1.5, 64, "SLEEP"), (2, 62, "in"), (2.5, 62, "the"), (3, 66, "SO"), (3.5, 64, "da"), (4, 62, "CANS"), 5.2),
    L((5.5, 59, "the"), (6, 62, "FOG"), (7, 62, "came"), (7.5, 64, "IN"), (8, 62, "with"), (8.5, 62, "its"), (9, 66, "SHOES"), (9.5, 64, "in"), (10, 62, "its"), (10.5, 59, "HAND"), 12.6),
    L((13.5, 62, "and"), (14, 66, "NO"), (14.5, 66, "bo"), (15, 64, "dy's"), (15.5, 64, "MOTH"), (16, 62, "er"), (16.5, 62, "is"), (17, 66, "CALL"), (17.5, 64, "ing"), (18, 62, "us"), 19),
    L((19.5, 66, "NO"), (20, 66, "bo"), (20.5, 64, "dy's"), (21, 64, "CALL"), (21.5, 62, "ing"), (22, 62, "us"), (22.5, 59, "HOME"), 25),
    L((25.5, 57, "there's"), (26, 59, "a"), (26.5, 62, "LIGHT"), (27, 62, "at"), (27.5, 62, "the"), (28, 64, "BOT"), (28.5, 62, "tom"), (29, 62, "that's"), (29.5, 64, "ON"), 31.6),
]
FLOOR = [
    L((9, 66, "DON'T"), (10.5, 64, "turn"), (11, 62, "OFF"), (12, 62, "the"), (12.5, 59, "LIGHT"), 15),
    L((16.5, 62, "she"), (17, 62, "THINKS"), (18.5, 64, "it's"), (19, 62, "the"), (19.5, 65, "MOON"), (24, 66, "~"), 27),  # F while the chord is dark, F sharp when it clears
    HANDS(32),
]
HOW = {
    "verse": VERSE, "lift": LIFT1,
    "chorus": chorus(("SLOW", "as", "a", "ROOM"), ("they", "BUILT", "the", "whole", "TOWN", "~", "a", "ROUND", "her")),
    "verse2": VERSE2, "lift2": LIFT2,
    "chorus2": chorus(("OLD", "as", "the", "RAIN"), ("she", "HUMS", "and", "the", "STREET", "lights", "come", "ON", "~"), last=65),  # the chord is dark there
    "floor": FLOOR,
    "chorus3": chorus(("DON'T", "turn", "it", "OFF"), ("she", "THINKS", "that", "the", "LIGHT", "is", "the", "MOON", "~"), last=0),
    "flood": [OHS(0), moved(16, OHS(0))],
    "end": [L(*HANDS()[:-2], (4.5, 66, "HAND"), 6.2)],
}
TUNE = SCORE.tune(HOW)
STOPS = []  # the holes are real: nobody plays in AIR bars. See band.py
