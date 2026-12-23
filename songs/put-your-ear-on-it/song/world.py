"""Where it happens: the middle of a lake at night, with snow on it. Two people's steps, the lake cracking from shore to shore, and the lake's own low sound under the whole song, so quiet you only know it was there when it stops."""
import zlib
from functools import lru_cache

import numpy as np
from scipy.ndimage import uniform_filter1d

from soundings import BUILD
from soundings.world import ice
from soundings.world.field import whole
from soundings import SR
from soundings.sound import band, comp, fx, put, room, shelf, silence, trim
from .score import SCORE as s

S = s.S
GONE = (S("end", 5), 2)  # the lake stops here


def _step(name, a, long, low):
    """One foot in cold snow, close: the crush of it, and the weight under that."""
    y = whole(name)[round(a * SR): round((a + long) * SR)].copy()
    y = trim(fx(band(y, 70, 7500), shelf(4500, -5)), .012, .12)
    y = y / np.abs(y).max()
    w = band(whole("deep")[round(low * SR): round((low + .4) * SR)], 45, 260)
    w = trim(w.copy(), .02, .2)
    w = w / np.abs(w).max()
    n = max(len(y), len(w))
    return .5 * np.pad(y, ((0, n - len(y)), (0, 0))) + .7 * np.pad(w, ((0, n - len(w)), (0, 0)))


def steps():
    """Two at the start. One at the very end, and by then you know that two of them standing is one too many."""
    out = silence(s.N)
    a, b = _step("pass", 3.22, .5, 7.15), _step("pass", 1.93, .5, 2.9)
    put(out, a, s.at(0, 0), 0, -.12)
    put(out, b, s.at(0, 2), 1, .14)
    put(out, a, s.at(S("end", 10), 1), 1, .3)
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
    put(out, big(a), s.at(1, 0) - peak, 0)
    b = _run(seed=8, seconds=.8, width=900, near=6, note=31, ring=1.2, echo=-1, shore=900)
    put(out, big(b), s.at(S("pre1"), 0) - np.abs(b).max(1).argmax() / SR, 1)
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
    """What is left when the lake stops: open air over snow, and the one still lying down breathing in and not letting it go. Made, not recorded."""
    rng = np.random.default_rng(23)
    n = s.N
    hush = lambda lo, hi: band(rng.standard_normal((n, 2)).astype("f"), lo, hi)
    slow = lambda every: np.interp(np.arange(n), np.arange(0, n + every * SR, every * SR), rng.uniform(.55, 1, len(np.arange(0, n + every * SR, every * SR))))[:, None]
    out = 1.0 * hush(140, 520) * slow(2.3) + .28 * hush(1800, 5200) * slow(1.1)
    out = out / out.std() * .0055
    out[: SR // 3] *= np.linspace(0, 1, SR // 3)[:, None]
    # breathing in: air past an open mouth, faster as the chest fills, and then the throat shuts
    m = round(.82 * SR)
    w = rng.standard_normal(m).astype("f")
    two = lambda y: np.stack([y, y], 1)
    air = sum(g * band(two(w), lo, hi) for lo, hi, g in ((420, 820, .8), (1350, 2100, 1.), (2700, 3600, .7), (4200, 7000, .3)))
    k = np.linspace(0, 1, m)
    shape = np.sin(np.pi / 2 * np.clip(k / .72, 0, 1)) ** 1.6 * np.clip((1 - k) / .07, 0, 1) ** .8
    air = (air / air.std() * shape[:, None] * .05).astype("f")
    put(out, air, s.at(S("end", 10), 2.5), 0, .06)
    return out.astype("f")


PLAYERS = dict(steps=steps, runs=runs, lake=lake, night=night)
