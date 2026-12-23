"""Who the players are and how each of them sits. What they play is on the page, song.txt. The number after a name is the midi note that 1 is for that player."""
from paperband import ensemble as p
from .score import SCORE as s, SHEET as page

CAPO = 0
SHAPE = {"C": "x32010", "Am": "x02210", "F": "133211", "G": "320003"}  # low string to high


def figure():
    """The one everybody else is built around. Close, felt on the strings."""
    return p.piano(s, page.notes("figure", 60, .5), name="piano_felt")


def bass():
    return p.bass(s, page.bass("bass"), player="fingers", kick=p.feet(s, page.drums()), sub=.3)


def strum():
    return p.strum(s, SHAPE, page.strum("strum"), CAPO, body="wood")


def cello():
    return p.bowed(s, [(b, q, n, d, -27 + 22 * (v - .67)) for b, q, n, d, v in page.notes("cello", 48)], high=2300)


def drums():
    return p.drums(s, page.drums(), kit="live")


PLAYERS = dict(figure=figure, bass=bass, strum=strum, cello=cello, drums=drums)
