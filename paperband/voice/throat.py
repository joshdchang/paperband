"""The stand-in singer. Every syllable has its own vowel, the vowel turns late, m and n close the lips, and there is real strength
between 1 and 4 kHz so she is heard through a band. There is no noise in it: consonants are only the breath stopping.

She is meant to be pretty and clear, not lifelike. The near-human version was rated "uncanny"."""
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly

from .. import SR, engine
from ..sound import trim
from .mouth import SAID, VOWEL, hums, shuts, start, word

RATE, HZ = 400, 24000
STEP = HZ // RATE
NEUTRAL = np.array([560, 1250, 2620], "d")


def ramp(t):
    return .5 - .5 * np.cos(np.pi * np.clip(t, 0, 1))


def blur(x, sec):
    return gaussian_filter1d(x, sec * RATE)


def wander(rng, n, sec):
    """Nobody holds quite still: a line that strays around 0 by about 1, changing its mind every `sec` seconds."""
    z = blur(rng.normal(size=n), sec)
    return z / max(1e-8, z.std())


@dataclass
class Breath:
    pitch: np.ndarray
    force: np.ndarray
    lips: np.ndarray  # 1 is closed, humming
    shape: np.ndarray  # three resonances


class Line:
    """One line of a song while it is being worked out, on its own stretch of the clock: a pitch, lips, a mouth, and the breath as corners that are joined up at the end."""

    def __init__(self, t, begin, end, note):
        self.on = (t >= begin) & (t < end)
        self.t = t[self.on]
        self.pitch, self.lips, self.mouth = np.full(len(self.t), float(note)), np.zeros(len(self.t)), np.repeat(NEUTRAL[None], len(self.t), 0)
        self.when, self.much = [], []

    def breathe(self, *corners):
        """(seconds, how much breath), as many as you like, in any order."""
        for at, much in corners:
            self.when.append(at)
            self.much.append(much)

    def breath(self):
        order = np.argsort(self.when, kind="stable")
        return np.interp(self.t, np.array(self.when)[order], np.array(self.much)[order], left=0, right=0)

    def open(self, want, since, seconds):
        """The mouth goes to another shape."""
        here = ramp(since / seconds)[:, None]
        self.mouth = self.mouth * (1 - here) + want * here

    def murmur(self, u, lead, hum):
        """The lips meet for an m or an n just before the vowel."""
        self.lips = np.maximum(self.lips, hum * np.exp(-((u + lead * .5) / (lead * .45 + .006)) ** 2))

    def shut(self, u, long, most):
        """A held note that ends on m or n closes before it is over."""
        close = min(most, long * .3)
        self.lips = np.maximum(self.lips, .85 * ramp((u - long + close) / (close * .7)) * (u < long + .12))


def vowel(said, u, long, size, soonest):
    """The three resonances of a vowel, size of the way from a mouth at rest. One with two halves turns late: a sung "I" is an "ah" for as long as it can be."""
    halves = VOWEL[said]
    one, two = np.array(halves[0], "d"), np.array(halves[-1], "d")
    turn = ramp((u - long * .58) / max(soonest, long * .36))[:, None] if len(halves) > 1 else 0
    return NEUTRAL * (1 - size) + size * (one * (1 - turn) + two * turn)


def unbroken(t, pitch):
    """A pitch with no holes in it: it goes straight from the end of one line to the start of the next."""
    live = np.isfinite(pitch)
    return np.interp(t, t[live], pitch[live])


def unsteady(rng, n):
    """The two or three speeds at which nobody holds quite still: call it with the seconds."""
    def ease(sec):
        z = blur(rng.normal(size=n), sec)
        return z / z.std()
    return ease


