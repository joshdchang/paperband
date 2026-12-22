"""Everybody Waves at Trains. You only hear the song in tune while you are on it: from the field it comes at you sharp, goes by, and falls.

A diesel at a crossing always blows the same thing: long, long, short, long. That is the hook. The horn says it, and she sings it back as "so long, so long".
First ten seconds: a crossing bell, that horn a long way off, a train that is the band; it reaches you and you are on it.
The bridge: the song goes past without you. The whole band drops in pitch and shrinks into the dark, and she is the one left standing in the grass.
The rails start to hum, and it comes back. Last five seconds: the horn, far away: long, long, short.

There is no synthesiser and no drum kit. Every sound is a recording from the railway or a steam whistle, the singer included (soundings/players/railway.py and soundings/voice/whistle.py).
Alt pop: straight eighths, plain triads. C major on board, D flat coming at you, B flat going away. The crossing bell is an F and belongs to all three."""
from soundings.voice import mouth
from soundings.score import L, Score, moved  # noqa: F401

SAY = {"wash": "ah", "thumb": "uh", "pin": "ih", "then": "eh", "you're": "oo", "back": "ae", "wards": "er", "ev": "eh", "ery": "ee", "bo": "uh", "dy": "ee", "thing": "ih", "i": "ai", "gets": "eh", "small": "aw", "wires": "ai", "pole": "oh", "knocks": "ah", "riv": "ih", "er": "er",
       "go": "oh", "ing": "ih", "glass": "ae", "whole": "oh", "arm": "ah", "up": "uh", "waved": "ei", "waves": "ei", "at": "ae", "trains": "ei", "so": "oh", "long": "aw", "al": "aw", "read": "eh", "y": "ee",
       "no": "oh", "your": "aw", "name": "ei", "some": "uh", "kitch": "ih", "en": "eh", "one": "uh", "sec": "eh", "ond": "uh", "yel": "eh", "low": "oh", "laugh": "ae", "moon's": "oo", "run": "uh", "ning": "ih",
       "since": "ih", "sta": "ei", "tion": "uh", "is": "ih", "n't": "ih", "e": "ee", "ven": "eh", "tired": "ai", "horse": "aw", "thinks": "ih", "called": "aw", "lev": "eh", "win": "ih", "dows": "oh",
       "ninth": "ai", "lies": "ai", "rails": "ei", "start": "ah", "hum": "uh", "town's": "au", "fold": "oh", "its": "ih", "self": "eh", "a": "uh", "way": "ei", "that": "ae", "fa": "ei", "ces": "ih", "seat": "ee",
       "oh": "oh", "got": "ah", "every": "eh", "down": "au", "know": "oh", "were": "er", "you": "oo", "grass": "ae", "dy's": "ee", "through": "oo", "face": "ei", "looks": "uu", "still": "ih", "there": "eh", "back,": "ae", "swim": "ih", "ming": "ih", "light": "ai", "been": "ih", "it": "ih"}
mouth.SAID.update(SAY)

FORM = [("open", 4), ("verse", 8), ("pre", 4), ("chorus", 12), ("turn", 4), ("verse2", 8), ("pre2", 4), ("chorus2", 12), ("post", 4),
        ("fall", 5), ("field", 10), ("near", 6), ("chorus3", 12), ("last", 8), ("away", 6), ("end", 3)]
# on board: C. Middle C is 60. name: (lowest note as the bass plays it, [the chord])
CHORDS = {
    "C": (36, [55, 60, 64, 67]), "C/E": (40, [55, 60, 64, 67]), "Am": (33, [57, 60, 64, 69]), "F": (29, [53, 57, 60, 69]), "G": (31, [55, 59, 62, 67]), "Dm": (38, [57, 62, 65, 69]), "Fm": (29, [53, 56, 60, 68]),
    "Em": (28, [55, 59, 64, 67]),
    # the field, after it has gone by: B flat
    "Bb": (34, [58, 62, 65, 70]), "Gmin": (31, [55, 58, 62, 67]), "Eb": (39, [55, 58, 63, 67]), "F5": (41, [53, 60, 65, 72]),
    # coming at you: D flat. These are the on-board chords a semitone up
    "Gb": (30, [54, 58, 61, 70]), "Db": (37, [56, 61, 65, 68]), "Bbm": (34, [58, 61, 65, 70]), "Ab": (32, [56, 60, 63, 68])}
