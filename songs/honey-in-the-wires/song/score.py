"""Honey in the Wires. A phone is ringing in a field at night.

It rings E flat and G, and those are the first two notes of the chorus. You walk to it through long grass, and the walking is the beat.
Nothing is explained. Every line is one thing you could point at.

Every syllable is placed by hand. Capitals are leaned on. About half of the long ones wait for the beat; the others get there early, the
way people do when they mean it. Concert pitch, middle C is 60.
"""
from soundings.score import L, Score, moved
from soundings.voice import mouth

# Which vowel every syllable has here, and which words close on a hum or a stop. Decided one by one, before the package learned to guess.
mouth.own(
    vowels=mouth.EARLY_VOWELS, starts=mouth.EARLY_STARTS,
    said=dict(
        ee="y me be sleep teeth ey sleeves sea mb deer ear", ih="in is drink riv its it thing's ring ing with hill still ming if", eh="there there's left them smell es when next bell her had'", ae="and as ap at ask had match an grass",
        ah="dark on stars got wires' fox jar chard' salt'", aw="warm horse call au hall dawn walks small your yours salt or for swal once' lost", uh="hon the a does some gust come was gainst hum up thun once ples from us", uu="put",
        oo="you to shoes moon roof you've", er="er er's der were chard", ai="i my i'll side like hind time rye wires", ei="say name way rain came", oh="oh home phone snow lows stone rope", au="down out"),
    whole={"~": (0, 1, 0), "oh": (0, .72, 0), "one": (46, .55, .7), "you": (40, .6, .5), "hum": (50, .45, 0), "ming": (60, .75, 1), "ey": (30, .7, 0), "er": (30, .8, 0), "er's": (30, .8, 0), "y": (30, .7, 0), "once": (46, .55, .7), "ear": (0, .7, 0)},
    hums=set("on home down in phone stone name rain warm come came them moon dawn time hum some ing ming fun".split()),
    shuts=set("dark drink left put had got ask ap match up gust teeth gainst next rope roof sleep that it horse lost out grass".split()))

FORM = [("intro", 9), ("v1", 12), ("p1", 4), ("c1", 8), ("t1", 4), ("v2", 10), ("p2", 4), ("c2", 8), ("t2", 8), ("bridge", 12), ("c3", 16), ("t3", 4), ("out", 8)]
# bass note, then the middle, low to high. The A flat minor only ever comes just before "home".
CHORDS = {"Eb": (27, [55, 58, 63, 65]), "Cm7": (36, [55, 58, 60, 63]), "Abmaj7": (32, [56, 60, 63, 67]), "Bb": (34, [53, 58, 62, 65]), "Fm9": (29, [56, 60, 63, 65]), "Gm7": (31, [53, 58, 62, 65]),
         "Eb/G": (31, [55, 58, 63, 65]), "Bbsus": (34, [53, 58, 63, 65]), "Abm6": (32, [56, 59, 63, 65])}
CHO = ["Abmaj7", "Eb/G", "Cm7", "Bb", "Abmaj7", "Gm7", "Abm6", "Eb"]
OHS = ["Abmaj7", "Eb/G", "Cm7", "Bb"]
PRE_ = ["Fm9", "Gm7", "Abmaj7", "Bb"]
BARS = (["Abmaj7", "Abmaj7", "Cm7", "Cm7", "Abmaj7", "Eb/G", "Abm6", "Eb", "Eb"]
        + ["Eb", "Eb", "Cm7", "Cm7", "Abmaj7", "Abmaj7", "Eb/G", "Bb", "Cm7", "Gm7", "Abmaj7", "Bb"] + PRE_ + CHO + OHS
        + ["Cm7", "Cm7", "Abmaj7", "Abmaj7", "Eb/G", "Bb", "Cm7", "Gm7", "Abmaj7", "Bb"] + PRE_ + CHO + OHS * 2
        + ["Cm7", "Cm7", "Abmaj7", "Abmaj7", "Eb/G", "Bb", "Cm7", "Cm7", "Fm9", "Gm7", "Abmaj7", "Bb"] + CHO * 2 + OHS
        + ["Abmaj7", "Eb/G", "Abmaj7", "Eb", "Abmaj7", "Eb/G", "Abm6", "Eb"])
SCORE = Score(112, FORM, BARS, CHORDS, lead=.5, tail=3)