def performance(lines, begin, seconds, seed, late=0.0, loose=1.0, colour=1.0, vibrato=.1, soft=0.0, plain=0.0, arc=0.0, uneven=0.0, manner=None, jaw=.016):
    """Lines from Score.tune() become one breath curve.

    The vowel lands on the note's time, so the word starts before it. A leaned-on word opens up; a little word is lighter and rounder.
    The end of a line is let go, not cut, unless the word is one that shuts. late: seconds behind the beat. loose: how untidy.
    soft: 0 to 1, how gently notes begin and lines end, each one a little differently. For a voice close to the ear.
    plain: 0 to 1, less mouth: vowels nearer each other, no scoop up into held notes, quicker steps. For when "wah-oo-ee" reads as a cartoon.
    arc: 0 to 1, how far a line knows where it is going: a leaned-on word on the note just sung is lighter, the highest one gets more breath, and no two
    held notes are scooped into alike. For a hook that repeats a word.
    uneven: 0 to 1, how differently notes arrive and leave: some hit straight on, some slid into, some words set apart by a gap; a line may stop short, fall or fade,
    and a long one runs low on air.
    manner: a whole way of singing. None treats every note alike. "leaning": no two notes start or stop alike, and held ones are hit, swelled or let go early.
    "spoken": every step, scoop, swell and shake is drawn by lot, with air between words and lines thrown away or held to the end of the breath.
    jaw: seconds a mouth takes to move; quick, wide vowels one after another are what makes a voice a cartoon."""
    assert manner in (None, "leaning", "spoken"), manner
    t = np.arange(round(seconds * RATE)) / RATE + begin
    who = _Singer(np.random.default_rng(seed), np.random.default_rng(seed + 9), loose, colour * (1 - .5 * plain), vibrato, soft, plain, arc, uneven, manner == "leaning", manner == "spoken")
    pitch, force, lips = np.full(len(t), np.nan), np.zeros(len(t)), np.zeros(len(t))
    shape = np.repeat(NEUTRAL[None], len(t), 0)
    for line in lines:
        got = who.line(t, line, late)
        pitch[got.on], force[got.on], lips[got.on], shape[got.on] = got.pitch, np.maximum(force[got.on], got.breath()), got.lips, got.mouth
    pitch, ease = unbroken(t, pitch), unsteady(who.rng, len(t))
    pitch = pitch + .07 * ease(.12) + .03 * ease(.02)
    force = np.clip(force * (1 + .06 * ease(.07)), 0, 1.2)
    return Breath(blur(pitch, .006), blur(force, .006), blur(lips, .012), np.stack([blur(shape[:, i], jaw) for i in range(3)], 1))


