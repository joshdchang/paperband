"""Who sings. One person, close; then the same person either side of herself, above, and once or twice a few of them together."""
from dataclasses import replace

import numpy as np

from paperband.measure import level
from paperband.sound import band, comp, db, fx, put, trim
from paperband.voice.throat import performance, sing
from .score import SCORE, TUNE

N, above = SCORE.N, SCORE.above


def lines(name):
    return [r for k, r in TUNE if k == name]


def span(rows):
    return rows[0][0][0] - .3, rows[-1][-1][0] + rows[-1][-1][2] + .4


# section: how bright, how open, loudness
HOW = dict(v1=(.45, .9, -24), p1=(.6, .95, -23.4), c1=(.85, 1, -22), v2=(.6, .95, -23.2), p2=(.7, .95, -22.8), c2=(.95, 1, -21.8), t2=(.6, .8, -23.5), bridge=(.5, .92, -24), c3=(1, 1, -21.6), c4=(1.1, 1, -21.4), out=(.4, .85, -25))


def lead():
    out = np.zeros((N, 2), "f")
    for name, (bright, wide, vol) in HOW.items():
        rows = lines(name)
        a, z = span(rows)
        b = performance(rows, a, z - a, 841, .008)
        y = sing(b, 341, size=1.0, bright=bright, open_=wide)
        low = sing(replace(b, force=b.force ** .8), 147, octave=-1, size=.95, bright=.2, open_=.8)
        y = np.stack([y + .13 * low, y + .13 * low], 1)
        y = fx(y, comp(-24, 3, 6, 90))
        put(out, trim(y * db(vol - level(y)), .02, .4).astype("f"), a)
    return out


PAIRS = dict(same=[(611, .8, .014, .97), (977, -.8, .024, 1.03)], above=[(433, .55, .02, .98), (257, -.55, .03, .94)], low=[(389, .4, .01, .95), (199, -.4, .02, .92)],
             crowd=[(71, .9, .03, .9), (72, -.9, -.004, 1.06), (73, .5, .04, 1.1), (74, -.5, .012, .93)])


def people(plan):
    out = np.zeros((N, 2), "f")
    for name, kinds in plan.items():
        rows = lines(name)
        for kind, vol in kinds.items():
            mine = [r for r in rows if kind not in ("crowd", "above") or word_of(r) in ("LEAVE", "ooh") or name in ("p2",)]
            if not mine:
                continue
            a, z = span(mine)
            move = {"above": lambda n: above(n[1], n[0]), "low": lambda n: n[1] - 12, "crowd": lambda n: n[1] - 12}.get(kind, lambda n: n[1])
            for j, (seed, pan, late, size) in enumerate(PAIRS[kind]):
                part = [[(t, (n1 if kind != "crowd" or j % 2 else n1 + 12), d, w, k) for (t, _, d, w, k), n1 in zip(r, map(move, r))] for r in mine]
                y = sing(performance(part, a, z - a, seed, late, 2.0), seed, size=size, bright=dict(same=.8, above=.45, low=.4, crowd=.7)[kind], open_=.95)
                put(out, trim(y * db(vol - 24 - level(np.stack([y, y], 1))), .02, .3).astype("f"), a, 0, pan)
    return fx(band(out, 140, 11000), comp(-28, 3, 8, 110))


def word_of(row):
    return row[0][3].strip(".,")


def sides():
    return people(dict(c1=dict(same=-3), p2=dict(same=-7), c2=dict(same=-1), t2=dict(same=-2), c3=dict(same=0), c4=dict(same=0, low=-6)))


def over():
    return people(dict(c2=dict(above=-2), t2=dict(above=-2), c3=dict(above=0), c4=dict(above=1)))


def crowd():
    return people(dict(c2=dict(crowd=-4), c3=dict(crowd=-1), c4=dict(crowd=0)))


PLAYERS = dict(lead=lead, sides=sides, over=over, crowd=crowd)
