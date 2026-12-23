"""The singer from Gold in the Throat, moved down a fifth. She can still only do vowels. What is new is what she does with them: quick words run together and lean
on the one that matters, she falls into a note from above the way he does, she flips into her head voice, and when she is singing his phrase the
line of her voice is the line of his, slowed four times, slides and shake and all."""
from dataclasses import dataclass

import numpy as np
from scipy.signal import resample_poly

from .. import SR
from ..sound import trim
from .mouth import SAID, hums, shuts, start as begins, word as bare
from .throat import HZ, NEUTRAL, RATE, Line, blur, fine, hill, overtones, ramp, unbroken, unsteady, vowel, wander

MARKS = "*^!<_\\/="


def word(w):
    return bare(w.strip(MARKS)).strip(MARKS)


def start(w):
    return begins(word(w))


TURN = (.09, .25)  # seconds after the vowel
# what a person does with a long note: strike it and let go; hold it straight; grow; up and back; pull back and then mean it
HOLDS = [((.1, 1.1), (.4, .9), (.85, .55)), ((.14, .97), (.5, .95), (.88, .9)), ((.12, .66), (.5, .9), (.86, 1.08)), ((.15, .76), (.45, 1.08), (.85, .6)), ((.08, 1.02), (.32, .7), (.8, 1.0))]


# how much a held note shakes and when it starts to: (depths in semitones, how often each, earliest and latest part of the note)
SHAKES = dict(little=((0, .035, .07, .11), (.35, .25, .25, .15), (.3, .65)), more=((0, .05, .11, .17), (.25, .25, .3, .2), (.3, .6)))


@dataclass
class Breath:
    pitch: np.ndarray
    force: np.ndarray
    lips: np.ndarray
    shape: np.ndarray
    head: np.ndarray  # 1 is the light voice on top
    airy: np.ndarray  # how much breath gets out where the voice starts and stops; most lines, none


def performance(lines, begin, seconds, seed, late=0.0, loose=1.0, gentle=1.0, mouth=1.0, clean=1.0, vary=0.0, steps=(1, 3, 8, 10), shake="little", reach=.075):
    """shake: "little" or "more", for held notes when vary is on.
    steps: the notes (0 is C) that have a whole tone above them in this key, for grace notes and shakes; the others go up a half tone.
    vary: how differently she treats one long note from the next: 0 is the same swell every time. clean: 1 strikes a new word on its pitch, hidden in its consonant, unless it is marked /. 0 slides into everything."""
    t = np.arange(round(seconds * RATE)) / RATE + begin
    who = _Singer(np.random.default_rng(seed), loose, gentle, mouth, clean, vary, steps, SHAKES[shake], reach)
    pitch, force, lips, head = np.full(len(t), np.nan), np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t))
    shape, airy = np.repeat(NEUTRAL[None], len(t), 0), np.zeros(len(t))
    for line in lines:
        got = who.line(t, line, late, airy)
        pitch[got.on], force[got.on], lips[got.on], shape[got.on], head[got.on] = got.pitch, np.maximum(force[got.on], got.breath()), got.lips, got.mouth, got.head
    pitch, ease = unbroken(t, pitch), unsteady(who.rng, len(t))
    pitch = pitch + .055 * ease(.12) + .025 * ease(.02)
    force = np.clip(force * (1 + .05 * ease(.07)), 0, 1.2)
    return Breath(blur(pitch, .005), blur(force, .006), blur(lips, .01), np.stack([blur(shape[:, i], .013) for i in range(3)], 1), blur(head, .012), blur(airy, .05))


