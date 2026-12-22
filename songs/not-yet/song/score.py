"""Not Yet.

THE IDEA: a child is always called in on the same two falling notes ("Jo-osh!", "din-ner!"), and so do doorbells, swings and playground taunts.
The song is the answer, "Not yet!", on those same two notes, played by the street itself: there is no drum kit and no synthesiser, only recordings.

First ten seconds: a sprinkler ticks (it sets the tempo: 163, unstretched), a screen door slams on the beat, feet run, a doorbell calls.
The hook: "not YE-et", a leap up and the call. Last five: the call from far away, and at last "Coming.", on the same two notes.
The bridge: a rubber ball gets away. Every bounce lights a lamp and moves the song to the next house, a minor third up. Each house's low note is the
next one's high note, so after four houses it is home again, and the ball keeps bouncing faster."""
import numpy as np

from soundings.voice import mouth
from soundings.score import L, Score, moved

SAY = {"sprink": "ih", "ler": "er", "los": "oo", "es": "ih", "bike's": "ai", "wheel": "ee", "some": "uh", "where": "eh", "pock": "ah", "moth": "aw", "gives": "ih", "back": "ae",
       "has": "ae", "n't": "ih", "ticed": "ih", "gone": "aw", "ice": "ai", "cream's": "ee", "streets": "ee", "ver": "er", "al": "aw", "ways": "ei", "dark's": "ah", "ly": "ee",
       "knees": "ee", "coat": "oh", "trees": "ee", "house": "au", "hill": "ih", "street": "ee", "says": "eh", "looks": "uu", "who": "oo", "chalked": "aw", "light": "ai", "nev": "eh",
       "ribs": "ih", "crick": "ih", "ets": "ih", "fibs": "ih", "chin": "ih", "dy's": "ee", "call": "aw", "ro": "oh", "sie": "ee", "dan": "ae", "iel": "eh", "mar": "ah", "cus": "uh",
       "ju": "oo", "sup": "uh", "off": "aw", "time": "ai", "sto": "aw", "lights": "ai", "com": "uh", "tooth": "oo", "porch": "aw", "bath": "ae", "brush": "uh", "no": "oh", "ye": "eh", "deer": "ee",
       "down": "au", "on": "ah", "moon": "oo", "word": "er", "said": "eh", "road": "oh", "hands": "ae", "shoes": "oo", "per": "er", "ry": "ee", "good": "uu", "night": "ai", "et": "eh", "gets": "eh", "o": "oh", "try": "ai"}
mouth.SAID.update(SAY)

KEY = -3  # everything is written in C and sounds in A: a third lower the hook sits where a voice is warm instead of where it squeaks
FORM = [("open", 6), ("ride", 2), ("verse", 8), ("pre", 4), ("chorus", 16), ("coast", 2), ("verse2", 8), ("pre2", 4), ("chorus2", 12),
        ("ball", 17), ("chorus3", 12), ("climb", 8), ("home", 8)]
# plain triads; the lift comes from where the call falls on them. Three of the houses are far from C, one note away each time.
CHORDS = {
    "C": (36, [55, 60, 64, 67]), "Em": (40, [55, 59, 64, 67]), "Am": (33, [57, 60, 64, 69]), "F": (29, [57, 60, 69, 72]), "G": (31, [55, 59, 62, 67]),
    "Eb": (39, [55, 58, 63, 67]), "Gb": (30, [54, 58, 61, 66]), "A": (33, [57, 61, 64, 69])}
CHORDS = {k: (low + KEY, [m + KEY for m in mid]) for k, (low, mid) in CHORDS.items()}
HOUSES = ["C", "Eb", "Gb", "A"]
V, CH = "C C Em Em Am Am F F ", "F F C C Em Em F G  Am Am F F C C G G "
CH2 = "Am Am F F Em Em F G  C F Am G "  # the second time the same tune stands on a darker floor, and then it climbs
BARS = ("C C C C F F  C G " + V + "Am Am G G " + CH + "C C " + V + "Am Am G G " + CH2 + "C C C Eb Eb Gb Gb A C Eb A Gb Eb G G G G " + "F F C C Em Em F G  Am Am F G " + "C C Eb Eb Gb Gb A A " + "C " * 8).split()
SCORE = Score(163, FORM, BARS, CHORDS, lead=.35, tail=2.2)

