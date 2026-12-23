"""The car. Everything here asks the page how fast it is going. The road's own tone, bent three and a half semitones, is an F, an F and an A."""
import numpy as np

from soundings.players import road
from soundings.players.field import found, whole
from soundings.sound import SR, band, bell, both, db, fx, put, room, silence, trim
from .score import FOOT, KEY, SCORE as s, STILL, fast, joints


def wheels():
    """The road is the drum: in the verses its joints are the only kick there is. In the choruses the drummer has one of his own, and they are the click in front of the man's consonant."""
    where = lambda t: next(n for n, (a, k) in reversed(s.form.items()) if t > s.at(a) - .15 or n == "away")

    def hard(t, i):
        return dict(away=1.0, lock=.95, v1=1.0, pre1=1.0, on1=.9, v2=.9, dark=1.0, brake=.55).get(where(t), .5)
    return road.thumps(s, joints(), hard=hard)


def tyres():
    y = road.rolling(s, fast, 0, STILL, begin=3.0)
    v, p, d, c = (s.at(s.S(k)) for k in ("v1", "pre1", "dark", "c3"))
    return y * np.interp(np.arange(s.N) / SR, [0, .35, v, v + 2, p, d - .1, d + .4, c - .1, c, FOOT - .05, FOOT + .25, STILL - .3, STILL], [0, .6, .55, .32, .16, .16, .5, .5, .16, .16, .8, .9, 0]).astype("f")[:, None]


def sings():
    """The same road ringing on the notes the four men stand on, a long way under them. It comes back when the headlights go off."""
    y = road.rolling(s, fast, 0, STILL, begin=3.0, sings=(53, 60, 65, 69), power=.7, dark=(1200, 5000), q=40)
    p, d, c = (s.at(s.S(k)) for k in ("pre1", "dark", "c3"))
    return y * np.interp(np.arange(s.N) / SR, [0, 2, p - 1, p, d, d + 1, c - .2, c, FOOT - .05, FOOT + .1, STILL - .25, STILL], [0, .28, .22, 0, 0, .6, .6, 0, 0, .9, .8, 0]).astype("f")[:, None]


# seconds after the key, how loud. It cools fast and then slowly: every wait is longer than the last
TICKS = [(2.35, .7), (2.8, .5), (3.32, .8), (3.93, .55), (4.7, .7), (5.62, .5), (6.75, .6), (8.15, .45), (9.95, .5)]


def cooling():
    return road.cooling(s.N, [(STILL + KEY + t, v) for t, v in TICKS])


def car():
    """The car that has been there all along and was only ever the road: it holds back, stops short, idles, and is turned off. No bump, because nothing is hit."""
    out = silence(s.N)
    squeal = found("skids", 13.35, .85, rms=.05)
    put(out, trim(band(squeal, 500, 7000), .12, .35), STILL - 1.5, -7)
    idle = band(whole("lacetti")[: round(5.4 * SR)], 35, 5000)  # the engine, and at 4.35 s the key
    long = 4.35 - KEY + .0
    idle = idle / (idle[: 4 * SR].std() + 1e-9) * .035
    y = idle[round(long * SR):]
    before = idle[round(.1 * SR): round(long * SR)][-round(2.4 * SR):]
    y = np.concatenate([before, y])
    t = np.arange(len(y)) / SR - len(before) / SR
    put(out, y * np.interp(t, [-len(before) / SR, -.4, .1, KEY + .3, KEY + 1.05], [0, .8, 1, 1, 0]).astype("f")[:, None], STILL - len(before) / SR)
    rock = band(found("deepthumps", 11.0, .5, semis=-3, peak=.5), 30, 160)
    put(out, trim(rock, .05, .25), STILL - .02, -17)
    return out


def cabin():
    """What is left when nothing is on: the air inside a shut car. Only just there, so that the silence is a place."""
    n = round((s.N / SR - STILL) * SR)
    y = band(np.random.default_rng(41).normal(0, 1, (n, 2)).astype("f"), 60, 380)
    out = silence(s.N)
    put(out, trim(y / y.std() * db(-62), 1.2, 2.0), STILL)
    return out


PLAYERS = dict(cabin=cabin, wheels=wheels, tyres=tyres, sings=sings, cooling=cooling, car=car)
