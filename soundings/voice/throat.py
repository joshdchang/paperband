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
    leaning, spoken = manner == "leaning", manner == "spoken"
    colour = colour * (1 - .5 * plain)
    t = np.arange(round(seconds * RATE)) / RATE + begin
    rng, how = np.random.default_rng(seed), np.random.default_rng(seed + 9)
    pitch, force, lips = np.full(len(t), np.nan), np.zeros(len(t)), np.zeros(len(t))
    shape = np.repeat(NEUTRAL[None], len(t), 0)
    for line in lines:
        shift = late + rng.normal(0, .004 * loose)
        row = [(a + shift + (rng.normal(0, .006) * loose if j else 0), p, d, w, k) for j, (a, p, d, w, k) in enumerate(line)]
        first, last = start(row[0][3])[0] / 1000, row[-1]
        a0, z0 = row[0][0], last[0] + last[2] * (how.uniform(.86, 1.02) if leaning else 1)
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
            if leaning:  # plain: one unbroken line, not "bwuh, bwuh"
                depth, hum = depth + (1 - depth) * .55 * plain, hum * (1 - .5 * plain)
            tied = word(w) == "~"
            said = said if tied else SAID[word(w)]
            if j:  # the note changes in 50 to 110 ms, during the consonant
                step = p - row[j - 1][1]
                run = ((.09 if spoken else .13) if tied else .055 + .006 * abs(step)) + (.02 if d > .6 else 0)
                run *= 1 - .35 * plain
                run *= rng.uniform(1 - .55 * uneven, 1 + .45 * uneven) if uneven else 1
                if spoken and soft:  # some steps are taken, some are slid into, and now and then one is reached for late
                    run *= rng.choice([.45, .8, 1.2, 1.9], p=[.35, .3, .25, .1]) if not tied else rng.uniform(.6, 1.5)
                f += step * ramp((u + (lead * .8 if not tied else .05)) / run)
            come = rng.choice(["hit", "slide", "on"], p=[.4, .25, .35]) if uneven and not tied and (k or d > .3) else "on"
            if spoken:
                if d > .2 and not tied:  # most from just under, some straight on, a few from well below or a hair above
                    deep = rng.choice([0, .12, .3, .6, -.15], p=[.4, .25, .2, .05, .1]) * (1 if k else .5) * loose
                    f -= deep * np.exp(-np.maximum(u + .01, 0) / rng.uniform(.03, .085)) * (u > -lead)
            elif d > .45 and not tied:
                deep = (how.choice((0, .5, 1, 1.5)) if leaning else 1) * {"hit": 1 - .9 * uneven, "slide": 1 + .5 * uneven, "on": 1}[come]
                f -= deep * (1 - plain) * (1 - arc + arc * rng.uniform(.1, 1.4) if arc else 1) * (.32 if k else .14) * np.exp(-np.maximum(u + .01, 0) / .05) * (u > -lead)
            get = VOWEL[said]
            one, two = np.array(get[0], "d"), np.array(get[-1], "d")
            size = colour * (.82 if k else .55) * (rng.uniform(1 - .25 * uneven, 1 + .2 * uneven) if uneven else 1)
            turn = ramp((u - d * .58) / max(.09, d * .36))[:, None] if len(get) > 1 else 0
            want = NEUTRAL * (1 - size) + size * (one * (1 - turn) + two * turn)
            here = ramp((u + lead + .02) / .06)[:, None]
            v = v * (1 - here) + want * here
            top = (1.0 if k == 2 else .66) * (1 if d > .3 or k else .95)
            if arc and k:
                top *= 1 + arc * (.1 if p == crest else -.2 if p == before else -.06)
                before = p
            if uneven and not k:
                top *= 1 - .3 * uneven * (j / max(6, len(row))) ** 1.5
            if not tied:  # the breath stops for the consonant and is back by the beat
                ease_in = soft * rng.uniform(.03, .13) * (how.choice((.1, .6, 1.2, 1.7)) if leaning else 1) * (1 if d > .3 or not j else .3) if soft else 0
                if uneven and j:  # sometimes a word stands on its own
                    apart = rng.random() < .4 * uneven and k and row[j - 1][2] > .25
                    depth *= .15 if apart else rng.uniform(1 - .5 * uneven, 1)
                    if apart:
                        stamps.append(a - lead - .075), amps.append(amps[-1] * .3)
                ease_in *= {"hit": 0, "slide": 1.4, "on": 1}[come]
                stamps += [a - lead - .012, a - lead * .55 - .004, a + .012 + ease_in]
                amps += [amps[-1] if j else 0.0, depth * top * (1 if j else .5), top * .9]
                if come == "hit":
                    stamps += [a + .045, a + min(.16, d * .5)]
                    amps += [top * (1 + .22 * uneven), top * .94]
                if hum:
                    m = np.maximum(m, hum * np.exp(-((u + lead * .5) / (lead * .45 + .006)) ** 2))
            if d > .45:  # a held note peaks early and then lets go
                more = j < len(row) - 1
                if spoken:  # its own swell
                    early, mid, late_ = [(1.06, .94, .82), (.84, 1.1, .92), (1.1, .78, .62), (.9, 1.0, 1.08)][rng.choice(4, p=[.35, .3, .2, .15])]
                    stamps += [a + d * .12, a + d * .42, a + d * .78]
                    amps += [top * early, top * mid, top * (late_ + (.06 if more else 0))]
                    if soft and more and word(row[j + 1][3]) != "~" and rng.random() < .45:  # air: the note is over a little before the next one starts
                        stamps += [a + d * .8, a + d * .92]
                        amps += [top * late_, top * .12]
                else:
                    early, later = 1.04, .96 if more else .84
                    if leaning:  # hit and ease off, swell into the next one, or let it go early
                        early, later = ((1.08, .8), (.86, 1.1), (1.0, .68))[how.choice(3, p=(.4, .35, .25) if more else (.55, 0, .45))]
                    stamps += [a + d * .3, a + d * .72]
                    amps += [top * early, top * later]
                if d > .75:
                    wait, much = (rng.uniform(.2, .65), rng.choice([.15, .8, 1.3, 2.0], p=[.35, .3, .2, .15])) if spoken and soft else (.3, 1)
                    much = rng.choice([0, 0, .6, 1]) if arc else much  # most people hold most notes straight
                    grow = much * ramp((u - wait) / .4) * ramp((d + .02 - u) / .16)
                    f += grow * vibrato * np.sin(2 * np.pi * (rng.uniform(4.8, 5.3) * u + .08 * u ** 2) + rng.uniform(0, 6))
            if hums(w) and d > .2:
                close = min(.15, d * .3)
                m = np.maximum(m, .85 * ramp((u - d + close) / (close * .7)) * (u < d + .12))
        end, drop = .04 if shut else min(.2, last[2] * .35), .35
        if leaning:
            end = .04 if shut else min(.26, last[2] * .4) * how.uniform(.45, 1.1)
        leave = rng.choice(["fade", "stop", "fall"], p=[1 - .6 * uneven, .35 * uneven, .25 * uneven]) if uneven and not shut and last[2] > .3 else "fade"
        if leave == "stop":  # she has said it
            z0, end, shut = z0 - last[2] * rng.uniform(.08, .25), .06, True
        elif leave == "fall":
            f -= rng.uniform(.9, 1.9) * ramp((s - z0 + .2) / .24)
        if spoken and soft and last[2] > .3:  # thrown away, let go, or held to the end of the breath and falling off it
            way = rng.choice(3, p=[.3, .4, .3])
            end = (min(.09, end), max(end, min(.55, last[2] * .5) * soft * rng.uniform(.6, 1)), max(end, min(.8, last[2] * .6)))[way]
            drop = (.05, .25, .6)[way]
        elif soft and last[2] > .3 and leave != "stop":
            end = max(end, min(.55, last[2] * .5) * soft * rng.uniform(.6, 1))
        stamps += [z0 - end, z0 - end * .4, z0 + (.012 if shut else .06)]
        amps += [amps[-1] * (.95 if shut else .8), amps[-1] * (.8 if shut else .35), 0]
        order = np.argsort(stamps, kind="stable")
        e = np.interp(s, np.array(stamps)[order], np.array(amps)[order], left=0, right=0)
        if not shut and last[2] > .5:
            f -= drop * ramp((s - z0 + max(.1, end * .6)) / max(.16, end * .7) if spoken else (s - z0 + .1) / .16)
        pitch[on], force[on], lips[on], shape[on] = f, np.maximum(force[on], e), m, v
    live = np.isfinite(pitch)
    pitch = np.interp(t, t[live], pitch[live])
    ease = lambda w: (lambda z: z / z.std())(blur(rng.normal(size=len(t)), w))  # nobody holds quite still
    pitch = pitch + .07 * ease(.12) + .03 * ease(.02)
    force = np.clip(force * (1 + .06 * ease(.07)), 0, 1.2)
    return Breath(blur(pitch, .006), blur(force, .006), blur(lips, .012), np.stack([blur(shape[:, i], jaw) for i in range(3)], 1))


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
