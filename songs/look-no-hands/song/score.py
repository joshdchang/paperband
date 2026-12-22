"""Look, No Hands. A kid's bike at dusk with a playing card in the spokes. Fast enough, the ticks become a note, and that note is the bass.

First ten seconds: a sprinkler ticking, a bell, the card speeding up until it sings. The hook: "no hands" jumps a fifth, three times, and the claps are gone.
Bridge: she stops pedalling, the bass note falls apart into ticks, and then the hill takes hold of it. Last five: the wheel runs down and a screen door claps, once.

Alt pop: straight eighths, plain triads with G and D left ringing, bass on the root. Nothing swung, no sevenths for colour. Middle C is 60."""
from soundings.voice import mouth
from soundings.score import L, Score, moved  # noqa: F401

SAY = dict(street="ee", lights="ai", look="uu", hose="oh", gar="ah", screen="ee", claps="ae", door="aw", sha="ae", tired="ai", cor="aw", try_="ai", hands="ae", teeth="ee", sup="uh", supper="uh",
           moon="oo", yet="eh", have="ae", hav="ae", same="ei", fish="ih", ry="ee", swal="ah", lows="oh", eve="eh", shut="uh", dogs="aw", spokes="oh", care="eh", ful="uu", gate="ei", goes="oh", left="eh",
           spoons="oo", draw="aw", dy="ee", calling="aw", call="aw", small="aw", back="ae", hill="ih", only="oh", on="ah", ly="ee", down="au", come="uh", en="uh", road="oh", ev="eh", win="ih", still="ih")
SAY |= dict(here="ee", ner="er", ning="ih", per="er", **{"try": "ai"})
SAY["one's"], SAY["dy's"], SAY["wind's"], SAY["i've"], SAY["there's"], SAY["en't"], SAY["it's"] = "uh", "ee", "ih", "ai", "eh", "uh", "ih"
mouth.SAID.update(SAY)

FORM = [("open", 6), ("verse", 8), ("pre", 6), ("chorus", 16), ("turn", 4), ("verse2", 8), ("pre2", 6), ("chorus2", 16),
        ("coast", 10), ("hill", 8), ("roll", 18), ("chorus3", 8), ("last", 8), ("end", 5)]
# G and D ring on top of nearly everything, like a street you know
CHORDS = {
    "Em": (28, [55, 59, 64, 67]), "C": (36, [55, 60, 64, 67]), "D": (38, [57, 62, 66, 69]), "G/B": (35, [55, 59, 62, 67]), "Am": (33, [57, 60, 64, 69]), "Bm": (35, [54, 59, 62, 66]),
    "E": (40, [55, 59, 64, 67]), "F": (41, [57, 60, 65, 69]), "Fl": (29, [53, 57, 60, 65]), "G": (31, [55, 59, 62, 67])}
V = "Em Em C C Em Em Am D "
P = "Am Am Bm Bm C D "
CH = "C C D D E E G/B G/B C C D D E E F F "
BARS = ("Em Em Em Em Em Em " + V + P + CH + "C D E G/B " + "Em Em C C Em Em G/B G/B " + P + CH
        + "F F F F F F F F F F " + "C C Em Em Fl Fl D D " + "Am Am Am Am Bm Bm Bm Bm C C D D C C D D D D " + "C C D D E E G/B G/B " + "C C D D E E F F " + "C C C C C").split()
SLOW = .45
SCORE = Score(168, FORM, BARS, CHORDS, meter=dict(coast=2, roll=2), pace=dict(coast=(1, SLOW), hill=[SLOW, SLOW, SLOW, SLOW, .47, .51, .55, .6], roll=(.62, 1), end=.72), lead=1.1, tail=1.6)

VERSE = [
    L((-.5, 59, "the"), (0, 64, "STREET"), (1, 64, "lights"), (1.5, 62, "come"), (2, 64, "ON"), (3, 62, "when"), (3.5, 62, "I"), (4, 67, "LOOK"), (5, 66, "at"), (5.5, 64, "them,"), 7),
    L((8, 59, "there's"), (8.5, 62, "a"), (9, 67, "RIV"), (10, 64, "er"), (10.5, 62, "a"), (11, 64, "SLEEP"), (12.5, 62, "in"), (13, 62, "the"), (13.5, 64, "GAR"), (14.5, 62, "den"), (15, 60, "HOSE,"), 16.7),
    L((17.5, 59, "a"), (18, 64, "SCREEN"), (19, 62, "door"), (19.5, 67, "CLAPS."), 20.4),
    L((23, 64, "and"), (23.5, 64, "the"), (24, 69, "WIND"), (25, 67, "is"), (25.5, 67, "TRY"), (26.5, 64, "ing"), (27, 64, "my"), (27.5, 69, "SHIRT"), (29.5, 66, "ON."), 31.2)]
