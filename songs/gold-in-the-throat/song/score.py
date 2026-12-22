"""Gold in the Throat. One blackbird in one garden sings the same phrase nine times in thirty recordings. Slowed four times it is C sharp, C sharp,
A, C sharp and a long E: an A chord, in tune, at 136 beats a minute. That is the chorus. His other favourite is B, D, B, D and a high G, and that
is the part with no words. The key, the speed and the tune are his. The rest is somebody answering him.

She has two voices: high and slow when she is doing the bird, low and quick when she is herself. Verse lines run in threes across the four.
Capitals are leaned on. After a syllable: * the bird's own shake, ^ into the head voice, ! cut short, < grows, / slides up into it (everything else is struck clean), = a long note all alone: it starts as almost nothing, opens and lets go, _ let fall, \\ falls in from above.
"""
from soundings.score import L, Score, moved
from soundings.voice import mouth

# Which vowel every syllable has here, and which words close on a hum or a stop. Decided one by one, before the package learned to guess.
mouth.own(
    vowels=mouth.EARLY_VOWELS,
    said=dict(ee="leaf y dy me bees seed eels lis ear", ih="in ing it it's been still milk tis is if sing", eh="spelled pears there's there hedge wren they're ten tell neck egg ev let wea hare's", ae="back and prac have as lad an at", ah="on got knock swal stars", aw="fall all door morn oak' salt warm wa",
                   uh="a the of up scruff ward from come son ones", uu="put good", oo="oo to moon spoon root new too", er="er ter ther ders", ai="by my right night i eye side i'm like climb sky", ei="snail name face say rain gave", oh="wrote go no bo told gold throat coat oak hold whole lowed jokes soap smoke slow oh", au="out"),
    starts=[(("squ", "str", "spr", "scr"), 95, .12, 0), (("st", "sl", "sh", "sp", "sn", "sm", "sk", "sw"), 85, .16, 0), (("pl", "pr", "dr", "tr", "cl", "fl", "gr", "thr", "br", "kn"), 66, .16, 0), (("s", "z"), 70, .2, 0), (("f", "ph", "th", "ch"), 55, .34, 0),
         (("p", "t", "k", "c"), 50, .08, 0), (("b", "d", "g", "j"), 44, .16, .2), (("h",), 45, .45, 0), (("m", "n"), 46, .62, 1), (("l",), 46, .62, .7), (("w", "r", "y"), 42, .6, .6), (("v",), 42, .4, .4)],
    whole={"~": (0, 1, 0), "oh": (0, .72, 0), "one": (46, .55, .7), "you": (40, .6, .5), "hum": (50, .45, 0), "ming": (60, .75, 1), "ey": (30, .7, 0), "er's": (30, .8, 0), "y": (30, .7, 0), "once": (46, .55, .7), "ear": (0, .7, 0), "knock": (46, .62, 1), "ones": (46, .55, .7), "ev": (0, .8, 0), "er": (24, .8, 0), "ing": (24, .8, 0), "whole": (45, .45, 0), "eels": (0, .7, 0), "egg": (0, .7, 0), "out": (0, .7, 0), "all": (0, .75, 0), "eye": (0, .7, 0), "wrote": (42, .6, .6)},
    hums=set("on in been name morn rain moon hum ing sing tell'n mine milk'n ten prac'n them climb upwar'n wren stone and've come ones spoon tis'n lis'n i'm".split()),
    shuts=set("wrote back leaf put it night hedge neck right not knock egg got smoke coat throat oak root soap out like as jokes seed gold lad ward'n up scruff".split()))

