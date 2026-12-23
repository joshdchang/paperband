"""Who sings. He is close, low and dry, and doesn't raise his voice until the lake does. From the last chorus on there is a second person in it, a little to one side, and by the end you can't say which of them is the one who isn't afraid."""
from dataclasses import replace

import numpy as np

from soundings import SR
from soundings.person import desk
from soundings.person.takes import pitch
from soundings.voice import close, worded
from soundings.voice.gesture import Gestures
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.36, 1.0, 1.35, .2, .004), pre1=(.4, 1.0, 1.25, .2, .002), h1=(.56, 1.0, 1.0, .24, 0), v2=(.42, 1.0, 1.25, .2, .002), h2=(.6, 1.0, .9, .26, 0), bridge=(.32, 1.0, 1.5, .2, .01), h3=(.64, 1.0, .85, .28, 0), end=(.3, 1.0, 1.6, .2, .008))
HARD = dict(v1=(.72, .6, .75, .72, .66, .72, .68, .55), pre1=(.72, .8), h1=(.86, .7, .84, .72, .9, .8, .58), v2=(.85, .75, .8, .8), h2=(1, .84, 1.02, .95, 1.02, .9, .5), bridge=(.62, .56, .6, .58, .68), h3=(.6, .52, .64, .6, 1.06, .95, 1.08, 1, 1.08, 1), end=(.55, .42))


class Person(Gestures):
    """His movements, and on top of them the thing a listener missed (it was "a flute" to five of them): no two notes begin alike. Straight in, scooped from under, leaned on, or out of a breath;
    a long one thins or blooms, not both; the shake comes in the last third and only sometimes; a little word is let go of early."""

    WAYS = dict(straight=.54, scoop=.06, lean=.26, breath=.14)

    def perform(self, lines, begin, seconds, seed, late=0.0, **rules):
        b = super().perform(lines, begin, seconds, seed + int(begin), late, **rules | dict(mouth=1.3, much=.55))  # the vowels have to be told apart
        rng = np.random.default_rng(seed + 77 + int(begin))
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
                if way in ("straight", "lean"):  # nearly every note curled up into place, and a listener called it cute: these are all but there. (Clamped harder, a third of a semitone, another called it stiff.)
                    f = np.where((u > (.035 if j else 0)) & (u < min(.22, .6 * d)), np.maximum(f, p - .7), f)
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
                    if d > .8 and rng.random() < .3:
                        f += on * up((x - .66) / .16) * up((d + .03 - u) / .1) * rng.uniform(.12, .24) * np.sin(2 * np.pi * (rng.uniform(4.5, 5.2) * u + rng.uniform(.1, .5) * np.maximum(u - .6 * d, 0) ** 2 + .12 * np.sin(2.1 * u + j)))
                if end and rng.random() < .18:
                    f -= near * rng.uniform(.8, 2) * up((u - d + .1) / .16)
        return replace(b, pitch=blur(f, .004), force=np.clip(blur(e, .005), 0, 1.2), airy=np.clip(airy, 0, 1.3), shape=shape, lips=lips)


SAME = dict(vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def lead():
    """He has the words now: somebody who doesn't exist, an octave under the page, moving the way the hum moved."""
    return worded.lead(s, TUNE, HOW, gestures=Person, who="tenor", seeds=dict(end=2), **SAME)


def hum():
    """The same without words, for whoever is going to sing it: soundings render hum, and mix it in his place."""
    return close.lead(s, TUNE, HOW, gestures=Person(), **SAME)


def two(size=1.09):
    """The other one, where the page is written, an octave over him: nothing before the last chorus, then at his side, and at the end alone, telling him what he told them.
    size: a longer throat on the same notes. As she came, five listeners heard a girl."""
    y = worded.others(s, page.sings("two"), "aunt", pan=.12)
    side = np.abs(y).max(0) / np.abs(y).max()
    at = int(s.at(s.S("bridge")) * SR)
    x = (y[at:] / side).mean(1)
    y[at:] = desk.move(x, pitch(x), size=size)[:, None] * side
    return y


PLAYERS = dict(lead=lead, two=two)