V, P = "C C Am Am F C F G ", "Am Am F G "
CH1, CH2 = "F F C C Am Am G G Dm F F C ", "F F C C Am Am G G Dm F Fm C "
TURN = "F F Am G "
FALL, FIELD, NEAR = "Eb Eb Gmin F5 Eb ", "Bb Bb Gmin Gmin Eb Eb Bb Bb F5 F5 ", "Gb Gb Db Db Bbm Ab "
BARS = ("Db Db Gb Gb " + V + P + CH1 + TURN + V + P + CH2 + TURN + FALL + FIELD + NEAR + CH2 + TURN + "F F Am C " + "Eb Eb Gmin F5 Eb Bb " + "Bb Bb Bb").split()
SHARP, FLAT = 2 ** (1 / 12), 2 ** (-2 / 12)
PACE = dict(open=SHARP, fall=FLAT, field=FLAT, near=SHARP, away=FLAT, end=FLAT)  # a train coming at you is faster as well as higher
SCORE = Score(164, FORM, BARS, CHORDS, pace=PACE, lead=.5, tail=3.2)

# ---- on board, facing backwards: somebody telling you quickly what goes by
VERSE = [
    L((-1.5, 60, "I"), (-1, 60, "got"), (-.5, 60, "the"), (0, 64, "SEAT"), (1, 64, "that"), (1.5, 62, "FA"), (2, 60, "ces"), (2.5, 60, "BACK"), (3.5, 57, "wards"), 4.7),
    L((5, 60, "EV"), (5.5, 60, "ery"), (6, 60, "thing"), (6.5, 62, "I"), (7, 64, "KNOW"), (8, 64, "gets"), (8.5, 57, "SMALL."), 11.2),
    L((12.5, 57, "the"), (13, 60, "WIRES"), (14, 60, "go"), (14.5, 62, "UP"), (15.5, 62, "and"), (16, 65, "UP"), (17, 65, "and"), (17.5, 69, "UP"), 19.6),
    L((20, 64, "and"), (20.5, 64, "a"), (21, 67, "POLE"), (22, 64, "KNOCKS"), (22.5, 62, "them"), (23, 55, "DOWN."), 25.1),
    L((25.5, 65, "there's"), (26, 65, "a"), (26.5, 65, "RIV"), (27, 64, "er"), (27.5, 64, "SWIM"), (28, 62, "ming"), (28.5, 62, "THROUGH"), (29.5, 59, "my"), (30, 62, "FACE"), (31, 59, "in"), (31.5, 59, "the"), (32, 57, "GLASS."), 34)]
YOU = [
    L((2.5, 62, "and"), (3, 64, "YOU,"), 4.7),
    L((5, 64, "YOU"), (5.5, 62, "in"), (6, 62, "the"), (6.5, 64, "LONG"), (7.5, 60, "GRASS,"), 9.2),
    L((9.5, 62, "with"), (10, 62, "your"), (10.5, 65, "WHOLE"), (11.5, 67, "ARM"), (12.5, 69, "UP"), (13.5, 67, "~"), 14.6)]
