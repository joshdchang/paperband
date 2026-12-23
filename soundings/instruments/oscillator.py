"""Sounds that nobody recorded, made of a few sine waves.

touch  a thumb on a string that is only half pressed: small, close and round
boom   a bass that speaks like a drum, slides, and is still there on a phone
saw    one old oscillator, never quite in tune with itself
steel  one long note on a steel guitar far away"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import PchipInterpolator

from .. import SR, ledger
from ..sound import band, trim
from ..voice.carrier import smooth


def touch(note, seconds, rng, force):
    t = np.arange(round(seconds * SR)) / SR
    f, high = 440 * 2 ** ((note - 69) / 12), note >= 70
    phase = np.cumsum(2 * np.pi * f / SR * (1 + .007 * np.exp(-t / .018) + .0009 * np.sin(t * 10 + rng.uniform(0, 6))))
    y = np.zeros(len(t))
    for j, amount in enumerate([1, .156, .069, .023, .017, .006] if high else [1, .47, .24, .135, .088, .044, .022, .014, .006], 1):
        a, k = rng.uniform(-np.pi, np.pi), j * (1 + (j * j - 1) * (.000029 if high else .000061)) * phase
        fall = (1.43 if high else 1.97) + .52 * (j - 1) ** 1.53
        y += amount * (np.cos(k + a) * np.exp(-t * fall) + .23 * np.cos(1.00145 * k + a + .72) * np.exp(-t * fall * .59))
    y = trim(y, .0058 if high else .0085, .38)
    knock = sum(np.sin(t * 2 * np.pi * q) * np.exp(-t * d) for q, d in [(119, 57), (216, 78), (394, 114), (712, 172)])
    return force * np.tanh((y + .073 * trim(knock, .0027, .03)) * 1.25).astype("f")


def boom(score, notes, tail=.09, bend=.035, knock=(5.5, .011), ring=1.15, shut=(.085, 1.4), over=(.16, .05), push=.8, grit=.55, who="boom"):
    """notes: [(seconds, midi, seconds long, how hard, midi it slides from or None)].
    bend: how fast a slide arrives. knock: semitones and seconds of the thump at its front. over: its second and third harmonic."""
    out = np.zeros(score.N)
    for t, n, d, v, slide in notes:
        ledger.note(who, t, n, d)
        m = round((d + tail) * SR)
        u = np.arange(m) / SR
        pitch = np.full(m, float(n))
        if slide is not None:
            pitch += (slide - n) * np.exp(-u / bend)
        pitch += knock[0] * v * np.exp(-u / knock[1])
        phase = np.cumsum(2 * np.pi * 440 * 2 ** ((pitch - 69) / 12) / SR)
        env = np.minimum(u / .004, 1) * np.exp(-u / ring) * np.clip((d + tail - u) / shut[0], 0, 1) ** shut[1]
        y = np.tanh((np.sin(phase) + over[0] * np.sin(2 * phase + .4) + over[1] * np.sin(3 * phase)) * (1 + push * v)) * env * v
        a = round(t * SR)
        out[a:a + m] += y[: max(0, score.N - a)]
    x = np.repeat(out[:, None], 2, 1).astype("f") * .3
    return x + band(np.tanh(x * 9) * .1, 140, 900) * grit


@lru_cache(None)
def cycle(f, top=5200):
    """One turn of a sawtooth after a gentle low-pass, as a table."""
    k = np.arange(1, int(top / f) + 1)
    x = np.arange(4097) / 4096
    return (np.sin(2 * np.pi * np.outer(x, k)) @ (1 / k / np.sqrt(1 + (k * f / 1150) ** 2))).astype("f")


def saw(f, seconds, rng):
    """One old oscillator, never quite in tune with itself."""
    n = round(seconds * SR)
    knots = np.arange(0, seconds + .5, .4)
    wander = np.interp(np.arange(n) / SR, knots, np.cumsum(rng.normal(0, .00022, len(knots))))
    place = np.cumsum(f * (1 + rng.uniform(-.0035, .0035) + wander) / SR) + rng.uniform(0, 1)
    place = (place % 1) * 4096
    i = place.astype(np.int32)
    q, w = cycle(f), (place - i).astype("f")
    return q[i] * (1 - w) + q[i + 1] * w


def steel(knots, U, seed, onset=.45, tail=.6, bright=1.0, tuned=0):
    """One long note on steel, swelled in with the volume knob, that never quite sits still.
    knots: [(beats in, midi)]. U: seconds in a beat. tuned: semitones the whole instrument is off by."""
    rng = np.random.default_rng(seed)
    b, p = map(np.array, zip(*knots))
    t = np.arange(round(b[-1] * U * SR)) / SR
    pitch = PchipInterpolator(b * U, p)(t)
    moving = np.abs(np.gradient(pitch) * SR)
    calm = smooth(np.clip(1 - moving / 3, 0, 1), .12)
    pitch = pitch + .11 * calm * np.minimum(t / 1.2, 1) * np.sin(2 * np.pi * np.cumsum(4.7 + .3 * np.sin(1.1 * t)) / SR)
    pitch += .03 * np.sin(2 * np.pi * .5 * t + 1)
    phase = np.cumsum(2 * np.pi * 440 / SR * 2 ** ((pitch + tuned - 69) / 12))
    y = sum(a * np.sin((k + 1) * phase + rng.uniform(0, 6)) for k, a in enumerate(np.array([1, .42, .16, .1, .05, .025, .012]) * bright ** np.arange(7)))
    y = np.tanh(1.3 * y)
    y += .03 * band(rng.standard_normal(len(t)).astype("f"), 900, 4200) * np.clip(moving / 12, 0, 1)
    env = np.sin(.5 * np.pi * np.clip(t / onset, 0, 1)) ** 1.6 * np.sin(.5 * np.pi * np.clip((t[-1] - t) / tail, 0, 1)) ** 1.5
    return (y * env * (.86 + .14 * np.sin(2 * np.pi * .31 * t + 2))).astype("f")
