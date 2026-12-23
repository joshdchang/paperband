"""Who sings: the hum of the recut of Stay Till the Static, chosen blind on While It Catches, never over G 4 here and never bare. She is in the water, talking up at somebody on a dock."""
from dataclasses import replace

import numpy as np

from soundings import ledger
from soundings.sound import band, bell, fx, put, shelf
from soundings.voice import close, hum, singer
from soundings.voice.throat import RATE, blur, ramp
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.17, .86, 2.8, .13, .010), c1=(.23, .9, 2.4, .15, .002), v2=(.18, .86, 2.7, .13, .008), c2=(.24, .9, 2.4, .15, .002), down=(.17, .87, 2.8, .14, .014), c3=(.25, .9, 2.3, .16, 0))
# What the first hum does with a long note, three ways so no two in a row go alike: (where in the note, how loud)
SWELLS = [((0, .6), (.36, 1), (.76, .84), (1, .5)), ((0, .72), (.2, 1), (.6, .78), (1, .42)), ((0, .5), (.55, 1), (.82, .9), (1, .62))]


def alive(b, rows, a, seed=5):
    """A long note opens and closes as it swells, shakes once it has settled, and gives out at the end of a line. High up, the vowel is an uh and not an oo: an oo there is one bare sine, which is a flute."""
    rng, t = np.random.default_rng(seed), np.arange(len(b.pitch)) / RATE + a
    pitch, force, lips, airy, i = b.pitch.copy(), b.force.copy(), b.lips.copy(), b.airy.copy(), 0
    swell = np.ones(len(t))
    for r in rows:
        for j, (at, p, d, *_) in enumerate(r):
            if d < .6:
                continue
            u = (t - at) / d
            on = ramp((t - at + .03) / .05) * ramp((at + d + .04 - t) / .05)
            where, loud = zip(*SWELLS[i % 3])
            i += 1
            swell *= 1 + on * (np.interp(u, where, loud) - 1)
            shut = np.interp(u, (0, .3, .7, 1), (.5, 0, .1, .6))
            lips += on * np.maximum(0, shut - lips)
            pitch += on * ramp((t - at - .2) / .35) * ramp((at + d - t) / .14) * .12 * np.sin(2 * np.pi * rng.uniform(4.7, 5.4) * (t - at) + rng.uniform(0, 6))
            if j == len(r) - 1:
                pitch -= on * .29 * ramp((u - .8) / .2)
                airy = np.maximum(airy, on * ramp((u - .7) / .25) * (.8, .3, 1)[i % 3])
    return replace(b, pitch=pitch, force=force * swell ** .4, lips=np.clip(blur(lips, .02), 0, 1), airy=blur(airy, .05)), blur(swell, .012), ramp((pitch - 65) / 5)


def rounder(b, high, by):
    """The same breath with the throat open wide enough, high up, that the octave above the note is in it."""
    shape = b.shape.copy()
    shape[:, 0] = np.maximum(shape[:, 0], high * by * 440 * np.exp2((b.pitch - 69) / 12))
    return replace(b, shape=shape)


def lead():
    out = np.zeros((s.N, 2), "f")
    for name, (bright, wide, low, chest, late) in HOW.items():
        rows = [r for k, r in TUNE if k == name]
        a, z = close.span(rows)
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note("lead", t, p, d)
        b = singer.performance(rows, a, z - a, 841, late, mouth=1.05, clean=1.0, vary=.4, reach=.034)
        b, swell, high = alive(b, rows, a)
        y = singer.sing(rounder(b, high, 1.4), 341, bright=bright, open_=wide, dark=1.15, fat=.3, air=.7)
        c = rounder(b, high, 2.1)
        h = hum.close(c, low=chest, wide=.55, clear=.18, edge=.05, air=.4)[: len(y)]
        y = y[: len(h)]
        slow = lambda q: np.interp(np.arange(len(y)) / 48000, np.arange(len(q)) / RATE, q).astype("f")[:, None]
        # her octave underneath doesn't thin out as she goes up
        h = h + slow(high) * (hum.close(c, low=chest * 1.7, wide=.55, clear=.18, edge=.05, air=.4)[: len(y)] - h)
        lips = slow(blur(b.lips, .03))
        y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
        put(out, close.even(y, -22) * slow(swell) ** .6, a)
    return fx(out, bell(300, -1, .8), bell(820, -2, .7), shelf(2600, -3.5))


def hummed():
    return lead()


def joiners():
    """Two others already holding her note as she lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section == "v1" and line in (3, 4))


def everybody():
    """Whoever else has gone in: they ask it after her the second time, and with her at the end."""
    return close.many(s, page.sings("all"), close.CROWD, .3, 1.4)


def below():
    """The last chorus has somebody under her as well, an octave down."""
    rows = [r for r in page.sings("all") if s.section(s.where(r[0][0] + .1)[0])[0] == "c3"]
    return close.many(s, rows, [(81, -.3, .02, .9, -12), (82, .3, .01, .94, -12)], .25, 1.4)


PLAYERS = dict(everybody=everybody, below=below, lead=lead, hummed=hummed, joiners=joiners)
