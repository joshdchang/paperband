"""The car. Everything here asks the page how fast it is going. The road's own tone, bent three and a half semitones, is an F, an F and an A."""
import numpy as np

from soundings.players import road
from soundings.players.field import found, whole
from soundings.sound import SR, band, bell, both, db, fx, put, room, silence, trim
from .score import FOOT, GAP, KEY, PLATE, SCORE as s, SLAB, STILL, fast, joints


def wheels():
    """The road is the drum: in the verses its joints are the only kick there is. In the choruses the drummer has one of his own, and they are the click in front of the man's consonant."""
    where = lambda t: next(n for n, (a, k) in reversed(s.form.items()) if t > s.at(a) - .15 or n == "away")

    def hard(t, i):
        return dict(away=1.0, lock=.95, v1=1.0, pre1=1.0, on1=.9, v2=.9, dark=1.0, brake=.55).get(where(t), .5)
    y = road.thumps(s, joints(), hard=hard)
    # until he sings it is rubber and not doom: the floor under it comes with the men, and all of it with the verse
    k, v = s.at(s.S("lock")), s.at(s.S("v1"))
    w = np.interp(np.arange(s.N) / SR, [k - .4, k - .3, v - .4, v - .3], [1, .55, .55, 0]).astype("f")[:, None]
    return y * (1 - w) + (.45 * y + .8 * band(y, 130, 4000)) * w


def plate():
    """A steel plate over a hole somebody dug: front wheels, back wheels, and it rocks once."""
    out, t = silence(s.N), s.lead + PLATE * SLAB
    for o, at, n, v in ((-.125 * SLAB, 7.12, -2, -4), (0, 4.89, -3, 0), (.19, 6.25, -1, -12)):
        x = band(found("clanks", at - .012, .5, semis=n, peak=.8), 260, 12000)
        put(out, trim(x, .002, .2), t + o - .01, v, -.12)
    return out


def window():
    """His window is down an inch. When the road has answered him he winds it nearly shut, to hear better, and all the way when he starts to talk."""
    rng = np.random.default_rng(9)
    a, k, z = s.lead + (GAP + 1.3) * SLAB, s.at(s.S("lock")), s.at(s.S("v1")) - .12
    m = int((z + .3) * SR)
    x = rng.normal(0, 1, (m, 2)).astype("f")
    clock, some = np.arange(m) / SR, lambda step, make: np.interp(np.arange(m) / SR, (k := np.arange(0, z + 1, step)), make(len(k)))
    slow = some(.03, lambda n_: np.convolve(rng.normal(0, 1, n_), np.hanning(9) / 2.2, "same"))
    gust = some(.4, lambda n_: rng.uniform(.75, 1.2, n_))
    shut = np.interp(clock, [0, a, k, z - .7, z, z + .02], [0, 0, .55, .55, 1, 1])
    open_, thin = band(x, 250, 5200), band(x, 1900, 9000)
    y = (open_ / open_.std() * (1 - shut)[:, None] ** 1.5 + .5 * thin / thin.std() * (np.sin(np.pi * shut) ** .7)[:, None]) * (gust * (1 + .3 * slow))[:, None].clip(.1)
    y = y * np.interp(clock, [0, .3, z - .03, z], [0, 1, .35, 0])[:, None] * .05 * np.array([1.25, .75])
    out = silence(s.N)
    out[:m] += y.astype("f")
    put(out, trim(band(found("slowthud", 0, .3, peak=.25), 90, 1800), .002, .1), z, -4, -.5)  # the glass goes home in the rubber
    return out


def engine():
    """A real one, a long way down, for as long as nobody has joined in."""
    k = s.at(s.S("lock"))
    y = band(whole("constant")[SR: SR + int((k + 1.5) * SR)], 90, 900)
    y = y / y.std() * .04 * np.interp(np.arange(len(y)) / SR, [0, .4, k - .5, k + 1.4], [0, 1, .8, 0]).astype("f")[:, None]
    out = silence(s.N)
    out[: len(y)] += y
    return out


def tyres():
    y = road.rolling(s, fast, 0, STILL, begin=3.0)
    v, p, d, c = (s.at(s.S(k)) for k in ("v1", "pre1", "dark", "c3"))
    return y * np.interp(np.arange(s.N) / SR, [0, .35, v, v + 2, p, d - .1, d + .4, c - .1, c, FOOT - .05, FOOT + .25, STILL - .3, STILL], [0, .6, .55, .32, .16, .16, .5, .5, .16, .16, .8, .9, 0]).astype("f")[:, None]


def sings():
    """The same road ringing on the notes the four men stand on, a long way under them. It comes back when the headlights go off."""
    y = road.rolling(s, fast, 0, STILL, begin=3.0, sings=(53, 60, 65, 69), power=.7, dark=(1200, 5000), q=40)
    v, p, d, c = (s.at(s.S(k)) for k in ("v1", "pre1", "dark", "c3"))
    return y * np.interp(np.arange(s.N) / SR, [v - .5, v + 2, p - 1, p, d, d + 1, c - .2, c, FOOT - .05, FOOT + .1, STILL - .25, STILL], [0, .2, .2, 0, 0, .6, .6, 0, 0, .3, .2, 0]).astype("f")[:, None]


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


PLAYERS = dict(plate=plate, window=window, engine=engine, cabin=cabin, wheels=wheels, tyres=tyres, sings=sings, cooling=cooling, car=car)
