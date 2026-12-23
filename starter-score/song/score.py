"""@TITLE@, a score with nobody singing. <The one idea, in a sentence. Everything in it should be able to point back at it.>

The music itself is on one page, song.txt: the figure, the lead and every player, in the same columns. This file only says what the chords are and when the first bar begins.
soundings read walk shows the page as it plays; soundings score checks it before any sound."""
from pathlib import Path

from soundings.sheet import Sheet

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"C": (36, [55, 60, 64, 67]), "Am": (33, [57, 60, 64, 69]), "F": (29, [57, 60, 65, 69]), "G": (31, [55, 59, 62, 67])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.3, tail=5)  # lead: the seconds of picture before bar 1. soundings picture VIDEO works it out
SCORE, TUNE = SHEET.score, SHEET.tune  # nobody sings, so TUNE is empty; the checks ask for it
STOPS = [(SCORE.S("wide", 7), 3, 1)]  # real silence: (bar, beat, beats of nothing)