VERSE2 = [  # the same tune broken into shorter breaths, and a hole where the swallows sing the line instead of her
    L((-.5, 59, "the"), (0, 64, "SAME"), (1, 64, "blue"), (1.5, 67, "FISH"), 2.5),
    L((3, 62, "is"), (3.5, 62, "in"), (4, 67, "EVE"), (5, 64, "ry"), (5.5, 62, "one's"), (6.5, 66, "WIN"), (7.5, 64, "dow,"), 8.3),
    L((9.5, 62, "my"), (10, 67, "SHA"), (11, 64, "dow"), (11.5, 62, "got"), (12, 64, "TIRED"), 13.6),
    L((14.5, 62, "and"), (15, 62, "got"), (15.5, 67, "OFF"), (16.5, 64, "at"), (17, 62, "the"), (17.5, 64, "COR"), (18.5, 62, "ner,"), 19.3),
    L((24.5, 66, "the"), (25, 71, "MOON"), (26.5, 67, "has"), (27, 67, "a"), (27.5, 74, "CARD"), (28.5, 71, "in"), (29, 67, "its"), (29.5, 67, "SPOKES."), 31.4)]
LEFT = L((16, 67, "THERE"), (16.5, 67, "goes"), (17, 67, "my"), (17.5, 72, "LEFT"), (18.5, 71, "hand,"), 19.5)
RIGHT = L((20, 69, "THERE"), (20.5, 69, "goes"), (21, 69, "my"), (21.5, 74, "RIGHT."), 22.7)
PRE = [
    L((0, 67, "CARE"), (1, 64, "ful,"), (2, 64, "says"), (2.5, 64, "the"), (3, 69, "GATE."), 5.6),
    L((8, 69, "CARE"), (9, 66, "ful,"), (10, 66, "says"), (10.5, 66, "the"), (11, 71, "WALL."), 13.8), LEFT, RIGHT]

# "no hands", three times, each one a beat and a half after the last: the wheel going round against the road.
# She says it twice and lets it drop (a, over C). Then she says it again and climbs (b, over E minor). At the very end the climb goes one higher (z).
WORDS = ("LOOK,", "no", "HANDS,", "no", "HANDS,", "no", "HANDS", "~")
HOOK = dict(a=((0, 74), (2, 67), (2.5, 71), (3.5, 67), (4, 71), (5, 67), (5.5, 69), (6.5, 67)),
            b=((0, 74), (2, 62), (2.5, 67), (3.5, 67), (4, 71), (5, 71), (5.5, 74)),
            z=((0, 74), (2, 62), (2.5, 67), (3.5, 67), (4, 71), (5, 71), (5.5, 74), (6.5, 76)))


def hook(b, which, early=0):
    p = [(b + q - (early if q == 0 else 0), m, w) for (q, m), w in zip(HOOK[which], WORDS)]
    return L(p[0], b + .95), L(*p[1:], b + 7.5)