V1 = [  # the last breath ends a hair early: exactly .75 s decides whether it shakes
    L((.5, 62, "the"), (1, 67, "DARK"), (1.75, 65, "is"), (2.5, 63, "WARM"), (3.5, 62, "as"), (4, 62, "a"), (4.5, 58, "HORSE."), 6.4),
    L((8.5, 65, "the"), (9, 67, "STARS"), (10, 65, "come"), (10.5, 63, "DOWN"), (11.75, 62, "to"), (12.5, 60, "DRINK."), 14.0),
    L((15.5, 60, "I"), (16, 63, "LEFT"), (16.75, 63, "my"), (17, 65, "SHOES"), (18.25, 63, "be"), (18.5, 65, "SIDE"), (19.25, 65, "the"), (19.5, 67, "RIV"), (20.25, 65, "er"), 21.0),
    L((22, 62, "and"), (22.25, 63, "the"), (22.5, 67, "RIV"), (23.25, 65, "er"), (23.5, 63, "PUT"), (24.75, 60, "them"), (25.5, 63, "ON."), (28, 62, "~"), 29.6),
    L((31.5, 67, "AU"), (32.25, 65, "gust"), (32.5, 67, "LEFT"), (33.25, 65, "its"), (33.5, 70, "TEETH"), (34.75, 67, "in"), (35, 67, "the"), (35.5, 65, "AP"), (36.25, 62, "ples."), 37.2),
    L((38.75, 60, "a"), (39, 65, "HER"), (39.75, 62, "on"), (40.5, 67, "WALKS"), (41.25, 65, "the"), (41.5, 63, "HALL"), (43, 62, "at"), (43.5, 65, "DAWN."), (45, 62, "~"), 46.3999),
]


def pre(again=False):
    """It rings. You go toward it."""
    return [L((0, 65, "SOME"), (.5, 65, "thing's"), (1, 68, "RING"), (1.75, 65, "ing"), (2.25, 65, "in"), (2.5, 65, "the"), (3, 68, "RYE," if again else "GRASS,"), 4.1), L((4.5, 70, "RING"), (5.25, 67, "ing,"), 6.2),
            L((7.5, 67, "ASK"), (8, 67, "ing"), (8.5, 67, "for"), (8.75, 67, "the"), (9, 72, "NAME"), (10.25, 70, "I"), (10.5, 67, "HAD"), 11.3), L((11.5, 67, "when"), (11.75, 67, "I"), (12, 67, "was"), (12.5, 70, "YOURS." if again else "SMALL."), 14.25)]


def chorus(o=0, fox=False, mine=False):
    """Four things, two bars each. The long high note is the last word."""
    r = lambda *row: moved(o, row)
    if fox:
        one = r((-1, 63, "there's"), (-.5, 67, "a"), (0, 75, "FOX"), (1, 74, "~"), (1.5, 72, "be"), (2, 72, "HIND"), (3, 70, "the"), (3.5, 67, "THUN"), (4.75, 67, "der."), 5.6)
        two = r((6, 63, "there's"), (6.25, 67, "an"), (6.5, 70, "OR"), (7.5, 70, "chard"), (8, 72, "IN"), (9, 72, "the"), (9.5, 74, "STONE."), (11, 72, "~"), (11.5, 70, "~"), 13.5)
    else:
        one = r((-1, 63, "oh,"), (-.5, 67, "there's"), (0, 72, "HON"), (1.75, 72, "ey"), (2.5, 70, "in"), (3, 70, "the"), (3.5, 67, "WIRES,"), 5.6)
        two = r((6, 63, "and"), (6.25, 67, "there's"), (6.5, 70, "SNOW"), (7.5, 70, "in"), (8, 72, "SIDE"), (9, 72, "the"), (9.5, 74, "PHONE."), (11, 72, "~"), (11.5, 70, "~"), 13.5)
    three = r(*([(14.5, 67, "I'll")] if mine else []), (15, 70, "SAY"), (15.75, 70, "your" if mine else "my"), (16, 72, "NAME"), (17.5, 70, "the"), (18, 72, "WAY"), (18.75, 70, "the"), (19.5, 74, "RAIN"), (21, 72, "~"), (21.5, 70, "does."), 22.5)
    you = "you" if mine else "me"
    four = r(*([(23, 70, "I'll")] if mine else []), (23.5, 71, "CALL"), (24.5, 70, you + ","), (25, 68, "CALL"), (26, 65, you + ","), (26.5, 68, "CALL"), (27.5, 70, you), (28, 75, "HOME."), 30.8 if o == 0 else 31.8)
    return [one, two, three, four]


