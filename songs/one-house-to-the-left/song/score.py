"""One House to the Left. Everyone on the street wakes up one house further along, and the only person who matters is next door when the pattern says so.

The song itself is on one page, song.txt. The bells are not on it: they ring a plain course of Plain Bob Minor from the first line to the last (song/method.py), one blow a beat."""
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update(fits="ih", butter="uh", thursday="er", unpack="ae", treble="eh", am="ae", bath="ae", mor="aw", ning="ih", o="uh", **{"she's": "ee", "dy's": "ee", "that's": "ae", "who's": "oo", "i'm": "ai", "i'll": "ai"}, thurs="er", till="ih", ev="eh", er="er", ing="ih", com="uh", ther="er", ly="ee", un="uh", mon="uh", moth="uh", nough="uh", tues="oo", walls="aw", wednes="eh", wi="ih", pack="ae")

# The band's home is C. The bells' home is G: one house to the right of it.
CHORDS = {"C": (36, [52, 55, 59, 62]), "C/E": (28, [55, 60, 62, 67]), "F": (29, [52, 57, 60, 64]), "Am": (33, [52, 55, 60, 64]), "G": (31, [50, 55, 57, 62])}
PAGE = Path(__file__).with_name("song.txt")
if PAGE.exists() and "PLACEHOLDER" not in PAGE.read_text():
    SHEET = Sheet(PAGE, CHORDS, lead=.15, tail=4.6)
    SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
