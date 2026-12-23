"""What joins a chorus over the guitars and lifts it without anybody noticing who came in: an autoharp, a hammered dulcimer, a celesta, a kalimba. Colours inside a band; alone, small bright bells turn creepy.

    instruments.play("autoharp", [(0., m, 2.2, .7) for m in strings((2, 6, 9))], 4)      # notes that begin together are one stroke across the strings

The autoharp's strings are recordings of single courses of a Hungarian zither and, lower down, a strumstick (VCSL); the kalimba's tongues are two mbiras' (VCSL): banks/shimmer, all CC0. The dulcimer and the celesta are worked out here.

How a stroke crosses was measured on John McCutcheon playing an autoharp (Eddie Owen Presents, CC BY 3.0; never heard here): 40 to 110 ms from the first string to the last, 1 to 1.5 ms a semitone, five or six dB between one string and
the next, some strings missed. The strings the bars hold down are crossed too, and are heard as a soft rattle."""
import json
from functools import lru_cache

import numpy as np
import soundfile as sf

from .. import BANKS, SR
from ..sound import add, bell, db, fx, highpass, hz, lowpass, passband, room, shelf
from . import instrument
from .drummer import tuned
from .playing import chords

HOME = BANKS / "shimmer"


def strings(tones, low=50, high=84):
    """Every string of an autoharp that a chord leaves free. tones: the chord, as midi notes or 0 to 11."""
    have = {m % 12 for m in tones}
    return [m for m in range(low, high + 1) if m % 12 in have]


@lru_cache(1)
def rows():
    return json.loads((HOME / "index.json").read_text())


@lru_cache(None)
def wave(file):
    y = sf.read(HOME / file, dtype="float32")[0]
    return y / np.sqrt((y[96: 96 + int(.25 * SR)] ** 2).mean() + 1e-12)


def recorded(what, midi, rng, last):
    """The nearest string to a note, moved there, never the same recording twice running."""
    near = sorted((r for r in rows() if r["what"] in what), key=lambda r: abs(r["midi"] - midi) + (3 if last.get(midi) == r["file"] else 0) + rng.uniform(0, .6))[0]
    last[midi] = near["file"]
    return tuned(wave(near["file"]), 100 * (midi - near["midi"]))


def held(y, long, fall):
    """Until a palm comes down on it."""
    n = min(len(y), round((long + 5 * fall) * SR))
    t = np.arange(n) / SR
    return (y[:n] * np.exp(-np.maximum(0, t - long) / fall) * np.minimum(1, (n - np.arange(n)) / 400)).astype("f")