@dataclass
class _Singer:
    """The choices behind performance(), whose words for them these are. One die, asked in the same order each time, so a seed is a take."""
    rng: np.random.Generator
    loose: float
    gentle: float
    mouth: float
    clean: float
    vary: float
    steps: tuple
    shakes: tuple
    reach: float

    def line(self, t, line, late, airy):
        rng = self.rng
        way = rng.choice(3, p=(.4, .4, .2) if not self.clean else (.35, .35, .3))  # a line can finish clean, dwindle, or go out on a breath
        shift, row = late + rng.normal(0, .004 * self.loose), []
        for j, (a, p, d, w, k) in enumerate(line):
            quick = d < .3
            # hurry through the little words, arrive on the big one a hair late
            push = (-.008 if quick and not k else .009 if k and d > .3 and j else 0)
            row.append((a + shift + push + (rng.normal(0, .005) * self.loose if j else 0), p, d, w, k, "".join(c for c in w if c in MARKS)))
        last, a0 = row[-1], row[0][0]
        before_vowel, z0 = start(row[0][3])[0] / 1000, last[0] + last[2]
        x = Line(t, a0 - before_vowel - .06, z0 + .12, row[0][1])
        x.head = np.zeros(len(x.t))
        x.breathe((a0 - before_vowel - .05, 0.0))
        said, prev, self.kind = "uh", .3, -1
        for j, (a, p, d, w, k, m) in enumerate(row):
            u, (lead, depth, hum) = x.t - a, start(w)
            lead = min(lead / 1000, .42 * prev)
            depth = depth if prev > .25 or not j else depth + (.55 - depth) * .5  # quick words only half close the mouth
            tied, prev = w.strip(MARKS) == "~", d
            said = said if tied else SAID[word(w)]
            if j:
                self.step(x, u, p - row[j - 1][1], d, k, m, lead, tied, row[j - 1][2])
            self.ornament(x, u, p, d, m, lead, tied)
            x.open(self.shaped(said, u, d, k, m), u + lead + .02, .05)
            top = (1.0 if k == 2 else .64 + .12 * j / len(row)) * (.82 if "_" in m else 1)
            up = ramp((u + .025) / .045) * (1 if "^" in m or tied and x.head[np.searchsorted(x.t, a) - 1] > .5 and p >= 76 else 0)
            x.head = x.head * (1 - ramp((u + .02) / .06)) + up
            if not tied:
                self.begin(x, a, d, m, lead, depth, top, not j)
                if hum:
                    x.murmur(u, lead, hum)
            elif "^" in m:  # the break: for a moment there is almost no voice at all
                x.breathe((a - .04, x.much[-1]), (a - .012, .35), (a + .03, .95))
            self.hold(x, u, a, d, k, m, top, t, airy)
            if self.gentle and d > .4 and j < len(row) - 1 and row[j + 1][3].strip(MARKS) != "~" and rng.random() < .6:
                x.breathe((a + d - .1, top * .7), (a + d - .05, top * .3))
            if hums(word(w)) and d > .2:
                x.shut(u, d, .14)
        self.end(x, z0, last[2], shuts(word(last[3])), way)
        airy[x.on] = np.maximum(airy[x.on], max((0, .15, 1)[way], .8 * any("=" in r[5] for r in row)))
        return x

    def step(self, x, u, step, d, k, m, lead, tied, before):
        """From one note to the next. before: how long the last one was."""
        if self.clean and not tied and "/" not in m and "^" not in m:
            run = min(.034 if d < .4 or not k else self.reach, .3 * before)  # she reaches for the big ones
            x.pitch += step * ramp((u + max(lead * .62, .022) + run / 2) / run)
            return
        run = .04 if "^" in m else (.11 if tied else min(.05 + .005 * abs(step), .4 * before)) + (.015 if d > .6 else 0)
        x.pitch += step * ramp((u + (lead * .8 if not tied else .05)) / run)

    def ornament(self, x, u, p, d, m, lead, tied):
        """What the marks on a word do to its pitch."""
        above = 2 if p % 12 in self.steps else 1
        if "\\" in m:
            x.pitch += above * ramp((u + lead + .03) / .03) * ramp((.045 - u) / .035)  # a grace note, not a slide
        elif "^" in m:
            x.pitch += 1.1 * np.exp(-np.maximum(u - .03, 0) / .05) * ramp((u + .03) / .05)
        elif d > .45 and not tied:
            x.pitch -= (.13 if not self.clean else .05) * np.exp(-np.maximum(u + .01, 0) / .04) * (u > -lead)
        if "=" in m:
            x.pitch -= .28 * np.exp(-np.maximum(u, 0) / .17) * (u > -lead)
        if "*" in m:  # his shake, the way a person would do it: up and back, twice, and then stay
            for c in TURN:
                x.pitch += above * ramp((u - c) / .028) * ramp((c + .1 - u) / .028)
        if "_" in m:
            x.pitch -= 1.6 * ramp((u - d * .45) / (d * .6))

    def shaped(self, said, u, d, k, m):
        want = vowel(said, u, d, min(1.12, (.9 if k else .62) * self.mouth), .08)
        if d > .6:  # a mouth never holds still on a long note: it opens, and then it starts to think about closing
            swell = ramp((u - .1) / (d * .45)) * ramp((d - u) / (d * .45))
            shut_ = ramp((u - d * .6) / (d * .4))
            o, c = (self.rng.uniform(.2, 1.9), self.rng.uniform(.2, 2.2)) if self.vary else (1, 1)
            want = want * np.stack([1 + .2 * o * swell - .12 * c * shut_, 1 + .08 * o * swell - .05 * c * shut_, 1 + .02 * swell], 1)
        if "=" in m:  # rounder, then open, then rounder again
            far = ramp(u / (d * .5)) * ramp((d - u) / (d * .55))
            want = want * np.stack([.84 + .3 * far, .92 + .16 * far, .98 + .04 * far], 1)
        return want

    def begin(self, x, a, d, m, lead, depth, top, first):
        easy = (.33 if first else .14 if d > .4 else 0) * self.gentle
        x.breathe((a - lead - .012, 0.0 if first else x.much[-1]), (a - lead * .55 - .004, depth * top * (.5 - .2 * self.gentle if first else 1)), (a + .012, top * (.55 if "<" in m else .95 - easy)))
        if self.gentle and d > .16:
            x.breathe((a + min(.09, d * .5), top * .95))

    def hold(self, x, u, a, d, k, m, top, t, airy):
        """What happens to a note once it is there."""
        rng, vary, gentle = self.rng, self.vary, self.gentle
        if "!" in m:
            z = min(.2, d * .55)
            x.breathe((a + z - .05, top * .9), (a + z, .03), (a + d - .06, .02))
        elif "=" in m:
            x.when[-2:], x.much[-2:] = [a + .012, a + min(.09, d * .5)], [top * .3, top * .42]
            x.breathe((a + d * .22, top * .78), (a + d * .46, top * 1.04), (a + d * .72, top * .74), (a + d * .95, top * .34))
            x.pitch += ramp((u - d * .42) / (d * .3)) * ramp((d + .02 - u) / .2) * .15 * np.sin(2 * np.pi * (5.1 * u + .09 * u ** 2) + rng.uniform(0, 6))
        elif d > .4 and vary:
            self.kind = int(rng.choice([q for q in range(len(HOLDS)) if q != self.kind]))  # never the same way twice running
            x.breathe(*((a + d * q, top * (1 + vary * (loud - .92))) for q, loud in HOLDS[self.kind]))
            if rng.random() < .4:  # some of them begin on a breath
                airy += .8 * vary * np.exp(-((t - a) / .07) ** 2)
            if d > .55:
                depths, often, when = self.shakes
                sway, late = rng.choice(depths, p=often), rng.uniform(*when) * d
                x.pitch += ramp((u - late) / .35) * ramp((d + .02 - u) / .16) * sway * np.sin(2 * np.pi * (rng.uniform(4.7, 5.7) * u + .1 * u ** 2) + rng.uniform(0, 6))
        elif d > .4:
            early, mid, late = (.62, .8, 1.05) if "<" in m else (1.06 - .1 * gentle, .92 + .06 * gentle, .8 - .14 * gentle)
            x.breathe((a + d * .12, top * early), (a + d * .45, top * mid), (a + d * .85, top * late))
            if d > .55:
                x.pitch += ramp((u - (.5 if "*" in m else .38)) / .4) * ramp((d + .02 - u) / .16) * (.12 if k else .08) * np.sin(2 * np.pi * (rng.uniform(5.0, 5.5) * u + .08 * u ** 2) + rng.uniform(0, 6))

    def end(self, x, z0, long, shut, way):
        """How a line is left. long: seconds its last note is written."""
        if self.vary and long > .5 and (r := self.rng.random()) < .6:  # some of them end by falling off, or by lifting
            x.pitch += (-1.7 if r < .42 else .8) * self.vary * ramp((x.t - z0 + (.17 if r < .42 else .1)) / .2)
        end = .045 + .05 * self.gentle if shut else min(.22 + .3 * self.gentle, long * (.35 + .17 * self.gentle)) * (.45, 1.25, .9)[way]
        was = x.much[-1]
        x.breathe((z0 - end, was * (.95 if shut else .8)), (z0 - end * .4, was * (.8 if shut else .35)), (z0 + (.012 if shut else .07), 0))


