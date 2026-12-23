"""Still August. The first cold night of autumn, and the lake is still warm. One of them has jumped in and is calling to the one on the dock.

The song itself is on one page, song.txt. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"o": "oh", "come": "uh", "in": "ih", "still": "ih", "august": "ah", "au": "ah", "gust": "uh", "water": "ah", "wa": "ah", "ter": "er", "no": "oh", "bo": "uh", "dy's": "ee", "dy": "ee", "told": "oh", "lake": "ei",
                   "tell": "eh", "leave": "ee", "oc": "ah", "to": "oh", "ber": "er", "dock": "ah", "down": "au", "here": "ee", "un": "uh", "der": "er", "keys": "ee", "shoe": "oo", "shoes": "oo", "see": "ee", "your": "aw", "breath": "eh",
                   "from": "uh", "say": "ei", "ing": "ih", "there's": "eh", "steam": "ee", "arms": "ah", "trees": "ee", "took": "uu", "off": "aw", "eve": "eh", "ev": "eh", "ery": "ee", "thing": "ih", "and": "ae", "stand": "ae", "they're": "eh",
                   "warm": "aw", "bread": "eh", "frost": "aw", "rope": "oh", "stay": "ei", "you're": "aw", "count": "au", "three": "ee", "don't": "oh", "wet": "eh", "hair": "eh", "moon": "oo", "piece": "ee", "pie": "ee", "ces": "ih", "one": "uh", "moon's": "oo", "either": "ee", "won't": "oh", "my": "ai", "i'm": "ai", "as": "ae", "cold": "oh", "late": "ei", "nobody": "oh"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60.
CHORDS = {"Bb": (34, [50, 53, 58, 62]), "Bb/D": (38, [50, 53, 58, 65]), "Eb": (27, [51, 55, 58, 65]), "Ebm": (27, [51, 54, 58, 61]), "Gm": (31, [50, 53, 55, 58]), "F": (29, [48, 53, 57, 60]), "Fsus": (29, [48, 53, 58, 60]), "Dm": (26, [50, 53, 57, 62]),
          "Cm": (36, [51, 55, 58, 60]), "F/A": (33, [48, 53, 57, 60]), "Ab": (32, [51, 56, 60, 63]), "Gb": (30, [49, 54, 58, 61]), "C": (36, [52, 55, 58, 60]), "Eb/F": (29, [51, 55, 58, 60])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=1.55, tail=6.0)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
