"""Running Out of Land. Someone on a boat that is already leaving shouts something, and all she catches is her own name, so she runs along the pier after it.

The song itself is on one page, song.txt: her words, her tune and every player, in the same columns. Look at it as it plays with: soundings read v2
This file only says what the chords are and how each word is said. The five hooks it started from, and the twenty-two that were tried after, are in hooks/."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({
    "you're": "aw", "al": "aw", "rea": "eh", "dy": "ee", "size": "ai", "of": "uh", "thumb": "uh", "mouth": "au", "mov": "oo", "ing": "ih", "gulls": "uh", "are": "ah", "loud": "au",
    "threw": "oo", "me": "ee", "word": "er", "it": "ih", "fell": "eh", "in": "ih", "sea": "ee", "came": "ei", "up": "uh", "stones": "oh", "as": "ae", "salt": "aw",
    "i've": "ai", "run": "uh", "far": "ah", "wood": "uu", "goes": "oh", "say": "ei", "gain": "eh", "wa": "aw", "ter's": "er", "ters": "er", "get": "eh", "ting": "ih", "wide": "ai",
    "with": "ih", "your": "aw", "hands": "ae", "i'm": "ai", "ning": "ih", "out": "au", "land": "ae", "on": "ah", "ly": "ee", "heard": "er", "my": "ai", "name": "ei",
    "got": "ah", "coat": "oh", "rain": "ei", "still": "ih", "sleeves": "ee", "wav": "ei", "they": "ei", "won't": "oh", "come": "uh", "down": "au",
    "har": "ah", "bour": "er", "lets": "eh", "go": "oh", "its": "ih", "lights": "ai", "one": "uh", "by": "ai", "swim": "ih", "like": "ai", "know": "oh", "way": "ei",
    "tak": "ei", "off": "aw", "shoes": "oo", "was": "uh", "wait": "ei", "stay": "ei", "or": "aw", "wea": "eh", "ther": "er", "has": "ae", "un": "uh", "der": "er", "tongue": "uh",
    "so": "oh", "what": "uh", "did": "ih", "you": "oo", "and": "ae", "the": "uh", "a": "uh", "is": "ih", "to": "oo", "oh": "oh"})

# name: (lowest note, as a bass plays it; [the chord, low to high])
CHORDS = {
    "Bb": (34, [53, 58, 62, 65]), "Bb/D": (38, [53, 58, 62, 65]), "Ebmaj7": (27, [55, 58, 62, 63]), "Eb": (27, [55, 58, 63, 67]), "Gm7": (31, [53, 55, 58, 62]), "Fsus": (29, [53, 58, 60, 65]), "F": (29, [53, 57, 60, 65]),
    "Cm7": (36, [51, 55, 58, 60]), "Ebm6": (27, [51, 54, 58, 60])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.3, tail=3.2)
SCORE, TUNE = SHEET.score, SHEET.tune
# Real silence: the hole at the end of the first run, where the echo is missing, where the pier ends, and before she says it with her hands.
STOPS = [(SCORE.S("pre1", 3), 2, 2), (SCORE.S("h1", 3), 2, 2), (SCORE.S("h2", 3), 2, 2), (SCORE.S("rise", 7), 3, 1), (SCORE.S("alone", 3), 3, 1)]