def sing(b, seed, *, octave=0, size=1.0, bright=1.0, open_=1.0, dark=1.0, air=1.0, head=.0, fat=.5):
    """bright: 0 is a hum behind a hand, 1 is somebody singing out. dark: how much of the edge goes when she is quiet or low, which is where a
    synthetic voice buzzes. air: breath in the soft beginnings and ends, never under a held note. head: how much of the light voice there always is."""
    rng = np.random.default_rng(seed)
    n = len(b.pitch)

    drift = lambda w: wander(rng, n, w)
    pitch = b.pitch + 12 * octave + .045 * drift(.09) + .018 * drift(.012)
    f = 440 * np.exp2((pitch - 69) / 12)
    push, h = np.clip(blur(b.force, .06), 0, 1.1), np.maximum(b.head, head)
    a = open_ * (1 - b.lips)
    r1 = np.maximum(size * b.shape[:, 0] * (1 + .012 * drift(.13)), f * 1.02)
    r2, r3 = size * b.shape[:, 1] * (1 + .01 * drift(.16)), size * b.shape[:, 2]
    deep = np.clip((73 - pitch) / 12, 0, 1.2)
    tilt = 1.3 - .3 * bright - .3 * push + .04 * drift(.1) + .75 * h + dark * (.16 + .5 * np.clip(.85 - push, 0, 1) + .42 * deep)
    fat = 1 + fat * dark
    gains = []
    for k in range(1, 60):
        q = k * f
        if q.min() > 9800:
            break
        mouth = .05 + (1.5 - .35 * dark) * hill(q, r1, (105 + .08 * r1) * fat) + (.55 + .45 * bright) * (1 - .2 * dark) * (1 - .3 * deep) * hill(q, r2, (150 + .03 * r2) * fat * (1 + .35 * deep)) + (.3 + .5 * bright) * (1 - .3 * dark) * (1 - .3 * deep) * hill(q, r3, 260 * fat) + (.2 + .55 * bright) * (1 - .6 * h) * (1 - .45 * dark) * hill(q, 3650 * size, 380 * fat)
        nose = .05 + 1.3 * hill(q, 260 * size, 120) + .2 * hill(q, 1050 * size, 160) + .1 * hill(q, 2400 * size, 300)
        g = (mouth * a + nose * .7 * (1 - a)) * k ** -tilt
        if k == 1:
            g = g + .16 + .5 * h + .1 * dark + .12 * deep
        if k > 4:
            g = g * np.exp(min(.2, .025 * k) * drift(.035))
        gains.append(g * np.clip((10400 - q) / 1600, 0, 1))
    mag = blur(np.sqrt(np.sum(np.square(gains), axis=0)), .02)
    phase = 2 * np.pi / HZ * np.cumsum(fine(f), dtype="d") + rng.uniform(0, np.pi)
    y = overtones(phase, ((g / (.1 + mag) ** .8, -np.arctan((f * k - r1) / 110) - np.arctan((f * k - r2) / 200)) for k, g in enumerate(gains, 1)), b.force)
    y *= fine((1 + .03 * drift(.02) + .012 * drift(.003)) * (1 - .12 * h))
    y *= fine(b.force ** 1.15)
    if air:
        from scipy.signal import butter, sosfilt
        z = rng.normal(size=len(y)).astype("f")
        warm = sosfilt(butter(2, [900, 4200], fs=HZ, btype="bandpass", output="sos"), z).astype("f")
        moving = np.clip(np.abs(np.gradient(blur(b.force, .02))) * RATE / 5, 0, 1)  # only while the breath is starting or stopping
        level_ = .035 * air * blur(moving, .03) * np.clip(b.force * 3, 0, 1) * (1 - .5 * b.lips) * b.airy
        y += warm / warm.std() * fine(level_) * float(np.abs(y).max()) * (.6 + .4 * np.sin(phase)).astype("f")
    return trim(resample_poly(y, SR // HZ, 1).astype("f"), .008, .02)
