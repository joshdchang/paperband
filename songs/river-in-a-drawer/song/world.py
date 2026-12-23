"""The room: only what a body does. A breath that is nearly a laugh, a drawer that is opened."""
import numpy as np

from soundings import SR
from soundings.players.field import found
from soundings.sound import band, put, silence, trim
from .band import MISSED
from .score import SCORE as s


def breath():
    """Out through the nose, once, and a little more that she tries to keep in: what is left of a laugh when you are trying to win (FSD50K 430627, CC0)."""
    out = silence(s.N)
    y = band(found("breath", .15, .27), 300, 6500)
    for at, long, g, up in ((.42, .17, -5, .9), (.6, .12, -14, .82)):
        k = np.arange(0, len(y) - 2, up)[: round(long * SR)]
        z = np.stack([np.interp(k, np.arange(len(y)), c) for c in y.T], 1).astype("f")
        z = trim(z, .012, long * .6)
        put(out, z / (z.std() + 1e-9) * .05, MISSED + at, g, .25)
    return out


def drawer():
    """The drawer (FSD50K 119141, CC0), in the bar where nobody sings."""
    out = silence(s.N)
    y = band(found("drawer", 1.93, 1.0), 90, 9000)
    put(out, trim(y / (np.abs(y).max() + 1e-9) * .3, .05, .2), s.at(s.S("who", 6), 1), 0, 0)
    return out


def house():
    """The room they are in. You only notice it when they stop: under the opening until the floor goes, and again after the last miss (Red Library Ambience R10-03, CC0)."""
    out = silence(s.N)
    y = band(found("R10-03-Noisy-Room-Tone", 5, 16), 70, 7000)
    y = y / y.std() * .0024
    put(out, trim(y[: round((s.at(s.S("fall")) - .25) * SR)], .3, .004), .25, 0, 0)
    put(out, trim(y[: round((s.N / SR - s.at(s.S("miss")) - .02) * SR)], .02, .003), s.at(s.S("miss")), 0, 0)
    return out


PLAYERS = dict(breath=breath, drawer=drawer, house=house)
