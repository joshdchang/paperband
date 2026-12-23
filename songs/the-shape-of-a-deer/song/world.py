"""The car. Everything here asks the page how fast it is going. The road's own tone, bent three and a half semitones, is an F, an F and an A: at full speed it is in the song's key, and until then it is on its way there."""
import numpy as np

from soundings.players import road
from soundings.players.field import found, whole
from soundings.sound import SR, band, bell, both, db, fx, put, room, silence, trim
from .score import FOOT, SCORE as s, STILL, fast, joints


def wheels():
    """At first the wheels are all there is. When the man is singing they are the click in front of his consonant."""
    lock = s.at(s.S("lock"))

    def hard(t, i):
        return 1.0 if t < lock - .2 else 1.0 if t > FOOT - .3 else .5
    return road.thumps(s, joints(), hard=hard)


def tyres():
    y = road.rolling(s, fast, 0, STILL, begin=3.0)
    t = np.arange(s.N) / SR
    lock = s.at(s.S("lock"))
    return y * np.interp(t, [0, lock - .1, lock + 1.6, lock + 5, FOOT - .05, FOOT + .25, STILL - .3, STILL], [.9, 1.0, .5, .16, .16, .8, .9, 0]).astype("f")[:, None]


def sings():
    """The same road through the notes the stairwell is about to open on. Nobody should be able to say when it stops being tyres."""
    y = road.rolling(s, fast, 0, STILL, begin=3.0, sings=(53, 60, 65, 69), power=.7, dark=(1200, 5000), q=40)
    t = np.arange(s.N) / SR
    lock = s.at(s.S("lock"))
    return y * np.interp(t, [0, .6, lock, lock + .5, lock + 2.5, FOOT - .05, FOOT + .1, STILL - .25, STILL], [0, .5, 1, .5, 0, 0, .9, .8, 0]).astype("f")[:, None]


# seconds after the car has stopped, how loud. It cools fast and then slowly: every wait is longer than the last
TICKS = [(1.9, .7), (2.32, .5), (2.8, .8), (3.38, .55), (4.1, .7), (4.98, .5), (6.05, .6), (7.4, .45), (9.15, .5)]


def cooling():
    return road.cooling(s.N, [(STILL + t, v) for t, v in TICKS])


def car():
    """The body of it: the nose comes up, and the key."""
    out = silence(s.N)
    rock = band(found("deepthumps", 11.0, .5, semis=-3, peak=.5), 30, 260)
    put(out, trim(rock, .02, .2), STILL - .02, -8)
    return out


def cabin():
    """What is left when nothing is on: the air inside a shut car. Only just there, so that the silence is a place."""
    n = round((s.N / SR - STILL) * SR)
    y = band(np.random.default_rng(41).normal(0, 1, (n, 2)).astype("f"), 60, 380)
    out = silence(s.N)
    put(out, trim(y / y.std() * db(-62), 1.2, 2.0), STILL)
    return out


PLAYERS = dict(cabin=cabin, wheels=wheels, tyres=tyres, sings=sings, cooling=cooling, car=car)
