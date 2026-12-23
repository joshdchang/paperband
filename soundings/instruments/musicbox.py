"""A small steel comb with a drum of pins turning against it.

One recorded tine (Freesound 157263, CC0, through FSD50K) moved to every pitch. A real comb is the same every time round: each tine has its own error in pitch, its own brightness and its own
late pin, for ever, and that is what is written here. Measured on a real box (USC Red Library R04-30, CC0): melody between 750 and 1950 Hz, 35 to 50 cents flat all over, notes ringing over
each other for half a second to a second."""
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr
from scipy.signal import butter, sosfilt

from .. import BANKS, SR
from . import instrument


@lru_cache(None)
def tine():
    x, sr = sf.read(BANKS / "street" / "tine.wav", dtype="float32", always_2d=True)
    x = soxr.resample(x.mean(1), sr, SR)
    a = int(np.argmax(np.abs(x) > .05 * np.abs(x).max()))
    x = x[max(0, a - 60):]
    return (x / np.abs(x).max()).astype("f")


TINE = 76.29


def comb(notes, seconds, seed=3, flat=0.0, wear=6.0, ring=1.0):
    """notes: [(seconds, midi, 0-1)]. One channel: the box itself, close, with no amplifier. flat: semitones the whole comb is under pitch. wear: cents each tine is out by itself."""
    n, rng = round(seconds * SR), np.random.default_rng(seed)
    out = np.zeros(n + SR * 3, "f")
    err, late, bright = rng.normal(0, wear / 100, 128), rng.normal(0, .004, 128), rng.uniform(.5, 1, 128)
    raw, last = tine(), {}
    for t, m, v in sorted(notes):
        k = int(round(m))
        r = 2 ** ((m - flat + err[k] - TINE) / 12)
        size = min(int(len(raw) / r) - 2, int(2.2 * SR * ring))
        pos = np.arange(size) * r
        y = np.interp(pos, np.arange(len(raw)), raw).astype("f")
        u = np.arange(size) / SR
        # the steel's second way of bending, six and a quarter times up, gone in a twentieth of a second; and the pin letting go
        f = 440 * 2 ** ((m - flat - 69) / 12)
        y += bright[k] * .10 * np.sin(2 * np.pi * min(6.27 * f, 11000) * u).astype("f") * np.exp(-u / .03).astype("f")
        y += .05 * bright[k] * np.sin(2 * np.pi * 2.0 * f * u).astype("f") * np.exp(-u / .35).astype("f")
        y *= np.exp(-u / (1.1 * ring)).astype("f") * np.minimum(1, (size - np.arange(size)) / 900).astype("f")
        a = max(0, round((t + late[k]) * SR))
        if a >= n:
            continue
        if k in last:  # a damper stops the tine just before its pin comes round again
            z = max(0, a - 400)
            out[z:a] *= np.linspace(1, .25, a - z, dtype="f")
        last[k] = a
        out[a:a + size] += v * y
    return out[:n]


def motor(seconds, seed=1):
    """The governor and the gears of the box: very quiet."""
    n, rng = round(seconds * SR), np.random.default_rng(seed)
    x = rng.standard_normal(n, dtype="f")
    u = np.arange(n) / SR
    hum = .4 * np.sin(2 * np.pi * 100 * u) + .2 * np.sin(2 * np.pi * 200 * u + 1)
    grit = sosfilt(butter(2, [1800, 5200], fs=SR, btype="bandpass", output="sos"), x) * (.6 + .4 * np.sin(2 * np.pi * 23 * u)) ** 2
    return (.02 * hum + .03 * grit).astype("f")


@instrument("music_box", 60, 108)
def play(notes, seconds, seed=3, flat=0.0, wear=6.0, ring=1.0, gears=0.0):
    """How long a note is written doesn't matter: a tine rings until its pin comes round again. flat: semitones the whole comb is under pitch. wear: cents each tine is out by itself. gears: how much of the motor is heard."""
    y = comb([(at, key, hard) for at, key, _, hard in notes], seconds, seed, flat, wear, ring)
    return y + gears * motor(seconds, seed) if gears else y