@dataclass
class _Singer:
    """The choices behind performance(), whose words for them these are. Every question is asked of the two dice in the same order each time, so a seed is a take."""
    rng: np.random.Generator
    how: np.random.Generator  # what only the leaning manner asks
    loose: float
    colour: float
    vibrato: float
    soft: float
    plain: float
    arc: float
    uneven: float
    leaning: bool
    spoken: bool

    def line(self, t, line, late):
        rng, shift = self.rng, late + self.rng.normal(0, .004 * self.loose)
        row = [(a + shift + (rng.normal(0, .006) * self.loose if j else 0), p, d, w, k) for j, (a, p, d, w, k) in enumerate(line)]
        last, a0 = row[-1], row[0][0]
        before_vowel = start(row[0][3])[0] / 1000
        z0 = last[0] + last[2] * (self.how.uniform(.86, 1.02) if self.leaning else 1)
        x = Line(t, a0 - before_vowel - .06, z0 + .1, row[0][1])
        x.breathe((a0 - before_vowel - .05, 0.0))
        leaned = [q[1] for q in row if q[4]]
        crest, before, said = (max(leaned) if len(set(leaned)) > 1 else None), None, "uh"
        for j, (a, p, d, w, k) in enumerate(row):
            u, (lead, depth, hum) = x.t - a, start(w)
            lead /= 1000
            if self.leaning:  # plain: one unbroken line, not "bwuh, bwuh"
                depth, hum = depth + (1 - depth) * .55 * self.plain, hum * (1 - .5 * self.plain)
            tied = word(w) == "~"
            said = said if tied else SAID[word(w)]
            if j:
                self.step(x, u, p - row[j - 1][1], d, lead, tied)
            come = rng.choice(["hit", "slide", "on"], p=[.4, .25, .35]) if self.uneven and not tied and (k or d > .3) else "on"
            if not tied:
                self.scoop(x, u, d, k, lead, come)
            size = self.colour * (.82 if k else .55) * (rng.uniform(1 - .25 * self.uneven, 1 + .2 * self.uneven) if self.uneven else 1)
            x.open(vowel(said, u, d, size, .09), u + lead + .02, .06)
            top = (1.0 if k == 2 else .66) * (1 if d > .3 or k else .95)
            if self.arc and k:
                top *= 1 + self.arc * (.1 if p == crest else -.2 if p == before else -.06)
                before = p
            if self.uneven and not k:
                top *= 1 - .3 * self.uneven * (j / max(6, len(row))) ** 1.5
            if not tied:
                self.begin(x, a, d, k, lead, depth, top, come, row[j - 1][2] if j else None)
                if hum:
                    x.murmur(u, lead, hum)
            if d > .45:
                after = row[j + 1][3] if j < len(row) - 1 else None
                self.swell(x, a, d, top, after)
                if d > .75:
                    self.shake(x, u, d)
            if hums(w) and d > .2:
                x.shut(u, d, .15)
        self.end(x, z0, last[2], shuts(last[3]))
        return x

    def step(self, x, u, step, d, lead, tied):
        """The note changes in 50 to 110 ms, during the consonant."""
        rng = self.rng
        run = ((.09 if self.spoken else .13) if tied else .055 + .006 * abs(step)) + (.02 if d > .6 else 0)
        run *= 1 - .35 * self.plain
        run *= rng.uniform(1 - .55 * self.uneven, 1 + .45 * self.uneven) if self.uneven else 1
        if self.spoken and self.soft:  # some steps are taken, some are slid into, and now and then one is reached for late
            run *= rng.choice([.45, .8, 1.2, 1.9], p=[.35, .3, .25, .1]) if not tied else rng.uniform(.6, 1.5)
        x.pitch += step * ramp((u + (lead * .8 if not tied else .05)) / run)

    def scoop(self, x, u, d, k, lead, come):
        """A note is arrived at from a little under it."""
        rng, uneven, arc = self.rng, self.uneven, self.arc
        if self.spoken:
            if d > .2:  # most from just under, some straight on, a few from well below or a hair above
                deep = rng.choice([0, .12, .3, .6, -.15], p=[.4, .25, .2, .05, .1]) * (1 if k else .5) * self.loose
                x.pitch -= deep * np.exp(-np.maximum(u + .01, 0) / rng.uniform(.03, .085)) * (u > -lead)
        elif d > .45:
            deep = (self.how.choice((0, .5, 1, 1.5)) if self.leaning else 1) * {"hit": 1 - .9 * uneven, "slide": 1 + .5 * uneven, "on": 1}[come]
            x.pitch -= deep * (1 - self.plain) * (1 - arc + arc * rng.uniform(.1, 1.4) if arc else 1) * (.32 if k else .14) * np.exp(-np.maximum(u + .01, 0) / .05) * (u > -lead)

    def begin(self, x, a, d, k, lead, depth, top, come, before):
        """The breath stops for the consonant and is back by the beat. before: how long the note before was; None for the first of a line."""
        rng, uneven, first = self.rng, self.uneven, before is None
        ease_in = self.soft * rng.uniform(.03, .13) * (self.how.choice((.1, .6, 1.2, 1.7)) if self.leaning else 1) * (1 if d > .3 or first else .3) if self.soft else 0
        if uneven and not first:  # sometimes a word stands on its own
            apart = rng.random() < .4 * uneven and k and before > .25
            depth *= .15 if apart else rng.uniform(1 - .5 * uneven, 1)
            if apart:
                x.breathe((a - lead - .075, x.much[-1] * .3))
        ease_in *= {"hit": 0, "slide": 1.4, "on": 1}[come]
        x.breathe((a - lead - .012, 0.0 if first else x.much[-1]), (a - lead * .55 - .004, depth * top * (.5 if first else 1)), (a + .012 + ease_in, top * .9))
        if come == "hit":
            x.breathe((a + .045, top * (1 + .22 * uneven)), (a + min(.16, d * .5), top * .94))

    def swell(self, x, a, d, top, after):
        """A held note peaks early and then lets go. after: the next word, None at the end of a line."""
        rng, more = self.rng, after is not None
        if self.spoken:  # its own swell
            early, mid, late = [(1.06, .94, .82), (.84, 1.1, .92), (1.1, .78, .62), (.9, 1.0, 1.08)][rng.choice(4, p=[.35, .3, .2, .15])]
            x.breathe((a + d * .12, top * early), (a + d * .42, top * mid), (a + d * .78, top * (late + (.06 if more else 0))))
            if self.soft and more and word(after) != "~" and rng.random() < .45:  # air: the note is over a little before the next one starts
                x.breathe((a + d * .8, top * late), (a + d * .92, top * .12))
            return
        early, late = 1.04, .96 if more else .84
        if self.leaning:  # hit and ease off, swell into the next one, or let it go early
            early, late = ((1.08, .8), (.86, 1.1), (1.0, .68))[self.how.choice(3, p=(.4, .35, .25) if more else (.55, 0, .45))]
        x.breathe((a + d * .3, top * early), (a + d * .72, top * late))

    def shake(self, x, u, d):
        rng = self.rng
        wait, much = (rng.uniform(.2, .65), rng.choice([.15, .8, 1.3, 2.0], p=[.35, .3, .2, .15])) if self.spoken and self.soft else (.3, 1)
        much = rng.choice([0, 0, .6, 1]) if self.arc else much  # most people hold most notes straight
        grow = much * ramp((u - wait) / .4) * ramp((d + .02 - u) / .16)
        x.pitch += grow * self.vibrato * np.sin(2 * np.pi * (rng.uniform(4.8, 5.3) * u + .08 * u ** 2) + rng.uniform(0, 6))

    def end(self, x, z0, long, shut):
        """How a line is left. long: seconds its last note is written. shut: the word closes by itself."""
        rng, uneven, s = self.rng, self.uneven, x.t
        end, drop, slow = .04 if shut else min(.2, long * .35), .35, self.soft and long > .3
        if self.leaning:
            end = .04 if shut else min(.26, long * .4) * self.how.uniform(.45, 1.1)
        leave = rng.choice(["fade", "stop", "fall"], p=[1 - .6 * uneven, .35 * uneven, .25 * uneven]) if uneven and not shut and long > .3 else "fade"
        if leave == "stop":  # she has said it
            z0, end, shut = z0 - long * rng.uniform(.08, .25), .06, True
        elif leave == "fall":
            x.pitch -= rng.uniform(.9, 1.9) * ramp((s - z0 + .2) / .24)
        if self.spoken and slow:  # thrown away, let go, or held to the end of the breath and falling off it
            way = rng.choice(3, p=[.3, .4, .3])
            end = (min(.09, end), max(end, min(.55, long * .5) * self.soft * rng.uniform(.6, 1)), max(end, min(.8, long * .6)))[way]
            drop = (.05, .25, .6)[way]
        elif slow and leave != "stop":
            end = max(end, min(.55, long * .5) * self.soft * rng.uniform(.6, 1))
        was = x.much[-1]
        x.breathe((z0 - end, was * (.95 if shut else .8)), (z0 - end * .4, was * (.8 if shut else .35)), (z0 + (.012 if shut else .06), 0))
        if not shut and long > .5:
            x.pitch -= drop * ramp((s - z0 + max(.1, end * .6)) / max(.16, end * .7) if self.spoken else (s - z0 + .1) / .16)


