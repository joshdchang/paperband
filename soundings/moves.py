"""What a producer does at one moment and not again: call these from treat(x, desk) in a song's mix. Every one of them is made out of the song's own sounds.

A place is (bar, beat), usually from the page: SHEET.when("coat") is where she sings it. Each of these is a surprise the first time and a habit the second."""
import numpy as np

from . import SR
from .sound import band, db, put, room, trim


def _span(d, at, beats):
    bar, beat = at[:2]
    a = d.score.at(bar, beat)
    return a, a + beats * d.score.U


SHORT = 200  # samples: less than this of a move is none of it


def _inside(d, a, z):
    """Samples from a to z seconds, as far as they are in what is being mixed: soundings mix pre..chorus has only a part, and a move may be before it, after it, or half in it."""
    return max(0, round(a * SR)), min(d.score.N, round(z * SR))


def _cut(y, a, z, fade=.012):
    i, j = max(0, round(a * SR)), max(0, round(z * SR))
    return trim(y[i:j].copy(), min(fade, (z - a) / 4), min(.03, (z - a) / 4)) if j - i > 200 else np.zeros((1, 2), "f")


def _add(x, d, y, when, gain=0.0, pan=0.0):
    if "moves" not in x:
        x["moves"] = np.zeros((d.score.N, 2), "f")
    put(x["moves"], y, when, gain, pan)


def throw(x, d, name, at, beats=1.0, every=.75, times=5, gain=-7, dark=3200, wide=.75):
    """One word goes off down the pier: it comes back every `every` beats, darker and further each time, from the other side, and leaves a long room behind it."""
    if name not in x:
        return
    a, z = _span(d, at, beats)
    y = band(_cut(x[name], a, z), 320, dark)
    mono = y.mean(1)
    for i in range(1, times + 1):
        mono = band(mono, 320, dark * .86 ** i)
        _add(x, d, mono, a + i * every * d.score.U, gain - 3.2 * (i - 1), wide * (-1) ** i)
    tail = room(np.concatenate([y, np.zeros((round(3.2 * SR), 2), "f")]), 3.0, 1.2, 3600)
    _add(x, d, tail, a + .05, gain - 1)


def back(x, d, name, at, beats=2.0, gain=-4, take=1.0, lo=250, hi=7000):
    """The echo of what is about to happen, played backwards into it. take: beats of the coming sound it is made from."""
    if name not in x:
        return
    a, _ = _span(d, at, 0)
    y = _cut(x[name], a, a + take * d.score.U)
    long = round(beats * d.score.U * SR)
    wet = room(np.concatenate([band(y, lo, hi), np.zeros((long, 2), "f")]), 2.4, 1.1, 6500)[:long][::-1].copy()
    if not np.abs(wet).max():
        return
    wet *= (np.linspace(0, 1, len(wet), dtype="f") ** 1.6)[:, None]
    wet *= x[name].std() * 3 / (wet[-long // 3:].std() + 1e-9) if wet.std() else 0
    _add(x, d, trim(wet, .02, .012), a - len(wet) / SR, gain)


def suck(x, d, at, beats=1.0, keep=("lead",), depth=-60):
    """Everybody but `keep` is pulled out in one breath just before a place, so that the place lands."""
    a, _ = _span(d, at, 0)
    s = d.clock
    g = db(np.interp(s, [a - beats * d.score.U, a - .12 * d.score.U, a - .004, a + .001], [0, depth, depth, 0]))
    for k in x:
        if k not in keep and k not in ("moves", "hall", "near"):
            x[k] = x[k] * d.curve(g)


def ring_out(x, d, at, beats=1.0, gain=-9, keep=("lead",)):
    """What hangs in the air after everybody stops: the last `beats` before a stop, in a big room. A stop with nothing after it sounds like a mistake in the file."""
    a, _ = _span(d, at, 0)
    y = sum(_cut(x[k], a - beats * d.score.U, a + .02) for k in x if k not in keep and k not in ("moves", "hall", "near", "throw", "kick", "bass"))
    wet = room(np.concatenate([band(y, 220, 5200), np.zeros((round(2.2 * SR), 2), "f")]), 2.0, 1.1, 4200)
    _add(x, d, trim(wet[len(y):], .012, .5), a, gain)


def under(x, d, at, beats, top=420, open_=.03, keep=()):
    """The band is heard through water: only what is under `top` Hz. It takes open_ seconds to come up again."""
    a, z = _span(d, at, beats)
    p, q = _inside(d, a - .02, z + .05)
    if q - p < SHORT:
        return
    t = np.arange(q - p, dtype="f") / SR + p / SR
    wet = np.interp(t, [a - .01, a + .02, z - open_, z], [0, 1, 1, 0]).astype("f")[:, None]
    for k in x:
        if k not in keep:
            y = x[k][p:q]
            x[k][p:q] = y * (1 - wet[: len(y)]) + 1.4 * band(y, 30, top) * wet[: len(y)]


def far(x, d, names, at, beats, gain=-3, come=.25):
    """These players are at the other end of the pier for a while: no lows, no top, mostly room. come: beats it takes them to get there and back."""
    a, z = _span(d, at, beats)
    g = np.interp(d.clock, [a - .02, a + come * d.score.U, z - come * d.score.U, z], [0, 1, 1, 0])
    i, j = _inside(d, a - .05, z + .05)
    if j - i < SHORT:
        return
    for k in names:
        if k in x:
            y = np.zeros_like(x[k])
            y[i:j] = band(x[k][i:j], 280, 2400)
            y[i:j] = .5 * y[i:j] + 1.1 * room(y[i:j], 2.2, 1.1, 3000)
            c = d.curve(g)
            x[k] = x[k] * (1 - c) + y * c * np.float32(db(gain))


def ride(x, d, names, points):
    """Hands on the faders, beat by beat: points [((bar, beat), dB)], straight lines between them."""
    t = [d.score.at(*p) for p, _ in points]
    g = d.curve(db(np.interp(d.clock, t, [v for _, v in points])))
    for k in names:
        if k in x:
            x[k] = x[k] * g


def open_up(x, d, names, at, beats, low=300, high=12000):
    """A sound that starts shut and opens until everything is in it: the top comes up over `beats`."""
    a, z = _span(d, at, beats)
    (i, j), n = _inside(d, a, z), 8
    if j - i < SHORT:
        return
    how_far = np.linspace(0, n - 1, round(z * SR) - round(a * SR))[i - round(a * SR):][: j - i]
    for k in names:
        if k not in x:
            continue
        y, out = x[k][i:j], np.zeros_like(x[k][i:j])
        for step in range(n):  # eight filters, one fading into the next
            hz = low * (high / low) ** (step / (n - 1))
            w = np.clip(1 - np.abs(how_far - step), 0, 1).astype("f")[:, None]
            out += band(y, 25, hz) * w
        x[k][i:j] = out
