"""One House to the Left. Everyone on the street wakes up one house further along, and the only person who matters is next door when the pattern says so.

The song itself is on one page, song.txt. The bells are not on it: they ring a plain course of Plain Bob Minor from the first line to the last (song/method.py), one blow a beat."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update(fits="ih", butter="uh", thursday="er", unpack="ae", treble="eh", am="ae", bath="ae", mor="aw", ning="ih", o="uh", **{"she's": "ee", "dy's": "ee", "that's": "ae", "who's": "oo", "i'm": "ai", "i'll": "ai"}, thurs="er", till="ih", ev="eh", er="er", ing="ih", com="uh", ther="er", ly="ee", un="uh", mon="uh", moth="uh", nough="uh", tues="oo", walls="aw", wednes="eh", wi="ih", pack="ae")

# The band's home is F. The bells' home is C: one house to the right of it.
CHORDS = {"F": (29, [57, 60, 64, 67]), "F/A": (33, [60, 65, 67, 72]), "Bb": (34, [57, 62, 65, 69]), "Dm": (26, [57, 60, 65, 69]), "C": (36, [55, 60, 62, 67]), "Gm": (31, [58, 62, 65, 69])}
PAGE = Path(__file__).with_name("song.txt")
if PAGE.exists() and "PLACEHOLDER" not in PAGE.read_text():
    SHEET = Sheet(PAGE, CHORDS, lead=.6, tail=13.0)
    SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
