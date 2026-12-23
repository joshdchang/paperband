"""While It Catches. A frost night in an orchard: everybody runs down the rows lighting small fires under the blossom. You hold somebody's eye while the match takes, and on NIGHT the whole valley is lit.

The song itself is on one page, song.txt. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"weath": "eh", "er": "er", "night": "ai", "catch": "ae", "es": "eh", "match": "ae", "row": "oh", "run": "uh", "light": "ai", "lit": "ih", "falls": "aw", "one": "uh", "not": "ah", "warm": "aw", "trees": "ee", "a": "uh", "pri": "ih", "cots": "ah", "sun": "uh", "rise": "ai", "un": "uh", "buck": "uh", "i've": "ai", "we're": "ih", "til": "ih", "whole": "oh", "der": "er", "riv": "ih",
                   "two": "oo", "be": "ee", "low": "oh", "coat": "oh", "sleeve": "ee", "wrong": "aw", "arm": "ah", "back": "ae", "wind": "ih", "flame": "ei", "hill": "ih", "them": "eh", "face": "ei", "down": "au", "hands": "ae", "cold": "oh", "road": "oh", "white": "ai", "peach": "ee", "dawn": "aw", "birds": "er", "while": "ai", "look": "uu", "me": "ee", "at": "ae"})

# Shapes in G with a capo on 2. (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"A": (33, [57, 61, 64, 69]), "A/C#": (37, [57, 61, 64, 69]), "D": (38, [57, 62, 66, 69]), "F#m": (30, [57, 61, 66, 69]), "E": (28, [56, 59, 64, 68]), "E/G#": (32, [56, 59, 64, 71]), "Esus": (28, [57, 59, 64, 69]), "Bm": (35, [59, 62, 66, 69]),
          "B/D#": (39, [59, 63, 66, 69]), "F": (29, [57, 60, 65, 69]), "G": (31, [55, 59, 62, 67]), "Dm": (38, [57, 62, 65, 69]), "A/E": (28, [57, 61, 64, 69]), "Dadd9": (38, [57, 62, 64, 66]), "D/F#": (30, [57, 62, 66, 69])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.5, tail=4.0, middle=57)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
