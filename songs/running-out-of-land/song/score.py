"""Running Out of Land. Someone on a leaving boat shouts something and all she catches is her own name, so she runs along the pier after it.

The horn of the boat is an F, and so is the top of "say it again": she is trying to get up to it, and each time it is further off. The beat is her running, felt and
not heard. The chord she lives on (B flat, the land) is kept back until the hook, which steps off it and on again. "As far as the wood goes" is where everything stops.
What comes back to her across the water is only vowels, which is all this singer has: in "over the water" the people on the boat are shouting the hook, and none of it is words.

She talks in the verses, nearly on one note, and sings only when she shouts. Every syllable is placed by hand. Middle C is 60. soundings score checks it."""
from soundings.score import L, Score, moved
from soundings.voice import mouth

mouth.SAID.update({
    "you're": "aw", "al": "aw", "rea": "eh", "dy": "ee", "size": "ai", "of": "uh", "thumb": "uh", "mouth": "au", "mov": "oo", "ing": "ih", "gulls": "uh", "are": "ah", "loud": "au",
    "threw": "oo", "me": "ee", "word": "er", "it": "ih", "fell": "eh", "in": "ih", "sea": "ee", "came": "ei", "up": "uh", "stones": "oh", "as": "ae", "salt": "aw",
    "i've": "ai", "run": "uh", "far": "ah", "wood": "uu", "goes": "oh", "say": "ei", "gain": "eh", "wa": "aw", "ter's": "er", "get": "eh", "ting": "ih", "wide": "ai",
    "with": "ih", "your": "aw", "hands": "ae", "i'm": "ai", "ning": "ih", "out": "au", "land": "ae", "on": "ah", "ly": "ee", "heard": "er", "my": "ai", "name": "ei",
    "got": "ah", "coat": "oh", "rain": "ei", "still": "ih", "sleeves": "ee", "wav": "ei", "they": "ei", "won't": "oh", "come": "uh", "down": "au",
    "har": "ah", "bour": "er", "lets": "eh", "go": "oh", "its": "ih", "lights": "ai", "one": "uh", "by": "ai", "swim": "ih", "like": "ai", "know": "oh", "way": "ei",
    "tak": "ei", "off": "aw", "shoes": "oo", "was": "uh", "wait": "ei", "stay": "ei", "or": "aw", "wea": "eh", "ther": "er", "has": "ae", "un": "uh", "der": "er", "tongue": "uh",
    "so": "oh", "and": "ae", "the": "uh", "a": "uh", "is": "ih", "to": "oo", "oh": "oh"})

FORM = [("far", 3), ("harbour", 8), ("v1", 8), ("pre1", 4), ("h1", 8), ("after1", 2), ("v2", 8), ("pre2", 3), ("h2", 8), ("over the water", 8), ("bridge", 8), ("rise", 8), ("alone", 4), ("h3", 16), ("last", 6)]
# name: (lowest note, as a bass plays it; [the chord, low to high])
CHORDS = {
    "Bb": (34, [53, 58, 62, 65]), "Bb/D": (38, [53, 58, 62, 65]), "Ebmaj7": (27, [55, 58, 62, 63]), "Eb": (27, [55, 58, 63, 67]), "Gm7": (31, [53, 55, 58, 62]), "Fsus": (29, [53, 58, 60, 65]), "F": (29, [53, 57, 60, 65]),
    "Cm7": (36, [51, 55, 58, 60]), "Ebm6": (27, [51, 54, 58, 60])}
VERSE = "Ebmaj7 Ebmaj7 Gm7 Gm7 Ebmaj7 Ebmaj7 Bb/D F"
PRE = "Cm7 Cm7 Fsus F"
HOOK = "Ebmaj7 Bb Ebmaj7 Bb Gm7 F Ebmaj7 Ebmaj7"
BARS = " ".join([
    "Ebmaj7 Ebmaj7 Ebmaj7", "Ebmaj7 Ebmaj7 Gm7 Gm7 Ebmaj7 Ebmaj7 Bb/D Fsus", VERSE, PRE, HOOK, "Ebmaj7 Ebmaj7", VERSE, "Cm7 Cm7 F", HOOK,
    "Ebmaj7 Bb Gm7 F Ebmaj7 Bb Gm7 F", "Cm7 Cm7 Bb/D Bb/D Ebmaj7 Ebmaj7 Ebm6 Ebm6", "Cm7 Cm7 Ebmaj7 Ebmaj7 Gm7 Gm7 Fsus F",
    "Ebmaj7 Bb Ebmaj7 Bb", "Gm7 F Ebmaj7 Ebmaj7", "Ebmaj7 Bb Ebmaj7 Bb", "Ebmaj7 Bb Gm7 F Ebm6 Ebm6 Bb Bb", "Ebmaj7 Ebmaj7 Bb Bb Bb Bb"]).split()
