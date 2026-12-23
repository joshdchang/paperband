"""A harmonica in somebody's hands: instruments.play("harmonica", notes, seconds). The reeds are recordings of a Hohner Special 20 (VCSL, CC0). What makes it a harmonica is what the player can't help:

  holes     ten holes, one breath out and another in. The harp is chosen to fit the tune, and each note is a hole and a direction. Notes in one breath run into each other, both reeds sounding for a moment;
            a change of direction leaves a small gap
  leaking   a mouth covers more than one hole. The neighbour in the same breath is there under most notes, sometimes as loud as a second voice
  bends     notes that are drawn low on the harp are reached from below and pulled down again; notes the harp hasn't got are only there as bends
  hands     cupped round the back, closed and dark or open and bright, and fluttering on a long note

Timings were measured on CC0 recordings of diatonic players (cbeeching's 48 clips and harp1 to harp5, from FSD50K): a reed takes 30 to 110 ms to speak, 0 to 20 inside a breath, from 5 to 35 cents under."""
from typing import NamedTuple

import numpy as np

from .. import SR
from ..recordings import index
from ..sound import add, db, fade, hz, lowpass, passband
from . import instrument
from .hold import colour, contour, life
from .playing import RANGE, STEP, bent, chords, grid, held, nearest, smooth, wander

BLOW = (60, 64, 67, 72, 76, 79, 84, 88, 91, 96)
DRAW = (62, 67, 71, 74, 77, 81, 83, 86, 89, 93)
BENDS = {(0, 1): 1, (1, 1): 2, (2, 1): 3, (3, 1): 1, (5, 1): 1, (7, 0): 1, (8, 0): 1, (9, 0): 2}  # (hole, drawn): how many semitones down it goes


def where(midi, key):
    """[(hole, drawn, semitones it has to be bent down, cost)] on a harp whose first hole is 60 + key."""
    out = []
    for drawn, row in enumerate((BLOW, DRAW)):
        for hole, m in enumerate(row):
            down = m + key - midi
            if down == 0 or 0 < down <= BENDS.get((hole, drawn), 0):
                out.append((hole, drawn, down, 1.5 * down))
    return out


def harp(notes):
    """The harp somebody would pick up for this tune: the one with the most of its notes, bends counting half."""
    def cost(key):
        return sum(d * min((c for *_, c in where(m, key)), default=6) for _, m, d, _ in notes) + .02 * abs(key) * sum(d for *_, d, _ in notes)
    return min(range(-7, 7), key=cost)


class Blow(NamedTuple):
    """One breath: everything that sounds without the air stopping."""
    when: float
    long: float
    hard: float
    lead: int  # the note on top
    hole: int
    drawn: int
    down: int  # semitones the lead is bent
    same: bool  # it goes on from the last one, in the same direction


class Reed(NamedTuple):
    """One reed that sounds in it."""
    midi: int
    less: float  # dB against the lead
    late: float
    long: float
    lead: bool


def mouthful(b, breath, end, before, key, fat, rng):
    """The reeds that sound: what was asked for, and what the mouth lets in. before: the hole of the last breath."""
    natural = DRAW if b.drawn else BLOW
    out = [Reed(m, 0., 0., min(d, end - b.when), m == b.lead) for _, m, d, _ in breath]
    have = {r.midi for r in out}
    for side, much in ((-1, 1.), (1, .55)):
        h = b.hole + side
        if 0 <= h <= 9 and natural[h] + key not in have and rng.uniform() < .35 + .6 * fat:
            level = -7 - 16 * (1 - fat) * rng.uniform(.5, 1.2) - 9 * rng.exponential(.6) + 6 * np.log2(much)
            if b.long > .5 and rng.uniform() < .5 * fat:  # opens on to it halfway, a second voice for a moment
                a = rng.uniform(.25, .5) * b.long
                out.append(Reed(natural[h] + key, level + 4, a, min(b.long - a, rng.uniform(.25, .7) * b.long), False))
            else:
                out.append(Reed(natural[h] + key, level, rng.uniform(0, .03), b.long * rng.uniform(.35, 1), False))
    if b.same and abs(b.hole - before) > 1:  # over the holes between
        step = 1 if b.hole > before else -1
        for j, h in enumerate(range(before + step, b.hole, step)):
            out.append(Reed(natural[h] + key, -9., -.026 * (abs(b.hole - before) - 1 - j), .03, False))
    return out


