"""Who sings: one person, close, who starts by telling you and ends by shouting it down the street. Only vowels until somebody real sings it.

The page is written between C4 and F5, and this stand-in sings it an octave down, where the person who will really sing it is. Up where it is written, two listeners heard an owl, a yodel and a cartoon."""
from dataclasses import replace

import numpy as np

from soundings import SR, ledger
from soundings.sound import band, bell, fx, put, room, silence
from soundings.voice import airy, close, hum, singer
from soundings.voice.gesture import Gestures
from soundings.voice.manner import mean
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

DOWN = -12
# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.5, .95, 1.2, .18, .004), c1=(.68, .98, .9, .2, 0), v2=(.55, .95, 1.1, .18, .003), c2=(.74, 1, .8, .2, -.002), cross=(.42, .92, 1.5, .16, .008), days=(.55, .95, 1.1, .18, .004), dodge=(.45, .93, 1.4, .16, .006), c3=(.85, 1, .65, .22, -.004), home=(.6, .97, 1.1, .2, 0), last=(.34, .9, 1.7, .15, .012))
HARD = dict(v1=(.8, .7, .8, .85, .8, .85, .75), c1=(.95, .85, .9, .9, 1, .6), v2=(.75, .8, 1, .7, .8, .75), c2=(1, .85, .95, .9, 1.05, .6), cross=(.7, .6, .7, .65), days=(.6, .7, .6, .8, .7, .9, 1), home=(1, .75), last=(.5,))
# how each breath comes in and is let go (soundings/voice/manner.py): no two in a row the same
WAYS = dict(v1=["clean fade", "sigh cut", "push cut", "lean fade", "clean cut", "clean fall", "sigh fade"], c1=["push cut", "clean fall", "clean swell", "push fade", "push cut", "sigh fall"], v2=["clean fade", "push cut", "clean swell", "sigh fall", "lean cut", "clean fade"],
            c2=["push cut", "sigh fall", "push swell", "clean fade", "push cut", "sigh cut"], cross=["sigh fade", "clean swell", "lean fade", "sigh fall"], days=["clean cut", "sigh fall", "clean fade", "push cut", "clean fade", "push cut", "push swell"],
            dodge=["push fade", "sigh cut", "clean fade", "sigh fall"], c3=["push cut", "clean fall", "push swell", "push fade", "push fall", "push cut", "clean swell"], home=["push fade", "sigh fall"], last=["sigh fade"])


def person(name, rows, down=DOWN, much=.4, air=.1, seed=841, his=False, dark=.85):
    """One section, sung: (seconds it begins, (n, 2)). much: how far his bends go, 1 all the way. air: breath inside the notes."""
    bright, wide, low, chest, late = HOW[name]
    a, z = close.span(rows)
    a = max(0, a)
    row = [[(t, p + down, d, w, k) for t, p, d, w, k in r] for r in rows]
    b = Gestures().perform(row, a, z - a, seed, late, much=much, mouth=1.25, clean=1.0, vary=.8, reach=.018) if his else singer.performance(row, a, z - a, seed, late, mouth=1.25, clean=1.0, vary=.9, reach=.018)
    t, hard = np.arange(len(b.force)) / RATE + a, np.ones(len(b.force))
    for j, r in enumerate(rows):
        hard[(t >= r[0][0] - .12) & (t < r[-1][0] + r[-1][2] + .15)] = HARD.get(name, (1,))[j % len(HARD.get(name, (1,)))]
    b = replace(b, force=b.force * blur(hard, .05))
    b, _ = mean(b, row, a, WAYS[name])
    y = singer.sing(b, 341, size=1.04, bright=bright, open_=wide, dark=dark, fat=.3, air=.6)
    h = hum.close(b, low=chest, wide=.6, clear=.35, edge=.08, air=.4)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
    y = y + air * airy.breath(y, seed)[: len(y)]
    return a, fx(close.even(y, -22), bell(240, -1.5, .8), bell(820, -1, .7), bell(2600, 2, .8)).astype("f")


def lead():
    out, by = silence(s.N), {}
    for k, r in TUNE:
        by.setdefault(k, []).append(r)
        for t, p, d, *_ in r:
            ledger.note("lead", t, p + DOWN, d)
    for k, rows in by.items():
        a, y = person(k, rows)
        put(out, y, a)
    return out


def other():
    """The one next door, who only ever says her own words back. The first time there is a wall in between: what a wall lets through is under 700 Hz. The last time there isn't."""
    rows = page.sings("other")
    c2 = [r for r in rows if s.section(s.where(r[0][0] + .05)[0])[0] == "c2"]
    out = [r for r in rows if r not in c2]
    one = [(88, .35, .012, 1.1, DOWN)]
    wall = band(close.many(s, c2, one, .4, 1.6), 120, 750)
    return .9 * wall + .6 * room(wall, .5, .5, 1500) + close.many(s, out, [*one, (89, .8, .03, 1.02, DOWN), (90, .1, .02, .95, DOWN)], .5, 1.0)


PLAYERS = dict(lead=lead, other=other)
