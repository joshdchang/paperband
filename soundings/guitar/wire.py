"""A pick engages a moving string. Muting, pitch and fret pressure are continuous."""

import ctypes as ct
from functools import lru_cache
import numpy as np

from ..dsp import kernel
from ..sound import SR

STEP = 32


@lru_cache
def fn():
    f = kernel().snd_wire
    f.argtypes = [
        ct.c_void_p,
        ct.c_void_p,
        ct.c_size_t,
        ct.c_void_p,
        ct.c_size_t,
        ct.c_size_t,
        ct.c_float,
        ct.c_int,
    ]
    f.restype = ct.c_int
    return f


def pulse(period, point, v, rng, s, up, electric):
    # Opposite-going transverse waves from a finite-width triangular
    # displacement. The initial edge rolls while the plectrum releases.
    k = int(np.ceil(period * 1.015))
    grow = rng.uniform(0.000039, 0.000088) * SR / (0.5 + v)
    t = np.arange(k + 60) - 22
    a = np.clip(point, 0.076, 0.424)
    edges = [0, period * a, period]
    z = np.tanh((t - edges[0]) / grow) * 0.5 - 0.5 * np.tanh((t - edges[1]) / grow)
    z -= (
        a
        / (1 - a)
        * 0.5
        * (np.tanh((t - edges[1]) / grow) - np.tanh((t - edges[2]) / grow))
    )
    z += (
        0.019
        * rng.standard_normal(len(t))
        * np.maximum(0, np.sin(np.pi * np.clip(t / period, 0, 1)))
    )
    z -= z.mean()
    return (z * (-1 if up else 1) * v**1.18 * 0.42 / np.sqrt(a)).astype("f")
