"""Where it happens: the middle of a lake at night, with snow on it. Two people's steps, the lake cracking from shore to shore, and the lake's own low sound under the whole song, so quiet you only know it was there when it stops."""
import numpy as np
from scipy.ndimage import uniform_filter1d

from soundings.players import ice
from soundings.players.field import whole
from soundings.sound import SR, band, bell, fx, put, room, shelf, silence, trim
from .score import SCORE as s, SHEET as page

S = s.S
GONE = (S("end", 9), 0)  # the lake stops here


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
    put(out, a, s.at(S("end", 12), 2), 1, .3)
    return out + .1 * room(band(out, 200, 3000), 2.4, 1.1, 2600)[: s.N]


def runs():
    """The whole width of it. Twice in the song: before anybody has said anything, and when he says that's the good noise."""
    real = whole("crack1").mean(1)
    real = real / np.abs(real).max()
    out = silence(s.N)
    a = ice.run(3, seconds=1.35, width=1100, near=16, real=real, note=26, ring=1.2, echo=-6, shore=1300)
    peak = np.abs(a).max(1).argmax() / SR
    put(out, a, s.at(1, 0) - peak + .0, 0)
    b = ice.run(8, seconds=.8, width=900, near=6, real=real, note=31, ring=1.2, echo=-7, shore=900)
    put(out, b, s.at(S("pre1"), 0) - np.abs(b).max(1).argmax() / SR, 1)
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


PLAYERS = dict(steps=steps, runs=runs, lake=lake)
