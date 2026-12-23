"""A Wurlitzer: steel reeds struck by small hammers, each swinging in a slot that hears it. No recording is played.

The slot is why it barks. A reed that stays inside it gives nearly its own plain note; one struck harder swings out past the edges, where the slot hears less the further it goes, and the wave folds over on itself. That is
u / (1 + u u), with the reed standing a little to one side, and it alone, with the small loudspeakers after it, comes within 1 to 6 dB, 3 in the middle, of the first eight partials of every note of a real EP200 from the lowest A to the top,
at four strengths (Greg Sullivan's recordings, how far each reed swings at each strength, how fast it stops). So the colour is never a layer: it goes with the finger, and with the note as it dies."""
import numpy as np
from scipy.signal import lfilter

from .. import SR
from ..sound import add, bell, both, db, fade, fx, highpass, hz, passband, room
from . import instrument
from .felt import pianist
from .playing import FULL, RANGE
from .sings import sings
from .synth import warm

KEYS = (33, 45, 56, 61, 67, 73, 79, 92)
SWING = (6.0, 5.0, 4.4, 2.9, 1.8, .95, .4, .18)  # how far the reed goes when it is struck as hard as it can be; 1 is where the slot hears it best
STOPS = (2.0, 4.0, 5.0, 6.0, 8.5, 14, 21, 33)  # dB a second the reed loses. What is heard loses less at first, while it still swings past the slot: that is how it sings
FADES = (.5, 3.4, 3.2, 3.4, 3.6, 3.0, 2.0, 2.0)  # and what the sound loses besides, bark and all: with all of it in the reed, a low note was a plain hum half a second in


def reed(midi, seconds, v, rng, own):
    """One note at twice the rate, so that the fold doesn't come back as another note."""
    rate, f = 2 * SR, hz(midi) * 2 ** (own.normal(0, 2.5) / 1200)
    n = int(seconds * rate)
    t = np.arange(n) / rate
    swing = np.interp(midi, KEYS, SWING) * (.22 + .78 * v ** 1.2) * 2 ** own.normal(0, .12)
    aside = .28 * 2 ** own.normal(0, .3) + rng.normal(0, .015)
    slow = np.interp(midi, KEYS, STOPS) * (1 + own.normal(0, .08))
    out = db(-slow * t) * (1 + .5 * np.exp(-t / .06) * v) * np.minimum(1, t / (.0009 + .0012 * (1 - v)))
    bend = 1 + .0012 * v * np.exp(-t / .05)  # it starts a hair sharp
    turn = 2 * np.pi * np.cumsum(f * bend) / rate
    u = swing * out * np.sin(turn) + swing * .09 * v * np.exp(-t / .022) * np.sin(6.2 * turn + rng.uniform(0, 6))
    y = (u + aside) / (1 + (u + aside) ** 2) - aside / (1 + aside ** 2)
    a = np.exp(-2 * np.pi * 9000 / rate)
    y = lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], y))
    return (y[::2] * db(-np.interp(midi, KEYS, FADES) * t[::2])).astype("f")


