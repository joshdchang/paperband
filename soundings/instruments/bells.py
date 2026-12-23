"""A ring of church bells hung to swing full circle, one person to a rope, and the tower they are in. No recording is played.

    dry = ring([(seconds, midi, how hard 0-1), ...], n)     # midi is the note people hear; the deepest thing in a bell (the hum) is an octave under it
    y = above(dry) | through_the_floor(dry) | street(dry)   # stand among them, below them with the rope in your hands, or outside

What each part comes from:
partials   a bell tuned the English way: hum, prime, tierce (a minor third, which is why bells sound sad in a major key), quint, nominal, and the rim partials over that, which stretch
           (hibberts.co.uk, measured on thousands). How long they last and how loud they start was set beside a real one with a hum of 141 Hz (FSD50K 76405, CC0, measured and not played)
warble     no casting is round: every partial is two, a fraction of a hertz to two hertz apart
turning    the bell is swinging when it is struck, mouth going up: it opens towards you and turns away, and its pitch bends a few cents while it moves
clapper    a ton of bell hit by forty kilos of iron: a clank that is gone in a twentieth of a second, a knock in the oak frame, and after the blow the clapper lies on the rim, so the top dies
           faster than in a bell that hangs still. The next blow is on the other side"""
from functools import lru_cache

import numpy as np
from scipy.signal import oaconvolve

from .. import SR, ledger
from ..sound import band, bell, comp, filtered_noise, fx, put, room
from . import instrument

# (times the note, dB when struck, dB lost a second for a bell on middle C)
PARTIALS = ((.5, -1, 2.6), (.998, -2, 4.8), (1.192, 0, 5.2), (1.502, -14, 11.), (2.0, 0, 9.5), (2.51, -15, 19.), (2.63, -14, 21.), (2.99, -4, 18.), (3.36, -17, 28.), (4.10, -7, 27.), (4.62, -20, 40.),
            (5.32, -11, 38.), (6.66, -14, 50.), (8.05, -17, 64.), (9.5, -20, 80.), (11.0, -23, 95.), (12.6, -26, 110.), (14.2, -29, 130.), (15.9, -32, 150.))


@lru_cache(None)
def strike(midi, hard, side, seed, seconds=9.):
    """One blow: (n, 2). side: which way it is swinging, 0 or 1."""
    casting, rng = np.random.default_rng(1000 + round(midi)), np.random.default_rng(seed)
    f0, n = 440 * 2 ** ((midi - 69) / 12), round(seconds * SR)
    t = np.arange(n) / SR
    size = (f0 / 262) ** .5
    swing = np.exp(-t / .55)  # it slows towards the balance
    bend = 2 ** ((5 * swing * np.sin(2 * np.pi * .55 * t + .6) * (1 if side else -1)) / 1200)
    phase = 2 * np.pi * np.cumsum(bend) / SR
    out = np.zeros((n, 2), "f")
    for k, (r, level, loss) in enumerate(PARTIALS):
        f = f0 * r * (1 + casting.normal(0, .0025) * (k > 4))
        if f > 15000:
            break
        gap, tilt = casting.uniform(.15, .9) * (1 + .35 * k ** .5), casting.uniform(.35, .75)
        level = level + casting.normal(0, 1.2) - (1 - hard) * (4 + 1.6 * k) + rng.normal(0, .7)
        m = min(n, round(95 / (loss * size) * SR))  # until nobody could hear it
        fall = np.exp(-t[:m] * loss * size / 8.686)
        for w, off, pan in ((tilt, -gap / 2, -.22), (1 - tilt, gap / 2, .22)):
            y = np.cos(phase[:m] * (f + off) + casting.uniform(0, 6.3)) * fall * w * 10 ** (level / 20)
            y[: 40 + 12 * (18 - k)] *= np.linspace(0, 1, 40 + 12 * (18 - k))
            out[:m] += (y[:, None] * np.sqrt([1 - pan, 1 + pan])).astype("f")
    # the mouth comes round, and goes away again: the top is what beams
    turn = 1 + .32 * swing * np.sin(2 * np.pi * .62 * t + (.2 if side else .9))
    top = band(out, 1500, 16000)
    out = out - top + top * turn[:, None].astype("f")
    m = round(.12 * SR)
    clank = filtered_noise(rng, m, 1400, 9000) * np.exp(-t[:m] / .011) * .5 + filtered_noise(rng, m, 500, 2600) * np.exp(-t[:m] / .02) * .35
    out[:m] += (clank * hard ** 1.5)[:, None] * .55
    frame = np.sin(2 * np.pi * np.cumsum(52 + 60 * np.exp(-t[: 4 * m] / .02)) / SR) * np.exp(-t[: 4 * m] / .11) * .7  # the frame takes it, and gives it to the walls
    out[: 4 * m] += (frame * hard)[:, None].astype("f")
    return out * .1


