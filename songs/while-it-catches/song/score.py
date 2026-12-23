"""While It Catches. A frost night in an orchard: everybody runs down the rows lighting small fires under the blossom. You hold somebody's eye while the match takes, and on NIGHT the whole valley is lit.

The song itself is on one page, song.txt. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"weath": "eh", "er": "er", "night": "ai", "catch": "ae", "es": "eh", "match": "ae", "row": "oh", "run": "uh", "light": "ai", "lit": "ih", "falls": "aw", "one": "uh", "not": "ah", "warm": "aw", "trees": "ee", "a": "uh", "pri": "ih", "cots": "ah", "sun": "uh", "rise": "ai", "un": "uh", "buck": "uh", "i've": "ai", "we're": "ih", "til": "ih", "whole": "oh", "der": "er", "riv": "ih",
                   "two": "oo", "be": "ee", "low": "oh", "coat": "oh", "sleeve": "ee", "wrong": "aw", "arm": "ah", "back": "ae", "wind": "ih", "flame": "ei", "hill": "ih", "them": "eh", "face": "ei", "down": "au", "hands": "ae", "cold": "oh", "road": "oh", "white": "ai", "peach": "ee", "dawn": "aw", "birds": "er", "while": "ai", "look": "uu", "me": "ee", "at": "ae", "half": "ae", "past": "ae", "four": "aw", "black": "ae", "out": "au", "tell": "eh", "moon": "oo", "it": "ih", "can": "ae", "wait": "ei", "frost": "aw", "too": "oo", "late": "ei", "smoke": "oh", "ly": "ai", "ing": "ih", "lying": "ai", "rows": "oh", "and": "ae", "bird": "er", "up": "uh", "gold": "oh", "on": "ah", "edge": "eh", "top": "ah", "fell": "eh", "wake": "ei", "were": "er", "its": "ih", "it's": "ih"})

# Josh sings it: low A to the D over middle C. In his own recordings he is loudest and surest from C# to B flat, a half tone flat at the C# above, and gone under B (23 Dec 2026, NOTES.md)
HIS = 45  # the midi note that 1 is when he sings it
CAPO = 5  # the hands make the shapes of E with the capo on the fifth fret, so chords are called by their shapes and sound a fourth higher
# (the lowest note, as a bass plays it; [the chord, low to high]), before the capo. Middle C is 60
SHAPES = {"E": (28, [52, 56, 59, 64]), "E/G#": (32, [52, 56, 59, 64]), "A": (33, [52, 57, 61, 64]), "C#m": (37, [52, 56, 61, 64]), "B": (35, [54, 59, 63, 66]), "Bsus": (35, [52, 54, 59, 64]), "F#m": (30, [54, 57, 61, 66]),
          "F#/A#": (34, [54, 58, 61, 66]), "C": (36, [52, 55, 60, 64]), "E/B": (35, [52, 56, 59, 64])}
CHORDS = {k: (low + CAPO, [m + CAPO for m in some]) for k, (low, some) in SHAPES.items()}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=1.3, tail=3.5, middle=HIS)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