FORM = [("intro", 10), ("v1", 10), ("p1", 6), ("c1", 16), ("t1", 4), ("v2", 10), ("p2", 6), ("c2", 16), ("t2", 4), ("bridge", 12), ("c3", 19), ("out", 9)]
# bass note, then the middle, low to high
CHORDS = {"A": (33, [57, 61, 64, 69]), "D": (38, [57, 62, 64, 66]), "Bm": (35, [57, 62, 64, 66]), "G": (31, [55, 59, 62, 66]), "F#m": (30, [57, 61, 64, 66]), "E": (40 - 12, [56, 59, 64, 66]), "Esus": (28, [57, 59, 64, 66]),
         "D/F#": (30, [57, 62, 64, 66]), "C#m": (37, [56, 59, 64, 68]), "Em": (28, [55, 59, 62, 64]), "A/C#": (37, [57, 61, 64, 69]), "GD": (31, [55, 59, 62, 66])}
CHO = ["D", "D", "F#m", "E", "Bm", "Bm", "F#m", "E", "G", "G", "D/F#", "E", "A", "A", "GD", "D"]
VER = ["A", "A", "F#m", "F#m", "D", "D", "Bm", "C#m", "D", "E"]
VER2 = ["A", "F#m", "D", "Bm", "G", "D", "Bm", "C#m", "D", "E"]  # it moves every bar now, under a tune that hardly does
PRE = ["Bm", "F#m", "D", "D", "Esus", "E"]
TURN = ["GD", "GD", "Em", "A"]
BARS = ["D", "D", "Bm", "G", "D", "D", "Bm", "Bm", "G", "G"] + VER + PRE + CHO + TURN + VER2 + PRE + CHO + TURN + ["D", "D", "D", "D", "Bm", "Bm", "Bm", "Bm", "G", "G", "E", "E"] + CHO[:12] + ["G", "D/F#", "Em", "A", "D", "GD", "D"] + ["A", "A", "D", "D", "A", "A", "A", "A", "A"]
SCORE = Score(136, FORM, BARS, CHORDS, lead=.4, tail=1)

# Where the words of a verse line fall, and how high. Two long syllables, then a hurry; each line has one place it is going.
ONE = [(-.375, 64), (0, 69), (1.25, 66), (1.625, 66), (2, 69), (3, 66), (3.375, 66), (3.75, 73), (4.75, 71), (5.125, 69), (5.5, 64)]
TWO = [(8.125, 64), (8.5, 73), (9.75, 71), (10.125, 69), (10.5, 71), (11.25, 69), (11.625, 66), (12, 69), (13, 66), (13.375, 64), (13.75, 61)]
SIX = [(15.25, 62), (15.625, 62), (16, 66), (17.25, 66), (17.625, 66), (18, 69), (19, 69), (19.375, 69), (19.75, 73), (20.75, 71), (21.125, 69), (21.5, 76)]


def spoken(words, notes, stop, o=0):
    return L(*[(q + o, p, w) for w, (q, p) in zip(words.split(), notes, strict=True)], stop + o)


def verse(one, two, six, run):
    return [spoken(one, ONE, 7.5), spoken(two, TWO, 15.0), spoken(six, SIX, 23.5), run]


V1 = verse("a SNAIL wrote my NAME on the BACK of a LEAF,", "the PEARS have been PRAC tis ing FALL ing all NIGHT.", "there's a DOOR in the HEDGE and a DOOR in the WREN.",
     L((24.25, 62, "I"), (24.625, 62, "put"), (25.125, 64, "my"), (25.5, 69, "EAR"), (26.25, 66, "to"), (26.625, 64, "it,"), (27.125, 64, "I"), (27.5, 64, "put"), (28, 66, "my"), (28.5, 71, "EYE"), (29.125, 68, "to"), (29.5, 66, "it,"), (30.25, 66, "I"), (30.625, 66, "put"), (31.125, 68, "my"), (31.5, 73, "WHOLE"), (32.5, 74, "FACE"), (34, 73, "~"), (34.5, 69, "~"), (35, 71, "IN."), 37.6))
