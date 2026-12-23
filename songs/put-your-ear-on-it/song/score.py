"""Put Your Ear On It. Two people in the middle of a frozen lake at night; one is frightened, one says lie down and listen: it only sings when it's holding. Then it stops.

The song itself is on one page, song.txt: her words, her tune and every player, in the same columns. This file only says what the chords are and how unusual words are said."""
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update({"horse": "aw", "breath": "eh", "job": "ah", "up": "uh","n't": "uh", "bod": "ah", "is": "ih",
    "lie": "ai", "down": "au", "put": "uu", "your": "aw", "ear": "ee", "on": "ah", "it": "ih", "ly": "ee", "sings": "ih", "sing": "ih", "when": "eh", "hold": "oh",
    "ing": "ih", "stay": "ei", "ten": "eh", "feet": "ee", "off": "aw", "me": "ee", "isn't": "ih", "that": "ae", "two": "oo", "of": "uh", "us": "uh", "stand": "ae",
    "is": "ih", "one": "uh", "too": "oo", "man": "eh", "y": "ee", "walk": "aw", "like": "ai", "you've": "oo", "al": "uh", "rea": "eh", "dy": "ee", "left": "eh",
    "there's": "eh", "a": "uh", "car": "ah", "bot": "ah", "tom": "uh", "with": "ih", "its": "ih", "lights": "ai", "still": "ih", "no": "oh", "bod's": "ah", "in": "ih",
    "i'd": "ai", "say": "ei", "that's": "ae", "the": "uh", "good": "uu", "noise": "aw", "take": "ei", "hat": "ae", "some": "uh", "thing": "ih", "hea": "eh", "vy": "ee",
    "see": "ee", "if": "ih", "minds": "ai", "i": "ai", "da": "uh", "drove": "oh", "pi": "ee", "an": "ae", "o": "oh", "ver": "er", "hard": "ah", "cleared": "ee",
    "throat": "oh", "you're": "aw", "not": "ah", "cold": "oh", "count": "au", "don't": "oh", "thank": "ae", "it'll": "ih", "ask": "ae", "what": "uh", "for": "aw",
    "near": "ee", "er": "er", "raised": "ei", "voice": "aw", "lowed": "au", "now": "au", "we": "ee", "weigh": "ei", "can't": "ae", "tell": "eh", "which": "ih", "you": "oo", "did": "ih", "last": "ae",
    "hear": "ee", "i'm": "ai", "and": "ae", "to": "oo", "so": "oh", "far": "ah",
})

# name: (lowest note, as a bass plays it; [the chord, low to high]). The lake at Yellowstone moans on a note a little under D, so the song is in D.
CHORDS = {"D": (38, [57, 62, 66, 69]), "D/F#": (30, [57, 62, 66, 69]), "G": (31, [55, 59, 62, 67]), "Gmaj7": (31, [55, 59, 62, 66]), "A": (33, [57, 61, 64, 69]), "Asus": (33, [57, 62, 64, 69]), "Bm": (35, [54, 59, 62, 66]), "Em": (28, [55, 59, 64, 67]),
          "Em7": (28, [55, 59, 62, 64]), "F#m": (30, [54, 57, 61, 66]), "C": (36, [55, 60, 64, 67]), "Dsus": (38, [57, 62, 64, 69])}
K = -5  # the whole song a fourth under where it was written, for the man who sings its words: in D the choruses made him young, and in C still, a little. The guitar is let down three semitones, string by string, and its hands move nothing
CHORDS = {k: (low + K, [n + K for n in up]) for k, (low, up) in CHORDS.items()}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []  # real silence: (bar, beat, beats of nothing)
