"""The singer from Gold in the Throat, moved down a fifth. She can still only do vowels. What is new is what she does with them: quick words run together and lean
on the one that matters, she falls into a note from above the way he does, she flips into her head voice, and when she is singing his phrase the
line of her voice is the line of his, slowed four times, slides and shake and all."""
from dataclasses import dataclass, field, replace

import numpy as np
from scipy.signal import resample_poly

from .. import SR
from ..dsp import trim
from .mouth import SAID, VOWEL, closes, hums, opens, shuts, start as begins, word as bare
from .throat import HZ, NEUTRAL, RATE, STEP, blur, hill, ramp

MARKS = "*^!<_\\/="
NEUTRAL = NEUTRAL[None]


def word(w):
    return bare(w.strip(MARKS)).strip(MARKS)


def start(w):
    return begins(word(w))


def lead_of(note):
    """How long before a note its word starts, in seconds."""
    return 0 if note[3].strip(MARKS) == "~" else start(note[3])[0] / 1000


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
    hiss: list = field(default_factory=list)  # the breath in s, t, f: (seconds in, seconds long, lowest Hz, highest Hz, dB under the vowel)


def performance(lines, begin, seconds, seed, late=0.0, loose=1.0, gentle=1.0, mouth=1.0, clean=1.0, vary=0.0, steps=(1, 3, 8, 10), shake="little", reach=.075, speak=0.0, fall=1.0):
    """fall: how far a note let go of on purpose (_) or by chance (vary) sinks: at 1 it is a tone and a half, and with a band under it five listeners laughed.
    speak: 0 to 1, how much of each word's first sound is there. At 0 a word is only its vowel, and two words on one note run together. At 1 the mouth goes
    to where the consonant is made and comes back, the breath really stops, and a leaned-on word is struck: a hook can sit on one note and still be a rhythm.
    shake: "little" or "more", for held notes when vary is on.
    steps: the notes (0 is C) that have a whole tone above them in this key, for grace notes and shakes; the others go up a half tone.
    vary: how differently she treats one long note from the next: 0 is the same swell every time. clean: 1 strikes a new word on its pitch, hidden in its consonant, unless it is marked /. 0 slides into everything."""
    t = np.arange(round(seconds * RATE)) / RATE + begin
    rng = np.random.default_rng(seed)
    pitch, force, lips, head = np.full(len(t), np.nan), np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t))
    shape, airy, hiss = np.repeat(NEUTRAL[:1], len(t), 0), np.zeros(len(t)), []
    for line in lines:
        way = rng.choice(3, p=(.4, .4, .2) if not clean else (.35, .35, .3))  # a line can finish clean, dwindle, or go out on a breath
        shift = late + rng.normal(0, .004 * loose)
        row = []
        for j, (a, p, d, w, k) in enumerate(line):
            quick = d < .3
            # hurry through the little words, arrive on the big one a hair late
            push = (-.008 if quick and not k else .009 if k and d > .3 and j else 0)
            row.append((a + shift + push + (rng.normal(0, .005) * loose if j else 0), p, d, w, k, "".join(c for c in w if c in MARKS)))
        first, last = start(row[0][3])[0] / 1000, row[-1]
        a0, z0 = row[0][0], last[0] + last[2]
        shut = shuts(word(last[3]))
        on = (t >= a0 - first - .06) & (t < z0 + .12)
        s = t[on]
        f, m_, v, hd = np.full(len(s), float(row[0][1])), np.zeros(len(s)), np.repeat(NEUTRAL[:1], len(s), 0), np.zeros(len(s))
        said, stamps, amps, prev = "uh", [a0 - first - .05], [0.0], .3
        n, before = len(row), -1
        for j, (a, p, d, w, k, m) in enumerate(row):
            u = s - a
            lead, depth, hum = start(w)
            lead = min(lead / 1000, .42 * prev)
            depth = depth if prev > .25 or not j else depth + (.55 - depth) * .5  # quick words only half close the mouth
            tied, prev = w.strip(MARKS) == "~", d
            said = said if tied else SAID[word(w)]
            if j:
                step = p - row[j - 1][1]
                run = .04 if "^" in m else (.11 if tied else min(.05 + .005 * abs(step), .4 * row[j - 1][2])) + (.015 if d > .6 else 0)
                if clean and not tied and "/" not in m and "^" not in m:
                    run = min(.034 if d < .4 or not k else reach, .3 * row[j - 1][2])  # she reaches for the big ones
                    f += step * ramp((u + max(lead * .62, .022) + run / 2) / run)
                else:
                    f += step * ramp((u + (lead * .8 if not tied else .05)) / run)
            if "\\" in m:
                f += (2 if p % 12 in steps else 1) * ramp((u + lead + .03) / .03) * ramp((.045 - u) / .035)  # a grace note, not a slide
            elif "^" in m:
                f += 1.1 * np.exp(-np.maximum(u - .03, 0) / .05) * ramp((u + .03) / .05)
            elif d > .45 and not tied:
                f -= (.13 if not clean else .05) * np.exp(-np.maximum(u + .01, 0) / .04) * (u > -lead)
            if "=" in m:
                f -= .28 * np.exp(-np.maximum(u, 0) / .17) * (u > -lead)
            if "*" in m:  # his shake, the way a person would do it: up and back, twice, and then stay
                for c in TURN:
                    f += (2 if p % 12 in steps else 1) * ramp((u - c) / .028) * ramp((c + .1 - u) / .028)
            if "_" in m:
                f -= 1.6 * fall * ramp((u - d * .45) / (d * .6))
            get = VOWEL[said]
            one, two = np.array(get[0], "d"), np.array(get[-1], "d")
            size = min(1.12, (.9 if k else .62) * mouth)
            turn = ramp((u - d * .58) / max(.08, d * .36))[:, None] if len(get) > 1 else 0
            want = NEUTRAL[0] * (1 - size) + size * (one * (1 - turn) + two * turn)
            if d > .6:  # a mouth never holds still on a long note: it opens, and then it starts to think about closing
                swell = ramp((u - .1) / (d * .45)) * ramp((d - u) / (d * .45))
                shut_ = ramp((u - d * .6) / (d * .4))
                o, c = (rng.uniform(.2, 1.9), rng.uniform(.2, 2.2)) if vary else (1, 1)
                want = want * np.stack([1 + .2 * o * swell - .12 * c * shut_, 1 + .08 * o * swell - .05 * c * shut_, 1 + .02 * swell], 1)
            if "=" in m:  # rounder, then open, then rounder again
                far = ramp(u / (d * .5)) * ramp((d - u) / (d * .55))
                want = want * np.stack([.84 + .3 * far, .92 + .16 * far, .98 + .04 * far], 1)
            here = ramp((u + lead + .02) / .05)[:, None]
            made = opens(w, k) if speak and not tied else None
            if made and made.place:  # to where the consonant is made, and from there into the vowel
                at = np.where(np.isnan(made.place), want if want.ndim == 1 else want[0], made.place)
                there, back = ramp((u + lead + .02) / .04)[:, None] * speak, ramp((u + made.held) / made.moves)[:, None]
                v = (v * (1 - there) + at * there) * (1 - back) + want * back
            else:
                v = v * (1 - here) + want * here
            if made:
                hiss += [(a - begin - made.held - long_, long_, lo, hi, g - 20 * (1 - speak) - (4 if not k else 0)) for long_, lo, hi, g in made.breath]
            top = 1.0 if k == 2 else .64 + .12 * j / n
            top *= .82 if "_" in m else 1
            up = ramp((u + .025) / .045) * (1 if "^" in m or tied and hd[np.searchsorted(s, a) - 1] > .5 and p >= 76 else 0)
            hd = hd * (1 - ramp((u + .02) / .06)) + up
            if not tied:
                stamps += [a - lead - .012, a - lead * .55 - .004, a + .012]
                amps += [amps[-1] if j else 0.0, depth * top * (1 if j else .5 - .2 * gentle), top * (.55 if "<" in m else .95 - (.33 if not j else .14 if d > .4 else 0) * gentle)]
                if speak:  # the breath stops for as long as this sound stops it, and a word that is meant is struck
                    amps[-2] *= 1 - speak * (1 - made.open)
                    amps[-1] = amps[-1] * (1 - speak) + top * (1.06 if k and "<" not in m else .55 if "<" in m else .92) * speak
                if gentle and d > .16:
                    stamps += [a + min(.09, d * .5)]
                    amps += [top * .95]
                if speak and j < n - 1 and closes(w) and row[j + 1][3].strip(MARKS) != "~" and d > .14:  # and it stops again on the last sound, not only at the end of a line
                    q = lead_of(row[j + 1])
                    stamps += [a + d - q - .055, a + d - q - .02]
                    amps += [top * .85, top * (1 - .85 * speak)]
                if hum:
                    m_ = np.maximum(m_, hum * np.exp(-((u + lead * .5) / (lead * .45 + .006)) ** 2))
            elif "^" in m:  # the break: for a moment there is almost no voice at all
                stamps += [a - .04, a - .012, a + .03]
                amps += [amps[-1], .35, .95]
            if "!" in m:
                z = min(.2, d * .55)
                stamps += [a + z - .05, a + z, a + d - .06]
                amps += [top * .9, .03, .02]
            elif "=" in m:
                stamps[-2:], amps[-2:] = [a + .012, a + min(.09, d * .5)], [top * .3, top * .42]
                stamps += [a + d * .22, a + d * .46, a + d * .72, a + d * .95]
                amps += [top * .78, top * 1.04, top * .74, top * .34]
                f += ramp((u - d * .42) / (d * .3)) * ramp((d + .02 - u) / .2) * .15 * np.sin(2 * np.pi * (5.1 * u + .09 * u ** 2) + rng.uniform(0, 6))
            elif d > .4 and vary:
                kind = int(rng.choice([q for q in range(5) if q != before]))
                before = kind
                stamps += [a + d * q for q, _ in HOLDS[kind]]
                amps += [top * (1 + vary * (v_ - .92)) for _, v_ in HOLDS[kind]]
                if rng.random() < .4:  # some of them begin on a breath
                    airy += .8 * vary * np.exp(-((t - a) / .07) ** 2)
                if d > .55:
                    depths, often, when = SHAKES[shake]
                    sway, late_ = rng.choice(depths, p=often), rng.uniform(*when) * d
                    f += ramp((u - late_) / .35) * ramp((d + .02 - u) / .16) * sway * np.sin(2 * np.pi * (rng.uniform(4.7, 5.7) * u + .1 * u ** 2) + rng.uniform(0, 6))
            elif d > .4:
                stamps += [a + d * .12, a + d * .45, a + d * .85]
                amps += [top * (.62 if "<" in m else 1.06 - .1 * gentle), top * (.8 if "<" in m else .92 + .06 * gentle), top * (1.05 if "<" in m else .8 - .14 * gentle)]
                if d > .55:
                    f += ramp((u - (.5 if "*" in m else .38)) / .4) * ramp((d + .02 - u) / .16) * (.12 if k else .08) * np.sin(2 * np.pi * (rng.uniform(5.0, 5.5) * u + .08 * u ** 2) + rng.uniform(0, 6))
            if gentle and d > .4 and j < n - 1 and row[j + 1][3].strip(MARKS) != "~" and rng.random() < .6:
                stamps += [a + d - .1, a + d - .05]
                amps += [top * .7, top * .3]
            if hums(word(w)) and d > .2:
                close = min(.14, d * .3)
                m_ = np.maximum(m_, .85 * ramp((u - d + close) / (close * .7)) * (u < d + .12))
        if vary and last[2] > .5 and (r_ := rng.random()) < .6:  # and some of them end by falling off, or by lifting
            f += (-1.7 * fall if r_ < .42 else .8) * vary * ramp((s - z0 + (.17 if r_ < .42 else .1)) / .2)
        end = .045 + .05 * gentle if shut else min(.22 + .3 * gentle, last[2] * (.35 + .17 * gentle)) * (.45, 1.25, .9)[way]
        airy[on] = np.maximum(airy[on], max((0, .15, 1)[way], .8 * any("=" in r[5] for r in row)))
        stamps += [z0 - end, z0 - end * .4, z0 + (.012 if shut else .07)]
        amps += [amps[-1] * (.95 if shut else .8), amps[-1] * (.8 if shut else .35), 0]
        order = np.argsort(stamps, kind="stable")
        e = np.interp(s, np.array(stamps)[order], np.array(amps)[order], left=0, right=0)
        pitch[on], force[on], lips[on], shape[on], head[on] = f, np.maximum(force[on], e), m_, v, hd
    live = np.isfinite(pitch)
    pitch = np.interp(t, t[live], pitch[live])
    ease = lambda w: (lambda z: z / z.std())(blur(rng.normal(size=len(t)), w))
    pitch = pitch + .055 * ease(.12) + .025 * ease(.02)
    force = np.clip(force * (1 + .05 * ease(.07)), 0, 1.2)
    return Breath(blur(pitch, .005), blur(force, .006 - .002 * speak), blur(lips, .01), np.stack([blur(shape[:, i], .013 - .005 * speak) for i in range(3)], 1), blur(head, .012), blur(airy, .05), hiss)


