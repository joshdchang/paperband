"""Running Out of Land. Someone on a leaving boat shouts something and all she catches is her own name, so she runs along the pier after it.

Everything points back at that: the beat is her feet on the planks, the boat's whistle is an A and so is the top of "say it again", each time she calls it back
she has to reach higher because the boat is further off, and the band gets wider as the water does. Verses stay on D, the land; the hook is over G, off the end of it.
What comes back to her across the water is only vowels, which is all this singer has: in "over the water" the people on the boat are shouting the hook and none of it is words.
"As far as the wood goes" is where her feet stop. Before the last chorus she takes a run at it, and jumps.
Every syllable is placed by hand. Middle C is 60. soundings score checks it."""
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
    "so": "oh", "and": "ae", "the": "uh", "a": "uh", "is": "ih", "to": "oo", "oh": "oh", "keeps": "ee", "small": "aw", "thing": "ih", "some": "uh"})

FORM = [("harbour", 8), ("v1", 8), ("pre1", 4), ("h1", 16), ("after1", 4), ("v2", 8), ("pre2", 4), ("h2", 16), ("over the water", 8), ("bridge", 8), ("rise", 8), ("run", 4), ("h3", 20), ("last", 6)]
# name: (lowest note, as a bass plays it; [the chord, low to high])
CHORDS = {
    "D": (38, [57, 62, 66, 69]), "D9": (38, [57, 62, 64, 66]), "Gmaj7": (31, [55, 59, 62, 66]), "G": (31, [55, 59, 62, 67]), "Gadd9": (31, [57, 59, 62, 67]),
    "Bm7": (35, [54, 57, 59, 62, 66]), "Asus": (33, [57, 62, 64, 69]), "A": (33, [57, 61, 64, 69]), "Em7": (28, [55, 59, 62, 64]), "Em9": (28, [55, 59, 62, 66]),
    "D/F#": (30, [57, 62, 66, 69]), "Gm6": (31, [55, 58, 62, 64]), "D/A": (33, [57, 62, 66, 69])}
VERSE = "D D9 Gmaj7 Gmaj7 Bm7 Bm7 Gmaj7 A"
PRE = "Em9 Em9 Asus A"
HOOK = "Gmaj7 D Gmaj7 D Bm7 A Gmaj7 Gmaj7"
BARS = " ".join([
    "D D9 Gmaj7 Gmaj7 D D9 Gmaj7 Asus", VERSE, PRE, HOOK, HOOK, "Gmaj7 Gmaj7 D D", VERSE, PRE, HOOK, HOOK,
    "Gmaj7 D Bm7 A Gmaj7 D Bm7 A", "Em7 Em7 D/F# D/F# Gmaj7 Gmaj7 Gm6 Gm6", "Em7 Em7 Gmaj7 Gmaj7 Bm7 Bm7 Asus A",
    "Gmaj7 D Gmaj7 D", "Bm7 A Gmaj7 Gmaj7", HOOK, "Gmaj7 D Bm7 A Gm6 Gm6 D D", "Gmaj7 Gmaj7 D D D D"]).split()
SCORE = Score(148, FORM, BARS, CHORDS, lead=.3, tail=5.0)

# Three steps down and a leap: F sharp, E, D, and up to the whistle. The leap is what changes: a fifth, then a sixth, and at the very end an octave.
SAY = lambda top=69, long=3.05: L((-.5, 66, "SAY"), (.5, 64, "it"), (1, 62, "a"), (1.5, top, "GAIN"), long)
WIDE = L((3.5, 62, "the"), (4, 66, "WA"), (4.5, 64, "ter's"), (5, 62, "GET"), (5.5, 59, "ting"), (6, 62, "WIDE"), 6.95)
HANDS = L((3.5, 62, "say"), (4, 66, "IT"), (4.5, 64, "with"), (5, 62, "your"), (5.5, 64, "HANDS"), 6.95)
LAND = L((3.5, 66, "i'm"), (4, 69, "RUN"), (4.5, 66, "ning"), (5, 64, "OUT"), (5.5, 62, "of"), (6, 61, "LAND"), 7.0)
NAME = L((.5, 62, "i"), (1, 64, "ON"), (1.5, 66, "ly"), (2, 69, "HEARD"), (3, 66, "my"), (3.5, 71, "NAME"), (5.5, 69, "~"), 7.1)
ROUND = lambda first=69, second=69, third=71, name=NAME: [SAY(first), WIDE, *(moved(8, r) for r in (SAY(second), HANDS)), *(moved(16, r) for r in (SAY(third), LAND)), moved(24, name)]

