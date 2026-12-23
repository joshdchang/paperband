"""Six of the town who can be told apart: they don't exist, and each sings the last chorus once, with its words, an octave under the page or two, where such a person talks (paperband/voice/worded.py). An octave higher they were a musical.

The one who whispers was tried like this too, by a man and by two women, and lost to the whisper with two listeners: NOTES.md, round 20."""
from paperband.voice import worded
from .score import SCORE as s

PEOPLE = "treble uncle alto deep girl rough".split()


def walkers(rows):
    """{who: the rows, sung by that one}"""
    return {who: worded.others(s, rows, who, down=24 if who in worded.MEN else 12, seed=j + 1) for j, who in enumerate(PEOPLE)}
