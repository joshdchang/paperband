"""Who the players are and how each of them sits. What they play is on the page, song.txt. The number after a name is the midi note that 1 is for that player."""
from soundings.players import ensemble as p
from .score import SCORE as s, SHEET as page

CAPO = 0
SHAPE = {"C": "x32010", "Am": "x02210", "F": "133211", "G": "320003"}  # low string to high


def piano():
    return p.piano(s, page.chords("piano", 60, .5))


def strum():
    return p.strum(s, SHAPE, page.strum("strum"), CAPO, body="wood")


def bass():
    return p.bass(s, page.bass("bass"), player="fingers", kick=p.feet(s, page.drums()), sub=.3)


def cello():
    return p.bowed(s, [(b, q, n, d, -27 + 22 * (v - .67)) for b, q, n, d, v in page.notes("cello", 48)], high=2300)


def vibes():
    return p.vibes(s, [(b, q, n, v) for b, q, n, _, v in page.notes("vibes", 72, .5)])


def drums():
    return p.drums(s, page.drums(), kit="live")


PLAYERS = dict(piano=piano, strum=strum, bass=bass, cello=cello, vibes=vibes, drums=drums)
