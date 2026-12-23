"""Together. Two strangers, two tunes, one air shaft: with the fan's low B under them they are sad, without it they are glad, and at the end they are both.

The song itself is on one page, song.txt. This file only says what the chords are, and when the fan is on."""
from pathlib import Path

from soundings.sheet import Sheet

CHORDS = {"D": (38, [57, 62, 66, 69]), "A": (33, [57, 61, 64, 69]), "G": (31, [55, 59, 62, 67]), "Em": (28, [55, 59, 64, 67]), "F#m": (30, [54, 57, 61, 66]), "Bm": (35, [54, 59, 62, 66])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.6, tail=3.5)
SCORE, TUNE = SHEET.score, SHEET.tune
S, at = SCORE.S, SCORE.at
# (switched on, seconds to get up to speed, switched off, seconds to run down)
FAN = [(0., 0, at(S("shaft", 3)), 2.3), (at(S("alone", 7)), at(S("hum")) - at(S("alone", 7)), at(S("home", 4), 2), 2.6)]
STOPS = []
