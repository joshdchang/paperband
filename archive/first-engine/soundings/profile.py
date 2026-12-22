"""Broad tone and stereo calibration from performances of different music.

A profile is time independent. It has no recorded phase, notes or rhythm.
"""

import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
from . import SR
from .dsp import db

CENTRES = np.array(
    [
        36,
        58,
        83,
        118,
        167,
        236,
        334,
        472,
        667,
        944,
        1335,
        1888,
        2670,
        3776,
        5340,
        7552,
        10680,
        15104.0,
    ]
)


def colour(z, sr=SR):
    f, p = signal.welch(z, fs=sr, axis=0, nperseg=4096, average="mean")
    if p.ndim > 1:
        p = p.mean(axis=1)
    spread = np.log2((f[1:, None]) / CENTRES)
    weights = np.exp(-0.5 * (spread / 0.325) ** 2)
    p = (p[1:, None] * weights).sum(axis=0)
    p /= np.sum(p)
    return 10 * np.log10(np.maximum(p, 1.0e-10))


def target(src, dst, amount=0.67, bound=4.5):
    curve = gaussian_filter1d(dst - src, 0.72)
    return np.clip(amount * curve, -bound, bound)


def apply(x, curve):
    # Symmetric FIR avoids a timing shift between different microphones.
    taps = signal.firwin2(
        6145,
        np.r_[0, CENTRES, SR / 2],
        db(np.r_[curve[0], curve, curve[-1]]),
        fs=SR,
        window="hann",
    )
    return signal.oaconvolve(
        x, taps.astype("f").reshape((-1,) + (1,) * (x.ndim - 1)), mode="same", axes=0
    ).astype("f")
