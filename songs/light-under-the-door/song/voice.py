"""Who has the tune: the low, close, whispered saxophone. One player, near you. It plays the words on the page and not only the notes: the ones in capitals are come to a hair late and leaned on, the small ones hurry, and what ends
on a t is over. Played as bare notes every one of them swelled and faded alike, and a blind listener heard that before anything else. He slides only where the page has a ^. In "big" a piano says it with him (keys, in band.py)."""
from paperband.voice.lead import sung_by
from .score import SCORE as s, TUNE

HOW = dict(walk=.5, wide=.62, under=.42, climb=.5, big=.7, end=.6)


def lead():
    return sung_by("saxophone", s, TUNE, HOW, slides=False)


PLAYERS = dict(lead=lead)