# The second time she does not tell it the same way. Four low words on one note, then the moon, an octave up, for as long as she can hold it.
V2 = [L((-.375, 64, "a"), (0, 64, "HARE'S"), (.75, 64, "got"), (1.125, 64, "the"), (1.5, 76, "MOON/="), (5.75, 73, "by"), (6.125, 71, "the"), (6.5, 69, "SCRUFF"), (7.25, 66, "of"), (7.625, 64, "the"), (8, 66, "NECK."), 9.4),
      L((11.75, 66, "I"), (12.125, 71, "SWAL"), (12.75, 69, "lowed"), (13.125, 66, "a"), (13.5, 71, "SEED"), (15.125, 69, "and"), (15.5, 69, "it's"), (15.875, 74, "TELL"), (16.5, 71, "ing"), (16.875, 69, "me"), (17.25, 71, "JOKES."), 18.1),
      L((20.25, 66, "there's"), (20.625, 66, "a"), (21, 74, "KNOCK"), 21.8), L((22.875, 69, "from"), (23.25, 69, "the"), (23.625, 73, "IN"), (24.375, 71, "side"), (24.75, 69, "of"), (25.125, 71, "EV"), (25.625, 69, "er"), (25.875, 66, "y"), (26.25, 66, "EGG."), 27.5),
      L((28, 64, "I"), (28.375, 64, "gave"), (28.75, 64, "it"), (29.125, 68, "WA"), (29.75, 64, "ter,"), (30.125, 64, "I"), (30.5, 64, "gave"), (30.875, 66, "it"), (31.25, 71, "WEA"), (31.875, 69, "ther,"), (32.25, 66, "I"), (32.625, 66, "gave"), (33, 69, "it"), (33.375, 69, "the"), (33.75, 74, "WHOLE"), (34.625, 78, "SKY,/"), (36, 76, "~"), (37, 73, "~"), (37.5, 71, "TOO."), 39)]
# Somebody lower, deadpan, in the hole where the band was.
SAYS1 = [L((6.5, 66, "spelled"), (7, 69, "RIGHT."), 8.3), L((22.5, 69, "go"), (23, 73, "IN."), 24.4)]
SAYS2 = [L((8.75, 66, "let"), (9.25, 69, "GO."), 10.6), L((26.75, 69, "come"), (27.25, 73, "OUT."), 28.2)]


def pre(last):
    return [L((.5, 74, "HOLD"), (1.5, 71, "STILL."), 3.6), L((4.5, 73, "STILL"), (5.5, 69, "er."), 7.4), L(*zip((8, 9, 9.5, 10, 11, 11.5, 12, 14), (69, 69, 71, 73, 71, 69, 66, 64), last.split() + ["~"]), 15.0), L((16.5, 69, "LIS"), (17.5, 64, "ten."), 18.8)]


def hook(o, a, b, top=False, low=False, shake=False):
    """His phrase, his timing. Low: the same phrase a third down, and it comes to rest."""
    w = b.split()
    if low:
        return moved(o, L((0, 71, a), (1.5, 69, a), (3.5, 66, w[0]), (4.5, 69, w[1]), (5, 73, w[2]), (6.25, 71, "~"), 7.4))
    row = [(0, 74, a), (1.5, 73, a + "*" * shake), (3.5, 69, w[0]), (4.5, 73, w[1]), (5, 76, w[2] + "/")]
    if top:
        row += [(6.25, 78, "~")]
    return moved(o, L(*row, 7.2))


NOBODY = ["and", "NO", "bo", "dy", "TOLD", "me."]


def morning(o, words, how=""):
    n = dict(low=[61, 61, 66, 64, 61, 64, 64, 64, 66, 66, 64]).get(how, [66, 66, 71, 69, 66, 69, 69, 69, 73, 71, 68])
    return moved(o, L(*zip((7.75, 8.125, 8.5, 9.5, 10, 10.5, 11, 11.375, 11.75, 12.5, 12.875), n, [*words.split(), *NOBODY[:5], "~", NOBODY[5]]), 15.2))


