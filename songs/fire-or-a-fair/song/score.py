"""Fire or a Fair. The first warm night of the year, flat country, a glow at the end of the road. Is that a fire or a fair? Either way, drive.

The song itself is on one page, song.txt. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"o": "oh", "here": "ee", "lean": "ee", "that's": "ae", "fire": "ai", "fair": "eh", "either": "ee", "ei": "ee", "ther": "er", "drive": "ai", "wheel": "ee", "roll": "oh", "nothing": "uh", "noth": "uh", "tween": "ee", "wheat": "ee", "leans": "ee", "win": "ih", "dow's": "oh", "ro": "oh", "road": "oh", "ven": "eh", "no": "oh", "tice": "ih", "glow": "oh", "miles": "ai", "grass": "ae", "coat": "oh", "boots": "oo", "moon": "oo", "town": "au", "sug": "uu", "gar": "er", "su": "uu", "smell": "eh", "smoke": "oh", "count": "au", "still": "ih", "ring": "ih", "peo": "ee", "ple": "oh", "backs": "ae", "fa": "ei", "ces": "ih", "them's": "eh", "wa": "ei", "ving": "ih", "know": "oh", "their": "eh", "try": "ai", "sing": "ih", "ing": "ih"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60. In F sharp, a fourth under where it was first written: from A4 up the hum is a flute, and now her last "drive" is the A flat
# that Stay Till the Static never goes over
CHORDS = {"F#": (30, [49, 54, 58, 61]), "F#/A#": (34, [49, 54, 58, 61]), "B": (35, [51, 54, 61, 63]), "C#": (37, [49, 53, 56, 61]), "C#sus": (37, [49, 54, 56, 61]), "D#m": (27, [51, 54, 58, 61]), "G#m": (32, [51, 54, 56, 59]),
          "E": (28, [52, 56, 61, 66]), "B/D#": (27, [51, 54, 59, 66]), "Bm/D": (38, [50, 54, 59, 66]),
          # what the bass walks down through in the last chorus, and the warm place inside the dark chord
          "F#/E": (28, [49, 54, 58, 61]), "F#/C#": (37, [49, 54, 58, 61]), "D": (38, [50, 54, 57, 62]), "A": (33, [49, 52, 57, 61]), "E/G#": (32, [52, 56, 59, 64])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.5, tail=3.6)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
