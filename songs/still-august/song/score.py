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
CHORDS = {"C": (36, [52, 55, 60, 64]), "C/E": (40, [52, 55, 60, 67]), "F": (29, [55, 57, 60, 67]), "Fm": (29, [53, 56, 60, 63]), "Am": (33, [52, 55, 57, 60]), "G": (31, [50, 55, 59, 62]), "Gsus": (31, [50, 55, 60, 62]),
          "Dm": (38, [50, 57, 60, 62]), "G/B": (35, [50, 55, 59, 62]), "Bb": (34, [53, 58, 62, 65])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.95, tail=5.0)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
