"""One person with their forehead near the glass. The hum from Stay Till the Static carries the tune and a mouth inside it says which vowel (hum.py and
singer.py in soundings/voice, first made for the recut of that song). Other voices arrive while she is still letting go of a word. In the tunnel there is nobody but her, until
the asking starts."""
from dataclasses import replace

import numpy as np

from soundings.sound import db, put, trim
from soundings import ledger
from soundings.voice import hum, singer
from soundings.measure import level
from soundings.sound import bell, comp, fx, shelf
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, TUNE

# section: how bright, how open, how much hum, how much of it an octave down, how late
HOW = dict(v1=(.3, .92, 1.45, .2, .012), c1=(.38, .94, 1.25, .2, .002), v2=(.32, .92, 1.4, .2, .010), c2=(.42, .95, 1.2, .24, .0), tunnel=(.27, .9, 1.55, .3, .012), c3=(.46, .96, 1.15, .28, -.002), out=(.28, .9, 1.55, .2, .015))
CROWD = [(71, .85, .018, .92, 0), (72, -.85, -.004, 1.06, -12), (73, .45, .03, 1.1, 0), (74, -.45, .012, .95, 0), (75, .65, .024, .9, -12), (76, -.65, .006, 1.0, 0)]
lines = lambda name: [r for k, r in TUNE if k == name]
span = lambda rows: (max(0, min(r[0][0] for r in rows) - .3), max(r[-1][0] + r[-1][2] for r in rows) + .6)
even = lambda y, vol: trim((lambda z: z * db(vol - level(z)))(fx(y.astype("f"), comp(-24, 3, 6, 90))), .02, .3).astype("f")


def she(rows, a, z, bright, wide, low, chest, late, seed=841):
    b = singer.performance(rows, a, z - a, seed, late, mouth=1.05, clean=1.0, vary=.4, shake="more")
    y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.1, fat=.3, air=.6)
    h = hum.close(b, low=chest, wide=.62, clear=.3, air=.35)[: len(y)]
    y = y[: len(h)]
    lips = np.interp(np.arange(len(y)) / 48000, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    return np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + (low + .5 * lips) * h / h.std()


def lead():
    out = np.zeros((s.N, 2), "f")
    for name, how in HOW.items():
        rows = lines(name)
        a, z = span(rows)
        for r in rows:
            [ledger.note("lead", t, p, d) for t, p, d, *_ in r]
        put(out, even(she(rows, a, z, *how), -22), a)
    return fx(out, bell(300, -1.5, .8), bell(1500, 1.5, .8), shelf(3000, -2))


def many(rows, who, bright, low=.8, move=None, shut=0., loose=1.8):
    out = np.zeros((s.N, 2), "f")
    a, z = span(rows)
    for seed, pan, late, size, down in who:
        part = [[(t, (move(p, t) if move else p) + down, d, w, k) for t, p, d, w, k in r] for r in rows]
        b = singer.performance(part, a, z - a, seed, late, loose, mouth=1.0, vary=.7, shake="more")
        b = replace(b, lips=np.maximum(b.lips, shut))
        y = singer.sing(b, seed, size=size, bright=bright, open_=.95, dark=1.05, fat=.3, air=.4)
        h = hum.sing(b, seed + 5, size=size, wide=.7, clear=.2)[: len(y)]
        y = y[: len(h)] / y.std() + low * h / h.std()
        put(out, even(np.stack([y, y], 1), -24), a, 0, pan)
    return out


def twins():
    """The same person, twice, at the sides: the reflection."""
    who = [(611, .8, .014, .97, 0), (977, -.8, .022, 1.03, 0)]
    return many(lines("c1")[3:], who, .4) + many(lines("c2"), who, .42) + many(lines("c3"), who, .45)


def above():
    who = [(433, .5, .018, .98, 0), (257, -.5, .026, .94, 0)]
    return many(lines("c2")[3:], who, .42, move=s.above) + many(lines("c3"), who, .45, move=s.above)


def joiners():
    """Mouths nearly shut, arriving on a note of the chord while she is still letting go, and staying when she has gone."""
    out = np.zeros((s.N, 2), "f")
    for name, which in (("c1", (1, 2, 4)), ("c2", (1, 2, 4)), ("c3", (1, 2, 4)), ("v2", (3,))):
        for j in which:
            t, p, d, w, k = lines(name)[j][-1]
            begin = t + .3
            rows = [[(begin, s.above(p, begin + .2), d + s.U * 3.2, "hum", 0)]]
            under = [[(begin + .12, p, d + s.U * 2.8, "hum", 0)]]
            out += many(rows, [CROWD[0], CROWD[3]], .25, 1.4, shut=.6) + many(under, [CROWD[2], CROWD[5]], .25, 1.4, shut=.6)
    return out


def asking():
    """be there: one, then two, then everybody."""
    rows = lines("tunnel")[2:]
    out = many(rows[2:6], CROWD[:2], .35) + many(rows[6:], CROWD, .45)
    return out + many(rows[10:], CROWD[2:4], .5, move=s.above)


PLAYERS = dict(lead=lead, twins=twins, above=above, joiners=joiners, asking=asking)