def fluttering(u, long, hands, rng):
    """The hand opening and closing on a long note, some of the time."""
    rate = rng.uniform(3.8, 5.4) * np.interp(u, [0, long], [rng.uniform(.7, 1), rng.uniform(.95, 1.3)])
    return np.sin(2 * np.pi * np.cumsum(rate * (1 + .2 * np.clip(wander(rng, len(rate), .35), -2, 2))) * STEP / SR) * np.clip(.6 + .55 * wander(rng, len(rate), .3), 0, 1.4) * np.clip((u - rng.uniform(.2, .5)) / .4, 0, 1) * rng.uniform(.4, 1) * hands


def bending(b, u, rng):
    """In cents, shared by every reed in the breath, though only the low drawn ones obey."""
    free, out = BENDS.get((b.hole, b.drawn), 0) - b.down, np.zeros(len(u))
    if free > 0 and b.long > .16 and rng.uniform() < .55:
        deep = rng.uniform(40, 95 * min(free, 1.6))
        out -= deep * np.exp(-np.maximum(0, u) / rng.uniform(.035, .09))
        if b.long > .8 and rng.uniform() < .5:
            out -= .8 * deep * np.exp(-((u - rng.uniform(.5, .8) * b.long) / rng.uniform(.07, .13)) ** 2)
    return out