SCORE = Score(148, FORM, BARS, CHORDS, lead=.3, tail=5.0)

# Three steps down and a leap: D, C, B flat, and up to the horn. The leap is what changes: a fifth, then a sixth, and once, at the very end, an octave.
# How she says each one is written too: ! cut off, < held back and then meant, _ let fall, = barely there, ^ her voice breaks. Never the same way twice running.
def SAY(top=65, long=3.05, how="   <"):
    a, b, c, d = (("" if m == " " else m) for m in how)
    return L((-.5, 62, "SAY" + a), (.5, 60, "it" + b), (1, 58, "a" + c), (1.5, top, "GAIN" + d), long)


WIDE = L((3.5, 58, "the"), (4, 62, "WA"), (4.5, 60, "ter's"), (5, 58, "GET"), (5.5, 55, "ting"), (6, 58, "WIDE_"), 6.95)
WIDER = L((4.5, 62, "WA"), (5, 60, "ter's"), (5.5, 58, "GET"), (6, 55, "ting"), (6.5, 58, "WIDE"), 7.1)
HANDS = L((3.5, 58, "say"), (4, 62, "IT!"), (4.5, 60, "with"), (5, 58, "your"), (5.5, 60, "HANDS!"), 6.6)
LAND = L((3.5, 62, "i'm"), (4, 65, "RUN"), (4.5, 62, "ning"), (5, 60, "OUT"), (5.5, 58, "of"), (6, 57, "LAND_"), 7.0)
NAME = L((.5, 58, "i"), (1, 60, "ON"), (1.5, 62, "ly"), (2, 65, "HEARD!"), (3, 62, "my"), (3.5, 67, "NAME"), (5.5, 65, "~_"), 7.1)

