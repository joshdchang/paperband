"""Where it happens: the middle of a lake at night, with snow on it. Two people's steps, the lake cracking from shore to shore, and the lake's own low sound under the whole song, so quiet you only know it was there when it stops."""
import zlib
from functools import lru_cache

import numpy as np
from scipy.ndimage import uniform_filter1d

from soundings import BUILD
from soundings.world import ice
from soundings.world.field import whole
from soundings import SR
from soundings.sound import band, bell, comp, fx, put, room, silence, trim
from .score import SCORE as s, SHEET as page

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
    put(out, .6 * a, max(0, s.at(S("end", 10), 0) - .15), 0, -.12)  # the first bar again, foot for foot. Where the lake answered, it doesn't
    put(out, .5 * b, max(0, s.at(S("end", 10), 2) - .15), 1, .14)
    return out + .1 * room(band(out, 200, 3000), 2.4, 1.1, 2600)[: s.N]


@lru_cache(None)
def _run(**how):
    """One is a minute's sums, and it never changes unless it is asked to: kept in build/."""
    kept = BUILD / f"run-{zlib.crc32(repr(sorted(how.items())).encode())}.npy"
    if not kept.exists():
        real = whole("crack1").mean(1)
        np.save(kept, ice.run(real=real / np.abs(real).max(), **how))
    return np.load(kept)


def runs():
    """The whole width of it. Twice in the song: before anybody has said anything, and when he says that's the good noise."""
    out = silence(s.N)
    # the snap is only its nearest metre: what frightens is how much lake there is behind it, so the body is lifted up to the snap
    big = lambda y: fx(y / np.abs(y).max() * .9, comp(-34, 4, 3, 160), comp(-24, 3, 20, 400))
    a = _run(seed=3, seconds=1.35, width=1100, near=16, note=26, ring=1.2, echo=0, shore=1300)
    a = a / np.abs(a).max()
    peak = np.abs(a).max(1).argmax() / SR
    put(out, 1.4 * big(a), s.at(1, 0) - peak, 0)
    b = _run(seed=8, seconds=.8, width=900, near=6, note=31, ring=1.2, echo=-1, shore=900)
    put(out, big(b), s.at(S("pre1"), 0) - np.abs(b).max(1).argmax() / SR, 1)
    # "when it's holding", and this is what holding sounds like: close, half across the lake, in the hole the band left
    c = _run(seed=31, seconds=.42, width=650, near=45, note=26, ring=1., echo=-4, shore=1150, bits=70, keep=3.)
    c = c / np.abs(c).max()
    for i, bar in enumerate((S("h1", 7), S("h2", 7), S("h3", 7))):
        put(out, 1.1 * big(c[:, ::-1] if i % 2 else c), s.at(bar, 0) - .03, 0)
    # the two after it are further out. One clean fall is a laser in a film; a real crack is a few dozen of them, a hundred metres apart, in a heap
    for i, (b, q, n, _, v) in enumerate(r for r in page.notes("pew", 50, .7) if r[0] < s.S("cabin")):
        c = _run(seed=21 + i, seconds=(.2, .14, .09)[i], width=520, near=300, note=n - 12, ring=1.3, echo=-40, shore=1500, bits=30, keep=3.)
        c = c / np.abs(c).max()
        c = c[:, ::-1] if i % 2 == 0 else c
        put(out, .7 * big(c) * v ** 1.3, s.at(b, q) - .02, 0)
    return out


def lake():
    """The real one, at Yellowstone, in December (National Park Service). Under everything, and then not."""
    y = band(whole("singinglake"), 110, 1500)
    r = 2 ** (1 / 12)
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
