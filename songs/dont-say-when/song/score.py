"""Don't Say When. In June the fireflies on one hillside fall into time with each other, and nobody counts them in: a burst, the dark, and then all of them at once.

The song itself is on one page, song.txt: her words, her tune and every player, in the same columns. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update({"count": "au", "ed": "eh", "us": "uh", "in": "ih", "whole": "oh", "hill": "ih", "came": "ei", "on": "ah", "say": "ei", "now": "au", "when": "eh", "feel": "ee", "hand": "ae", "sec": "eh", "ond": "uh", "counts": "au", "ry": "ee", "sleeve": "ee", "stands": "ae", "stand": "ae", "creek": "ee", "love": "uh", "still": "ih", "moun": "au", "tain's": "ih", "eyes": "ai", "shut": "uh", "sleep": "ee", "goes": "oh", "dark": "ah", "same": "ei"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"C": (36, [55, 60, 64, 67]), "C/E": (28, [55, 60, 64, 67]), "F": (29, [57, 60, 65, 69]), "G": (31, [55, 59, 62, 67]), "Gsus": (31, [55, 60, 62, 67]), "G/B": (35, [55, 59, 62, 67]),
          "Am7": (33, [55, 57, 60, 64]), "Am": (33, [57, 60, 64, 69]), "Dm7": (26, [57, 60, 62, 65]), "Em7": (28, [55, 59, 62, 64]), "D/F#": (30, [54, 57, 62, 66])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.4, tail=4.0)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []  # real silence: (bar, beat, beats of nothing), e.g. (SCORE.S("lift", 1), 3, 1)