# ---- verse: somebody out of breath telling you things. Three leaned-on words a line, three eighths apart, then the street answers.
TALK = lambda b, w, n=(60, 64, 64, 62, 64, 64, 62, 60), end=5.1: L((b - .5, n[0], w[0]), *((b + .5 * i, n[i + 1], w[i + 1]) for i in range(7)), b + end)
VERSE = [
    TALK(0, "the SPRINK ler is COUNT ing the LAWN.".split()),
    L((7.5, 60, "it"), (8, 64, "GETS"), (8.5, 64, "to"), (9, 67, "NINE"), (10.5, 64, "and"), (11, 62, "it"), (11.5, 64, "LOS"), (12, 62, "es"), (12.5, 62, "its"), (13, 59, "PLACE."), 14.8),
    TALK(16, "my BIKE'S ly ing DOWN like a DEER,".split(), (60, 69, 67, 64, 64, 62, 60, 57)),  # it lies down as she says it
    L((23.5, 60, "one"), (24, 65, "WHEEL"), (25, 64, "still"), (25.5, 65, "GO"), (26.5, 67, "ing"), (27, 69, "SOME"), (28.5, 65, "where."), 30.4),
]
VERSE2 = [
    L((-1, 60, "there's"), (-.5, 60, "a"), (0, 67, "MOTH"), (1, 64, "TRY"), (1.5, 64, "ing"), (2, 67, "ON"), (2.5, 64, "the"), (3, 62, "PORCH"), (4, 60, "light."), 5.8),
    L((7.5, 60, "the"), (8, 64, "SWING"), (8.5, 64, "has"), (9, 62, "n't"), (9.5, 64, "NO"), (10, 67, "ticed"), (10.5, 67, "I'm"), (11, 64, "GONE."), 14.4),
    TALK(16, "we CHALKED a whole HOUSE on the ROAD,".split(), (64, 69, 69, 67, 67, 64, 62, 60), 5.4),
    L((23.5, 60, "and"), (24, 69, "NOW"), (24.5, 69, "there's"), (25, 67, "a"), (25.5, 69, "LIGHT"), (26, 72, "in"), (26.5, 72, "the"), (27, 69, "DOOR."), 30.4),
]
PRE = lambda how, first, second: [
    L((-1, 64, "and"), (-.5, 64, "the"), (0, 69, "ICE"), (1, 67, "cream's"), (1.5, 64, how[0]), (2.5, 64, how[1]), (3, 67, "O"), (4.5, 64, "ver."), 6.7),
    L((7.5, 62, "it's"), (8, 67, first), (9, 64, second), *([] if len(how) < 3 else [(9.25, 64, how[2])]), (9.5, 62, how[0]), (10.5, 62, how[1]), (11, 67, "O"), (12.5, 62, "ver."), 13.8),
]
# ---- the hook: up to the word, and down the call
YET = lambda b, low=60, top=67, land=64: L((b - .5, low, "not"), (b, top, "YET"), (b + 1.5, land, "~"), (b + 3, low, "not"), (b + 3.5, top, "YET"), (b + 5, land, "~"), b + 6.9)
YET2 = lambda b: L((b - .5, 60, "not"), (b, 67, "YET"), (b + 1.5, 64, "~"), (b + 3, 64, "not"), (b + 3.5, 71, "YET"), (b + 5, 67, "~"), b + 6.9)
UP = lambda last: L((7.5, 60, "the"), (8, 67, "DARK'S"), (9, 64, "on"), (9.5, 62, "ly"), (10, 64, "UP"), (11, 62, "to"), (11.5, 60, "my"), (12, 60, last), 14.7)
WHY = lambda w: L((23.5, 64, w[0]), (24, 69, w[1]), (25, 67, w[2]), (25.5, 65, w[3]), (26, 69, w[4]), (27, 67, w[5]), (27.5, 64, w[6]), (28, 62, w[7]), 30.8)
MORE = [
    L((32, 69, "ONE"), (32.5, 67, "more"), (33, 72, "HOUSE,"), (34, 69, "ONE"), (34.5, 67, "more"), (35, 72, "HILL,"), (36, 69, "one"), (36.5, 67, "more"), (37, 72, "STREET"), (39.5, 72, "O"), (41, 69, "ver."), 44.2),
    L((48, 60, "ONE"), (48.5, 62, "more"), (49, 64, "HOUSE,"), (50, 62, "ONE"), (50.5, 64, "more"), (51, 67, "HILL,"), (52, 64, "one"), (52.5, 67, "more"), (53, 72, "STREET"), (55.5, 74, "O"), (57, 71, "ver."), 60.6),
]
# the second chorus never gets to "over": it goes on asking, a step higher each time, and the ball takes the end of the sentence. The third chorus finishes it.
ASK = [
    L((32, 60, "ONE"), (32.5, 62, "more"), (33, 64, "HOUSE,"), (34, 62, "ONE"), (34.5, 64, "more"), (35, 67, "HILL,"), (36, 60, "one"), (36.5, 62, "more"), (37, 65, "STREET,"), (38, 65, "one"), (38.5, 67, "more"), (39, 69, "HOUSE,"), 39.9),
    L((40, 64, "ONE"), (40.5, 67, "more"), (41, 69, "HILL,"), (42, 67, "ONE"), (42.5, 69, "more"), (43, 72, "STREET,"), (44, 71, "one"), (45, 74, "MORE"), 47.9)]
