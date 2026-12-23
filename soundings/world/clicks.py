"""Small things a finger does to a machine, made from their ringing parts and not recorded: a light switch, a cassette key."""
import numpy as np

from .. import SR
from ..sound import band


def ping(rows, decay, seconds, rng):
    t = np.arange(round(seconds * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / (decay * d)) for f, a, d in rows)


def switch(up, rng, room_size=1.0):
    """An old toggle: the finger loads the spring, it snaps over, the plate answers, the wall box rings."""
    y = np.zeros(round(.3 * SR))
    for t, g, f in [(0, .16, 1.5), (.021, 1, 1.0 if up else .88), (.0265, .45, 1.32)]:
        k = ping([(196 * f, 1.1 * room_size, 2.6), (523 * f, .8, 1.5), (1245 * f, .7, .8), (2489 * f, .5, .45), (4180 * f, .22, .25)], .011, .2, rng)
        a = round(t * SR)
        y[a:a + len(k)] += g * k[: len(y) - a]
    return (y / abs(y).max()).astype("f")


def button(seed=1, down=True):
    """A cassette key: spring, plastic, then the block it sits in."""
    r = np.random.default_rng(seed)
    y = np.zeros(round(.22 * SR))
    for t, g, f in [(0, .5, 1.25), (.028 if down else .05, 1, 1), (.041 if down else .066, .35, 1.6)]:
        k = ping([(148 * f, 1.2, 2.2), (412 * f, .9, 1.2), (1130 * f, .6, .6), (2700 * f, .3, .35)], .014, .15, r)
        k += .5 * r.normal(size=len(k)) * np.exp(-np.arange(len(k)) / SR / .002)
        a = round(t * SR)
        y[a:a + len(k)] += g * k[: len(y) - a]
    y = band(y.astype("f"), 90, 7000)
    return y / abs(y).max()