def ladder(o, words):
    """Two breaths' worth in one, climbing, and it runs straight into the next one."""
    return moved(o, L(*zip((7.75, 8.125, 8.5, 9.25, 9.625, 10, 10.75, 11.125, 11.5, 12.125, 12.5, 13, 13.625, 14.125, 14.5, 15.25), (66, 69, 71, 69, 69, 73, 71, 71, 74, 73, 71, 74, 73, 71, 76, 73), [*words.split(), "and", "NO", "bo", "dy,", "NO", "bo", "dy", "TOLD", "me."]), 15.75))


def slowly(o):
    """The quick words at the bird's speed."""
    return moved(o, L((8, 74, "NO"), (9.5, 71, "bo"), (11.5, 66, "dy"), (12.5, 69, "TOLD"), (13, 71, "~"), (13.75, 69, "me."), 14.6))


def chorus(two, song, three, rain, top=False):
    soap = two == "STARS,"
    return [hook(0, "GOLD,", "in the THROAT,", shake=True), morning(0, "and it's MORN ing"), hook(16, two, "in the SOAP," if soap else "in the COAT,", low=True), morning(16, song, "low"), hook(32, three, "in the SMOKE," if soap else "in the OAK,"), ladder(32, rain),
            hook(48, "GOLD,", "in the THROAT.", top), slowly(48)]


C1 = chorus("BEES,", "and they're SING ing", "SALT,", "and it's RAIN ing all UP ward")
C2 = chorus("STARS,", "and they're SING ing", "EELS,", "and they're CLIMB ing like LAD ders", True)
# The last time, she holds the word and everybody else sings his other phrase under it. Then his phrase again, only now it does not stop on the E,
# where he always leaves it: it comes home. It is the only time in the song.
HOME = [L((48, 78, "GOLD/"), (56, 76, "~"), (60, 73, "~"), 61.6), L((62.5, 69, "in"), (63.5, 73, "the"), (64, 74, "THROAT.="), 70.2), L((71.5, 66, "and"), (71.875, 69, "NO"), (72.375, 66, "bo"), (72.75, 64, "dy"), (73.125, 66, "TOLD"), (73.75, 62, "me."), 74.9)]
C3 = C1[:6] + HOME


def ohs(o=0):
    """His other phrase."""
    return [moved(o, L((0, 71, "oh"), (1, 74, "OH"), (3, 71, "oh"), (4.5, 74, "OH"), (6, 71, "oh"), (7, 74, "~"), (8, 79, "OH"), (9.5, 78, "~"), (10, 76, "~"), (11, 74, "~"), (12, 73, "OH"), (13, 71, "~"), (13.5, 69, "~"), 15.2))]


BRIDGE = [L((2, 73, "SLOW"), (3.5, 69, "er."), 6.0), L((10, 76, "SLOW"), (11.5, 73, "as"), (12, 71, "a"), (12.5, 69, "ROOT."), 15.6), L((18.5, 66, "SAY"), (19.5, 69, "it"), (20, 71, "to"), (20.5, 73, "ME"), 23.4),
          L((26, 71, "like"), (26.5, 74, "I'M"), (28, 76, "NEW."), (32, 78, "~"), (34, 76, "~"), (36, 73, "~"), 39.0)]
OUT = [spoken("there's a DOOR in the HEDGE and a DOOR in the WREN.", SIX, 23.5, -16), hook(8, "OH", "oh oh OH")]
SAYS3 = [L((6.5, 64, "go"), (7, 69, "IN."), 8.6)]
HOW = dict(v1=V1, p1=pre("STILL as the IN side of MILK."), c1=C1, t1=ohs(), v2=V2, p2=pre("STILL as the MOON in a SPOON."), c2=C2, t2=ohs(), bridge=BRIDGE, c3=C3, out=OUT)
SAYS = dict(v1=SAYS1, v2=SAYS2, out=SAYS3)
# where she is him
HOOKS = [(k, o) for k, n in (("c1", 4), ("c2", 4), ("c3", 3)) for o in range(0, 16 * n, 16)] + [("out", 8)]
TUNE = SCORE.tune(HOW)
