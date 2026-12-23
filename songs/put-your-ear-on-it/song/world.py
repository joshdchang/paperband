"""Where it happens: the middle of a lake at night, with snow on it. Two people's steps, the lake cracking from shore to shore, and the lake's own low sound under the whole song, so quiet you only know it was there when it stops."""
from functools import lru_cache

import numpy as np
from scipy.ndimage import uniform_filter1d

from paperband.world import ice
from paperband.world.field import whole
from paperband import SR
from paperband.sound import band, bell, fx, put, room, shelf, silence, trim
from .score import K, SCORE as s, SHEET as page

S = s.S
GONE = (S("end", 5), 2)  # the lake stops here


def _step(a, long=.85):
    """One foot in cold snow, close, heel to toe. Whole and by itself: with a weight put under it, it was heard as a bump."""
    y = whole("snow6")[round(a * SR): round((a + long) * SR)].copy()
    y = trim(fx(band(y, 90, 11000), bell(180, 3, .8)), .03, .2)
    return y / np.abs(y).max()


def steps():
    """Two at the start, and the same two at the very end, and by then you know that two of them standing is one too many."""
    out = silence(s.N)
    a, b = 1.5 * _step(1.6), .9 * _step(4.15)
    put(out, a, max(0, s.at(0, 0) - .15), 0, -.12)
    put(out, b, max(0, s.at(0, 2) - .15), 1, .14)
    put(out, .42 * a, max(0, s.at(S("end", 10), 0) - .15), 0, -.12)  # the first bar again, foot for foot. Where the lake answered, it doesn't
    put(out, .36 * b, max(0, s.at(S("end", 10), 2) - .15), 1, .14)
    return out + .1 * room(band(out, 200, 3000), 2.4, 1.1, 2600)[: s.N]


@lru_cache(None)
def splinters():
    """Real ice, breaking: what every crack here is made of."""
    out = []
    for name, cuts in dict(crack1=[(0, .5)], crack4=[(0, .5)], field1=[(.95, .3), (3.17, .3), (8.68, .3), (12.76, .3), (3.45, .2), (13.12, .2)], icestep=[(.55, .4)]).items():
        x = whole(name).mean(1)
        out += [g / np.abs(g).max() for a, long in cuts if len(g := x[round(a * SR): round((a + long) * SR)]) > 2000]
    return out


def runs():
    """The lake breaking, close. Before anybody has said anything it goes the whole way across, past your feet; one thing answers, a long way off. Once more, and that time it is where the machine begins."""
    out = silence(s.N)

    def crack(bar, beat, loud, way=1, top=None, edge=0, **how):
        y = ice.rift(splinters(), way=way, **how)
        y = band(y, 25, top) if top else y
        y = fx(y, shelf(4500, edge)) if edge else y
        y = y / np.abs(y).max()
        put(out, loud * y, s.at(bar, beat) - .46 * how["seconds"], 0)  # it is nearest, and heaviest, on the beat
    crack(1, 0, .145, edge=-5, seed=5, seconds=1.1, width=420, deep=1.6)
    mine = [r for r in page.notes("pew", 50, .7) if r[0] < s.S("cabin")]
    for i, (b, q, *_, v) in enumerate(mine):
        crack(b, q, .1 * v ** 1.3, way=(-1, 1)[i % 2], top=2200, seed=4 + 7 * i, seconds=(.4, .3, .22)[i], width=170, near=55, deep=1.5, after=1.6)
    crack(S("pre1"), 0, .15, top=260, seed=3, seconds=.9, width=300, near=40, deep=3., after=2.2)  # the good noise: all weight
    crack(S("h1"), 0, .18, edge=-3, way=-1, seed=5, seconds=1.9, width=700, near=12, deep=1.6)  # the one from the beginning, and this time it is the first beat of the machine
    # what comes back for "holding", the first time: low, and from the other side of the lake. The second time nothing does, and nobody says so
    crack(S("h1", 7), 0, .1, top=420, seed=31, seconds=.5, width=200, near=60, deep=2.2, after=1.8)
    crack(S("h3", 12), 0, .11, top=700, way=-1, seed=31, seconds=.5, width=200, near=60, deep=2.2, after=1.8)  # and once more, when he says I
    return out


def lake():
    """The real one, at Yellowstone, in December (National Park Service). Under everything, and then not."""
    r = 2 ** ((K + 1) / 12)
    y = band(whole("singinglake"), 104 / r, 1416 / r)  # slowed, it still ends where it ended
    n = s.N
    k = np.arange(n) * r + 52 * SR
    y = np.stack([np.interp(k % (len(y) - 1), np.arange(len(y)), c) for c in y.T], 1).astype("f")
    e = np.sqrt(uniform_filter1d((y ** 2).mean(1), 24000) + 1e-9)[:, None]
    y = (y / e ** .7).astype("f")
    z = round(s.at(*GONE) * SR)
    y[z:] = 0
    y[z - 400: z] *= np.linspace(1, 0, 400)[:, None]
    y[: SR // 2] *= np.linspace(0, 1, SR // 2)[:, None]
    return y / y.std() * .02


def night():
    """What is left when the lake stops: open air over snow. Made, not recorded. (A breath held after the last step was tried: a listener found it detached from the singing.)"""
    rng = np.random.default_rng(23)
    n = s.N
    hush = lambda lo, hi: band(rng.standard_normal((n, 2)).astype("f"), lo, hi)
    slow = lambda every: np.interp(np.arange(n), np.arange(0, n + every * SR, every * SR), rng.uniform(.55, 1, len(np.arange(0, n + every * SR, every * SR))))[:, None]
    out = hush(140, 520) * slow(2.3) + .07 * hush(900, 2600) * slow(1.1)
    out = out / out.std() * .005
    out[: SR // 3] *= np.linspace(0, 1, SR // 3)[:, None]
    return out.astype("f")


PLAYERS = dict(steps=steps, runs=runs, lake=lake, night=night)
