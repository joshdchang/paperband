"""The guitar's relatives, played: a banjo and a mandolin. The instruments are instruments/guitar/family.py, the fingers are the acoustic guitar's. (A 12-string takes a guitar's hands and patterns, so it is
acoustic.picked(body="twelve"). Give it fewer notes than six strings: every one is two, and all of them ring.)

banjo      soft bare fingers on four strings and the short fifth. Shapes low to high with the short one last, "00000" is open G: D G B D g
mandolin   a pick on four pairs: single notes, two or three at once, and the tremolo, which is one hand going and not a row of notes"""
from functools import partial
from typing import NamedTuple

import numpy as np

from ... import SR, ledger
from ...measure import level
from ...sound import band, comp, db, fx, shelf
from .. import instrument
from . import fingering, flattop
from .acoustic import INDEX, MIDDLE, THUMB, fingered, followed, phrased
from .family import KINDS, TUNED
from .flattop import Touch


def _set(y, squeeze, low=70, *tone):
    y = fx(band(y, low, 16000), *tone)
    y = fx(y * db(-20 - level(y)), comp(-28, squeeze, 12, 200))
    return y * db(-20 - level(y))


def banjo(score, hands, play, seed=0, capo=0, tune=(), who="banjo", life=1.0, sway=0.0, hears=(), uneven=1.0, soft=.15, space=1.1, worn=.6):
    """play(bar) -> [(sixteenth, how hard 0-1, strings "51", 5 the short one, 1 the thin one)] or None. tune: strokes to lean on, {(bar, sixteenth)}.
    soft: flesh and not picks, 1 as soft as it goes. The rest is acoustic.phrased() and fingered()."""
    at = {"1": 3, "2": 2, "3": 1, "4": 0, "5": 4}
    tuning, rng = tuple(p + capo for p in TUNED["banjo"]), np.random.default_rng(seed)
    grips = [(score.at(b, q / 4), tuple(None if c == "x" else p + int(c) for p, c in zip(tuning, x))) for b in range(score.total) for q, x in hands[score.bars[b]]]
    strokes = []
    for bar in range(score.total):
        for six, v, path in play(bar) or ():
            t = score.at(bar, six / 4)
            held = [g for a, g in grips if a <= t + .02][-1]
            for j, s in enumerate(at[c] for c in path):
                if held[s] is not None:
                    ledger.note(who, t, held[s], score.long(bar, six / 4, 1))
                    strokes.append((t + .006 * j + rng.normal(0, .003), s, held[s], True, .34 * v * (.62 if s == 4 else 1.25 if (bar, six) in tune else 1)))
    out = np.zeros((score.N, 2), "f")
    if not strokes:
        return out
    strokes = phrased(strokes, rng, life, sway, hears)
    finger = (THUMB, THUMB, INDEX, MIDDLE, THUMB)
    touches = fingered(strokes, rng, uneven, finger)
    touches = [Touch(e.string, e.start, e.force, e.place * (.9 - .15 * soft), e.slip * (.15 + 1.1 * soft), e.width * (.3 + .7 * soft), e.angle * .6, e.rest, 1., .1) for e in touches]
    y = flattop.play(touches, followed(strokes, grips), tuning, score.N, seed, worn=worn, space=space, hand=.5, kind=KINDS["banjo"])
    return out + _set(y, 1.5, 180, shelf(300, -8), shelf(1500, 4), shelf(3000, 4))


