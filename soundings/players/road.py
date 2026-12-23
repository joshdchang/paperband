"""A concrete road under a car, on the song's own clock: the joints between the slabs, the tyres singing over them, the brakes, and the engine ticking as it cools.

The arithmetic that makes it music: a car's wheels are about 2.75 m apart. At 62 miles an hour that is a tenth of a second, a sixteenth at 150 beats a minute, and slabs of 22 m come
every two beats: da-DUM, 75 times a minute. Front wheels, back wheels. Slow the car and both shrink together, so it is the same figure at any speed. Everything here asks the Score for the time, so a song that
changes speed (`pace=`) is a car that does.

    joints(s, a, z)                       [(seconds, how fast, "front" or "back")] from bar a to bar z, at full speed
    thumps(s, joints, hard=)              what the wheels say
    rolling(s, fast, t0, t1, "steady")    a recording of driving whose pitch and strength follow the speed
    cooling(n, times)                     metal ticking"""
import numpy as np

from .. import SR
from ..sound import band, bell, both, fx, put, room, silence, trim
from .field import whole
from .foley import bend, cut, mono


def joints(s, a, z, every=2.0, base=.25):
    """Where the joints fall in bars a to z of a song at one speed. every: beats between slabs. base: beats between the front wheels and the back ones, which land on the beat.
    While the car speeds up or brakes the song has to say it itself, from the distance: songs/the-shape-of-a-deer/song/score.py does."""
    beats = range(0, round(sum(s.meter(b) for b in range(a, z)) / every))
    return [(s.at(a, i * every - back), 1.0, w) for i in beats for back, w in ((base, "front"), (0, "back"))]


def thumps(s, places, hard=lambda t, i: 1.0, note=41, seed=5, body="concretefist", under="deepthumps", sung=lambda v: 0.0):
    """A wheel dropping over a joint, heard from inside: a floor that booms on `note`, a tyre that slaps, a rattle in the door. Faster is brighter and shorter. sung(speed): 0 to 1, how much of a mouth is in it."""
    rng, out = np.random.default_rng(seed), silence(s.N)
    booms = [cut(under, t - .012, t + .5) for t in (.271, 3.131, 6.033, 8.805, 11.082)]
    fist = cut(body, .004, .5)
    for i, (t, v, which) in enumerate(places):
        big = 1.0 if which == "back" else .62
        g = big * hard(t, i) * rng.uniform(.9, 1.1)
        low = bend(booms[rng.integers(len(booms))], note - 43.0 + (0 if which == "back" else .6) + rng.normal(0, .12))
        slap = bend(fist, note - 39.7 + rng.normal(0, .25))
        n = round((.36 - .12 * min(v, 1)) * SR)
        k = np.arange(n) / SR
        tone = np.sin(2 * np.pi * 440 * 2 ** ((note - 69) / 12) * k + .5 * np.sin(2 * np.pi * 31 * k) * np.exp(-k / .02)) * np.exp(-k / (.085 if which == "back" else .06)) * np.minimum(1, k / .004)
        y = np.zeros(n)
        y[: min(n, len(low))] += .8 * low[:n]
        y[: min(n, len(slap))] += (.3 + .35 * v) * slap[:n]
        y += .75 * tone
        y = band(y.astype("f"), 34, 700 + 2600 * v)
        m = sung(v)
        if m:
            y = (1 - .5 * m) * y + m * band(y, 420, 900) * 1.6 + m * .7 * band(y, 1000, 1500)
        put(out, trim(y, .001, .05), t - .003, 20 * np.log10(max(g, 1e-3)) - 9, rng.uniform(-.06, .06) + (-.05 if which == "front" else .05))
    return out


def rolling(s, fast, t0, t1, name="steady", begin=2.0, semis=3.3, floor=.0, power=1.6, dark=(300, 2600), sings=(), q=34, seed=1):
    """The tyres. fast(seconds) -> 0 to 1. semis: how much the recording is bent at full speed (choose it so that what the road sings is in the key). It climbs to there as the car does, and falls when it brakes.
    sings: notes the road rings at full speed, as a grooved road does; they slide with the speed too, because it is the recording that is rung and then played faster and slower. q: how narrow, 20 wind, 60 nearly a flute."""
    n = round((t1 - t0) * SR)
    t = t0 + np.arange(n) / SR
    v = np.array([max(fast(q), .015) for q in t[::480]])
    v = np.interp(np.arange(n) / 480, np.arange(len(v)), v)
    x = whole(name)[round(begin * SR):]
    if sings:
        x = ringing(x[: 60 * SR], [p - semis for p in sings], q)
    at = np.cumsum(v * 2 ** (semis / 12))
    at = at % (len(x) - 2)
    i = at.astype(int)
    w = (at - i).astype("f")[:, None]
    y = x[i] * (1 - w) + x[i + 1] * w
    y = y / (y[np.interp(t, t[::480], [fast(q) for q in t[::480]]) > .9].std() + 1e-9) * .1
    out, wide = np.zeros((n, 2), "f"), np.clip((v - .2) / .8, 0, 1)
    lo, hi = band(y, 45, dark[0]), band(y, 45, dark[1])
    c = (wide ** 1.3).astype("f")[:, None]
    out = (lo * (1 - c) + hi * c) * (floor + (1 - floor) * v ** power).astype("f")[:, None]
    full = silence(s.N)
    put(full, trim(out.astype("f"), .25, .02), t0)
    return full


def ringing(x, notes, q=34):
    """Any noise, heard through a few strings: only what is near these notes and the octave over each."""
    from scipy.signal import iirpeak, lfilter
    out = np.zeros_like(x)
    for p in notes:
        for up, g in ((0, 1.0), (12, .35), (19, .12)):
            f = 440 * 2 ** ((p + up - 69) / 12)
            b, a = iirpeak(f, q * (1 + up / 30), SR)
            y = lfilter(b, a, x, axis=0)
            y = lfilter(b, a, y, axis=0)
            out += (g * y / (y.std() + 1e-9)).astype("f")
    return out


def cooling(n, times, seed=3, note=88):
    """An exhaust shrinking as it cools: small, hard, dry, never twice from the same place, each one duller than the one before. times: [(seconds, how loud)]."""
    rng, out = np.random.default_rng(seed), silence(n)
    tick = mono("tapick")[: round(.03 * SR)]
    tick = tick / abs(tick).max()
    for i, (t, g) in enumerate(times):
        k = np.arange(round(.16 * SR)) / SR
        f0 = 440 * 2 ** ((note - .35 * i + rng.normal(0, .8) - 69) / 12)
        y = sum(a * np.exp(-k / d) * np.sin(2 * np.pi * f0 * r * k + rng.uniform(0, 6)) for r, a, d in ((1, 1, .018), (1.63, .7, .011), (2.71, .5, .007), (.41, .5, .024)))
        y[: len(tick)] += 1.4 * bend(np.pad(tick, (0, 400)), -5 + rng.normal(0, 1))[: len(tick)]
        y = band((y * np.minimum(1, k / .0006)).astype("f"), 500, 9000 - 350 * i)
        put(out, trim(y / abs(y).max(), .0004, .02), t, 20 * np.log10(g) - 16, rng.uniform(-.25, .1))
    return out + .35 * room(out, .5, .35, 4200)
