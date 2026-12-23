"""SUPPER'S ALMOST. A dance record from 1923 sticks one bar before its tune gets home, the way you stay out in the last of the light while somebody
calls that supper's almost ready. The whole song lives in that bar. Only at the very end does the needle let go, and everyone goes in.

Who it matters to: whoever used to call you in. For most of the song the hook is their voice, far off, from a porch, and she answers it close up: not yet.
In the bridge the name being called is hers. In the last chorus she is the one calling, and the porch calls back.

How it is heard. First ten seconds: a gramophone is wound, the record plays, the record sticks. The hook sits on the stuck bar: G held, down to E flat the way
people really call a name, G, F#. The last five: the record gets through to the F it always wanted ("READ-y"), feet run up a porch, a screen door bangs.
The rule that keeps it honest: nobody plays a B flat chord with B flat in the bass until "ready". The bass climbs E flat, F, G, A and falls back.

160 is the record's own number: at its true speed (80 turns a minute, where it is in tune in B flat) one turn is .75 s, two beats.
Every syllable is placed by hand. Middle C is 60. paperband score checks it."""
from paperband.voice import mouth
from paperband.score import L, Score, moved  # noqa: F401

SAY = {"leave": "ee", "stairs": "eh", "snake": "ei", "ate": "ei", "bell": "eh", "says": "eh", "loaf": "oh", "bath": "ae", "low's": "oh", "washed": "ah", "sup": "uh", "per's": "er", "some": "uh", "body's": "ah", "y's": "ee", "sew": "oh", "found": "au", "sun's": "uh",
       "jam": "ae", "its": "ih", "hun": "uh", "dred": "eh", "asleep": "ee", "bee": "ee", "gone": "ah", "they're": "eh", "ball": "aw", "fath": "ah", "light": "ai", "sleeve": "ee",
       "ready": "eh", "read": "eh", "porch": "aw", "saying": "ei", "swal": "ah", "moth": "uh", "moon": "oo", "hands": "ae", "trees": "ee", "al": "aw", "bats": "ae", "shad": "ae", "isn't": "ih",
       "n't": "eh", "who's": "oo", "undo": "oo", "bird": "er", "two": "oo", "shoe": "oo", "name": "ei", "bike": "ai"}
mouth.SAID.update(SAY)

FORM = [("open", 6), ("drop", 4), ("verse1", 12), ("pre1", 8), ("chorus1", 16), ("turn", 4), ("verse2", 12), ("pre2", 4), ("chorus2", 8),
        ("spring", 12), ("wind", 4), ("last", 16), ("home", 8)]
CHORDS = {
    "Eb": (39, [55, 60, 63, 67]), "F": (41, [57, 60, 63, 69]), "G": (43, [55, 60, 63, 67]), "A": (45, [57, 60, 65, 69]),  # the climb: C minor over G, F over A
    "Gm": (43, [55, 58, 62, 67]), "Cm": (36, [55, 60, 63, 67]), "Dm": (38, [57, 62, 65, 69]), "Bb": (34, [58, 62, 65, 70])}
CLIMB = "Eb F G A "
VERSE = "Eb Eb Gm F Eb Eb Gm F Cm Dm Eb F "
PRE = "Cm Cm Gm Gm Cm Dm Eb F "
BARS = ("F " * 6 + CLIMB + VERSE + PRE + CLIMB * 4 + CLIMB + VERSE + "Cm Dm Eb F " + CLIMB * 2
        + "G F Eb Eb Gm F Cm Gm Eb Eb F F " + "F F F F " + CLIMB * 4 + "Bb F Bb Bb F F F Bb").split()
SCORE = Score(160, FORM, BARS, CHORDS, lead=2.0, tail=7.5)


def stuck(b, end=3.9):
    """The bar the needle can't get past."""
    return ((b, 67, "SUP"), (b + 2.5, 63, "per's"), (b + 3, 67, "AL"), (b + 3.5, 66, "most"), b + end)


def low(lines):
    """She sings an octave under where the tune is written. Up there the stand-in is a kazoo; down here it is somebody."""
    return [(*((t, m - 12, w) for t, m, w in row), stop) for *row, stop in lines]


def two(b):
    return L(*stuck(b)[:-1], *stuck(b + 4, 3.85))


