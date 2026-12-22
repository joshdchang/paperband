"""Dog Star. Somebody whistles for a star the way you would whistle for a dog.

A band is practising behind a garage door at dusk. The door goes up. Nothing is explained; every line is something you could point at.
"Dog Star" is sung on the two notes people use to call somebody in for dinner. Its light really is eight years late.
Every syllable is placed by hand. Capitals are leaned on, and about half of those come in early, ahead of the beat. Middle C is 60.
"""
from soundings.score import L, Score
from soundings.voice import mouth

# Which vowel every syllable has here, and which words close on a hum or a stop. Decided one by one, before the package learned to guess.
# What the mouth does: first resonance, second, third; two of them when the vowel turns, which it does late.
mouth.own(
    vowels=dict(ee=[(320, 2350, 2950)], ih=[(430, 2050, 2700)], eh=[(590, 1850, 2650)], ae=[(730, 1750, 2600)], ah=[(780, 1230, 2600)], aw=[(640, 1000, 2600)], uh=[(640, 1300, 2600)], uu=[(470, 1150, 2500)], oo=[(360, 980, 2500)],
             er=[(510, 1420, 2000)], ai=[(780, 1300, 2600), (440, 2050, 2750)], ei=[(560, 1950, 2700), (380, 2250, 2850)], oh=[(580, 1020, 2550), (430, 900, 2500)], au=[(780, 1300, 2600), (480, 1000, 2500)]),
    said=dict(ee="ery street field knees creek jeans bees seen me", ih="it in its fin gers kitch driv sit ing did if", eh="her ev when sev en left", ae="shad and hands drank at that an dan", ah="gar dark star on ons off all called wall dog lot god are", aw="gone",
                   uh="a the hung un of come up stuck but some gust was from love com cov just does", uu="put looks shook foot look good", oo="to into two you moon through set'", er="burn er ter ered for'", ai="i my dry by i'm right night time like mine quiet qui light bright",
                   ei="lake saved late eight blamed stay gain name way", oh="ow road coats own bowl gold floor' door' stone both home going know only oh", au="now round mouth out au' loud"),
    starts=mouth.EARLY_STARTS,
    whole={"~": (0, 1, 0), "you": (40, .6, .5), "you're": (40, .6, .5), "years": (44, .6, .6), "of": (0, .8, 0), "eight": (0, .55, 0), "oh": (0, .6, 0), "all": (0, .7, 0), "own": (0, .8, 0), "ery": (40, .55, .4), "ow": (20, .8, 0), "ered": (40, .6, .5), "knees": (50, .62, 1), "coats": (60, .06, 0), "creek": (72, .1, 0), "kitch": (60, .06, 0),
         "called": (62, .06, 0), "come": (58, .06, 0), "cov": (62, .06, 0), "goes": (50, .14, .2), "one": (46, .55, .7)},
    hums={"hung", "down", "in", "and", "an", "on", "when", "burn", "come", "time", "gone", "home", "stone", "moon", "gain", "gan", "den", "en", "en.", "ing", "ting", "ons", "again", "from", "them", "came", "jeans", "been"} - {"en."},
    shuts={"sit", "it", "out", "lake", "put", "looks", "up", "et", "street", "drank", "shook", "stuck", "coats", "creek", "jump", "dark", "late", "eight", "right", "foot", "night", "set", "get", "look", "got", "at", "mouth", "both", "kitch", "but", "just", "gust", "off", "like", "that"})
mouth.SAID.update({"dripped": "ih", "herons": "eh", "there's": "eh", "drive": "ai", "stand": "ae", "au": "aw", "came": "ei", "door": "aw", "floor": "aw", "flew": "oo", "goes": "oh", "et": "eh", "wore": "aw", "for": "er", "pair": "eh", "ran": "ae", "got": "ah", "with": "ih", "jump": "uh", "den": "eh", "you're": "er",
             "years": "ee", "called": "aw", "wall": "aw", "all": "aw", "off": "aw", "dog": "aw", "set": "eh", "ly": "ee", "get": "eh", "ting": "ih", "ered": "er", "ting'": "ih", "star": "ah", "her": "eh", "dow": "oh", "to": "uu", "though": "oh", "ing": "ih", "en": "eh", "way": "ei"})

FORM = [("street", 6), ("riff", 4), ("v1", 16), ("p1", 8), ("c1", 14), ("t1", 4), ("v2", 8), ("p2", 4), ("c2", 14), ("ohs", 8), ("bridge", 12), ("c3", 14), ("c4", 8), ("home", 6)]
# root (as a bass plays it), third, fifth and the colour on top
CHORD = {"D": (38, [54, 57, 62, 66]), "Bm": (35, [54, 57, 62, 66]), "G": (31, [55, 59, 62, 66]), "A": (33, [57, 61, 64, 69]), "Em": (28, [55, 59, 62, 64]), "D/F#": (30, [54, 57, 62, 66]), "E": (28, [56, 59, 64, 68]), "F#": (30, [54, 58, 61, 66]), "Asus": (33, [57, 62, 64, 69])}
RF = ["D", "Bm", "G", "A"]
VE = ["D", "D", "Bm", "Bm", "G", "G", "A", "A"]
CH = ["G", "G", "D", "D", "Bm", "Bm", "A", "A", "G", "A", "Bm", "E", "G", "F#"]
BARS = (["D", "Bm", "G", "A", "D", "D"] + RF + VE + ["D", "D", "Bm", "Bm", "G", "G", "Em", "A"] + ["G", "G", "A", "A", "Bm", "E", "E", "A"] + CH + ["Bm", "Bm", "G", "A"] + VE + ["Bm", "E", "E", "A"] + CH
        + ["Bm", "G", "D", "A"] * 2 + ["G", "G", "D/F#", "D/F#", "Em", "Em", "Bm", "Bm", "G", "G", "A", "A"] + CH + RF + ["D", "Bm", "G", "A"] + ["D"] * 6)
