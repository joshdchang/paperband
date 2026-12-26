"""Who has the tune: the low, close, whispered saxophone. One player, near you. In "big" a piano says it with him (keys, in band.py)."""
from paperband import ensemble as p
from .score import SCORE as s, SHEET as page


def lead():
    return p.on(s, "saxophone", page.notes("lead", 56, .55), who="lead")


PLAYERS = dict(lead=lead)