def sing(b, seed, *, octave=0, size=1.0, bright=1.0, open_=1.0, dark=1.0, air=1.0, head=.0, fat=.5, grain=1.0):
    """bright: 0 is a hum behind a hand, 1 is somebody singing out. dark: how much of the edge goes when she is quiet or low, which is where a
    synthetic voice buzzes. air: breath in the soft beginnings and ends, never under a held note. head: how much of the light voice there always is.
    grain: how much every overtone flickers by itself. It keeps a bare voice from being an organ; lifted 5 dB for a band it is a bow on a string."""
    rng = np.random.default_rng(seed)
    n = len(b.pitch)

    def drift(w):
        z = blur(rng.normal(size=n), w)
        return z / max(1e-8, z.std())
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
            g = g * np.exp(grain * min(.2, .025 * k) * drift(.035))
        gains.append(g * np.clip((10400 - q) / 1600, 0, 1))
    mag = blur(np.sqrt(np.sum(np.square(gains), axis=0)), .02)
    out = lambda x: np.interp(np.arange(STEP * n) / STEP, np.arange(n), x).astype("f")
    phase = 2 * np.pi / HZ * np.cumsum(out(f), dtype="d") + rng.uniform(0, np.pi)
    y = np.zeros(n * STEP, "f")
    for k, g in enumerate(gains, 1):
        angle = -np.arctan((f * k - r1) / 110) - np.arctan((f * k - r2) / 200)
        y += out(g / (.1 + mag) ** .8) * np.sin(k * phase + out(angle))
    y *= out((1 + grain * (.03 * drift(.02) + .012 * drift(.003))) * (1 - .12 * h))
    y *= out(b.force ** 1.15)
    if air:
        from scipy.signal import butter, sosfilt
        z = rng.normal(size=len(y)).astype("f")
        warm = sosfilt(butter(2, [900, 4200], fs=HZ, btype="bandpass", output="sos"), z).astype("f")
        moving = np.clip(np.abs(np.gradient(blur(b.force, .02))) * RATE / 5, 0, 1)  # only while the breath is starting or stopping
        level_ = .035 * air * blur(moving, .03) * np.clip(b.force * 3, 0, 1) * (1 - .5 * b.lips) * b.airy
        y += warm / warm.std() * out(level_) * float(np.abs(y).max()) * (.6 + .4 * np.sin(phase)).astype("f")
    return trim(resample_poly(y, SR // HZ, 1).astype("f"), .008, .02)