# Threes across the fours: a skipping rhythm, stress on 0, 1.5, 3, 4.5
VERSE1 = [
    L((-.5, 63, "the"), (0, 67, "ROAD"), (.5, 65, "is"), (1, 65, "still"), (1.5, 67, "WARM"), (2, 65, "as"), (2.5, 65, "a"), (3, 70, "LOAF"), (4, 67, "of"), (4.5, 67, "BREAD"), 6.6),
    L((7.5, 65, "my"), (8, 70, "SHAD"), (9, 67, "ow"), (9.5, 67, "got"), (10, 70, "HOME"), (11, 67, "with"), (11.5, 65, "out"), (12, 69, "ME"), 14.2),
    L((15, 63, "there's"), (15.5, 65, "a"), (16, 67, "MOON"), (16.5, 65, "in"), (17, 65, "the"), (17.5, 67, "BIRD"), (18.5, 65, "bath"), (19, 70, "NO"), (19.5, 67, "bod"), (20, 67, "y's"), (20.5, 72, "WASHED"), (21.5, 70, "it"), 22.3),
    L((23, 67, "and"), (23.5, 67, "a"), (24, 70, "SWAL"), (24.5, 67, "low's"), (25, 67, "un"), (25.5, 70, "DO"), (26.5, 67, "ing"), (27, 65, "the"), (27.5, 60, "STREET"), 30),
    L((32, 67, "SOME"), (32.5, 67, "bod"), (33, 67, "y's"), (33.5, 70, "MOTH"), (34, 67, "er"), (34.5, 67, "is"), (35, 72, "CALL"), (36.5, 70, "ing"), (37, 70, "a"), (37.5, 74, "NAME"), 39.1),
    L((39.5, 70, "and"), (40, 70, "it"), (40.5, 74, "IS"), (41.5, 72, "n't"), (42, 70, "MINE"), 43.1),
    L((43.5, 67, "no"), (44, 67, "it"), (44.5, 70, "IS"), (45.5, 69, "n't"), (46, 65, "MINE"), 47.5),
]
# Half the words, and the thing itself answers each line: the hose, a bicycle bell, the ball going away, the gate.
VERSE2 = [
    L((-.5, 65, "the"), (0, 72, "HOSE"), (.5, 70, "is"), (1, 67, "a"), (1.5, 67, "SNAKE"), 3.1),
    L((7, 65, "there's"), (7.5, 67, "a"), (8, 70, "BEE"), (8.5, 67, "in"), (9, 67, "my"), (9.5, 74, "BELL"), 11.2),
    L((15.5, 67, "the"), (16, 72, "TREES"), (16.5, 70, "ate"), (17, 67, "our"), (17.5, 75, "BALL"), 19.2),
    L((23, 67, "and"), (23.5, 70, "the"), (24, 74, "GATE"), (24.5, 72, "says"), (25, 70, "good"), (25.5, 67, "NIGHT"), 27.4),
    L((32, 67, "SOME"), (32.5, 67, "bod"), (33, 67, "y's"), (33.5, 70, "FATH"), (34, 67, "er"), (34.5, 67, "is"), (35, 72, "CALL"), (36.5, 70, "ing"), (37, 70, "a"), (37.5, 74, "NAME"), 39.1),
    L((39.5, 70, "and"), (40, 70, "it's"), (40.5, 74, "AL"), (41.5, 72, "most"), (42, 70, "MINE"), 43.1),
    L((43.5, 67, "oh"), (44, 67, "it's"), (44.5, 70, "AL"), (45.5, 69, "most"), (46, 65, "MINE"), 47.5),
]
# Then the running stops and the lines get long.
PRE_ = [
    L((.5, 72, "BATS"), (2, 70, "are"), (2.5, 67, "SEW"), (3.5, 67, "ing"), (4, 65, "the"), (4.5, 67, "DARK"), (6, 65, "to"), (6.5, 62, "the"), (7, 63, "TREES"), 9),
    # "One more" climbs like a tune. As three short jumps ("ma-HOH, ma-HOH, ma-HOOH") it was a cartoon character winding up.
    L((9.5, 67, "one"), (10.5, 70, "MORE"), 12.3), L((13, 70, "one"), (14, 74, "MORE"), 15.6),
    L((16, 72, "HOLD"), (17.5, 70, "the"), (18, 72, "LIGHT"), (19, 70, "by"), (19.5, 69, "the"), (20, 74, "SLEEVE"), 22.8),
    L((23.5, 70, "one"), (24.5, 72, "MORE"), (25.5, 72, "one"), (26.5, 75, "MORE"), (27.5, 75, "one"), (28.5, 77, "MORE"), 30),
]
YET = L((8.5, 67, "and"), (9, 72, "NO"), (9.5, 72, "bod"), (10, 70, "y's"), (10.5, 75, "FOUND"), (11.5, 74, "me"), (12, 72, "YET"), 15.2)
SHOE = L((24.5, 67, "there's"), (25, 70, "a"), (25.5, 75, "RIV"), (26.5, 74, "er"), (27, 72, "in"), (27.5, 74, "my"), (28, 77, "SHOE"), 31.2)
JAM = L((40.5, 67, "and"), (41, 67, "the"), (41.5, 72, "SUN's"), (42, 70, "got"), (42.5, 75, "JAM"), (43.5, 74, "on"), (44, 72, "its"), (44.5, 69, "HANDS"), 47.2)
STAIRS = L((56.5, 75, "LEAVE"), (57.5, 74, "me"), (58, 72, "a"), (58.5, 77, "LIGHT"), (59.5, 74, "on"), (60, 72, "the"), (60.5, 74, "STAIRS"), (61.5, 72, "~"), 63.2)
CHORUS = [two(0), YET, two(16), SHOE, two(32), JAM, two(48), STAIRS]
CHORUS2 = [two(0), YET, two(16), L((24.5, 67, "and"), (25, 67, "the"), (25.5, 72, "SUN's"), (26, 70, "got"), (26.5, 75, "JAM"), (27.5, 74, "on"), (28, 77, "its"), (28.5, 77, "HANDS"), 31.2)]
SPRING = [
    L((24, 67, "SOME"), (25, 67, "bod"), (25.5, 67, "y's"), (26, 70, "CALL"), (27.5, 67, "ing"), (28, 65, "a"), (28.5, 67, "NAME"), 31.4),
    L((35, 65, "and"), (35.5, 67, "it's"), (36, 70, "MINE"), 40.2),
]
# After the bridge she has to come back from a long way off, so these start small and near each other.
WIND = [L((5.5, 65, "one"), (6.5, 67, "more"), 8.6), L((9.5, 67, "one"), (10.5, 69, "MORE"), (11.5, 69, "one"), (12.5, 72, "MORE"), 14.6)]
PORCH = L((40.5, 70, "and"), (41, 70, "the"), (41.5, 75, "PORCH"), (42, 74, "light"), (42.5, 79, "SAYS"), (43.5, 77, "my"), (44, 77, "NAME"), 47.2)
# The last time she goes over the top of it.
YET3 = L((8.5, 70, "and"), (9, 75, "NO"), (9.5, 75, "bod"), (10, 74, "y's"), (10.5, 79, "FOUND"), (11.5, 77, "me"), (12, 77, "YET"), 15.2)
LAST = [
    two(0), YET3, two(16), SHOE, two(32), PORCH, two(48),
    # the record is cut in half and then in quarters under one held word. (She used to stutter with it, and that was a cartoon.)
    L((56, 67, "SUP"), (58, 63, "per's"), (58.5, 67, "AL"), (63.25, 66, "most"), 63.95),
]
HOME = [
    L((0, 65, "READ"), (2.5, 62, "y"), 3.8), L((4, 67, "SUP"), (6.5, 63, "per's"), (7, 67, "AL"), (7.5, 66, "most"), 7.9), L((8, 65, "READ"), (10.5, 62, "y"), 14.5),
    L((16, 72, "OH"), (18, 70, "~"), (19, 72, "~"), (20, 75, "~"), (22, 74, "~"), (23, 72, "~"), (24, 72, "~"), (26, 70, "~"), (27, 69, "~"), (28, 70, "~"), 30.5),
]
PRE2 = [(*((t - 16, m, w) for t, m, w in row), stop - 16) for *row, stop in PRE_[3:]]
CALLED = {"sup", "per's", "al", "most", "read", "y"}
called = lambda line: {w.lower() for _, _, w in line[:-1]} <= CALLED
down = lambda lines: [row if called(row) else low([row])[0] for row in lines]  # the call stays up where it is called from
HOW = {k: down(v) for k, v in dict(verse1=VERSE1, pre1=PRE_, chorus1=CHORUS, verse2=VERSE2, pre2=PRE2, chorus2=CHORUS2, spring=SPRING, wind=WIND, last=LAST, home=HOME).items()}
TUNE = SCORE.tune(HOW)
_S = SCORE.S
# Everything stops: before the drop, on "one more" with nothing after it (twice), and for a breath before the last word.
STOPS = [(_S("open", 5), 2.5, 1.5), (_S("pre1", 7), 2, 1.5), (_S("pre2", 3), 2, 1.5), (_S("wind", 3), 3, 1)]