# higher the second time, quicker to jump: "laughing" is a laugh, and the horse gets called
VERSE2 = [
    L((-1, 67, "SOME"), (-.5, 67, "bo"), (0, 67, "dy's"), (.5, 69, "KITCH"), (1.5, 67, "en,"), (2.5, 64, "ONE"), (3, 64, "SEC"), (3.5, 62, "ond"), (4, 60, "LONG,"), 5.8),
    L((6.5, 67, "YEL"), (7, 64, "low,"), (7.5, 64, "and"), (8, 69, "EV"), (8.5, 69, "ery"), (9, 67, "bo"), (9.5, 64, "dy"), (10, 72, "LAUGH"), (11, 69, "ing."), 12.4),
    L((13, 64, "the"), (13.5, 64, "MOON'S"), (14, 64, "been"), (14.5, 65, "RUN"), (15, 64, "ning"), (15.5, 65, "since"), (16, 67, "the"), (16.5, 69, "STA"), (18, 65, "tion"), 19.2),
    L((19.5, 64, "and"), (20, 64, "it"), (20.5, 67, "IS"), (21, 64, "n't"), (21.5, 64, "E"), (22, 62, "ven"), (22.5, 60, "TIRED."), 24.8),
    L((25.5, 65, "there's"), (26, 65, "a"), (26.5, 69, "HORSE"), (27.5, 67, "that"), (28, 67, "THINKS"), (29, 67, "I"), (29.5, 71, "CALLED"), (31, 67, "it,"), 32.2)]

# ---- the hook: long, long, short, long, with the arm going up on the last one
SO = lambda b, n=(62, 64, 60, 67), end=6.8: L((b, n[0], "SO"), (b + 1.5, n[1], "LONG,"), (b + 3, n[2], "so"), (b + 3.5, n[3], "LONG,"), b + end)
WHOLE = [
    SO(0),
    L((7.5, 67, "EV"), (8, 67, "ery"), (8.5, 64, "bo"), (9, 62, "dy"), (9.5, 64, "WAVES"), (11, 62, "at"), (11.5, 60, "TRAINS."), 14.6),
    L((16, 62, "SO"), (17.5, 64, "LONG,"), (19, 60, "so"), (19.5, 67, "LONG,"), (21, 69, "~"), (21.5, 67, "~"), 22.9),
    L((23.5, 67, "NO"), (24, 67, "bo"), (24.5, 64, "dy"), (25, 62, "gets"), (25.5, 62, "your"), (26, 64, "NAME."), (27.5, 62, "~"), 30.4),
    SO(32, (62, 64, 60, 69)),
    L((39.5, 67, "I"), (40, 67, "WAVED"), (41, 64, "with"), (41.5, 62, "my"), (42, 64, "WHOLE"), (43.5, 60, "ARM."), 46.6),
    SO(48, (65, 67, 64, 69), end=6.5),
    L((55, 67, "I"), (55.5, 69, "was"), (56, 69, "al"), (56.5, 72, "READ"), (57.5, 69, "y"), (58, 67, "~"), (59.5, 64, "SMALL."), 62.4)]
CHORUS = [*WHOLE[:4], SO(32, (65, 67, 64, 69), end=6.5), L((39, 67, "I"), (39.5, 69, "was"), (40, 69, "al"), (40.5, 72, "READ"), (41.5, 69, "y"), (42, 67, "~"), (43.5, 64, "SMALL."), 46.4)]
SMALL2 = lambda b: L((b, 67, "I"), (b + .5, 68, "was"), (b + 1, 68, "al"), (b + 1.5, 72, "READ"), (b + 2.5, 68, "y"), (b + 3.5, 67, "~"), (b + 4.5, 64, "SMALL."), b + 7.4)
# the second time it's shorter and other things wave: the washing, and somebody getting smaller in three steps, each a step higher
CHORUS2 = [
    SO(0, (62, 64, 60, 69)),
    L((7, 64, "E"), (7.5, 64, "ven"), (8, 67, "the"), (8.5, 69, "WASH"), (9.5, 67, "ing"), (10, 67, "WAVES"), (11.5, 62, "at"), (12, 64, "TRAINS."), 14.6),
    SO(16),
    L((23, 62, "you're"), (23.5, 62, "a"), (24, 67, "THUMB,"), (25, 64, "then"), (25.5, 64, "a"), (26, 69, "PIN,"), (27, 67, "then"), (27.5, 67, "a"), (28, 71, "LIGHT."), 30.8),
    SO(32, (65, 67, 64, 69), end=6.5), SMALL2(39)]
