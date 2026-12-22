"""The stand-in singer. Every syllable has its own vowel, the vowel turns late, m and n close the lips, and there is real strength
between 1 and 4 kHz so she is heard through a band. There is no noise in it: consonants are only the breath stopping.

She is meant to be pretty and clear, not lifelike. The near-human version was rated "uncanny"."""
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly

from .. import SR
from ..dsp import trim
from .mouth import SAID, VOWEL, hums, shuts, start, word

RATE, HZ = 400, 24000
STEP = HZ // RATE
NEUTRAL = np.array([560, 1250, 2620], "d")


def ramp(t):
    return .5 - .5 * np.cos(np.pi * np.clip(t, 0, 1))


def blur(x, sec):
    return gaussian_filter1d(x, sec * RATE)


@dataclass
class Breath:
    pitch: np.ndarray
    force: np.ndarray
    lips: np.ndarray  # 1 is closed, humming
    shape: np.ndarray  # three resonances


def performance(lines, begin, seconds, seed, late=0.0, loose=1.0, colour=1.0, vibrato=.1, soft=0.0, plain=0.0, arc=0.0):
    """Lines from Score.tune() become one breath curve.

    The vowel lands on the note's time, so the word starts before it. A leaned-on word opens up; a little word is lighter and rounder.
    The end of a line is let go, not cut, unless the word is one that shuts. late: seconds behind the beat. loose: how untidy.
    soft: 0 to 1, how gently notes begin and lines end, each one a little differently. For a voice close to the ear.
    plain: 0 to 1, less mouth: vowels nearer each other, no scoop up into held notes, quicker steps. For when "wah-oo-ee" reads as a cartoon.
    arc: 0 to 1, how far a line knows where it is going: a leaned-on word on the note just sung is lighter, the highest one gets more breath, and no two
    held notes are scooped into alike. For a hook that repeats a word."""
    colour = colour * (1 - .5 * plain)
    t = np.arange(round(seconds * RATE)) / RATE + begin
    rng = np.random.default_rng(seed)
    pitch, force, lips = np.full(len(t), np.nan), np.zeros(len(t)), np.zeros(len(t))
    shape = np.repeat(NEUTRAL[None], len(t), 0)
    for line in lines:
        shift = late + rng.normal(0, .004 * loose)
        row = [(a + shift + (rng.normal(0, .006) * loose if j else 0), p, d, w, k) for j, (a, p, d, w, k) in enumerate(line)]
        first, last = start(row[0][3])[0] / 1000, row[-1]
        a0, z0 = row[0][0], last[0] + last[2]
        shut = shuts(last[3])
        on = (t >= a0 - first - .06) & (t < z0 + .1)
        s = t[on]
        f, m, v = np.full(len(s), float(row[0][1])), np.zeros(len(s)), np.repeat(NEUTRAL[None], len(s), 0)
        said = "uh"
        stamps, amps = [a0 - first - .05], [0.0]
        leaned = [q[1] for q in row if q[4]]
        crest, before = (max(leaned) if len(set(leaned)) > 1 else None), None
        for j, (a, p, d, w, k) in enumerate(row):
            u = s - a
            lead, depth, hum = start(w)
            lead = lead / 1000
            tied = word(w) == "~"
            said = said if tied else SAID[word(w)]
            if j:  # the note changes in 50 to 110 ms, during the consonant
                step = p - row[j - 1][1]
                run = (.13 if tied else .055 + .006 * abs(step)) + (.02 if d > .6 else 0)
                run *= 1 - .35 * plain
                f += step * ramp((u + (lead * .8 if not tied else .05)) / run)
            if d > .45 and not tied:
                f -= (1 - plain) * (1 - arc + arc * rng.uniform(.1, 1.4) if arc else 1) * (.32 if k else .14) * np.exp(-np.maximum(u + .01, 0) / .05) * (u > -lead)
            get = VOWEL[said]
            one, two = np.array(get[0], "d"), np.array(get[-1], "d")
            size = colour * (.82 if k else .55)
            turn = ramp((u - d * .58) / max(.09, d * .36))[:, None] if len(get) > 1 else 0
            want = NEUTRAL * (1 - size) + size * (one * (1 - turn) + two * turn)
            here = ramp((u + lead + .02) / .06)[:, None]
            v = v * (1 - here) + want * here
            top = (1.0 if k == 2 else .66) * (1 if d > .3 or k else .95)
            if arc and k:
                top *= 1 + arc * (.1 if p == crest else -.2 if p == before else -.06)
                before = p
            if not tied:  # the breath stops for the consonant and is back by the beat
                ease_in = soft * rng.uniform(.03, .13) * (1 if d > .3 or not j else .3) if soft else 0
                stamps += [a - lead - .012, a - lead * .55 - .004, a + .012 + ease_in]
                amps += [amps[-1] if j else 0.0, depth * top * (1 if j else .5), top * .9]
                if hum:
                    m = np.maximum(m, hum * np.exp(-((u + lead * .5) / (lead * .45 + .006)) ** 2))
            if d > .45:  # a held note peaks early and then lets go
                stamps += [a + d * .3, a + d * .72]
                amps += [top * 1.04, top * (.96 if j < len(row) - 1 else .84)]
                if d > .75:
                    grow = ramp((u - .3) / .4) * ramp((d + .02 - u) / .16) * (rng.choice([0, 0, .6, 1]) if arc else 1)  # most people hold most notes straight
                    f += grow * vibrato * np.sin(2 * np.pi * (rng.uniform(4.8, 5.3) * u + .08 * u ** 2) + rng.uniform(0, 6))
            if hums(w) and d > .2:
                close = min(.15, d * .3)
                m = np.maximum(m, .85 * ramp((u - d + close) / (close * .7)) * (u < d + .12))
        end = .04 if shut else min(.2, last[2] * .35)
        if soft and last[2] > .3:
            end = max(end, min(.55, last[2] * .5) * soft * rng.uniform(.6, 1))
        stamps += [z0 - end, z0 - end * .4, z0 + (.012 if shut else .06)]
        amps += [amps[-1] * (.95 if shut else .8), amps[-1] * (.8 if shut else .35), 0]
        order = np.argsort(stamps, kind="stable")
        e = np.interp(s, np.array(stamps)[order], np.array(amps)[order], left=0, right=0)
        if not shut and last[2] > .5:
            f -= .35 * ramp((s - z0 + .1) / .16)
        pitch[on], force[on], lips[on], shape[on] = f, np.maximum(force[on], e), m, v
    live = np.isfinite(pitch)
    pitch = np.interp(t, t[live], pitch[live])
    ease = lambda w: (lambda z: z / z.std())(blur(rng.normal(size=len(t)), w))  # nobody holds quite still
    pitch = pitch + .07 * ease(.12) + .03 * ease(.02)
    force = np.clip(force * (1 + .06 * ease(.07)), 0, 1.2)
    return Breath(blur(pitch, .006), blur(force, .006), blur(lips, .012), np.stack([blur(shape[:, i], .016) for i in range(3)], 1))


