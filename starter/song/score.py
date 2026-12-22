"""@TITLE@. <The one idea, in a sentence. Everything else in the song should be able to point back at it.>

The song itself is on one page, song.txt: her words, her tune and every player, in the same columns. This file only says what the chords are and how unusual words are said.
soundings read verse shows the page as it plays; soundings score checks it before any sound."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({})  # a vowel for any word the dictionary does not know, or that this song says differently: {"heron": "eh"}

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"C": (36, [55, 60, 64, 67]), "Am": (33, [57, 60, 64, 69]), "F": (29, [57, 60, 65, 69]), "G": (31, [55, 59, 62, 67])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []  # real silence: (bar, beat, beats of nothing), e.g. (SCORE.S("lift", 1), 3, 1)
