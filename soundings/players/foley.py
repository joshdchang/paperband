"""Real noises as one-offs: cut out of a recording, bent a little until they agree with the key, and lined up on their loudest moment.

mono(name)                    a whole recording, one channel
cut(name, from, to, semis)    one piece of it, peak 1
events(name, ...)             every separate footstep, drop or tap in it"""
from functools import lru_cache
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from .. import SR
from ..sound import trim
from .field import path


@lru_cache(None)
def mono(name):
    x, sr = sf.read(path(name), dtype="float32", always_2d=True)
    k = gcd(sr, SR)
    return resample_poly(x.mean(1), SR // k, sr // k).astype("f") if sr != SR else x.mean(1)


def bend(y, semis):
    """Tape speed: up is also shorter."""
    k = np.arange(0, len(y) - 2, 2 ** (semis / 12))
    return np.interp(k, np.arange(len(y)), y).astype("f")


def cut(name, a, z, semis=0.0, fade=(.004, .03)):
    y = trim(bend(mono(name)[round(a * SR):round(z * SR)].copy(), semis), *fade)
    return y / (np.abs(y).max() + 1e-9)


def events(name, gap, before, after, top=12, floor=.3):
    """Every separate event in a recording, each lined up on its loudest moment. gap, before, after: seconds."""
    x = mono(name)
    w = round(.01 * SR)
    e = np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1))
    e = np.convolve(e, np.ones(3) / 3, "same")
    out, taken = [], np.zeros(len(e), bool)
    for i in np.argsort(-e):
        if e[i] < floor * e.max() or len(out) >= top:
            break
        if not taken[i] and before * 100 < i < len(e) - after * 100:
            out.append(int(i))
            taken[max(0, i - round(gap * 100)):i + round(gap * 100)] = True
    return [cut(name, i / 100 - before, i / 100 + after, fade=(before * .7, after * .6)) for i in sorted(out)]