SCORE = Score(176, FORM, BARS, CHORD, lead=.4, tail=2.0)
S, U = SCORE.S, SCORE.U


def moved(o, *row):
    return tuple((q[0] + o, *q[1:]) if isinstance(q, tuple) else q + o for q in row)


V1 = [
    L((-.5, 62, "I"), (0, 66, "HUNG"), (1, 66, "my"), (1.5, 69, "SHAD"), (2.5, 66, "ow"), (3, 66, "OUT"), (4.25, 64, "to"), (4.5, 62, "DRY."), 6.6),
    L((7.5, 62, "it"), (8, 66, "DRIPPED"), (9, 66, "a"), (9.5, 69, "LAKE"), (10.5, 66, "in"), (11, 64, "the"), (11.5, 62, "ROAD."), 14.4),
    L((15, 62, "now"), (15.5, 62, "there's"), (16, 67, "HER"), (16.5, 67, "ons"), (17, 66, "in"), (17.5, 64, "the"), (18, 66, "DRIVE"), (19.5, 62, "way"), 21.0),
    L((22, 62, "STAND"), (22.75, 62, "ing"), (23.25, 62, "a"), (23.5, 67, "ROUND"), (25, 66, "like"), (25.5, 64, "COATS."), (27, 61, "~"), 29.6),
    L((31.5, 66, "AU"), (32.25, 66, "gust"), (33, 66, "came"), (33.5, 69, "IN"), (34.5, 66, "on"), (35, 66, "its"), (35.5, 69, "HANDS"), (36.5, 66, "and"), (37, 66, "KNEES"), 38.9),
    L((39.5, 62, "and"), (40, 66, "DRANK"), (41, 66, "the"), (41.5, 69, "BOWL"), (42.5, 66, "by"), (43, 64, "the"), (43.5, 62, "DOOR."), 46.4),
    L((47.5, 62, "it"), (48, 67, "SHOOK,"), (49, 67, "and"), (49.5, 71, "ALL"), (50.5, 69, "the"), (51, 71, "GOLD"), (52, 69, "flew"), (52.5, 67, "OFF"), 54.6),
    L((55.5, 64, "and"), (56, 67, "STUCK"), (57, 67, "to"), (57.5, 66, "the"), (58, 67, "KITCH"), (58.75, 67, "en"), (59.5, 69, "FLOOR."), 62.8),
]
CALL = [L((15.5, 69, "I"), (16, 71, "PUT"), (17, 71, "two"), (17.5, 74, "FIN"), (18.5, 73, "gers"), (19, 71, "in"), (19.5, 69, "my"), (20, 71, "MOUTH"), 23.6)]
PRE = [
    L((0, 67, "EV"), (.5, 67, "ery"), (1, 71, "DOG"), (2, 69, "on"), (2.5, 67, "the"), (3, 71, "STREET"), (4, 69, "goes"), (4.5, 67, "QUI"), (5.5, 66, "et,"), 7.2),
    L((8, 69, "EV"), (8.5, 69, "ery"), (9, 73, "STONE"), (10, 71, "in"), (10.5, 69, "the"), (11, 73, "FIELD"), (12, 71, "looks"), (12.5, 69, "UP."), 15.0),
] + CALL


def chorus(last=False):
    """The call, something quick, the call again, a held breath. Then the fact, then the three orders."""
    call = lambda o, a, b: [moved(o, (0, 74, "DOG"), (1.5, 71, "STAR!"), 3.4), moved(o, (4, 74, "DOG"), (5.5, a, "STAR!"), 7.6 if not b else b)]
    return [*call(0, 69, 0),
            L((8, 66, "JUMP"), (9, 66, "the"), (9.5, 69, "DARK"), (10.5, 66, "like"), (11, 66, "a"), (11.5, 69, "GAR"), (12.5, 66, "den"), (13, 62, "WALL."), 15.4),
            *call(16, 66, 7.1),
            L((23.5, 69, "COME"), (24.5, 69, "when"), (25, 71, "you're"), (25.5, 73, "CALLED."), 30.6),
            L((31.5, 71, "you're"), (32, 74, "EIGHT"), (33, 74, "years"), (33.5, 74, "LATE"), (34.5, 71, "and"), (35, 71, "you're"), (35.5, 73, "RIGHT"), (36.5, 71, "on"), (37, 69, "TIME."), 39.1),
            L((39.5, 66, "I"), (40, 69, "SAVED"), (41, 69, "you"), (41.5, 66, "the"), (42, 71, "FOOT"), (43, 69, "of"), (43.5, 69, "the"), (44, 68, "NIGHT."), 47.2),
            L((48, 71, "SIT."), 49.5), L((52, 70, "STAY."), 54.4),
            L((56, 74, "BURN."), 63.2 if last else 62.2)]


