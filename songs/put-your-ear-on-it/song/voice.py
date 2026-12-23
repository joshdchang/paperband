"""Who sings. He is close, low and dry, and doesn't raise his voice until the lake does. From the bridge on there is a second person in it, a little to one side, and by the end you can't say which of them is the one who isn't afraid."""
from dataclasses import replace

import numpy as np

from soundings.sound import SR, band, put
from soundings.voice import close
from soundings.voice.gesture import Gestures
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.22, .9, 2.4, .18, .004), pre1=(.26, .92, 2.2, .18, .002), h1=(.42, .95, 1.8, .22, 0), v2=(.28, .92, 2.2, .18, .002), h2=(.46, .96, 1.6, .24, 0), bridge=(.2, .88, 2.6, .18, .01), h3=(.5, .97, 1.5, .26, 0), end=(.18, .88, 2.7, .18, .008))
HARD = dict(v1=(.72, .6, .75, .72, .66, .72, .68, .55), pre1=(.72, .8), h1=(1, .8, 1, .85, .9, .7), v2=(.85, .75, .8, .8), h2=(1, .85, 1.02, .9, .95, .75), bridge=(.62, .56, .6, .58, .68), h3=(1.05, .9, 1.06, .95, 1, .85), end=(.55, .42))


class Person(Gestures):
    """His movements, and on top of them the thing a listener missed (it was "a flute" to five of them): no two notes begin alike. Straight in, scooped from under, leaned on, or out of a breath;
    a long one thins or blooms, not both; the shake comes in the last third and only sometimes; a little word is let go of early."""

    WAYS = dict(straight=.34, scoop=.26, lean=.22, breath=.18)

    def perform(self, lines, begin, seconds, seed, late=0.0, **rules):
        b = super().perform(lines, begin, seconds, seed, late, **rules | dict(mouth=1.3))  # the vowels have to be told apart
        rng = np.random.default_rng(seed + 77)
        t = np.arange(len(b.pitch)) / RATE + begin - late
        f, e, lips, shape, airy = b.pitch.copy(), b.force.copy(), b.lips.copy(), b.shape.copy(), b.airy.copy()
        up = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
        before = None
        for line in lines:
            for j, (a, p, d, w, k) in enumerate(line):
                u, end = t - a, j + 1 == len(line)
                joined = not end and line[j + 1][0] - a - d < .02
                near = (u > -.15) & (u < d + .35)
                if w.strip("*^!<_=/").startswith("~"):
                    continue
                names = [n for n in self.WAYS if n != before and not (n == "breath" and j and d < .4)]
                odds = np.array([self.WAYS[n] for n in names])
                way = before = str(rng.choice(names, p=odds / odds.sum()))
                if way == "scoop":
                    f -= near * rng.uniform(.7, 1.6) * np.exp(-np.maximum(u, 0) / rng.uniform(.035, .06)) * up((u + .05) / .05)
                    e *= 1 - near * .3 * np.exp(-(np.maximum(u, 0) / .06) ** 2) * (u > -.05)
                elif way == "lean":  # hit, and at once let off
                    e *= 1 + near * (.3 * np.exp(-((u - .035) / .035) ** 2) - .22 * up((u - .06) / .12) * (u < d))
                    f += near * .22 * np.exp(-np.maximum(u - .01, 0) / .05) * (u > -.01)
                elif way == "breath":
                    e *= 1 - near * .75 * (1 - up((u + .02) / rng.uniform(.12, .2))) * (u > -.06)
                    airy = np.maximum(airy, near * np.exp(-((u - .02) / .07) ** 2))
                else:
                    e *= 1 - near * .8 * (u > -.05) * (u < -.004)
                if d < .3 and k != 2 and joined:  # a little word is short
                    cut = d * rng.uniform(.62, .85)
                    e *= 1 - near * .7 * up((u - cut) / .035) * (1 - up((u - d + .03) / .03))
                if d > .5:
                    x = u / d
                    on = near * (u > 0)
                    if rng.random() < .55:  # it blooms: starts small, opens, stops while it is open
                        e *= 1 + on * (-.42 + .62 * up(x / .8))
                        shape *= (1 + (on * .16 * up(x / .7) * (1 - up((x - 1) / .1))))[:, None] ** np.array([1, .4, 0])
                    else:  # it thins: the voice goes and the breath stays
                        e *= 1 - on * .62 * up((x - .15) / .85)
                        shape *= (1 - (on * .14 * up((x - .2) / .8) * (1 - up((x - 1) / .1))))[:, None] ** np.array([1, .4, 0])
                        airy = np.maximum(airy, on * .7 * up((x - .5) / .5) * (u < d + .2))
                    if d > .8 and rng.random() < .45:
                        f += on * up((x - .66) / .16) * up((d + .03 - u) / .1) * rng.uniform(.12, .24) * np.sin(2 * np.pi * (rng.uniform(4.5, 5.2) * u + rng.uniform(.1, .5) * np.maximum(u - .6 * d, 0) ** 2 + .12 * np.sin(2.1 * u + j)))
                if end and rng.random() < .45:
                    f -= near * rng.uniform(.8, 2) * up((u - d + .1) / .16)
        return replace(b, pitch=blur(f, .004), force=np.clip(blur(e, .005), 0, 1.2), airy=np.clip(airy, 0, 1.3), shape=shape, lips=lips)


def _breaths():
    """What air there is before a line, if there is room for any: in through an open mouth, quicker the harder the line, stopping just before the voice. Never the same twice, and not before every line."""
    rng, out, last = np.random.default_rng(40), np.zeros((s.N, 2), "f"), 0
    for name, r in TUNE:
        a, gap = r[0][0], r[0][0] - last
        last = r[-1][0] + r[-1][2]
        if gap < .38 or rng.random() < .3:
            continue
        long = min(rng.uniform(.24, .46), gap * .7)
        n = round(long * SR)
        k, w = np.linspace(0, 1, n), rng.standard_normal(n).astype("f")
        w = np.stack([w, w], 1)
        y = sum(g * band(w, lo * m, hi * m) for lo, hi, g in ((480, 900, .6), (1400, 2200, 1.), (2700, 3800, .8), (4500, 8000, .35)) for m in [rng.uniform(.92, 1.08)])
        y = y / y.std() * (np.sin(np.pi / 2 * np.clip(k / .75, 0, 1)) ** 1.8 * np.clip((1 - k) / .12, 0, 1))[:, None]
        put(out, (y * .0085 * (1.3 if name.startswith("h") else 1) * rng.uniform(.7, 1.2)).astype("f"), a - long - rng.uniform(.03, .07))
    return out


def lead():
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}, gestures=Person()) + _breaths()


def two():
    """The other one: a man, an octave under, who hasn't made a sound until he is allowed nearer. One person, not a choir."""
    rows = page.sings("two")
    return close.many(s, rows, [(75, .3, .018, 1.16, -12)], .3, 1.9) if rows else 0


PLAYERS = dict(lead=lead, two=two)
