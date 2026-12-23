"""Who sings. He is close, low and dry, and doesn't raise his voice until the lake does. From the last chorus on there is a second person in it, a little to one side, and by the end you can't say which of them is the one who isn't afraid."""
from dataclasses import replace

import numpy as np

from paperband import SR
from paperband.sound import band
from paperband.voice import worded
from paperband.voice.gesture import Gestures
from paperband.voice.lead import sung_by
from paperband.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.36, 1.0, 1.35, .2, .004), pre1=(.4, 1.0, 1.25, .2, .002), h1=(.56, 1.0, 1.0, .24, 0), v2=(.42, 1.0, 1.25, .2, .002), h2=(.6, 1.0, .9, .26, 0), bridge=(.32, 1.0, 1.5, .2, .01), h3=(.64, 1.0, .85, .28, 0), end=(.3, 1.0, 1.6, .2, .008))
HARD = dict(v1=(.72, .6, .75, .72, .66, .72, .68, .55), pre1=(.72, .8), h1=(.86, .7, .84, .72, .9, .8, .58), v2=(.85, .75, .8, .8), h2=(1, .84, 1.02, .95, 1.02, .9, .5), bridge=(.62, .56, .6, .58, .68), h3=(.6, .52, .64, .6, 1.06, .95, 1.08, 1, 1.08, 1), end=(.55, .42))


class Person(Gestures):
    """His movements, and on top of them the thing a listener missed (it was "a flute" to five of them): no two notes begin alike. Straight in, scooped from under, leaned on, or out of a breath;
    a long one thins or blooms, not both; the shake comes in the last third and only sometimes; a little word is let go of early."""

    WAYS = dict(straight=.54, scoop=.06, lean=.26, breath=.14)

    def perform(self, lines, begin, seconds, seed, late=0.0, **rules):
        seed += int(begin) + (6 if begin > s.at(s.S("end")) else 0)  # the last chorus lost six seconds, and he says the end as he said it before
        b = super().perform(lines, begin, seconds, seed, late, **rules | dict(mouth=1.3, much=.55))  # the vowels have to be told apart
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


# the breath before a line, by its place in the section: some smaller, some not there. All of them, evenly, were "separate little inhalations inserted between phrases"
HUSH = dict(v2={1: -5, 2: -10, 3: -40, 4: -40, 5: -8, 6: -12, 7: -40}, h2={4: -4, 5: -6, 6: -12}, bridge={3: -12, 4: -40})


def lead():
    """He has the words now: somebody who doesn't exist, an octave under the page, moving the way the hum moved."""
    y = sung_by("tenor", s, TUNE, HOW, gestures=Person, seeds=dict(end=2), **SAME)
    t, db = np.arange(s.N) / SR, np.zeros(s.N)
    # his first three lines are from another go, joined in the breath before "walk like": "the most naturally sung" of three
    first = sung_by("tenor", s, [r for r in TUNE if r[0] in ("v1", "pre1", "h1")], HOW, gestures=Person, seeds=dict(v1=2), **SAME)
    walk = [r for k, r in TUNE if k == "v1"][3][0][0]
    over = np.clip((t - walk + .37) / .06, 0, 1).astype("f")[:, None]
    y = first * (1 - over) + y * over
    for name, rows in HUSH.items():
        lines = [r for k, r in TUNE if k == name]
        for j, less in rows.items():
            over = lines[j - 1][-1][0] + lines[j - 1][-1][2]
            a, z = max(over + min(.18, .2 * (lines[j][0][0] - over)), lines[j][0][0] - .8), lines[j][0][0] - .1  # not the end of the last word, nor the first consonant of the next
            db += less * np.clip((t - a) / .05, 0, 1) * np.clip((z - t) / .04, 0, 1)
    for name, early, long in (("h2", -.05, .12), ("h3", .7, .95)):  # "holding": the go is cut a third of a second after its last note, and what hung on till then was a thin whistle, and then hiss. The last one he lets go of slowly
        end = [r for k, r in TUNE if k == name][-1][-1]
        x = np.clip((t - end[0] - end[2] + early) / long, 0, 1)
        db += -60 * x ** 2 * (t < end[0] + end[2] + 1)
    say = [r for k, r in TUNE if k == "v1"][-1][-1]  # and "say" left a buzz on the air after it
    x = np.clip((t - say[0] - say[2] + .02) / .1, 0, 1)
    db += -60 * x ** 2 * (t < say[0] + say[2] + 1)
    last = [r for k, r in TUNE if k == "h3"][-1][-1]  # the long one ran as even as a machine: his breath goes, so it gets smaller and darker all the way down
    x = np.clip((t - last[0] - .3) / (last[2] - .3), 0, 1) * (t < last[0] + last[2] + 2)
    db -= 7 * x
    y = y + (band(y, 20, 1100) - y) * (.85 * x).astype("f")[:, None]
    return y * (10 ** (db / 20)).astype("f")[:, None]


def hummed():
    """The same without words, for whoever is going to sing it: paperband mix hum."""
    return sung_by("hum", s, TUNE, HOW, gestures=Person, **SAME)


def two():
    """The other one, where the page is written, an octave over him: nothing before the last chorus, then at his side. In C she had a longer throat put on her, because five listeners heard a girl; down here she is a woman by herself.
    Her breaths were 7 to 11 dB under her words, and three listeners named them: 12 less."""
    tune = page.sings("two")
    y = worded.others(s, tune, "aunt", pan=.12)
    t, db = np.arange(s.N) / SR, np.zeros(s.N)
    for last, line in zip(tune, tune[1:]):
        a, z = last[-1][0] + last[-1][2] + .15, line[0][0] - .1
        db -= 12 * np.clip((t - a) / .05, 0, 1) * np.clip((z - t) / .04, 0, 1)
    return y * (10 ** (db / 20)).astype("f")[:, None]


PLAYERS = dict(lead=lead, hummed=hummed, two=two)