V1 = [
    L((-1, 60, "you're"), (-.5, 60, "al"), (0, 62, "REA"), (.5, 62, "dy"), (1, 62, "the"), (1.5, 62, "SIZE<"), (2.5, 60, "of"), (3, 58, "my"), (3.5, 60, "THUMB="), 6.4),
    L((7.5, 60, "your"), (8, 62, "MOUTH"), (9, 62, "is"), (9.5, 62, "MOV"), (10, 60, "ing!"), 10.6),
    L((11, 58, "and"), (11.5, 58, "the"), (12, 60, "GULLS!"), (13, 58, "are"), (13.5, 55, "LOUD_"), 15.0),
    # the word goes up to the note of the horn and falls down the whole scale into the water
    L((15.5, 60, "you"), (16, 62, "THREW"), (16.5, 62, "me"), (17, 62, "a"), (17.5, 65, "WORD<"), (18.5, 63, "and"), (19, 62, "it"), (19.5, 60, "FELL"), (20, 58, "in"), (20.5, 57, "the"), (21, 55, "SEA="), 23.0),
    L((23.5, 55, "it"), (24, 58, "CAME"), (24.5, 58, "up"), (25, 58, "the"), (25.5, 60, "STONES"), (27, 58, "as"), (27.5, 62, "SALT/"), (28.5, 60, "in"), (29, 58, "my"), (29.5, 60, "MOUTH<"), 31.0),
]
# The second time she is alone with the drum, and the line starts from the top instead of talking its way up.
V2 = [
    L((-1, 58, "i've"), (-.5, 60, "got"), (0, 62, "your"), (.5, 65, "COAT<"), (2.5, 62, "the"), (3, 60, "RAIN"), (4, 58, "still"), (4.5, 60, "in"), (5, 58, "it_"), 6.3),
    L((7.5, 58, "the"), (8, 62, "SLEEVES"), (9, 62, "are"), (9.5, 65, "WAV<"), (10.5, 62, "ing"), 11.2),
    L((11.5, 58, "they"), (12, 60, "won't"), (12.5, 62, "COME"), (13.5, 55, "DOWN="), 15.2),
    L((15.5, 60, "the"), (16, 62, "HAR"), (16.5, 62, "bour"), (17, 62, "lets"), (17.5, 65, "GO_"), (18.5, 63, "of"), (19, 62, "its"), (19.5, 60, "LIGHTS"), (20, 58, "one"), (20.5, 57, "by"), (21, 55, "ONE="), 23.0),
    L((23.5, 58, "and"), (24, 62, "THEY"), (24.5, 62, "swim"), (25, 60, "to"), (25.5, 62, "YOU<"), (27, 60, "like"), (27.5, 65, "THEY"), (28.5, 62, "KNOW"), (29, 60, "the"), (29.5, 60, "WAY"), 31.0),
]
PRE1 = [L((-.5, 58, "i've"), (0, 60, "RUN!"), (1, 60, "as"), (1.5, 63, "FAR<"), (2.5, 62, "as"), (3, 60, "the"), (3.5, 67, "WOOD"), (5, 65, "GOES<"), 8.4)]
PRE2 = [L((-.5, 58, "i'm"), (0, 60, "TAK"), (1, 60, "ing"), (1.5, 63, "OFF!"), (3, 62, "my"), (3.5, 67, "SHOES<"), (5.5, 65, "~"), (7.5, 67, "~"), 10.6)]
H1 = [SAY(65), WIDE, moved(8, SAY(65, 3.05, " ! =")), moved(8, HANDS), moved(16, SAY(67, 3.05, "!  <")), moved(16, LAND), moved(24, NAME)]
# The second time she doesn't finish it: a violin says that line for her.
H2 = [SAY(65, 2.4, "   !"), WIDER, moved(8, SAY(67, 3.4)), moved(16, SAY(67, 3.05, "! !_")), moved(16, LAND), moved(24, NAME)]
# She listens for the first half. Then she sings back what she is getting: no words in it.
OHS = [L((15.5, 62, "OH"), (16.5, 60, "~"), (17, 58, "~"), (17.5, 67, "OH"), (20, 65, "~"), 22.6), L((23.5, 62, "OH"), (24.5, 60, "~"), (25, 58, "~"), (25.5, 65, "OH"), (28, 62, "~"), 30.6)]
BRIDGE = [
    L((-1, 55, "was"), (-.5, 55, "it"), (0, 60, "WAIT!"), 1.6),
    L((2, 58, "was"), (2.5, 58, "it"), (3, 63, "STAY="), 5.2),
    L((7, 58, "was"), (7.5, 58, "it"), (8, 62, "ON!"), (9, 60, "ly"), (9.5, 58, "the"), (10, 60, "WEA<"), (11.5, 53, "ther="), 14.0),
    L((15.5, 55, "the"), (16, 58, "SEA"), (17.5, 58, "has"), (18, 60, "it"), (18.5, 62, "UN"), (19.5, 58, "der"), (20.5, 55, "its"), (21, 58, "TONGUE<"), (24, 60, "~"), (26, 58, "~_"), 30.0),
]
# On the beat this time, hands round her mouth.
RISE = [L((0, 58, "SAY"), (1, 58, "it"), (1.5, 60, "a"), (2, 63, "GAIN"), 6.0), L((8, 58, "SAY"), (9, 60, "it"), (9.5, 62, "a"), (10, 65, "GAIN"), 14.0), L((16, 60, "SAY"), (17, 62, "it"), (17.5, 65, "a"), (18, 67, "GAIN"), 23.0)]
# Nearly nothing behind her. The first is hardly said; on the second her voice breaks.
ALONE = [SAY(65, 2.9, "   ="), WIDER, moved(8, SAY(65, 3.05, " ! ^")), moved(8, HANDS)]
# The last time she finds the answer in what she did hear. The only place the tune goes dark, and then it lets go.
MINE = L((-.5, 62, "i"), (0, 63, "ON"), (.5, 63, "ly"), (1, 66, "HEARD!"), (2, 63, "my"), (2.5, 70, "NAME<"), (5, 66, "~"), (8, 65, "~_"), 12.5)
SOSAY = L((3, 58, "so"), (3.5, 62, "SAY"), (4.5, 60, "my"), (5, 58, "NAME="), 9.5)
# She leaves a hole after the third, for the people on the boat.
H3 = [SAY(67, 3.05, "   <"), LAND, moved(8, NAME), *(moved(16, r) for r in (SAY(65, 2.4, "!  !"), WIDER, moved(8, SAY(67)), moved(8, HANDS))), *(moved(32, r) for r in (SAY(67, 5.4, "   <"), moved(8, SAY(70, 3.05, "!  <")), moved(8, LAND), moved(16, MINE)))]
HOW = {"v1": V1, "pre1": PRE1, "h1": H1, "v2": V2, "pre2": PRE2, "h2": H2, "over the water": OHS, "bridge": BRIDGE, "rise": RISE, "alone": ALONE, "h3": H3, "last": [SOSAY]}
TUNE = SCORE.tune(HOW)
# The wood runs out: everything stops at once but the water, and "say" is left standing on its own. Only the first time. The second time it runs out a bar early.
STOPS = [(SCORE.S("pre1", 3), 2, 2)]
