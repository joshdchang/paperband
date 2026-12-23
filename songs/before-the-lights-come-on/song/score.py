"""Before the Lights Come On. The power goes out on a whole street, everybody comes outside in their socks, and she has until it comes back to say something to one person.

The song itself is on one page, song.txt: her words, her tune and every player, in the same columns. This file only says what the chords are and how unusual words are said.
soundings read verse shows the page as it plays; soundings score checks it before any sound.

One note runs through it, B: the hum of the kitchen before the power goes. It is the second string of a guitar left open, so it rings inside every chord here."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"mm": "oo", "come": "uh", "on": "ah", "ohn": "uh",  # a high one held: with the mouth wide open it was heard as a trombone
                   "be": "ih", "fore": "aw", "lights": "ai", "the": "uh", "kitch": "ih", "en": "uh", "stopped": "ah", "socks": "ah", "bo": "uh", "dy's": "ih", "moth": "uh", "giv": "ih", "moths": "aw",
                   "lit": "ih", "turns": "er", "here": "ee", "tast": "ei", "ed": "ih", "ery": "ee", "mor": "ah", "row": "oh", "we'll": "ee", "clocks": "ah", "you'll": "oo"})

# an L is made with the tongue: with the lips in it "lights" came out as "waah", a trombone
mouth.WHOLE.update({w: (50, .74, .1) for w in ("lights", "lit", "looked", "love", "late", "lis", "let")})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60
CHORDS = {"G": (31, [55, 59, 62, 67]), "Em": (28, [55, 59, 64, 67]), "C": (36, [55, 59, 64, 67]), "Bm": (35, [54, 59, 62, 66]), "D": (38, [54, 57, 59, 62]), "Am": (33, [57, 59, 64, 67]), "G/B": (35, [55, 59, 62, 67]), "Dsus": (38, [55, 57, 59, 62])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, middle=55)
SCORE, TUNE = SHEET.score, SHEET.tune
SPELT = {"ohn": "on"}
STOPS = []  # real silence: (bar, beat, beats of nothing)