def hill(x, c, w):
    return w * w / (w * w + (x - c) ** 2)


def sing(b, seed, *, octave=0, size=1.0, bright=1.0, open_=1.0, buzz=1.0, dark=0.0):
    """size: under 1 a bigger throat, over 1 a smaller one. bright: 0 is a hum behind a hand, 1 is somebody singing out.
    open_: how far the mouth opens. buzz: how much the top glitters. dark: takes the top off. Returns one channel."""
    rng = np.random.default_rng(seed)
    n = len(b.pitch)

    def drift(w):
        z = blur(rng.normal(size=n), w)
        return z / max(1e-8, z.std())
    pitch = b.pitch + 12 * octave + .05 * drift(.09) + .02 * drift(.012)
    f = 440 * np.exp2((pitch - 69) / 12)
    push = np.clip(blur(b.force, .06), 0, 1.1)
    a = open_ * (1 - b.lips)
    r1 = np.maximum(size * b.shape[:, 0] * (1 + .012 * drift(.13)), f * 1.02)  # the first resonance follows a high note up
    r2, r3 = size * b.shape[:, 1] * (1 + .01 * drift(.16)), size * b.shape[:, 2]
    tilt = 1.3 + dark - .3 * bright - .3 * push + .04 * drift(.1)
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
    out = lambda x: np.interp(np.arange(STEP * n) / STEP, np.arange(n), x).astype("f")
    phase = 2 * np.pi / HZ * np.cumsum(out(f), dtype="d") + rng.uniform(0, np.pi)
    y = np.zeros(n * STEP, "f")
    for k, g in enumerate(gains, 1):
        angle = -np.arctan((f * k - r1) / 110) - np.arctan((f * k - r2) / 200)
        y += out(g / (.1 + mag) ** .8) * np.sin(k * phase + out(angle))
    y *= out(1 + .03 * drift(.02) + .012 * drift(.003))
    y *= out(b.force ** 1.15)
    return trim(resample_poly(y, SR // HZ, 1).astype("f"), .008, .02)