@instrument("autoharp", 41, 90, ways=("up",))
def autoharp(notes, seconds, seed=0, cross=.075, bars=.5, near=.12, wide=1.0):
    """Notes that begin together are one stroke, from the low strings to the high; "up" comes back the other way, lighter and over fewer. cross: seconds a plain stroke takes from end to end; a hard one is quicker. bars: how much of the held-down strings is heard."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    out, last = np.zeros((n + SR, 2), "f"), {}
    how = {(round(r[0], 4), r[1]): r[4] for r in notes if len(r) > 4}
    drift = 0.
    for when, end, v, chord in chords([r[:4] for r in notes]):
        up = any("up" in str(how.get((round(w, 4), m), "")) for w, m, *_ in chord)
        keys = sorted((r for r in chord), key=lambda r: r[1], reverse=up)
        span = max(1, abs(keys[-1][1] - keys[0][1]))
        takes = cross * (1.35 - .6 * v) * rng.lognormal(0, .2) * span / 34
        drift = .7 * drift + rng.normal(0, .004)
        start = when + drift - .35 * takes * (len(keys) > 3)  # the hand sets off early, so that the middle of the stroke is on the beat
        bend, swell = rng.uniform(.8, 1.25), rng.uniform(.3, .7)
        for w, m, long, hard in keys:
            u = abs(m - keys[0][1]) / span
            if len(keys) > 5 and rng.uniform() < .10 + .12 * up:
                continue  # the pick goes over it
            level = 14 * np.log10(max(.05, hard)) + rng.normal(0, 2.6) - 5 * (u - swell) ** 2 * 2 - (4 if up else 0) - .10 * max(0, m - 70)
            y = recorded(("zither",) if m >= 59 else ("strumstick",), m + rng.normal(0, .03), rng, last)
            y = lowpass(y, 1800 + 4000 * hard, 1)  # opened further, the broad strokes were "metallic, slightly scratchy"
            pan = wide * (2 * (m - 50) / 34 - 1) * .8
            add(out, (held(y, max(.1, w + long - start - takes * u ** bend), .07)[:, None] * np.sqrt([1 - np.clip(pan, -.9, .9), 1 + np.clip(pan, -.9, .9)])).astype("f"), max(0, start + takes * u ** bend), .05 * db(level))
        if bars and len(keys) > 3:
            m = round((takes + .03) * SR)
            env = np.zeros(m)
            for at in np.linspace(0, takes, max(3, int(span * .8))):
                i = int(np.clip(at + rng.normal(0, .001), 0, takes) * SR)
                env[i:] += rng.uniform(.3, 1) * np.exp(-np.arange(m - i) / SR / .004)
            r = passband(rng.normal(size=m).astype("f") * env.astype("f"), 700, 3800, 1)
            add(out, np.repeat(r[:, None], 2, 1), max(0, start), .006 * bars * db(14 * np.log10(max(.05, v))))
    y = fx(out[:n], bell(260, 2., .8), bell(3200, -2., .8))
    return (y + near * room(y, .7)).astype("f")


def string(midi, v, long, rng, own):
    """One course of a dulcimer: two steel strings not quite together, struck an eighth of the way along by a small wooden hammer."""
    f, t = hz(midi), np.arange(round(min(long, 6.) * SR)) / SR
    y, stiff, soft = np.zeros(len(t)), 1.2e-4 * 2 ** ((midi - 60) / 12), 900 + 3600 * v
    apart = own.uniform(.7, 2.4)
    for k in range(1, 40):
        g = k * f * np.sqrt(1 + stiff * k * k)
        if g > 12000:
            break
        much = abs(np.sin(np.pi * k * .117)) / k ** .55 / (1 + (g / soft) ** 2) * 2 ** own.normal(0, .5)
        die = 1 / (.55 + (f / 700) + (g / 2600) ** 1.4)
        a, b = rng.uniform(0, 6.28, 2)
        one = np.sin(2 * np.pi * g * t + a)
        two = np.sin(2 * np.pi * g * 2 ** (apart / 1200) * t + b)
        y += much * (one * (.65 * np.exp(-t / (.35 * die)) + .35 * np.exp(-t / (1.6 * die))) + .8 * two * np.exp(-t / die))
    y *= 1 - np.exp(-t / .0007)
    m = round(.03 * SR)
    y[:m] += passband(rng.normal(size=m).astype("f"), 500, 3500, 1) * np.exp(-np.arange(m) / SR / .004) * .25 * np.abs(y).max()
    return (y / np.sqrt((y[: round(.25 * SR)] ** 2).mean() + 1e-12)).astype("f")


@instrument("dulcimer", 50, 90)
def dulcimer(notes, seconds, seed=0, roll=0., near=.16, wide=.9):
    """Hammered: two little wooden hammers, and nothing damps it but the next chord if the notes say so. roll: how many strokes a second a note of more than half a second is kept alive with, 0 for none; they are never even, and the second hammer is the lighter one."""
    rng, n, out = np.random.default_rng(seed), round(seconds * SR), np.zeros((round(seconds * SR) + SR, 2), "f")
    drift = 0.
    for i, (when, m, long, v, *_) in enumerate(sorted(notes)):
        drift = .7 * drift + rng.normal(0, .004)
        strokes = [(0., v)]
        if roll and long > .5:
            at, k = 0., 0
            while (at := at + 1 / roll * rng.lognormal(0, .09)) < long - .08:
                k += 1
                strokes.append((at, v * (.42 + .3 * (at / long) ** 1.5) * (.8 if k % 2 else 1.) * rng.lognormal(0, .13)))
        for at, hard in strokes:
            own = np.random.default_rng([11, int(round(m))])
            y = held(string(m + own.normal(0, .025), hard, long - at + .8, rng, own), long - at, .25)
            pan = np.clip(wide * (2 * (m - 50) / 34 - 1), -.8, .8)
            add(out, (y[:, None] * np.sqrt([1 - pan, 1 + pan])).astype("f"), max(0, when + at + drift), .06 * db(16 * np.log10(max(.05, hard)) - .12 * max(0, m - 72)))
    y = fx(out[:n], bell(240, 3., .8), bell(520, 1.5, 1.), shelf(6000, -3))
    return (y + near * room(y, 1.1)).astype("f")


@instrument("celesta", 60, 96)
def celesta(notes, seconds, seed=0, near=.12):
    """Steel bars over wooden boxes, struck by felt from above: nearly all of it is the note itself, a little of the octave and a high bar tone that is gone at once. Dampers, as in a piano."""
    rng, n, out = np.random.default_rng(seed), round(seconds * SR), np.zeros((round(seconds * SR) + SR, 2), "f")
    for when, m, long, v, *_ in sorted(notes):
        own = np.random.default_rng([13, int(round(m))])
        f, t = hz(m + own.normal(0, .02)), np.arange(round(min(long + .6, 4.) * SR)) / SR
        die = 1.1 * 2 ** (-(m - 72) / 18)
        y = np.zeros(len(t))
        for ratio, g, d in ((1, 1., 1.), (2., .05 + .05 * v, .5), (2.76, .02 + .09 * v, .10), (4., .015 + .05 * v, .3), (5.4, .01 + .06 * v, .05)):
            if ratio * f < 14000:
                y += g * 2 ** own.normal(0, .4) * np.sin(2 * np.pi * f * ratio * 2 ** (own.normal(0, 3) / 1200) * t + rng.uniform(0, 6.28)) * np.exp(-t / (die * d))
        k = round(.025 * SR)
        y[:k] += passband(rng.normal(size=k).astype("f"), 200, 1600, 1) * np.exp(-np.arange(k) / SR / .006) * .35
        y = held((y * (1 - np.exp(-t / (.003 - .0018 * v)))).astype("f"), long, .09)
        pan = np.clip((m - 78) / 30, -.5, .5)
        add(out, (y[:, None] * np.sqrt([1 - pan, 1 + pan])).astype("f"), max(0, when + rng.normal(0, .006)), .10 * db(18 * np.log10(max(.05, v)) + rng.normal(0, 1)))
    y = out[:n]
    return (y + near * room(y, 1.0)).astype("f")


@instrument("kalimba", 44, 90)
def kalimba(notes, seconds, seed=0, near=.12, wood=.5):
    """Tongues of iron let go by two thumbs, over a hollow board. A tongue rings until the thumb comes back to it. wood: how much of the board is heard."""
    rng, n, out, last, plays = np.random.default_rng(seed), round(seconds * SR), np.zeros((round(seconds * SR) + SR, 2), "f"), {}, sorted(notes)
    for i, (when, m, long, v, *_) in enumerate(plays):
        again = next((w for w, k, *_ in plays[i + 1:] if k == m), 1e9) - when
        y = recorded(("kalimba",), m + rng.normal(0, .02), rng, last)
        y = held(highpass(lowpass(y, 1200 + 6500 * v, 1), .7 * hz(m)), min(again - .02, max(long, 1.2)), .05)
        side = 1 if i % 2 else -1
        pan = .3 * side + rng.normal(0, .05)
        add(out, (y[:, None] * np.sqrt([1 - pan, 1 + pan])).astype("f"), max(0, when + rng.normal(0, .007)), .06 * db(17 * np.log10(max(.05, v)) + rng.normal(0, 1.2)))
    y = fx(out[:n], bell(330, 5. * wood, .9))
    return (y + near * room(y, .8)).astype("f")


# joining a chorus


def joins(who, s, bars, seed=2, tones=None, **how):
    """One of them over the chords of these bars (a range), as it was liked best: in from the first beat, fuller from the middle, let ring at the end. Put it well under the guitars, 5 to 7 dB below where it is plainly heard.
    tones: bar -> [notes of its chord], if not the song's own chords. The rest goes to the instrument."""
    bars, part = list(bars), dict(autoharp=_brushed, dulcimer=_hammered, celesta=_topped, kalimba=_thumbed)[who]
    tones, notes, before = tones or (lambda b: s.chord(b)[1]), [], {}
    for k, b in enumerate(bars):
        pcs = {m % 12 for m in tones(b)}
        notes += [(s.at(b, q), m, s.long(b, q, z), v, *w) for q, m, z, v, *w in part(k, pcs, k >= len(bars) / 2, k == len(bars) - 1, k in (0, len(bars) // 2), before)]
    from . import play
    return play(who, notes, s.N / SR, seed, **how)[: s.N]


def _of(pcs, low, high):
    return [m for m in range(low, high + 1) if m % 12 in pcs]


def _brushed(k, pcs, big, last, first, before):
    """One broad stroke opens each half; after it the hand only brushes. Strummed hard in every bar it made the biggest chorus of all, and nobody wanted to stay in it."""
    top = 86 if big else 81
    hits = [(0, 3.9 if last else 2.9, (.82 if big else .74) if first or last else .46, 50, top, "")]
    if not last:
        hits.append((2.5, 1.4, .32, 57, 81, "") if k % 2 else (3, .95, .25, 62, 84, "up"))
    return [(q, m, z, v * (1.08 if big else 1), w) for q, z, v, lo, hi, w in hits for m in strings(pcs, lo, hi)]


def _hammered(k, pcs, big, last, first, before):
    """Eighths that go up through the chord and turn, two strings to begin with, everything ringing into everything else. Taken for the guitars opening out."""
    have, low = _of(pcs, 57, 83), 65 if big else 62
    i = min(range(len(have)), key=lambda j: abs(have[j] - low))
    up = lambda j: have[min(max(0, i + j), len(have) - 1)]
    run = [(0, 0, .8), (.5, 2, .5), (1, 3, .55)] if last else [(0, 0, .8), (.5, 2, .42), (1, 1, .5), (1.5, 3, .55), (2, 2, .6), (2.5, 1, .4), (3, 3, .55), (3.5, 2, .45)]
    return [(q, up(j), min(4 - q, 2.2), v) for q, j, v in run] + [(0, up(-2), 3.9, .6)] + [(0, up(4), 3.9, .6)] * first


def _topped(k, pcs, big, last, first, before):
    """A high note of the chord, as near the last one as it can be but higher from the middle of the chorus on, two under it, and a small answer in the second half of the bar."""
    top = min(_of(pcs, 74, 86), key=lambda m: abs(m - (83 if big and first else before.get("top", 79))))
    before["top"] = top
    under = [m for m in _of(pcs, 66, top - 1)][-2:]
    out = [(.02 * j, m, 3.8, .55 - .1 * j) for j, m in enumerate([top, *under[::-1]])]
    return out if last else [*out, (2.5, under[-1], 1.4, .38), (3, top, .95, .42)]


def _thumbed(k, pcs, big, last, first, before):
    """The low tongues, on the beat and nowhere else, under somebody who has the figure (the dulcimer). Wherever it had a rhythm of its own it was another tune: "a bit cute", "a little pop ornament"."""
    have = _of(pcs, 48, 67)
    i = min(range(len(have)), key=lambda j: abs(have[j] - 55))
    up = lambda j: have[min(max(0, i + j), len(have) - 1)]
    return [(q, up(j), 2.2, v) for q, j, v in ((0, 0, .6), (0, -1, .5), (1, 1, .36), (2, 2, .45), (3, 1, .36))[:3 if last else 5]]