def ohs(o=0, up=False):
    return [moved(o, ((.5, 75, "oh"), (1, 74, "oh"), (1.5, 72, "oh"), (2.5, 70, "oh"), (3.5, 67, "OH"), 5.5)),
            moved(o, ((6, 67, "oh"), (6.5, 70, "oh"), (7, 72, "oh"), (7.5, 75, "OH"), (9.5, 74, "~"), (10, 72, "~"), (11.5, 74 if up else 70, "OH"), 14.6))]


V2 = [
    L((-.5, 60, "you've"), (-.25, 62, "got"), (0, 67, "SWAL"), (.75, 65, "lows"), (1.5, 63, "UP"), (2.25, 63, "your"), (2.5, 65, "SLEEVES."), (3.5, 63, "~"), 5.2),
    L((6.5, 60, "you"), (7, 63, "SMELL"), (7.75, 63, "like"), (8, 67, "MATCH"), (8.75, 65, "es"), (9.5, 63, "and"), (9.75, 62, "the"), (10.5, 63, "SEA."), (12, 60, "~"), 13.0),
    L((14.5, 60, "I"), (15, 63, "PUT"), (15.5, 63, "my"), (16, 67, "EAR"), (17.25, 65, "a"), (17.5, 65, "GAINST"), (18.25, 65, "the"), (18.5, 67, "HILL"), (19.25, 65, "side,"), 20.1),
    L((21.5, 60, "it"), (21.75, 62, "was"), (22, 65, "HUM"), (23, 63, "ming"), (23.5, 62, "in"), (24, 62, "its"), (24.5, 60, "SLEEP."), 27.0),
    L((30.5, 62, "the"), (31, 67, "MOON"), (32.25, 65, "came"), (32.75, 63, "IN"), (33.5, 63, "with"), (34, 65, "OUT"), (35, 63, "its"), (35.5, 65, "SHOES."), (37, 62, "~"), 38.6),
]
BRIDGE = [
    L((1, 60, "I"), (1.25, 60, "was"), (1.5, 60, "a"), (2, 63, "DEER"), (3.25, 60, "once."), 4.4),
    L((5.5, 63, "YOU"), (6.25, 62, "were"), (7, 60, "the"), (7.5, 60, "SALT."), 10.6),
    L((13, 62, "I"), (13.25, 62, "was"), (13.5, 62, "a"), (14, 67, "BELL"), (15.25, 63, "once."), 16.4),
    L((17.5, 67, "YOU"), (18.25, 65, "were"), (19, 63, "the"), (19.5, 62, "ROPE."), 23.0),
    L((25.5, 65, "NEXT"), (26, 67, "TIME"), (27, 65, "be"), (27.5, 67, "RAIN."), 30.6),
    L((33, 63, "I'll"), (33.5, 65, "BE"), (34.25, 65, "the"), (34.5, 68, "ROOF."), (35.75, 67, "~"), 38.4),
    L((41, 67, "I'll"), (41.5, 70, "BE"), (42.25, 70, "the"), (42.5, 72, "ROOF."), (43.75, 74, "~"), 45.8),
]
OUT = [L((.5, 62, "the"), (1, 67, "DARK"), (1.75, 65, "is"), (2.5, 63, "WARM"), (3.5, 62, "as"), (4, 62, "a"), (4.5, 58, "HORSE."), 6.4),
       L((8.5, 60, "the"), (9, 67, "RIV"), (9.75, 65, "er's"), (10.25, 63, "STILL"), (11.25, 63, "got"), (11.5, 62, "my"), (12, 63, "SHOES"), (13.25, 58, "on."), 15.4)]
HOW = dict(v1=V1, p1=pre(), c1=chorus(), t1=ohs(), v2=V2, p2=pre(True), c2=chorus(fox=True), t2=ohs() + ohs(16, True), bridge=BRIDGE, c3=chorus() + chorus(32, True, True), t3=ohs(0, True), out=OUT)
_g = chorus()
TAPE = [_g[0], moved(-16, _g[3])]  # what is inside the phone, first and last: line one, then line four
TAPES = (("intro", 4), ("out", 4))


def tape(where):
    name, bar = where
    return [r for _, r in SCORE.tune({name: [moved(4 * bar, r) for r in TAPE]})]


TUNE = SCORE.tune(HOW)
# What the guitars pick up from the singers when the words stop.
RIFF = [(.5, 75, .5), (1, 74, .5), (1.5, 72, 1), (2.5, 70, 1), (3.5, 67, 2.5), (6, 67, .5), (6.5, 70, .5), (7, 72, .5), (7.5, 75, 2), (9.5, 74, .5), (10, 72, 1.5), (11.5, 70, 3)]
