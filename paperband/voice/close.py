"""The singer he likes best: a hum, with a little mouth for the vowels, and other people joining as she lets go. Start here; choir.py is the older, brighter voice."""
from dataclasses import replace

import numpy as np

from .. import ledger
from ..measure import level
from ..sound import band, bell, comp, db, fx, put, trim
from . import hum, singer
from .throat import RATE, blur

CROWD = [(71, .85, .014, .92, 0), (72, -.85, -.004, 1.06, -12), (73, .45, .024, 1.1, 0), (74, -.45, .01, .95, 0), (75, .65, .02, .9, -12), (76, -.65, .006, 1.0, 0)]


def span(rows):
    return min(r[0][0] for r in rows) - .3, max(r[-1][0] + r[-1][2] for r in rows) + .6


def even(y, vol):
    y = fx(y.astype("f"), comp(-24, 3, 6, 90))
    return trim(y * db(vol - level(y)), .02, .3).astype("f")


def lead(s, tune, how, seed=841, vary=.4, reach=.075, touch=None, gestures=None):
    """how: {section: (bright, open, how much hum, how much chest, seconds late)}. vary: how differently she treats one long note from the next.
    reach: seconds she takes to get to a big note; .03 goes straight there. touch: {(section, line): how hard she sings it}, 1 if left out; .6 is close to
    talking, and darker. gestures: a gesture.Gestures, and she moves the way he does when he hums instead of the way singer.py says. The marks in singer.py (! < _ ^ = \\ /) say what she does with single notes. Use both: a lead without them makes one gesture all song."""
    out = np.zeros((s.N, 2), "f")
    for name, (bright, wide, low, chest, late) in how.items():
        rows = [r for k, r in tune if k == name]
        a, z = span(rows)
        a = max(0, a)
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note("lead", t, p, d)
        b = (gestures.perform if gestures else singer.performance)(rows, a, z - a, seed, late, mouth=1.0, clean=1.0, vary=vary, reach=reach)
        if touch:
            t, hard = np.arange(len(b.force)) / RATE + a, np.ones(len(b.force))
            for j, r in enumerate(rows):
                hard[(t >= r[0][0] - .12) & (t < r[-1][0] + r[-1][2] + .15)] = touch.get((name, j), 1)
            b = replace(b, force=b.force * blur(hard, .05))
        y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.1, fat=.3, air=.6)
        h = hum.close(b, low=chest, wide=.55, clear=.2, edge=.06, air=.4)[: len(y)]
        y = y[: len(h)]
        lips = np.interp(np.arange(len(y)) / 48000, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
        y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
        put(out, even(y, -22), a)
    return fx(out, bell(300, -1, .8), bell(820, -1.5, .7), bell(2400, 1.5, .8))


def many(s, rows, who=CROWD, bright=.4, low=1.0, move=None, vol=-24, size=1.0):
    """rows sung by several people."""
    out = np.zeros((s.N, 2), "f")
    if not rows:
        return out
    a, z = span(rows)
    a = max(0, a)
    for j, (seed, pan, late, big, down) in enumerate(who):
        part = [[(t, (move(p, t) if move else p) + down, d, w, k) for t, p, d, w, k in r] for r in rows]
        b = singer.performance(part, a, z - a, seed, late, 1.7, mouth=1.0, vary=.8)
        y = singer.sing(b, seed, size=big * size, bright=bright, open_=.96, dark=1.05, fat=.3, air=.5)
        h = hum.sing(b, seed + 5, size=big, wide=.7, clear=.25)[: len(y)]
        y = y[: len(h)] / y.std() + low * h / h.std()
        put(out, even(np.stack([y, y], 1), vol), a, 0, pan)
    return fx(band(out, 140, 11000), bell(400, -3, .7))


def joiners(s, tune, want, beats=2.0, vol=-24):
    """As she lets go of a long note, two others are already holding it and the note above. want(section, line number) -> bool."""
    rows, seen = [], {}
    for name, r in tune:
        k = seen[name] = seen.get(name, -1) + 1
        if not want(name, k):
            continue
        t, p, d, *_ = r[-1]
        bar = s.where(t + .1)[0]
        both = s.tones(bar) & s.tones(min(s.total - 1, bar + 1)) or s.tones(bar)
        up = next(p + q for have in (both, s.tones(bar)) for q in range(3, 13) if (p + q) % 12 in have)  # a note both bars have, or else one this bar has
        rows += [(j, [(t + .06 + .06 * j, q, d + beats * s.U, "OH", 2)]) for j, q in enumerate((up, p))]
    out = np.zeros((s.N, 2), "f")
    for j, (_, r) in enumerate(rows):
        seed, pan, late, size, _ = CROWD[j % 4]
        a, z = span([r])
        a = max(0, a)
        b = singer.performance([r], a, z - a, seed, late, 1.4, vary=.6)
        b = replace(b, force=b.force * np.clip((np.arange(len(b.force)) / RATE - .25) / .4, .12, 1))
        y = singer.sing(b, seed, size=size, bright=.4, open_=.92, dark=1.05, fat=.3, air=.6)
        h = hum.sing(b, seed + 5, size=size, wide=.6)[: len(y)]
        y = y[: len(h)] / y.std() + h / h.std()
        put(out, even(np.stack([y, y], 1), vol), a, 0, pan * .8)
        ledger.note("joiners", r[0][0], r[0][1], r[0][2])
    return band(out, 150, 10000)