CHORUS3 = [SO(0, (62, 64, 60, 72)), *WHOLE[1:3], L((23.5, 67, "I"), (24, 71, "WAVED"), (25, 67, "with"), (25.5, 67, "my"), (26, 69, "WHOLE"), (27.5, 71, "ARM."), 30.8), SO(32, (65, 67, 64, 69), end=6.5), SMALL2(39)]
# over everybody else's "oh", at the very end: the hook once more, and the last one goes up
LAST = [SO(16, (62, 64, 60, 69)), L((24, 64, "SO"), (25.5, 69, "LONG,"), (27, 67, "so"), (27.5, 72, "LONG,"), 31.7)]
OH = [L((0, 69, "OH,"), (1.5, 67, "OH,"), (3, 65, "oh"), (3.5, 67, "OH."), 7.4), L((8, 69, "OH,"), (9.5, 67, "OH,"), (11, 64, "oh"), (11.5, 62, "OH."), 15)]

# ---- the one in the grass. It is quiet, and she is close, and it is in the key the train left behind
FIELD_ = [  # nothing keeps time here but her, so she doesn't either
    L((1.5, 58, "e"), (2, 62, "LEV"), (2.5, 60, "en"), (3.15, 62, "YEL"), (3.55, 60, "low"), (4.4, 58, "WIN"), (5.65, 57, "dows."), 6.9),
    L((8.2, 62, "YOU"), (10.1, 60, "were"), (10.45, 58, "in"), (10.8, 58, "the"), (11.3, 65, "NINTH."), 13.6),
    L((15.75, 58, "the"), (16.25, 63, "GRASS"), (17.65, 62, "lies"), (18.45, 55, "DOWN."), 22),
    L((23.6, 58, "the"), (24.1, 62, "GRASS"), (25.4, 63, "gets"), (26, 67, "UP."), (27.6, 65, "~"), 29.6),
    L((30.5, 62, "and"), (31, 62, "the"), (31.5, 65, "RAILS"), (33, 63, "START"), (34, 62, "to"), (34.5, 65, "HUM"), 41)]
HOW = {"verse": VERSE, "pre": YOU, "chorus": CHORUS, "verse2": VERSE2, "pre2": YOU, "chorus2": CHORUS2, "field": FIELD_, "chorus3": CHORUS3, "last": LAST}
TUNE = SCORE.tune(HOW)
S = SCORE.S
# the whole band stops for the last word before each chorus; the bell gets one stroke
STOPS = [(S(k, 3), 2.5, 1.5) for k in ("pre", "pre2")]

# ---- the train itself, as the people in the field hear it: the same band, recorded at its own speed, played past them by soundings/players/passing.py
REEL_FORM = [("coming", 4), ("going", 5), ("back", 6), ("gone", 6), ("spare", 2)]
REEL = Score(164, REEL_FORM, ("C C F F " + "F F Am G F " + "F F C C Am G " + "F F Am G F C " + "C C").split(), CHORDS, lead=1.0, tail=2.0)
CALL = lambda s, name, bars: [moved(8 * i, SO(0, n)) for i, n in enumerate(bars)]
REEL_HOW = {"coming": [SO(8)], "going": [SO(0, (69, 69, 67, 69)), SO(8, (64, 64, 62, 67))], "back": [SO(0), SO(8), SO(16, (64, 64, 62, 69))], "gone": [SO(0, (69, 69, 67, 69)), SO(8, (64, 64, 62, 67)), SO(16)]}
REEL_TUNE = REEL.tune(REEL_HOW)