ROAD = lambda b: L((b + .5, 62, "I've"), (b + 1, 62, "got"), (b + 1.5, 62, "the"), (b + 2, 66, "WHOLE"), (b + 3, 64, "ROAD"), (b + 4.5, 62, "in"), (b + 5, 64, "my"), (b + 5.5, 66, "TEETH,"), b + 7.4)
ROAD2 = lambda b: L((b + .5, 62, "I've"), (b + 1, 62, "got"), (b + 1.5, 64, "the"), (b + 2, 69, "WHOLE"), (b + 3, 66, "ROAD"), (b + 4.5, 64, "in"), (b + 5, 66, "my"), (b + 5.5, 69, "TEETH,"), b + 7.4)
DOWN = lambda b, top=(69, 71): L((b + .5, 62, "and"), (b + 1, 62, "I"), (b + 1.5, 67, "HAV"), (b + 2.5, 66, "en't"), (b + 3, 67, "come"), (b + 3.5, top[0], "DOWN"), (b + 5, top[1], "YET."), b + 6.9)
MOON = lambda b: L((b + .5, 69, "LEAVE"), (b + 2, 66, "my"), (b + 2.5, 69, "SUP"), (b + 3.5, 66, "per"), (b + 4.5, 62, "on"), (b + 5, 62, "the"), (b + 5.5, 64, "MOON,"), (b + 6.5, 66, "~"), b + 7.5)
HIGH = lambda b: L((b + 1, 67, "I"), (b + 1.5, 69, "HAV"), (b + 2.5, 67, "en't"), (b + 3, 69, "come"), (b + 3.5, 72, "DOWN"), (b + 5, 74, "YET."), b + 7.9)
CHORUS = [*hook(0, "a"), ROAD(8), *hook(16, "b"), DOWN(24), *hook(32, "a", .5), MOON(40), *hook(48, "b"), HIGH(56)]
MOON2 = lambda b: L((b + .5, 74, "LEAVE"), (b + 2, 69, "my"), (b + 2.5, 74, "SUP"), (b + 3.5, 71, "per"), (b + 4.5, 66, "on"), (b + 5, 66, "the"), (b + 5.5, 69, "MOON,"), b + 7.5)
# the second time round she throws the supper at the moon
CHORUS2 = [*hook(0, "a"), ROAD2(8), *CHORUS[3:8], MOON2(40), *CHORUS[9:]]
CHORUS3 = [*hook(0, "a"), ROAD2(8), *hook(16, "b"), DOWN(24, (71, 74))]

HILL = [  # the top: close, quiet, nearly spoken
    L((-.5, 59, "from"), (-.25, 62, "up"), (0, 64, "HERE"), (1.25, 62, "the"), (1.5, 67, "TOWN"), (2.5, 64, "is"), (2.75, 62, "a"), (3, 64, "DRAW"), (3.5, 62, "er"), (3.75, 60, "of"), (4.25, 62, "SPOONS,"), 6.3),
    L((7.25, 62, "and"), (7.5, 67, "NO"), (8.25, 67, "bo"), (8.5, 67, "dy's"), (9, 74, "CALL"), (10, 71, "ing"), (10.5, 69, "me"), (11.25, 67, "IN."), 14),
    L((15.25, 60, "there's"), (15.5, 60, "a"), (16, 65, "HAND"), (17, 64, "in"), (17.25, 62, "the"), (17.5, 69, "SMALL"), (18.5, 67, "of"), (18.75, 65, "my"), (19.25, 67, "BACK,"), 21.8),
    L((23.25, 62, "and"), (23.5, 62, "it's"), (23.75, 69, "ON"), (24.75, 66, "ly"), (25, 64, "the"), (25.5, 66, "HILL."), 28.6)]
ROLL = [  # "careful" again, only now it is the hill talking, and it is in a hurry
    L((-1, 64, "it's"), (0, 67, "ON"), (1, 64, "ly"), (2, 64, "the"), (2.5, 69, "HILL,"), 5.4),
    L((7, 66, "it's"), (8, 69, "ON"), (9, 66, "ly"), (10, 66, "the"), (10.5, 71, "HILL,"), 13.4),
    L((16, 67, "ON"), (16.5, 67, "ly"), (17, 67, "the"), (17.5, 72, "HILL,"), 19.3),
    L((20, 69, "ON"), (20.5, 69, "ly"), (21, 69, "the"), (21.5, 74, "HILL,"), 23.3),
    moved(8, LEFT), moved(8, RIGHT)]
LAST = [*hook(0, "a", .5), MOON(8), *hook(16, "z"), HIGH(24)]
END = [L((8, 74, "LOOK"), 9.8)]
HOW = dict(verse=VERSE, pre=PRE, chorus=CHORUS, verse2=VERSE2, pre2=PRE, chorus2=CHORUS2, hill=HILL, roll=ROLL, chorus3=CHORUS3, last=LAST, end=END)
TUNE = SCORE.tune(HOW)
OHS = SCORE.tune(dict(turn=[L((0, 74, "OH"), (.75, 71, "~"), 2.4), L((4, 74, "OH"), (4.75, 69, "~"), 6.4), L((8, 74, "OH"), (8.75, 71, "~"), 10.4), L((12, 74, "OH"), (12.75, 67, "~"), 15)]))
STREET = [VERSE[0], L(*VERSE[1][:-2], (15, 62, "HOSE,"), 16)]  # the first verse again, sung by other people underneath the last chorus
UNDER = SCORE.tune(dict(last=STREET))
STOPS = [(SCORE.S("pre", 5), 2.8, 1.2), (SCORE.S("pre2", 5), 2.8, 1.2)]
