"""One, Two, Three, Nobody. The kitchen clock has lost its fourth tick, so nobody in the house can finish counting until Four comes home.

Where it is heard: the opening tune is three notes and a hole. In the verses the band leaves the fourth beat alone. Every verse ends "one, two,
three" and the chorus lands on the word FOUR. At the very end she counts three and the clock says the last one.
Alt pop: straight, quick, bright; no swing, no sevenths, nothing brushed. Middle C is 60."""
from paperband.voice import mouth
from paperband.score import L, Score, moved  # noqa: F401

SAY = {"lit": "ih", "bo": "uh", "ket": "eh", "tle": "uh", "ery": "ee", "ev": "eh", "dow": "oh", "shook": "uu", "hummed": "uh", "pear": "eh", "danced": "ae", "stove": "oh", "drawer": "aw", "stood": "uu", "took": "uu"}
mouth.SAID.update(SAY)

FORM = [("open", 2), ("v1", 8), ("c1", 8), ("v2", 6), ("c2", 8), ("bridge", 4), ("c3", 8), ("tag", 4), ("end", 1)]
CHORDS = {"F": (29, [60, 65, 69]), "Eb": (27, [58, 63, 67]), "Bb": (34, [58, 62, 65]), "C": (36, [60, 64, 67]), "Dm": (38, [57, 62, 65])}
V, V2, C = "F Eb Bb F F Eb Bb C ", "Bb F Eb Eb Bb C ", "Bb F C Dm Bb F C F "
BARS = ("F Eb " + V + C + V2 + C + "Dm Bb F C " + C[:-2] + "C F Eb Bb F F").split()
SCORE = Score(140, FORM, BARS, CHORDS, lead=.15, tail=1.0)

COUNT = L((0, 65, "ONE,"), (1, 69, "two,"), (2, 67, "THREE,"), 2.85)
NOBODY = L((4.5, 67, "and"), (5, 72, "NO"), (5.5, 70, "bo"), (6, 67, "dy."), 7.2)
COUNT_UP = L((29, 67, "ONE,"), (30, 69, "TWO,"), (31, 72, "THREE,"), 31.9)
verse = lambda a, b, c: [COUNT, NOBODY, a, b, c, COUNT_UP]
V1 = verse(
    L((7.5, 62, "the"), (8, 65, "CLOCK"), (8.5, 65, "has"), (9, 67, "a"), (9.5, 70, "STONE"), (10.5, 69, "in"), (11, 67, "its"), (11.5, 69, "SHOE."), 14.4),
    L((15.5, 65, "it"), (16, 69, "LIMPS"), (16.5, 69, "down"), (17, 67, "the"), (17.5, 69, "HALL"), (19, 65, "with"), (19.5, 67, "its"), (20, 70, "HAT"), (20.5, 70, "in"),
      (21, 67, "its"), (21.5, 67, "HAND"), 23.4),
    L((24.5, 62, "and"), (25, 65, "it"), (25.5, 70, "LOOKS"), (26, 69, "in"), (26.5, 67, "on"), (27, 70, "YOU."), 28.4))
# The second verse doesn't stop to count: it goes straight to looking, higher up, and the house calls back "nobody".
V2 = [
    L((-.5, 65, "I"), (0, 70, "LOOKED"), (.5, 70, "in"), (1, 72, "the"), (1.5, 74, "BREAD"), (2.5, 72, "and"), (3, 70, "the"), (3.5, 72, "DRAWER."), 4.8),
    L((7.5, 67, "I"), (8, 70, "PUT"), (8.5, 70, "out"), (9, 72, "some"), (9.5, 75, "MILK"), (11, 70, "in"), (11.5, 70, "the"), (12, 72, "LID"), (12.5, 70, "of"), (13, 70, "a"), (13.5, 67, "JAR"), 14.4),
    L((16.5, 65, "and"), (17, 67, "I"), (17.5, 70, "LEFT"), (18, 70, "it"), (18.5, 72, "the"), (19, 74, "DOOR."), 20.4),
    moved(-8, COUNT_UP)]


def chorus(one, two, three, four, five, six):
    """Two halves with the same bones. Each argument is the words of one line."""
    def line(words, *notes, stop):
        assert len(words.split()) == len(notes), words
        return L(*((q, p, w) for (q, p), w in zip(notes, words.split())), stop)
    return [
        line(one, (0, 74), (1.5, 72), (2, 70), (4, 72), (4.5, 72), (5, 70), (5.5, 69), stop=7.2),
        line(two, (7.5, 67), (8, 72), (8.5, 72), (9, 74), (9.5, 76), (10.5, 72), stop=11.3),
        line(three, (11.5, 69), (12, 74), (12.5, 72), (13, 69), (13.5, 74), stop=15.4),
        line(four, (16, 77), (17.5, 74), (18, 72), (18.5, 74), (20, 72), (20.5, 72), (21, 74), (21.5, 72), stop=22.7),
        line(five, (23, 67), (23.5, 67), (24, 72), (24.5, 74), (25, 76), stop=27.2),
        six]


MOVED = L((27.5, 72, "and"), (28, 72, "NO"), (28.5, 74, "bo"), (29, 72, "dy"), (29.5, 69, "MOVED."), 31.2)
DANCED = L((27.5, 72, "and"), (28, 76, "EV"), (28.5, 74, "ery"), (29, 72, "BO"), (29.5, 74, "dy"), (30.4, 74, "~"), 31)
SNOW = ("FOUR came IN, COLD as a SPOON,", "and SAT down be TWEEN us", "and NO bo dy MOVED.", "FOUR shook the SNOW OUT of its HAIR,", "and the KET tle HUMMED,")
C1 = chorus(*SNOW, MOVED)
C2 = chorus("FOUR came HOME, GOLD as a PEAR,", "and SAT in the WIN dow", "and NO bo dy MOVED.", "THREE stood up, TWO TOOK its cold HAND,", "and one lit the STOVE,", MOVED)
C3 = chorus(*SNOW, DANCED)
HOW = dict(
    v1=V1, c1=C1, v2=V2, c2=C2, c3=C3,
    bridge=[L((0, 69, "ONE."), 3.3), L((4, 70, "TWO."), 7.3), L((8, 72, "THREE."), 14.6)],
    tag=[L((0, 77, "DANCED!"), 3.6)],
    end=[L((0, 65, "one,"), (1, 69, "two,"), (2, 67, "three."), 2.8)])
TUNE = SCORE.tune(HOW)
REPLY = SCORE.tune(dict(v2=[L((5, 72, "NO"), (5.5, 70, "bo"), (6, 69, "dy!"), 7.2), L((14.5, 70, "NO"), (15, 70, "bo"), (15.5, 67, "dy!"), 16.4)]))  # the house answers
GANG = SCORE.tune(dict(tag=[L((8, 65, "ONE!"), (9, 69, "TWO!"), (10, 67, "THREE!"), (11, 72, "FOUR!"), 14)]))  # the whole house can count now
S = SCORE.S
STOPS = [(S("v1"), 3, .95), (S("bridge", 3), 3, .97), (S("end"), 0, 4)]