def hill(x, c, w):
    return w * w / (w * w + (x - c) ** 2)


def fine(x, step=STEP, first=0, out=None):
    """A control, RATE times a second, as one value for every sample: straight lines, `step` samples apart. out: only as much as fits in it, from point `first` on."""
    x = np.ascontiguousarray(x, "d")
    out = np.empty((len(x) - first) * step, "f") if out is None else out
    engine.call("snd_stretch", x, len(x), first, len(out) // step, step, out)
    return out


def overtones(phase, parts, breath, bulge=None, block=80):
    """A voice from its overtones. parts: (how loud, how far round it starts) for the 1st, 2nd, ..., both as controls. breath: the control everything is
    multiplied by afterwards: where it is nothing, nothing is worked out. bulge: how far the pulse leans at each sample, more for the higher ones."""
    y, step = np.zeros(len(phase), "f"), len(phase) // len(breath)
    angle, how_loud, how_far = np.empty(block * step), np.empty(block * step, "f"), np.empty(block * step, "f")
    sounding = [i for i in range(0, len(breath), block) if breath[i: i + block + 1].any()]  # in pieces that stay in the cache
    for k, (loud, turn) in enumerate(parts, 1):
        for i in sounding:
            if not loud[i: i + block + 1].any():
                continue  # too high to be heard here
            at = slice(i * step, min(i + block, len(breath)) * step)
            size = at.stop - at.start
            a = np.multiply(k, phase[at], out=angle[:size])
            a += fine(turn, step, i, how_far[:size])
            if bulge is not None:
                a += .04 * k * bulge[at]
            y[at] += np.multiply(fine(loud, step, i, how_loud[:size]), np.sin(a, out=a), out=a)
    return y


def sing(b, seed, *, octave=0, size=1.0, bright=1.0, open_=1.0, buzz=1.0, dark=0.0, gentle=0.0):
    """size: under 1 a bigger throat, over 1 a smaller one. bright: 0 is a hum behind a hand, 1 is somebody singing out.
    open_: how far the mouth opens. buzz: how much the top glitters. dark: takes the top off.
    gentle: 0 to 1, how much softer singing is also a mouth less open and a rounder sound, not only a quieter one. Returns one channel."""
    rng = np.random.default_rng(seed)
    n = len(b.pitch)

    drift = lambda w: wander(rng, n, w)
    pitch = b.pitch + 12 * octave + .05 * drift(.09) + .02 * drift(.012)
    f = 440 * np.exp2((pitch - 69) / 12)
    push = np.clip(blur(b.force, .06), 0, 1.1)
    a = open_ * (1 - b.lips) * (1 - gentle * (.26 - .32 * push))
    r1 = np.maximum(size * b.shape[:, 0] * (1 + (.012 + .01 * gentle) * drift(.13)), f * 1.02)  # the first resonance follows a high note up
    r2, r3 = size * b.shape[:, 1] * (1 + (.01 + .01 * gentle) * drift(.16)), size * b.shape[:, 2]
    tilt = 1.3 + dark - .3 * bright + .42 * gentle - (.3 + .55 * gentle) * push + .04 * drift(.1)
    gains = []
    for k in range(1, 60):
        q = k * f
        if q.min() > 9800:
            break
        mouth = .05 + 1.5 * hill(q, r1, 105 + .08 * r1) + (.55 + .45 * bright) * hill(q, r2, 150 + .03 * r2) + (.3 + .5 * bright) * hill(q, r3, 260) + (.2 + .55 * bright) * hill(q, 3650 * size, 380)
        nose = .05 + 1.3 * hill(q, 260 * size, 120) + .2 * hill(q, 1050 * size, 160) + .1 * hill(q, 2400 * size, 300)
        g = (mouth * a + nose * .7 * (1 - a)) * k ** -tilt
        if k == 1:
            g = g + .16
        if k > 4:  # no two breaths light up the top of the voice the same way
            g = g * np.exp(buzz * min(.2, .025 * k) * drift(.035))
        gains.append(g * np.clip((10400 - q) / 1600, 0, 1))
    mag = blur(np.sqrt(np.sum(np.square(gains), axis=0)), .02)
    phase = 2 * np.pi / HZ * np.cumsum(fine(f), dtype="d") + rng.uniform(0, np.pi)
    y = overtones(phase, ((g / (.1 + mag) ** .8, -np.arctan((f * k - r1) / 110) - np.arctan((f * k - r2) / 200)) for k, g in enumerate(gains, 1)), b.force)
    y *= fine(1 + .03 * drift(.02) + .012 * drift(.003))
    y *= fine(b.force ** 1.15)
    return trim(resample_poly(y, SR // HZ, 1).astype("f"), .008, .02)
