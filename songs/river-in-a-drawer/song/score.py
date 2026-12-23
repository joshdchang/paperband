"""River in a Drawer. Two sisters play a clapping game that gets faster every time round, and the rule, "don't you miss me", is a rule, then a plea, then a question.

The song itself is on one page, song.txt. The page is in F#, which is G# dorian: 2 is home (G#), 6 the fifth, 7 the bright old-church sixth, 7b the dark one."""
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update({"drowned": "au", "ry": "ee", "mo": "uh", "riv": "ih", "drawer": "aw", "fed": "eh", "spoon": "oo", "tea": "ee", "wan": "ah", "ted": "ih", "drown": "au", "swim": "ih", "miss": "ih", "me": "ee", "tween": "ee", "noth": "uh", "be": "ee",
                   "sis": "ih", "but": "uh", "ton": "ih", "off": "aw", "man's": "ae", "cheek": "ee", "throat": "oh", "ferry": "eh", "fer": "eh", "laughs": "ae", "some": "uh", "float": "oh", "boat": "oh", "none": "uh", "nev": "eh",
                   "shut": "uh", "full": "uu", "mouth": "au", "taught": "aw", "shoe": "oo", "fast": "ae", "through": "oo", "said": "eh", "it's": "ih", "what": "uh", "see": "ee", "who's": "oo", "was": "uh", "then": "eh", "now": "au",
                   "hand": "ae", "hands": "ae", "right": "ai", "left": "eh", "have": "ae", "don't": "oh", "went": "eh", "ev": "eh", "ery": "ee", "time": "ai", "hear": "ee", "thing": "ih", "too": "oo", "us": "uh", "oth": "uh", "one": "uh", "put": "uu", "goes": "oh", "more": "aw", "for": "aw", "door": "aw", "had": "ae", "keep": "ee", "salt": "aw"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"Dm": (26, [57, 62, 65, 69]), "C": (24, [55, 60, 64, 67]), "Bb": (34, [53, 58, 62, 65]), "F": (29, [53, 57, 60, 65]), "G": (31, [55, 59, 62, 67]), "Am": (33, [52, 57, 60, 64]), "Gm": (31, [55, 58, 62, 67]), "A": (33, [52, 57, 61, 64])}
CHORDS = {k: (b - 6 if b > 32 else b + 6, [n - 6 for n in up]) for k, (b, up) in CHORDS.items()}  # named as in C, sounded six semitones lower, so that she can stay close and dark

# Faster every time round, and a little faster inside each round. The first section is the game before the song: its clock is in band.py.
def climb(a, z, n=8):
    return [round(a + (z - a) * i / (n - 1), 1) for i in range(n)]


BPM = dict(open=[80], fall=[88], v1=climb(88, 93), c1=climb(96, 102), v2=climb(104, 121, 7), c2=climb(121, 125), who=climb(122, 126, 6), v3=climb(128, 134), c3=climb(136, 143), c4=climb(146, 168), miss=[88, 84, 80, 80])
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.4, tail=1.6, pace={k: [b / 88 for b in v] for k, v in BPM.items()})
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
