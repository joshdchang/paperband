"""Who sings: the hum of the recut of Stay Till the Static, one person telling another. She was chosen blind on While It Catches and is the same here, in a key where she never goes over A flat 4. Then everybody at the light, on the leap."""
from dataclasses import replace

import numpy as np

from soundings import ledger
from soundings.sound import band, bell, fx, put, shelf
from soundings.voice import close, hum, singer
from soundings.voice.throat import RATE, blur, ramp
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.16, .86, 2.9, .13, .012), pre=(.2, .88, 2.6, .14, .006), c1=(.24, .9, 2.4, .15, .002), v2=(.17, .86, 2.8, .13, .008), c2=(.24, .9, 2.4, .15, .002), bridge=(.16, .86, 2.9, .13, .014), c3=(.25, .9, 2.3, .16, 0),
           home=(.24, .9, 2.4, .15, .004), end=(.16, .86, 2.9, .13, .014))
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
        b = singer.performance(rows, a, z - a, 841, late, mouth=1.05, clean=1.0, vary=.4)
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


def everybody():
    """The same three words and the same leap, soft and wide, and an octave under."""
    return close.many(s, page.sings("all"), close.CROWD, .3, 1.3)


def high():
    """In the last chorus somebody finds the part above hers. Nobody has had it before."""
    return close.many(s, page.sings("high"), close.CROWD[:4:2] + close.CROWD[3:6:2], .3, 1.5)


def people():
    """The ones at the light, a long way off: the first voices on the record, and what is there when the car gets close."""
    return close.many(s, page.sings("people"), close.CROWD, .24, 1.6)


def ask():
    """The second time, her question comes back from the others."""
    return close.many(s, page.sings("ask"), close.CROWD[1:5], .26, 1.5)


def doubles():
    """Herself again, one each side, when it is too big for one of her."""
    rows = [(k, r) for k, r in TUNE if k in ("c1", "c2", "c3", "home")]
    out = 0
    for seed, side in ((907, -.85), (1311, .85)):
        y = band(close.lead(s, rows, {k: (.42, .93, 1.2, .1, .012) for k in ("c1", "c2", "c3", "home")}, seed=seed, vary=.8, reach=.032), 190, 12000)
        out = out + y.mean(1, keepdims=True) * np.sqrt([1 - side, 1 + side]).astype("f")
    return out


def joiners():
    """Two people already holding her note as she lets go of it."""
    lets_go = dict(v1=(1, 4), pre=(0,), c1=(1, 3, 4, 5), v2=(1, 3), bridge=(1, 2, 5), c2=(1, 3, 4), c3=(1, 3, 4, 5), home=(0,))
    return close.joiners(s, TUNE, lambda k, j: j in lets_go.get(k, ()), 2.0)


PLAYERS = dict(lead=lead, hummed=hummed, everybody=everybody, high=high, people=people, ask=ask, doubles=doubles, joiners=joiners)
