"""The Same Tune. Not a song. One tune with words, a small folk band under it, and a different instrument singing it each time: paperband render NAME puts one in build/parts, and
python -m song.sing FOLDER NAME .. leaves each of them alone and in the band."""
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update({})  # a vowel for any word the dictionary does not know, or that this song says differently: {"heron": "eh"}

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"D": (38, [57, 62, 66, 69]), "D/F#": (30, [57, 62, 66, 69]), "G": (31, [59, 62, 67, 71]), "Bm": (35, [59, 62, 66, 71]), "Em": (28, [59, 64, 67, 71]), "A": (33, [57, 61, 64, 69]), "A/C#": (37, [57, 61, 64, 69]), "Gm": (31, [58, 62, 67, 70])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []  # real silence: (bar, beat, beats of nothing), e.g. (SCORE.S("lift", 1), 3, 1)
