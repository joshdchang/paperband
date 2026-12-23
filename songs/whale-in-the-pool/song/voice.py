"""Who sings. In the verses she is close, dark and low, with her own octave under her, inside the band and not on top of it. In the choruses somebody joins at the sides; by the last one the whole street has come out."""
import numpy as np

from paperband.voice import choir
from paperband.measure import level
from paperband.sound import db, put, trim
from paperband.voice.throat import performance, sing
from .score import SCORE, TUNE

# section: (how bright 0-1.2, how open 0-1, dB)
HOW_SHE_SINGS = dict(verse=(.35, .78, -23), lift=(.5, .85, -22.5), chorus=(.75, .95, -21.5), verse2=(.42, .8, -22.8), lift2=(.55, .87, -22.4), chorus2=(.8, .97, -21.3), floor=(.3, .8, -23.5), chorus3=(.88, 1, -21), flood=(.85, 1, -21.4), end=(.3, .75, -25))
DARK = dict(verse=.4, lift=.3, verse2=.35, lift2=.28, floor=.5, end=.5, chorus=.18, chorus2=.15, chorus3=.1, flood=.12)
CH = ("chorus", "chorus2", "chorus3")


def lead():
    return choir.lead(SCORE, TUNE, HOW_SHE_SINGS, dark=DARK, soft=.4, plain=.8)


def low():
    """The same person an octave down, right behind her. Without it everything she has is above 250 Hz, and that is what sounds whiny."""
    out = np.zeros((SCORE.N, 2), "f")
    for name in HOW_SHE_SINGS:  # nearly all chest and no buzz: with a full voice down there it was heard as another motor
        rows = [r for k, r in TUNE if k == name]
        a, z = choir.span(rows)
        y = sing(performance(rows, max(a, 0), z - max(a, 0), 347, .007, .8, soft=.6, plain=1), 347, octave=-1, size=.95, bright=.1, open_=.7, buzz=.2, dark=.9)
        y = np.stack([y, y], 1)
        put(out, trim(y * db(-24 - level(y)), .02, .3).astype("f"), max(a, 0))
    return out


def twins():
    """The same one doubled at the sides in the choruses. In the second verse somebody else joins, just for the lines about nobody."""
    return choir.people(SCORE, TUNE, dict(chorus=-3, chorus2=-1, chorus3=0, flood=0)) + choir.people(
        SCORE, TUNE, dict(verse2=-2), move=SCORE.above, bright=.5, want=lambda r: r[0][3] in ("and", "NO"))


def above():
    """A third or so over the hook, from the second chorus on."""
    return choir.people(SCORE, TUNE, dict(chorus2=-3, chorus3=-1), crew=choir.PAIR, move=SCORE.above, want=lambda r: len(r) > 7)


def street():
    """Everybody, low ones too, on the ohs."""
    return choir.people(SCORE, TUNE, dict(chorus2=-3, chorus3=0, flood=0), crew=choir.CROWD, want=lambda r: len(r) <= 4)


PLAYERS = dict(lead=lead, low=low, twins=twins, above=above, street=street)