CHORUS = lambda last, why: [YET(0), UP(last), YET2(16), WHY(why.split()), *MORE]

# ---- the ball: bounce times are physics, not the grid. A ball keeps the same share of its speed each time, so the gaps shrink by one ratio.
# After FREE bounces a hand takes over: they go on speeding up, evenly, until there are 330 a second. That is an E, the note the hook starts on.
STILL, ROLL, KEEP, FREE = 2, 14, .885, 19  # bars of nothing first; bars it would take to stop; how much of each gap the next one keeps
BOUNCE = [STILL * 4 + ROLL * 4 * (1 - KEEP ** n) for n in range(FREE)]  # beats from the start of the section
ARRIVE, LET_GO, TOP = 63.5, 66.5, 391.995 * 2 ** (KEY / 12) * 60 / 163  # beat where it becomes the note, beat where it stops, bounces a beat by then
_b, _r = BOUNCE[-1], 1 / (BOUNCE[-1] - BOUNCE[-2])
_grow = np.log(TOP / _r) / (ARRIVE - _b)
while BOUNCE[-1] < LET_GO:
    BOUNCE.append(BOUNCE[-1] + 1 / (_r * np.exp(_grow * min(BOUNCE[-1] - _b, ARRIVE - _b))))
CALLS = "RO sie|DAN iel|MAR cus|JUNE ~|SUP per|SHOES off|WASH hands|BATH time|BRUSH teeth|STO ry|GOOD night|LIGHTS out".split("|")
LADDER = [(67, 64), (70, 67), (73, 70), (76, 73)]
BALL = []
for i, w in enumerate(CALLS):
    a, gap = BOUNCE[i], BOUNCE[i + 1] - BOUNCE[i]
    (one, two), (p, q) = w.split(), LADDER[i % 4]
    BALL.append(L((a, p, one), (a + min(1.5, gap * .42), q, two + "."), a + min(4.4, gap * .9)))
CLIMB = [  # four houses, and nobody says it the same way twice: sung, sung higher, chanted, and then once, slowly
    YET(0), YET(8, 63, 70, 67),
    L((15.5, 54, "not"), (16, 61, "YET,"), (17, 54, "not"), (17.5, 61, "YET,"), (18.5, 54, "not"), (19, 61, "YET,"), (20, 54, "not"), (20.5, 61, "YET"), (21.5, 58, "~"), 22.9),
    L((23.5, 57, "not"), (24, 64, "YET"), (27, 61, "~"), 31.6)]
COMING = (18, 19.5)
HOME = [L((COMING[0], 67, "COM"), (COMING[1], 64, "ing."), 21.6)]
HOW = {
    "verse": VERSE, "pre": PRE(("TWO", "streets"), "AL", "ways"), "chorus": CHORUS("KNEES.", "the DAY left its COAT in the TREES."),
    "verse2": VERSE2, "pre2": PRE(("ONE", "street", "been"), "NEV", "er"), "chorus2": CHORUS("RIBS.", "the CRICK ets are ALL tell ing FIBS.")[:4] + ASK,
    "ball": BALL, "chorus3": CHORUS("CHIN.", "and NO bo dy's CALL ing me IN.")[:5], "climb": CLIMB, "home": HOME}
HOW = {k: [tuple((q[0], q[1] + KEY, *q[2:]) if isinstance(q, tuple) else q for q in row) for row in rows] for k, rows in HOW.items()}
TUNE = SCORE.tune(HOW)
STOPS = [(SCORE.S("pre", 3), 2.5, 1.45), (SCORE.S("pre2", 3), 2.5, 1.45)]
