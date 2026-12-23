"""A Town Knocks Back. After a quarrel, lying an inch from somebody who is pretending to be asleep, I tap on the pillow for an answer; a whole town, nine miles off, answers instead and starts walking.

The song itself is on one page, song.txt: the words, the tune and every player, in the same columns. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"n't": "uh", "was": "uh", "beans": "ee", "gown": "au", "hats": "ae", "o": "oh", "peo": "ee", "ple": "uh", "ruth": "oo", "stair": "eh", "such": "uh", "tells": "eh", "that's": "ae", "their": "eh", "they've": "ei", "touched": "uh", "ty": "ee", "wipe": "ai", "learned": "er", "vow": "au", "els": "uh", "only": "oh", "pil": "ih", "wasn": "uh", "pressed": "eh", "you're": "er", "twice": "ai", "knock": "ah", "ry": "ee", "ev": "eh", "put": "uu", "shoes": "oo", "no": "oh", "a": "uh", "wake": "ei", "sleep": "ee", "nine": "ai", "miles": "ai", "inch": "ih", "an": "ae", "ah": "ah", "ee": "ee", "in": "ih", "told": "oh", "them": "eh"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"Dm7": (38, [57, 60, 62, 65]), "Bb": (34, [58, 62, 65, 69]), "F": (29, [57, 60, 65, 69]), "F/A": (33, [57, 60, 65, 69]), "C": (36, [55, 60, 64, 67]), "Csus": (36, [55, 60, 62, 67]), "Gm7": (31, [58, 62, 65, 67]),
          "Am7": (33, [55, 60, 64, 69]), "A": (33, [57, 61, 64, 69]), "Bbm": (34, [58, 61, 65, 70]), "Dm/C": (36, [57, 60, 62, 65])}
if __name__ != "__hooks__":
    SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS)
    SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []  # real silence: (bar, beat, beats of nothing)
