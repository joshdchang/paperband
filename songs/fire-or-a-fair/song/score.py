"""Fire or a Fair. The first warm night of the year, flat country, a glow at the end of the road. Is that a fire or a fair? Either way, drive.

The song itself is on one page, song.txt. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"o": "oh", "here": "ee", "lean": "ee", "that's": "ae", "fire": "ai", "fair": "eh", "either": "ee", "ei": "ee", "ther": "er", "drive": "ai", "wheel": "ee", "roll": "oh", "nothing": "uh", "noth": "uh", "tween": "ee", "wheat": "ee", "leans": "ee", "win": "ih", "dow's": "oh", "ro": "oh", "road": "oh", "ven": "eh", "no": "oh", "tice": "ih", "glow": "oh", "miles": "ai", "grass": "ae", "coat": "oh", "boots": "oo", "moon": "oo", "town": "au", "sug": "uu", "gar": "er"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60. G shapes with a capo on the fourth fret, the way a porch would have it
CHORDS = {"B": (35, [54, 59, 63, 66]), "B/D#": (27, [54, 59, 63, 66]), "E": (28, [56, 59, 66, 68]), "F#": (30, [54, 58, 61, 66]), "F#sus": (30, [54, 59, 61, 66]), "G#m": (32, [56, 59, 63, 66]),
          "D#m": (27, [54, 58, 63, 66]), "C#m": (37, [56, 59, 61, 64]), "A": (33, [57, 61, 66, 71]), "E/G#": (32, [56, 59, 64, 71]), "Em/G": (31, [55, 59, 64, 71])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.5, tail=3.6)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