V1 = [
    L((-1, 57, "you're"), (-.5, 59, "al"), (0, 62, "REA"), (.5, 62, "dy"), (1, 61, "the"), (1.5, 66, "SIZE"), (2.5, 64, "of"), (3, 62, "my"), (3.5, 64, "THUMB"), 6.6),
    L((7.5, 62, "your"), (8, 66, "MOUTH"), (9, 64, "is"), (9.5, 62, "MOV"), (10, 59, "ing"), 10.6),
    L((11, 57, "and"), (11.5, 59, "the"), (12, 64, "GULLS"), (13, 62, "are"), (13.5, 59, "LOUD"), 15.0),
    # the word goes up to the whistle's note and falls down the whole scale into the water
    L((15.5, 62, "you"), (16, 66, "THREW"), (16.5, 64, "me"), (17, 62, "a"), (17.5, 69, "WORD"), (18.5, 66, "and"), (19, 64, "it"), (19.5, 62, "FELL"), (20, 61, "in"), (20.5, 59, "the"), (21, 57, "SEA"), 23.0),
    L((23.5, 57, "it"), (24, 59, "CAME"), (24.5, 62, "up"), (25, 62, "the"), (25.5, 64, "STONES"), (27, 62, "as"), (27.5, 66, "SALT"), (28.5, 64, "in"), (29, 62, "my"), (29.5, 64, "MOUTH"), 31.0),
]
V2 = [
    L((-1, 57, "i've"), (-.5, 59, "got"), (0, 62, "your"), (.5, 62, "COAT"), (1.5, 66, "with"), (2, 64, "the"), (2.5, 66, "RAIN"), (3.5, 64, "still"), (4, 64, "IN"), (5, 62, "it"), 6.3),
    L((7.5, 62, "the"), (8, 66, "SLEEVES"), (9, 64, "are"), (9.5, 62, "WAV"), (10, 59, "ing"), 10.6),
    L((11, 57, "they"), (11.5, 59, "won't"), (12, 64, "COME"), (13.5, 62, "DOWN"), 15.0),
    L((15.5, 62, "the"), (16, 66, "HAR"), (16.5, 64, "bour"), (17, 62, "lets"), (17.5, 69, "GO"), (18.5, 66, "of"), (19, 64, "its"), (19.5, 62, "LIGHTS"), (20, 61, "one"), (20.5, 59, "by"), (21, 57, "ONE"), 23.0),
    L((23.5, 57, "and"), (24, 59, "THEY"), (24.5, 62, "swim"), (25, 62, "to"), (25.5, 64, "YOU"), (27, 62, "like"), (27.5, 66, "THEY"), (28.5, 64, "KNOW"), (29, 62, "the"), (29.5, 64, "WAY"), 31.0),
]
PRE1 = [L((-.5, 62, "i've"), (0, 64, "RUN"), (1, 62, "as"), (1.5, 66, "FAR"), (2.5, 64, "as"), (3, 66, "the"), (3.5, 71, "WOOD"), (5, 69, "GOES"), 8.4)]
PRE2 = [L((-.5, 62, "i'm"), (0, 64, "TAK"), (1, 62, "ing"), (1.5, 66, "OFF"), (3, 66, "my"), (3.5, 71, "SHOES"), (5.5, 69, "~"), 8.6)]
# She listens for the first half. Then she sings back what she is getting: no words in it.
OHS = [L((15.5, 66, "OH"), (16.5, 64, "~"), (17, 62, "~"), (17.5, 71, "OH"), (20, 69, "~"), 22.6), L((23.5, 66, "OH"), (24.5, 64, "~"), (25, 62, "~"), (25.5, 69, "OH"), (28, 66, "~"), 30.6)]
BRIDGE = [
    L((-1, 59, "was"), (-.5, 59, "it"), (0, 66, "WAIT"), 1.6),
    L((2, 62, "was"), (2.5, 62, "it"), (3, 67, "STAY"), 5.2),
    L((7, 62, "was"), (7.5, 62, "it"), (8, 66, "ON"), (9, 64, "ly"), (9.5, 62, "the"), (10, 64, "WEA"), (11.5, 57, "ther"), 14.0),
    L((15.5, 59, "the"), (16, 62, "SEA"), (17.5, 62, "has"), (18, 64, "it"), (18.5, 66, "UN"), (19.5, 62, "der"), (20.5, 59, "its"), (21, 62, "TONGUE"), (24, 64, "~"), (26, 62, "~"), 30.0),
]
# On the beat this time, hands round her mouth.
RISE = [L((0, 62, "SAY"), (1, 62, "it"), (1.5, 64, "a"), (2, 67, "GAIN"), 6.0), L((8, 62, "SAY"), (9, 64, "it"), (9.5, 66, "a"), (10, 69, "GAIN"), 14.0), L((16, 64, "SAY"), (17, 66, "it"), (17.5, 69, "a"), (18, 71, "GAIN"), 23.0)]
RUN = [SAY(69), WIDE, moved(8, SAY(69)), moved(8, HANDS)]
# The last time she finds the answer in what she did hear. The only place the tune goes dark, and then it lets go.
MINE = L((-.5, 66, "i"), (0, 67, "ON"), (.5, 67, "ly"), (1, 70, "HEARD"), (2, 67, "my"), (2.5, 74, "NAME"), (5, 70, "~"), (8, 69, "~"), 12.5)
SOSAY = L((3, 62, "so"), (3.5, 66, "SAY"), (4.5, 64, "my"), (5, 62, "NAME"), 9.5)
H3 = [SAY(74), LAND, moved(8, NAME), *(moved(16, r) for r in ROUND(71, 71, 74)), *(moved(48, r) for r in (SAY(71), WIDE, moved(8, SAY(74)), moved(8, LAND), moved(16, MINE)))]
HOW = {"v1": V1, "pre1": PRE1, "h1": [*ROUND(), *(moved(32, r) for r in ROUND(69, 71, 71))], "v2": V2, "pre2": PRE2, "h2": [*ROUND(), *(moved(32, r) for r in ROUND(71, 71, 71))],
       "over the water": OHS, "bridge": BRIDGE, "rise": RISE, "run": RUN, "h3": H3, "last": [SOSAY]}
TUNE = SCORE.tune(HOW)
# The wood runs out: everything stops at once but the water, and "say" is left standing on its own.
STOPS = [(SCORE.S("pre1", 3), 2, 2), (SCORE.S("pre2", 3), 2, 2)]