@instrument("wurlitzer", 33, 96)
def play(notes, seconds, seed=0, tremble=.3, rate=5.5, drive=.25, pedal=None, near=.14, hands=1.0, people=True, lid=1.0):
    """An electric piano with reeds, through its own two small loudspeakers. tremble: the knob on the lid, 0-1. drive: how hot the amplifier is. lid: 1 through the loudspeakers in its lid, 0 straight from the socket in the back. pedal: [(down, up), ..] in seconds; none if left out.
    people: chords are spread and weighed as two hands do it."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    out, knocks = np.zeros(n, "f"), np.zeros(n, "f")
    rows = pianist([r[:4] for r in notes], np.random.default_rng([seed, 88])) if people else notes
    for when, midi, long, v, *let in rows:
        v = float(np.clip(v * rng.uniform(.95, 1.05), .04, 1))
        until = max([when + long] + [b for a, b in pedal or () if a <= when + long < b])
        fall = let[0] if let else rng.uniform(.08, .24)  # a finger is not a switch
        y = reed(midi, until - when + fall + .05, v, rng, np.random.default_rng([7, int(midi)]))
        ref = 10 * np.log10(np.mean(y[: int(.4 * SR)] ** 2) + 1e-12)
        y *= np.float32(db(FULL + RANGE * .85 * np.log10(v) - 2.5 * max(0, (midi - 72) / 12) - ref + rng.normal(0, .4)))
        k = int((until - when) * SR)
        y[k:] *= db(-60 * np.arange(len(y) - k) / SR / fall).astype("f")
        add(out, fade(y, 0, .01), when)
        for at, loud in ((when - .006, -40 + 14 * v), (until + .004, -45)):  # the hammer and the key; the damper
            m = int(.05 * SR)
            k = passband(rng.standard_normal(m).astype("f"), 110, 1300, 1) * np.exp(-np.arange(m) / (.008 * SR)).astype("f")
            add(knocks, fade(k * np.float32(hands * db(loud + 3)), .001, .01), max(0, at))
    y = highpass(out, 130, 1)  # the coupling, and loudspeakers four inches by eight
    a = np.exp(-2 * np.pi * 2600 / SR)
    y = .35 * y + .65 * lfilter([1 - a], [1, -a], y).astype("f")
    y = fx(both(y), bell(2300, 7.0 * lid, .55), bell(420, -1.5 * lid, .8))  # the two loudspeakers in the lid speak loudest here. The reeds were measured at the socket in the back, which is dark
    level = np.sqrt((y ** 2).mean() + 1e-12)
    y = warm(np.pad(y, ((SR // 2, 0), (0, 0))), .15 + .6 * drive)[SR // 2:]  # the valve leans to one side, and a render that began there began with a click
    y *= np.float32(level / np.sqrt((y ** 2).mean() + 1e-12) * 1.25)
    if tremble:
        t = np.arange(n) / SR
        w = np.sin(2 * np.pi * rate * t + rng.uniform(0, 6))
        y = y * (1 - .55 * tremble * (.5 + .5 * w) ** 1.2).astype("f")[:, None]
    y = y + both(knocks)
    return fade(y + near * room(y, .45, .32, 4800), 0, .02)


@sings("wurlitzer")
def singing(lines, seconds, seed=0, graces=2, weight=.85, hang=.42, ease=0.0, **how):
    """The hand is the piano's (piano.py). The reed answers it with colour: a leaned word barks a little, a thrown-away one is nearly a sine. hang: seconds a reed is let sound after its key. ease: how much lighter the high notes are struck, as the tune has already lifted them."""
    from .piano import sung
    rows, feet = sung(lines, np.random.default_rng([seed, 3]), False, False, graces, weight)
    # Two reeds are left sounding together for a moment where the tune moves on: that catch is the hand in it. Cut clean apart, or handed over smoothly, it was "a keyboard" (5 for a person against 3 and 2.5)
    how = dict(tremble=.24, drive=.4, lid=0) | how
    rows = [(a, m, b, v * (1 - ease * np.clip((m - 57) / 12, 0, 1)), fall) for a, m, b, v, fall in rows]
    if len(last := lines[-1]) > 2 and last[-1].hard < .5:  # somebody finishing: each word a little later and lighter than the one before it, and the last left to ring until it is gone
        rng, tail = np.random.default_rng([seed, 5]), [i for i, x in enumerate(rows) if x[0] > last[0].at - .1]
        for k, i in enumerate(tail):
            far, (a, m, b, v, fall) = (k + 1) / len(tail), rows[i]
            rows[i] = (a + .11 * far ** 2 + rng.uniform(0, .02), m, b + .11 * far ** 2 - .05 * rng.uniform(), v * (1 - .3 * far) * rng.uniform(.85, 1.12), fall)
        a, m, b, v, _ = rows[-1]
        rows[-1] = (a, m, max(b, a + 3.2), v, 1.2)
    return play([(a, m, b - a, v, max(fall, hang)) for a, m, b, v, fall in rows], seconds, seed, people=False, pedal=[(a, b) for a, b, far in feet if far == 1 and b < lines[-1][-1].at], **how)
