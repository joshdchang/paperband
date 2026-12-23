"""Who sings: the soft hum of Stay Till the Static, close, telling one other person something. Others arrive as a line lets go, and in the second half of the chorus the valley has her line with her."""
from dataclasses import replace

import numpy as np

from soundings import ledger
from soundings.sound import bell, fx, put, shelf
from soundings.voice import close, hum, singer
from soundings.voice.throat import RATE, blur, ramp
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
_ALL = dict(v1=(.16, .86, 2.9, .13, .012), pre=(.2, .88, 2.6, .14, .006), c1=(.2, .88, 2.7, .15, .002),
            v2=(.17, .87, 2.8, .13, .01), c2=(.22, .88, 2.6, .15, .002), dawn=(.18, .88, 2.7, .14, .008), c3=(.26, .9, 2.4, .18, 0), out=(.16, .86, 2.9, .14, .012))
HOW = {k: v for k, v in _ALL.items() if any(q == k for q, _ in TUNE)}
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
                pitch -= on * .12 * ramp((u - .8) / .2)
                airy = np.maximum(airy, on * ramp((u - .7) / .25) * (.8, .3, 1)[i % 3])
    return replace(b, pitch=pitch, force=force * swell ** .4, lips=np.clip(blur(lips, .02), 0, 1), airy=blur(airy, .05)), blur(swell, .012), ramp((pitch - 65) / 5)


def chosen(rows, seed=29):
    """She lingers on some words and hurries past others: a big word is come to late and takes it from the one before; the small ones after it catch up. Never the same amount twice."""
    rng, out = np.random.default_rng(seed), []
    for r in rows:
        at = [q[0] for q in r]
        for j in range(1, len(r)):
            room = min(r[j - 1][2], r[j][2])
            at[j] += min(.05, .22 * room) * (rng.uniform(.35, 1) if r[j][4] else -rng.uniform(0, .7))
        ends = at[1:] + [r[-1][0] + r[-1][2]]
        out.append([(t, p, max(.06, min(d + (q[0] - t), e - t)), *rest) for q, t, e in zip(r, at, ends) for _, p, d, *rest in [q]])
    return out


def spoken(rows, a, n):
    """The mouth closes for a moment before a word and the end of a line gives out, some sooner than others. Without it every note is as full as the last, and that is a pipe."""
    t, g, rng = np.arange(n) / RATE + a, np.ones(n), np.random.default_rng(3)
    for r in rows:
        for j, (at, p, d, w, k) in enumerate(r):
            if j and w.strip("^!<_") != "~":
                g *= 1 - (.62 if k else .4) * np.exp(-((t - at + .022) / (.03 if k else .02)) ** 2)
            g *= np.where((t >= at) & (t < at + d), 1.06 if k else rng.uniform(.68, .86), 1)
        at, _, d, *_ = r[-1]
        g *= 1 - (1 - rng.uniform(.25, .7)) * ramp((t - at - d * rng.uniform(.35, .6)) / (d * .5)) * (t < at + d + .3)
    return blur(g, .008)


def mouth(b, rows, a, seed=11):
    """Lips meeting between the words, sometimes a touch and sometimes a whole m, and the big high ones pushed: they start a shade under, hard, and settle. A pipe does none of that."""
    t, rng = np.arange(len(b.lips)) / RATE + a, np.random.default_rng(seed)
    lips, pitch, force = b.lips.copy(), b.pitch.copy(), b.force.copy()
    for r in rows:
        for j, (at, p, d, w, k) in enumerate(r):
            if j and w.strip("^!<_") != "~":
                wide = rng.uniform(.018, .034) * (1.5 if k else 1)
                lips = np.maximum(lips, rng.uniform(.55, 1) * np.exp(-((t - at + .015) / wide) ** 2))
            if k and p >= 64 and d > .3:
                cost = rng.uniform(.3, 1)
                pitch -= .55 * cost * np.exp(-np.maximum(t - at, 0) / .045) * (t > at - .02) * (t < at + d)
                force *= 1 + .22 * cost * np.exp(-((t - at - .07) / .06) ** 2)
    return replace(b, lips=np.clip(blur(lips, .006), 0, 1), pitch=blur(pitch, .004), force=force)


def rounder(b, high, by):
    """The same breath with the throat open wide enough, high up, that the octave above the note is in it."""
    shape = b.shape.copy()
    shape[:, 0] = np.maximum(shape[:, 0], high * by * 440 * np.exp2((b.pitch - 69) / 12))
    return replace(b, shape=shape)


def lead():
    out = np.zeros((s.N, 2), "f")
    for name, (bright, wide, low, chest, late) in HOW.items():
        rows = chosen([r for k, r in TUNE if k == name])
        a, z = close.span(rows)
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note("lead", t, p, d)
        b = singer.performance(rows, a, z - a, 841, late, mouth=1.05, clean=1.0, vary=.2, reach=.02)
        b = replace(b, airy=b.airy * .3, force=b.force * spoken(rows, a, len(b.force)))
        b, swell, high = alive(b, rows, a)
        b = mouth(b, rows, a)
        y = singer.sing(rounder(b, high, 1.4), 341, bright=bright, open_=wide, dark=1.15, fat=.3, air=.7)
        c = rounder(b, high, 2.1)
        h = hum.close(c, low=chest, wide=.55, clear=.18, edge=.05, air=.4)[: len(y)]
        y = y[: len(h)]
        slow = lambda q: np.interp(np.arange(len(y)) / 48000, np.arange(len(q)) / RATE, q).astype("f")[:, None]
        # her octave underneath doesn't thin out as she goes up
        h = h + slow(high) * (hum.close(c, low=chest * 1.7, wide=.55, clear=.18, edge=.05, air=.4)[: len(y)] - h)
        lips = slow(blur(b.lips, .03))
        y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
        y = close.even(y, -22) * slow(swell) ** .6
        put(out, y, a)
    return fx(out, bell(300, -1, .8), bell(820, -2, .7), shelf(2600, -3.5))


def joiners():
    """Two people already holding her note and the one above as she lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section[0] == "c", 2.0)


def crowd():
    """Everybody in the rows: soft, wordless, wide."""
    return close.many(s, page.sings("crowd"), close.CROWD, .3, 1.7)


PLAYERS = dict(lead=lead, joiners=joiners, crowd=crowd)
