"""A milking barn as a band: a row of pulsators, the pump they all hang on, and glass.

A pulsator is a small valve on the vacuum pipe over each stall. It slides one way and back, about 60 to 70 times a minute, and milkers write it down as "kung-cha". Eight of them, each a sixteenth
after the one before and each with a note of its own, are a sequencer: at 137 beats a minute one pulsation every two beats is 68.5 a minute, which is what a real one does.

stalls   every machine in the row, from the moment it is switched on until it is switched off, each further away than the last
pump     the hum everything hangs on: it climbs to its note when the switch is thrown, and falls when it is cut
glass    a real milk bottle set down on a plank, tuned. A full one rings lower and shorter than an empty one"""
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr

from .. import ledger
from ..sound import render_voice
from .. import SR, instruments
from ..sound import band, bell, both, db, fx, put, room, shelf, silence, trim


@lru_cache(None)
def mono(path):
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    return soxr.resample(y.mean(1), sr, SR).astype("f")


def _speed(y, rate):
    return soxr.resample(y, SR * rate, SR).astype("f")


def _stroke(note, hard, back, wood, rng, air=.3, bar=.12, iron=1.0, tone=1.0, body=0.0, dry=0.0, sung=1.0):
    """One stroke of a valve on a pipe: a knock, the note the pipe gives it, and the smallest breath of air. The air is over in a twentieth of a second and has nothing over 3 kHz, so it is never a hiss.
    bar: how much of a real marimba bar is in the note. Much of it and a listening model hears a marimba and no machine. iron: the upper, crooked tones of the pipe. tone: how long the note itself
    lasts: a long one over 600 Hz is a rubber ball or a cartoon to people. body: the dull weight of the valve reaching its end, under the note.
    dry: how much of the recorded knock itself is left as it was, for a tenth of a second: a real latch or valve is what stops it being plastic. sung: how much of the note."""
    n = round(.26 * SR)
    t = np.arange(n) / SR
    k = np.zeros(n, "f")
    a = wood[int(rng.integers(len(wood)))]
    k[: min(n, len(a))] = a[:n]
    k = band(k, 200, 5200)
    f = 440 * 2 ** ((note - 69) / 12)
    pipe = np.zeros(n)
    for ratio, level, dies in ((.5, .35, .05 * tone), (1, 1, .045 * tone), (2.76, .3 * iron, .018 * (1 + .8 * (iron > 1))), (5.4, .12 * iron, .008 * (1 + 1.2 * (iron > 1)))):  # a short iron pipe held at both ends, shut up by the hose on it
        pipe += level * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / (dies * (.6 if back else 1)))
    from scipy.signal import fftconvolve
    rung = fftconvolve(k * np.exp(-t / .012), pipe)[:n]
    sung = instruments.play("marimba", [(0.0, note, .2, .35 + .5 * hard)], .4, seed=int(rng.integers(99)), who="stalls")[:n].mean(1) * np.exp(-t / .07) if bar else 0 * t
    puff = band(rng.standard_normal(n).astype("f"), 600, 2600) * np.clip((t - .012) / .012, 0, 1) * np.exp(-np.maximum(0, t - .024) / (.014 if back else .026))
    one = lambda x: x / (np.sqrt((x[: SR // 20] ** 2).mean()) + 1e-9)
    y = sung * one(rung) + (.75 if back else .55) * one(k * np.exp(-t / .02)) + (.5 if back else 1) * air * one(puff) + (bar * one(sung) if bar else 0)
    if dry:
        whole = np.zeros(n, "f")
        whole[: min(n, len(a))] = a[:n]
        y = y + dry * (.6 if back else 1) * one(band(whole, 90, 7000) * np.exp(-np.maximum(0, t - .03) / .035))
    if body:
        y = y + body * (.5 if back else 1) * one(np.sin(2 * np.pi * np.cumsum(95 + 120 * np.exp(-t / .006)) / SR) * np.exp(-t / .022))
    return trim(y.astype("f"), .0008, .05) * .1 * hard


def stalls(s, notes, on, off, woods, knocks, seed=3, every=2.0, apart=.25, back=-9.0, lean=None, far=1.0, loose=.0025, each=0, free=None, **stroke):
    """notes: one for each stall, nearest first. on, off: beats from the start of the song at which each is switched on and off. woods, knocks: a recording of knocks on wood and the seconds they
    fall at. every: beats a pulsation takes. apart: beats each is behind its neighbour. back: dB of the valve sliding home, half a pulsation later. lean: {stall: dB}. far: how fast the row walks away. each: every machine has so many of the knocks for its own, 0 is all of them.
    free: (beat, [beats a pulsation takes, for each]): until that beat each keeps its own pace from the moment it is switched on and nobody is in step; then a breath, and all of them fall into the figure at once."""
    rng, raw = np.random.default_rng(seed), mono(str(woods))
    wood = [_speed(raw[round(a * SR): round((a + .2) * SR)], r) for a in knocks for r in (.94, 1.0, 1.07, 1.14)]
    out = silence(s.N)
    for j, m in enumerate(notes):
        dry = np.zeros(s.N, "f")
        own = [wood[(4 * (j * each + i) + q) % len(wood)] for i in range(each) for q in range(4)] or wood
        takes = {b: [_stroke(m if not b else m - 12, v, b, own, rng, **stroke) for v in (.72, .8, .86, .92, .97, 1.0)] for b in (0, 1)}
        start, beats = on[j], []
        if free and on[j] < free[0]:
            start, pace = free[0], free[1][j]
            beats += [(on[j] + i * pace / 2, i % 2, i == 0) for i in range(int((start - .9 - on[j]) / (pace / 2)) + 1)]
        k = int(np.ceil((start - j * apart) / every - 1e-6))
        while (q := k * every + j * apart) < off[j] - 1e-6:
            beats += [(q + b * every / 2, b, k * every <= start) for b in (0, 1) if q + b * every / 2 < off[j] - 1e-6]
            k += 1
        if beats:
            for beat, b, first in beats:
                t = s.at(0, beat) + rng.normal(0, loose)
                y = takes[b][int(rng.integers(6))]
                if not b:
                    ledger.note("stalls", t, m, .15)
                i = round(t * SR)
                if 0 <= i < s.N - len(y):
                    dry[i: i + len(y)] += y * db(back * b + (lean or {}).get(j, 0) + rng.normal(0, .8) + (1 if first else 0))
        away = far * j
        y = both(band(dry, 180, max(1800, 11000 * .8 ** away)))
        side = (-1) ** (j + 1) * .75 * .9 ** away
        y = y * np.sqrt([1 - side, 1 + side]).astype("f")
        put(out, y, 0, -1.3 * away)
        put(out, room(y, 1.3, .9, 4200), 0, -13 + 1.0 * away)
    return out


def hurry(s, rows, woods, knocks, seed=5, **stroke):
    """One valve worked by hand, faster and faster: rows [(seconds, midi, how hard)]."""
    rng, raw = np.random.default_rng(seed), mono(str(woods))
    wood, out = [_speed(raw[round(a * SR): round((a + .2) * SR)], r) for a in knocks for r in (.95, 1.0, 1.06)], silence(s.N)
    for t, m, v in rows:
        put(out, both(_stroke(m, v, 0, wood, rng, **stroke)), t)
    return out + .5 * room(out, 1.6, 1.0, 5000)


def pump(s, hum, start, cut, note=36, up=2.4, down=4.2, chug=.3, seed=1, hz=49.4, rev=None):
    """hum: a recording of a motor whose lowest note is hz. start, cut: seconds. The tape is slowed and sped, so that everything in it climbs and falls together, as a motor does. chug: how much it leans on every half beat.
    rev: [(seconds, semitones)], somebody opens it up and lets it back."""
    raw = band(mono(str(hum)), 35, 900)[SR: -SR]
    long = cut + down + .2 - start
    step = 256
    u = np.arange(0, long + .1, step / SR)
    full = 440 * 2 ** ((note - 69) / 12) / hz
    climb = 1 - np.exp(-u / (up / 3.2))
    away = np.clip((u - (cut - start)) / down, 0, 1)
    fall = (1 - away) ** 1.5
    rate = full * np.maximum(.04, climb * fall)
    if rev:
        rate = rate * 2 ** (np.interp(u + start, *zip(*rev)) / 12)
    need = int(rate.sum() * step) + SR
    loop = raw
    while len(loop) < need:  # laid over itself, a second at a time
        f = np.linspace(0, 1, SR, dtype="f")
        loop = np.concatenate([loop[:-SR], loop[-SR:] * (1 - f) + raw[:SR] * f, raw[SR:]])
    y = render_voice(loop, np.stack([rate, np.ones(len(rate))], 1).astype("f"), step, round(long * SR))
    t = np.arange(len(y)) / SR
    beat = np.interp(t + start, [s.at(0, q / 2) for q in range(int(s.total * 8) + 2)], np.arange(int(s.total * 8) + 2)) % 1
    y = y * (1 - chug * np.interp(beat, [0, .12, .8, 1], [0, .1, 1, 0])) * np.interp(t, u, np.clip(climb * 1.4, 0, 1) * np.maximum(0, fall) ** .6)
    y = np.tanh(2.2 * y / (np.abs(y).max() + 1e-9)) * .12
    out = silence(s.N)
    put(out, trim(fx(both(y), bell(130, 2), shelf(600, -9)), .02, .3), start)
    return out + .2 * room(out, 1.4, 1.0, 900)


def setdown(s, t, bottles, knocks, floor, note=82, air=60, loud=.32, wet=.7, pan=0.0):
    """An empty bottle of thick glass put down on concrete by somebody who has not let go of it yet: its edge, then its whole foot, then it is still. It hardly rings: the floor and the hand stop it. What says
    glass is the first fiftieth of a second; what says empty is the air in it, one low short note (air), after the knock. note: what the glass itself gives, low because it is thick. floor: (a recording, seconds) of a dull knock."""
    raw, n = mono(str(bottles)), round(.7 * SR)
    u, y = np.arange(n) / SR, np.zeros(n, "f")
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    stone = band(mono(str(floor[0]))[round(floor[1] * SR): round((floor[1] + .25) * SR)].copy(), 60, 1100)
    stone /= np.abs(stone).max() + 1e-9
    for late, hard, a in ((0, .55, knocks[0]), (.052, 1.0, knocks[1 % len(knocks)]), (.118, .16, knocks[0])):
        real = _speed(raw[round((a - .003) * SR): round((a + .1) * SR)], 2 ** ((note - 94.2) / 12 * .55))
        real = real / (np.abs(real).max() + 1e-9) * np.exp(-np.arange(len(real)) / SR / .06).astype("f")
        wall = sum(level * np.sin(2 * np.pi * f(note) * r * u) * np.exp(-u / dies) for r, level, dies in ((1, .5, .16), (1.52, .4, .12), (2.31, .3, .07), (3.72, .2, .03)))
        hit = (.5 * wall * np.clip(u / .0008, 0, 1)).astype("f")
        hit[: min(n, len(real))] += .6 * real[:n]
        hit[: min(n, len(stone))] += .75 * (stone * np.exp(-np.arange(len(stone)) / SR / .045).astype("f"))[:n]
        i = round(late * SR)
        y[i:] += hard * hit[: n - i]
    y += (.22 * np.sin(2 * np.pi * f(air) * u + .4) * np.exp(-np.maximum(0, u - .06) / .11) * np.clip((u - .05) / .02, 0, 1)).astype("f")
    out = silence(s.N)
    put(out, trim(fx(both(y), shelf(5000, -5)), .0004, .15) * loud, t, 0, pan)
    ledger.note("glass", t, note, .2)
    return out + wet * room(out, 1.5, .9, 3000)


def glass(s, rows, bottles, knocks, wood=None, own=94.2, wet=.5, soft=0.0):
    """rows: [(seconds, midi, how full 0-1, dB, pan)]. soft: 0-1, how gently it is set down: the contact goes, the ring stays. bottles: the recording, knocks: the seconds of its clean knocks, own: the note it rings."""
    raw, out = mono(str(bottles)), silence(s.N)
    for j, (t, m, full, g, pan) in enumerate(rows):
        a = knocks[j % len(knocks)]
        y = _speed(raw[round((a - .004) * SR): round((a + .11) * SR)], 2 ** ((m - own) / 12))
        n = round(2.6 * SR)
        u = np.arange(n) / SR
        ring = np.zeros(n, "f")
        ring[: min(n, len(y))] = y[:n]
        f = 440 * 2 ** ((m - 69) / 12)  # the recording is cut off by the next bottle: its own partials go on for as long as this one would have
        for ratio, level, dies in ((1, 1, .55), (1.0165, .5, .42), (1.594, .32, .22), (2.42, .1, .1)):
            ring += (.16 * level * np.sin(2 * np.pi * f * ratio * u + j) * np.exp(-u / (dies * (1 - .75 * full))) * np.clip((u - .001) / .003, 0, 1)).astype("f")
        ring = band(ring, 300, 14000 * (1 - .7 * full))
        ring *= (1 - soft * np.exp(-u / .018)).astype("f")
        if wood is not None:
            k = band(wood[0][round(wood[1] * SR): round((wood[1] + .2) * SR)].copy(), 80, 900)
            ring[: len(k)] += .35 * k / (np.abs(k).max() + 1e-9) * np.exp(-np.arange(len(k)) / SR / .05).astype("f")
        put(out, trim(both(ring), .0005, .3) * .25, t, g, pan)
        ledger.note("glass", t, m, .4)
    return out + wet * room(out, 1.6, 1.0, 4500)
