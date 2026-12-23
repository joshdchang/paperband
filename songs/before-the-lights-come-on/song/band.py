"""Who the players are and how each of them sits. What they play is on the page, song.txt. Nobody plugs anything in: that is the song."""
import numpy as np

from soundings.players import ensemble as p
from soundings.sound import band, room
from .score import SCORE as s, SHEET as page

CAPO = 0
# the second string is open in every one of these: B, the note the kitchen hums
SHAPE = {"G": "320003", "Em": "022000", "C": "x32000", "Bm": "x24402", "D": "xx0202", "Am": "x02000", "G/B": "x20003", "Dsus": "xx0203"}
LOW = {"G": "6", "Em": "6", "D": "4", "Dsus": "4"}


def fingers():
    """One guitar, close, all song: thumb underneath and the quick line on top. Nobody's hand is even, so this one drifts: a little harder and softer over a bar or two, and never quite together with itself."""
    play, rng = page.pick("fingers", LOW), np.random.default_rng(12)
    walk = np.convolve(rng.normal(0, 1, s.total * 16 + 24), np.hanning(24) / np.hanning(24).sum() ** .5 / 3, "valid")

    def hand(bar):
        return [(q, v * (1 + .14 * walk[bar * 16 + q]) * (1.06 if q % 8 == 0 else 1), k, 3 * walk[bar * 16 + q] + (4 if q % 4 == 2 else 0)) for q, v, k, _ in play(bar)]
    tune = [(b, q, n, d, v * (1 + .1 * walk[round(b * 16 + q * 4)])) for b, q, n, d, v in page.notes("riff", 55)]
    return p.pick(s, SHAPE, hand, CAPO, 4, "fingers", tune)


def strum():
    """Two more guitars, one each side, when everybody is singing. Never the hardest of the three strengths it was recorded at: that one scrapes."""
    play = page.strum("strum")
    return p.strum(s, SHAPE, lambda bar: [(q, f * .84, *r) for q, f, *r in play(bar)], CAPO)


def bass():
    return p.bass(s, page.bass("bass"), sub=.7, smooth=True)


def loud(v, at_six=-27):
    """How hard, 0 to 1, as the dB a bow plays at."""
    return at_six + 22 * (v - .67)


def cello():
    return p.bowed(s, [(b, q, n, d, loud(v)) for b, q, n, d, v in page.notes("cello", 43)], high=2300)


def violin():
    return p.bowed(s, [(b, q, n, d, loud(v, -28)) for b, q, n, d, v in page.notes("violin", 67)], "vn", 180, 3600, .9)


def piano():
    return p.piano(s, page.chords("piano", 55, .5))


def far():
    """Somebody across the road has opened the window and is playing the piano in the dark: an old upright, mostly room."""
    y = p.piano(s, page.notes("far", 67, .5), 3, "piano_upright")
    y = band(y, 200, 3600)
    return .45 * y + 1.0 * room(y, 2.4, 1.1, 3400)


def drums():
    return p.drums(s, page.drums())


PLAYERS = dict(fingers=fingers, strum=strum, bass=bass, cello=cello, violin=violin, piano=piano, far=far, drums=drums)
