"""A small band that leaves room: a picked guitar, a strummed one when it opens up, a bass and a soft kit. Nobody plays the tune."""
import numpy as np

from paperband import SR, ensemble as p
from .score import SCORE as s, SHEET as page

SHAPE = {"D": "xx0232", "D/F#": "2x0232", "G": "320033", "Bm": "x24432", "Em": "022000", "A": "x02220", "A/C#": "x42220", "Gm": "355333"}  # low string to high
LOW = {"D": "4", "D/F#": "6", "G": "6", "Em": "6", "Gm": "6"}


def pick():
    """The same part played twice, one on each side of whoever sings."""
    one, two = (p.pick(s, SHAPE, page.pick("pick", LOW, .6), 0, seed, "picked", body="measured", sway=.02).mean(1, keepdims=True) for seed in (4, 15))
    return p.side(one, -.8) + p.side(two, .8)


def strum():
    return p.strum(s, SHAPE, page.strum("strum"), 0, body="wood")


def land(y, much):
    """The chorus's first beat, leaned on: much dB more of it, gone again by the third."""
    t = np.arange(len(y)) / SR - s.at(s.S("lift"))
    up = np.interp(t, [-.04, -.01, .25, 1.1], [0, much, much, 0])
    return (y * 10 ** (up / 20)[:, None]).astype("f")


def bass():
    return land(p.bass(s, page.bass("bass"), player="fingers", kick=p.feet(s, page.drums()), sub=.3), 3.5)


def drums():
    got = p.drums(s, page.drums(), kit="live", weight=6)
    return got | dict(kick=land(got["kick"], 4))


PLAYERS = dict(pick=pick, strum=strum, bass=bass, drums=drums)
