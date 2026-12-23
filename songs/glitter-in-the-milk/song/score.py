"""Glitter in the Milk. Half past four in a milking barn. Somebody walks in with last night still on them, and the one who milks, who never gets to go, asks: was it loud?

The song itself is on one page, song.txt: her words, her tune and every player, in the same columns. This file only says what the chords are and how unusual words are said.
soundings read verse shows the page as it plays; soundings score checks it before any sound."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"boots": "oo", "lay": "ei", "glit": "ih", "hm": "uh", "strang": "ei", "stran": "ei", "gers": "er", "stamp's": "ae", "fin": "ih", "ish": "ih", "ers": "er", "noon": "oo", "stamp": "ae", "hum": "uh", "bed": "eh", "here": "ee", "mor": "aw", "ry": "ee", "ery": "ee", "wipe": "ai", "comes": "uh", "oth": "uh", "peo": "ee", "ple's": "uh", "she's": "ee", "truck": "uh", "side": "ai", "drink": "ih", "loud": "au", "ask": "ae", "lis": "ih", "ten": "ih"})  # a vowel for any word the dictionary does not know, or that this song says differently: {"heron": "eh"}

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"C": (36, [55, 60, 64, 67]), "Am": (33, [57, 60, 64, 69]), "F": (29, [57, 60, 65, 69]), "G": (31, [55, 59, 62, 67]), "Dm": (38, [57, 62, 65, 69]), "Fm": (29, [56, 60, 65, 68]),
          "C/E": (28, [55, 60, 64, 67]), "Gsus": (31, [55, 60, 62, 67]), "Fmaj9": (29, [57, 60, 64, 67])}
# What the eight machines knock, nearest first: a sixteenth apart, so two beats go round once. The loud ones are 3, 3 and 2 apart. Nothing in it is wrong over any chord of the song.
ROW = [76, 67, 72, 79, 67, 72, 74, 69]
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=1.9, tail=2.5)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []  # real silence: (bar, beat, beats of nothing), e.g. (SCORE.S("lift", 1), 3, 1)
