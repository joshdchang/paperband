"""Who sings: one person, close, who starts by telling you and ends by shouting it down the street. Only vowels until somebody real sings it.

Mostly the hum, low and dark, with a mouth in front of it that says which vowel: the way it is in Stay Till the Static, which every listener here believed sooner than ours. High, ours was an owl; an octave
under that and pushed, a muted trombone. No swoops: a note starts where it is."""
from dataclasses import replace

import numpy as np

from soundings import SR, ledger
from soundings.sound import band, put, room, silence
from soundings.voice import close, hum, singer
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.18, .88, 2.8, .14, .01), c1=(.3, .92, 2.1, .16, .002), v2=(.2, .88, 2.7, .14, .008), c2=(.36, .94, 1.8, .18, 0), cross=(.16, .86, 2.9, .13, .014), days=(.18, .88, 2.8, .14, .01), dodge=(.16, .86, 2.9, .13, .012), c3=(.42, .95, 1.6, .22, -.002), home=(.24, .9, 2.4, .15, .006), last=(.12, .84, 3.0, .13, .02))
HARD = dict(v1=(.8, .7, .8, .85, .8, .85, .75), c1=(.95, .85, .9, .9, 1, .6), v2=(.75, .8, 1, .7, .8, .75), c2=(1, .85, .95, .9, 1.05, .6), cross=(.7, .6, .7, .65), days=(.6, .7, .6, .8, .7, .9, 1), dodge=(.9, .6, .7, .55), c3=(.85, .75, 1, .95, 1.05, 1.05, 1), home=(.75, .6), last=(.42,))


def person(name, rows, seed=841, mouth=1.05, wet=0):
    """One section, sung: (seconds it begins, (n, 2))."""
    bright, wide, low, chest, late = HOW[name]
    a, z = close.span(rows)
    a = max(0, a)
    b = singer.performance(rows, a, z - a, seed, late, mouth=mouth, clean=1.0, vary=.6, reach=.02)
    t, hard = np.arange(len(b.force)) / RATE + a, np.ones(len(b.force))
    for j, r in enumerate(rows):
        hard[(t >= r[0][0] - .12) & (t < r[-1][0] + r[-1][2] + .15)] = HARD[name][j % len(HARD[name])]
    b = replace(b, force=b.force * blur(hard, .05))
    y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.15, fat=.3, air=.7)
    h = hum.close(b, low=chest, wide=.55, clear=.18, edge=.05, air=.4)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    return a, close.even(np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std(), -22)


def lead():
    out, by = silence(s.N), {}
    for k, r in TUNE:
        by.setdefault(k, []).append(r)
        for t, p, d, *_ in r:
            ledger.note("lead", t, p, d)
    for k, rows in by.items():
        a, y = person(k, rows)
        put(out, y, a)
    return out


def other():
    """The one next door, who only ever says her own words back. The first time there is a wall in between: what a wall lets through is under 700 Hz. The last time there isn't."""
    rows = page.sings("other")
    c2 = [r for r in rows if s.section(s.where(r[0][0] + .05)[0])[0] == "c2"]
    out = [r for r in rows if r not in c2]
    one = [(88, .35, .012, 1.1, 0)]
    wall = band(close.many(s, c2, one, .4, 1.6), 120, 750)
    return .9 * wall + .6 * room(wall, .5, .5, 1500) + close.many(s, out, [*one, (89, .8, .03, 1.02, 0), (90, .1, .02, .95, 0)], .5, 1.0)


PLAYERS = dict(lead=lead, other=other)