def ring(blows, n, seed=0, who="bells", spread=.55, uneven=.007, seconds=9.):
    """Every bell stands in its own place in the frame. uneven: seconds a good band is off, blow by blow. seconds: how long one is let ring; 18 for the last of all."""
    rng, out, turn = np.random.default_rng(seed), np.zeros((n, 2), "f"), {}
    notes = sorted({m for _, m, _ in blows})
    for i, (t, m, hard) in enumerate(sorted(blows)):
        turn[m] = 1 - turn.get(m, 0)
        ledger.note(who, t, m, 1.2)
        where = spread * (((notes.index(m) * 5) % 7) / 3 - 1) if len(notes) > 1 else 0
        put(out, strike(m, round(5 * hard) / 5, turn[m], i % 3, seconds), t + rng.normal(0, uneven), rng.normal(0, .5) + 14 * (hard - round(5 * hard) / 5), float(np.clip(where, -.9, .9)))
    return out


def stone(seconds, dark, seed=4, first=.011):
    """A small room of stone: hard close walls, then a tail that is thick at once."""
    rng, n = np.random.default_rng(seed), round(seconds * 1.4 * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for lo, hi, long in ((60, 250, seconds * 1.15), (250, 1000, seconds), (1000, 3500, seconds * dark), (3500, 11000, seconds * dark * .45)):
        out += np.stack([filtered_noise(rng, n, lo, hi) for _ in (0, 1)], 1) * np.exp(-6.9 * t / long)[:, None] * (1 if hi < 3000 else .6)
    out *= np.clip((t - .004) / .02, 0, 1)[:, None] * .02
    for j in range(16):
        out[round((first * (1 + j * .55 + rng.uniform(-.2, .2))) * SR), j % 2] += .5 * .86 ** j * rng.choice((-1, 1))
    return (out / np.sqrt((out ** 2).sum(0))).astype("f")


def _in(y, h):
    return np.stack([oaconvolve(y[:, e], h[:, e])[: len(y)] for e in (0, 1)], 1).astype("f")


def above(y, wet=.5):
    """In the bell chamber, where nobody stands while they ring."""
    y = y + wet * _in(y, stone(3.4, .62))
    return fx(np.tanh(1.5 * y) / 1.5, bell(65, 3, .8), bell(3000, 1.5, .8), comp(-22, 2.2, 14, 260))


def through_the_floor(y, wet=.8):
    """In the ringing room underneath: two floors of oak in between. The hum and the knock come through."""
    y = band(y, 40, 900, 1) + .12 * band(y, 900, 3500)
    return y + wet * _in(y, stone(1.6, .5, 6, .006))


def street(y, wet=1.1):
    """Outside, over the roofs: louvres take the top, the air takes more, and the houses give it back."""
    y = band(y, 110, 2300, 1)
    back = np.zeros_like(y)
    for late, g, p in ((.11, -7, -.7), (.19, -9, .8), (.34, -13, -.4), (.52, -17, .6)):
        put(back, band(y, 200, 1600), late, g, p)
    y = .7 * y + back
    return y + wet * room(y, 3.2, 1.2, 2600)


@instrument("church_bells", 48, 86)
def play(notes, seconds, seed=0, spread=.55, uneven=.007, last=9.):
    """Bells hung to swing full circle. How long a note is written doesn't matter: nothing stops a bell. last: seconds one is let ring. uneven: seconds a good band is off, blow by blow."""
    return ring([(at, key, hard) for at, key, _, hard in notes], round(seconds * SR), seed, spread=spread, uneven=uneven, seconds=last)