V2 = [
    L((-.5, 62, "I"), (0, 66, "WORE"), (1, 66, "the"), (1.5, 69, "CREEK"), (2.5, 66, "for"), (3, 66, "a"), (3.5, 66, "PAIR"), (4.5, 64, "of"), (5, 62, "JEANS."), 6.9),
    L((7.5, 62, "it"), (8, 66, "RAN"), (9, 66, "at"), (9.5, 69, "BOTH"), (10.5, 66, "of"), (11, 64, "the"), (11.5, 62, "KNEES."), 14.4),
    L((15.5, 62, "the"), (16, 67, "MOON"), (17, 67, "got"), (17.5, 71, "IN"), (18.25, 67, "to"), (18.5, 66, "the"), (19, 67, "BUT"), (19.75, 66, "ter"), (20.25, 64, "a"), (20.5, 62, "GAIN"), 22.8),
    L((23.5, 62, "and"), (24, 64, "BLAMED"), (25, 64, "it"), (25.5, 69, "ALL"), (26.5, 66, "on"), (27, 66, "the"), (27.5, 64, "BEES."), 30.8),
]
_oh = lambda o: moved(o, (0, 78, "OH"), (1.5, 74, "oh"), (3, 78, "OH"), (4, 74, "~"), (5.5, 71, "oh"), 7.3)
_ah = lambda o: moved(o, (7.5, 69, "oh"), (8, 74, "OH"), (9.5, 71, "oh"), (11, 69, "OH"), (12.5, 71, "~"), 14.8)
OHS = [_ah(0), _oh(16), _ah(16)]
BRIDGE = [
    L((.5, 62, "you"), (1, 62, "set"), (1.5, 66, "OUT"), (2.5, 64, "when"), (3, 62, "I"), (3.5, 62, "was"), (4, 66, "SEV"), (5.5, 62, "en."), 7.4),
    L((8.5, 62, "you're"), (9, 64, "ON"), (10, 62, "ly"), (10.5, 62, "just"), (11.5, 69, "GET"), (12.5, 66, "ting"), (13, 66, "IN."), 15.2),
    L((16.5, 67, "LOOK"), (17.5, 66, "at"), (18, 67, "YOU,"), 20.4),
    L((21.5, 67, "all"), (22, 71, "COV"), (23, 69, "ered"), (23.5, 67, "in"), (24, 66, "DARK."), (26, 64, "~"), 28.4),
    L((31, 66, "come"), (32, 71, "IN,"), 34.4), L((35, 67, "come"), (36, 71, "IN,"), 38.4), L((39, 69, "come"), (40, 73, "IN,"), 42.4), L((43, 71, "come"), (44, 76, "IN!"), 46.9),
]
C4 = [L((8, 71, "COME"), (9.5, 69, "when"), (10.5, 71, "you're"), (11.5, 73, "CALLED!"), 15.0), moved(16, (0, 74, "DOG"), (1.5, 71, "STAR!"), 3.4), moved(16, (4, 74, "DOG"), (5.5, 71, "STAR!"), 7.4), L((24, 71, "SIT."), 25.5), L((28, 73, "STAY."), 30.0)]
# Everybody else in the garage. They are already shouting while the last word is still being held.
_star = lambda o: [moved(o, (0, 74, "DOG"), (1.5, 71, "STAR!"), 3.4), moved(o, (4, 74, "DOG"), (5.5, 71, "STAR!"), 7.4)]
GANG = dict(c1=[r for r in chorus() if r[0][2] in ("SIT.", "STAY.")], c2=[r for r in chorus() if r[0][2] in ("DOG", "SIT.", "STAY.", "BURN.")], ohs=[_oh(0), _ah(0), _oh(16), _ah(16)],
            bridge=BRIDGE[-3:], c3=[r for r in chorus() if r[0][2] in ("DOG", "COME", "SIT.", "STAY.", "BURN.")], c4=_star(0) + _star(16) + [C4[0], *C4[-2:]])
HOW = dict(v1=V1, p1=PRE, c1=chorus(), v2=V2, p2=[moved(-16, *CALL[0])], c2=chorus(), ohs=OHS, bridge=BRIDGE, c3=chorus(True), c4=C4)


TUNE = SCORE.tune(HOW)
# The call, played by a guitar that can't stand still: three, three, two.
RIFF = [(0, 74, 1.5), (1.5, 71, 1.5), (3, 74, 1), (4, 71, 1.5), (5.5, 69, 1.5), (7, 66, 1), (8, 67, 1.5), (9.5, 69, 1.5), (11, 71, 1), (12, 73, 1.5), (13.5, 71, .5), (14, 69, 2)]