def mandolin(score, line, seed=0, who="mandolin", rate=12.2, space=1.8, worn=.6, squeeze=1.6):
    """line: [(bar, beat, midi or (midi, ..) low to high, beats, how hard 0-1, shake?)]. shake: a tremolo for as long as the note lasts, out of the wrist: a real one goes 12 times a second,
    no two gaps alike, a stroke up 2 or 3 dB under a stroke down and each 3 or 4 dB off the last, and it starts at a stroke and swells. A number instead of True is where in the note (0-1) it is loudest."""
    rng, tuning = np.random.default_rng(seed), TUNED["mandolin"]
    touches, grips = [], [(0., (None,) * 4)]
    for bar, beat, midi, beats, hard, shake in sorted(line, key=lambda r: r[:2]):
        t, long = score.at(bar, beat) + rng.normal(0, .005), score.long(bar, beat, beats)
        held = [None] * 4
        for m in sorted(np.atleast_1d(midi).tolist(), reverse=True):
            s = next(k for k in reversed(range(4)) if tuning[k] <= m and held[k] is None)
            held[s] = m
            ledger.note(who, t, m, long)
        # What was held rings on while the hand can leave it there, unless it rubs.
        stay = [h if h is not None or was is None or any(abs(was - m) % 12 in (1, 2, 10, 11) for m in np.atleast_1d(midi)) else was for h, was in zip(held, grips[-1][1])]
        grips.append((t - .02, tuple(stay)))
        on = [s for s in range(4) if held[s] is not None]
        strokes, x, down, roll = [(t, hard, True)], t, True, 0.
        if shake:
            peak, drift = (.6 if shake is True else shake), 0.
            x += .5 / rate * rng.uniform(1.2, 1.9)  # it takes hold of the note first
            while x < t + long - .035:
                u = (x - t) / long
                drift = .8 * drift + rng.normal(0, .045)
                swell = np.interp(u, [0, .08, peak, 1], [.3, .26, 1, .26])
                strokes.append((x, hard * swell * db(rng.normal(0, 2.8) - (0 if down else 2.2)), down := not down))
                x += 1 / (rate * (.72 + .33 * swell + drift)) * rng.uniform(.86, 1.15) * (1.05 if down else .95)
        for j, (x, v, down) in enumerate(strokes):
            roll = .75 * roll + rng.normal(0, .5) if j else 0.  # the pick turns in the fingers as it goes, so its tone wanders and doesn't jump
            place, wrist = .2 + .035 * np.tanh(roll) + rng.normal(0, .012), rng.normal(0, .3)
            for i, s in enumerate(on if down else on[::-1]):
                if j and len(on) > 1 and rng.random() < .15:
                    continue
                go = x + i * (.009 if not j else .004) * rng.uniform(.7, 1.3)
                touches.append(Touch(s, float(max(.01, go)), float(np.clip(3.4 * v ** 1.1 * (1 if s == on[-1] else .7), .12, 4)), float(np.clip(place + (0 if down else .035), .12, .32)), float(.0011 * np.exp(rng.normal(0, .25) + .45 * roll - .9 * (v - .5) + (0 if down else .45) + (.35 if j else 0))),
                                     .002, float((.85 + wrist) * (1 if down else -1)), .0014, .15 if j else 1., .04))
    out = np.zeros((score.N, 2), "f")
    if not touches:
        return out
    touches.sort(key=lambda e: e.start)
    return out + _set(flattop.play(touches, grips, tuning, score.N, seed, worn=worn, space=space, hand=.4, kind=KINDS["mandolin"]), squeeze)


# written as notes: any of the family, one string for each note

class Right(NamedTuple):
    """The right hand on each of them. force: newtons for a note played all out. place: where on the string. squeeze: how much it is evened. tone: what is done to the whole: nothing under so many Hz, and shelves."""
    force: float
    place: float
    squeeze: float
    tone: tuple


HAND = dict(guitar=Right(3.2, .19, 1.6, (70,)), twelve=Right(2.8, .19, 1.6, (70,)), mandolin=Right(3.4, .2, 1.6, (70,)),
            banjo=Right(1.6, .16, 1.5, (180, shelf(300, -8), shelf(1500, 4), shelf(3000, 4))))


def noted(name, notes, seconds, seed=0, worn=.9, space=.9, hand=.6):
    """Single notes and chords, fingered by itself. "flesh": a fingertip and not a pick; "palm": the hand resting by the bridge; "up": the pick coming back. worn: 0 is new strings, 2 a year old.
    space: how much of the room. hand: how much of the noise a hand makes."""
    n, rng, tuning = round(seconds * SR), np.random.default_rng(seed), TUNED[name]
    force, place, squeeze, tone = HAND[name]
    touches, stops, grips = [], [], [(0., (None,) * len(tuning))]
    rows = fingering(notes, tuning, keep=(4,) if name == "banjo" else ())
    for (at, key, long, hard, how), s in rows:
        at = max(.03, at)
        roll = sum(1 for (t, k, *_), _ in rows if abs(t - at) < .012 and (k > key if "up" in how else k < key))  # through a chord one string after another
        go = at + .007 * roll + rng.normal(0, .002)
        held = list(grips[-1][1])
        held[s] = key
        grips.append((max(grips[-1][0], at - .02), tuple(held)))
        soft = "flesh" in how
        touches.append(Touch(s, float(go), float(force * hard ** 1.1), float(np.clip(place + rng.normal(0, .012), .08, .32)), .0012 if soft else .0003, .006 if soft else .003,
                             float((.6 + rng.normal(0, .1)) * (-1 if "up" in how else 1)), .01, .9, .15))
        after = next((t for (t, *_), q in rows if q == s and t > at + .012), 1e9)
        end = at + (min(long, .05) if "palm" in how else long)
        if end < min(after - .04, seconds):
            stops.append((end, min(after - .015, end + .4, seconds), (s,), 14. if "palm" in how else 30.))
    out = np.zeros((n, 2), "f")
    if not touches:
        return out
    touches.sort(key=lambda e: e.start)
    return out + _set(flattop.play(touches, grips, tuning, n, seed, tuple(stops), worn=worn, space=space, hand=hand, kind=KINDS[name]), squeeze, *tone)


for called, name, high in (("guitar", "guitar", 83), ("twelve_string", "twelve", 80), ("banjo", "banjo", 81), ("mandolin", "mandolin", 93)):
    instrument(called, min(TUNED[name]), high, ways=("flesh", "palm", "up"))(partial(noted, name))