def sounding(out, r, b, rows, u, swell, flutter, bend, follows, rng):
    """One reed, put into out. u, swell, flutter, bend: the breath. follows: another breath comes straight after."""
    down = b.down if r.lead else 0
    source = r.midi + down
    soft = "soft" if b.hard < .4 else "vib" if r.long > .7 and rng.uniform() < .6 else "normal"
    some = [q for q in rows if q["part"] == soft and abs(q["midi"] - source) <= 2] or [q for q in rows if q["part"] == "normal"]
    y, lead_in = held("harmonica", nearest(some, source, int(rng.integers(3))), source, r.long + .2)
    x = np.arange(len(y) // STEP + 3) * STEP / SR - lead_in
    now = lambda line: np.interp(x + r.late, u, line)
    speak = rng.uniform(.01, .06) if b.same else rng.uniform(.025, .1) * (1.25 - .5 * b.hard)
    gone = rng.uniform(.035, .08) if b.same or rng.uniform() < .4 else rng.uniform(.015, .04) if r.long < b.long * .97 or follows else rng.uniform(.04, .1)
    here = now(bend) * (1 if r.lead else .5)
    cents = here - 100 * down - rng.uniform(6, 55) * np.exp(-np.maximum(x, 0) / rng.uniform(.02, .055)) - 25 * np.clip((x - r.long + .02) / .08, 0, 1) + 5 * now(flutter) * (1 if r.lead else .4)
    level = db(RANGE * np.log10(max(.05, b.hard)) + 20 * np.log10(now(swell)) + r.less + 1.6 * now(flutter) + 1.1 * wander(rng, len(x), .12) + .5 * wander(rng, len(x), .02) + here / 60)
    level *= np.clip((r.long + gone - x) / gone, 0, 1) * (1 - np.exp(-(np.maximum(0, x + lead_in * (not b.same)) / speak) ** 1.5))
    loud, sway, parts = life("harmonica_vib" if r.long > .5 else f"harmonica_{soft}", source, len(x), rng, 1.3)
    y = colour(y, hz(source), parts, begin=.03, lead=lead_in, stop=lead_in + r.long)
    add(out, fade(bent(y, cents + sway, level * db(loud)), 0, .01), b.when + r.late - lead_in)


def in_the_hand(out, cup, drive, rng):
    """Cupped round the back, closed and dark or open and bright, and the little microphone in it."""
    n = len(out)
    c = smooth(np.convolve(cup, np.hanning(7) / 3, "same"), n)
    dark, honk = lowpass(out, 1100, 1), passband(out, 500, 1500, 1)
    y = dark * (1 - c) + lowpass(out, 4300, 1) * c + honk * (.9 * (1 - c))
    env = np.sqrt(np.convolve((y ** 2).mean(1), np.ones(960, "f") / 960, "same"))[:, None]
    air = passband(rng.normal(size=(n, 1)).astype("f"), 900, 6000, 1)
    y = y + air / air.std() * env * np.float32(db(-26)) * (.4 + c)
    if drive:
        k = .25 * (1.02 - drive) + 1e-3
        y = (1 - drive) * y + drive * np.tanh(y / k + .22) * k - drive * np.tanh(.22) * k
    return y


@instrument("harmonica")
def play(notes, seconds, seed=0, key=None, fat=.5, hands=1.0, drive=.5):
    """key: semitones above a C harp; without it one is picked. fat: how much of the neighbouring holes gets in. hands: how much the cupped hand does. drive: how hard the little microphone is pushed."""
    rng, n = np.random.default_rng(seed), int(seconds * SR)
    out, rows = np.zeros((n, 2), "f"), index("harmonica")
    key = harp(notes) if key is None else key
    t = grid(seconds + 2)
    cup, last = np.full(len(t), .45), None
    phrases = chords(notes)
    for i, (when, end, v, breath) in enumerate(phrases):
        after = phrases[i + 1][0] if i + 1 < len(phrases) else 1e9
        end = min(end, after)
        lead = max(breath, key=lambda r: r[1])[1]
        spots = where(lead, key) or [(0, 1, 0, 0)]
        hole, drawn, down, _ = min(spots, key=lambda s: s[3] + (0 if last is None else .25 * abs(s[0] - last["hole"]) + .3 * (s[1] != last["drawn"])))
        touching = last is not None and when - last["end"] < .09
        same = touching and drawn == last["drawn"]
        when += rng.normal(0, .011) + (.012 if touching and not same else 0)
        long = end - when - (rng.uniform(.012, .03) if touching else 0)
        v = float(np.clip(v * rng.uniform(.78, 1.12) * db(-.35 * max(0, lead - 73)), .05, 1))  # up there the reeds are small and he goes easier on them
        if long < .04:
            continue
        b = Blow(when, long, v, lead, hole, drawn, down, same)
        reeds = mouthful(b, breath, end, last and last["hole"], key, fat, rng)
        inside = (t - when > -.1) & (t - when < long + .3)
        u = t[inside] - when
        swell = 10 ** (contour("reed", long, rng)(np.clip(u / long, 0, 1)) / RANGE) if long > .45 else np.interp(u, [0, .02, long], [.95, 1, .85])
        flutter = fluttering(u, long, hands, rng) if long > .55 and hands else np.zeros(len(u))
        cup[inside] = np.clip(.3 + .45 * v * swell + .3 * flutter + (.25 * np.exp(-((u - .12) / .09) ** 2) if rng.uniform() < .5 * hands else 0), 0, 1)
        bend = bending(b, u, rng)
        for r in reeds:
            sounding(out, r, b, rows, u, swell, flutter, bend, after - end < .09, rng)
        if (last is None or when - last["end"] > .16) and rng.uniform() < .7:  # the breath before
            m = int(rng.uniform(.09, .2) * SR)
            puff = passband(rng.normal(size=(m, 1)).astype("f"), 800, 4500, 1) * (np.linspace(0, 1, m) ** 2)[:, None].astype("f")
            add(out, np.repeat(puff / puff.std() * np.float32(db(-56 + rng.normal(0, 3))), 2, 1), max(0, when - m / SR))
        last = dict(end=end, hole=hole, drawn=drawn)
    return fade(passband(in_the_hand(out, cup, drive, rng).astype("f"), 190, 7500, 1), 0, .02)
