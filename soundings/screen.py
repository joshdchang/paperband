"""What happens to a song that turns out to have been playing on something.

freeze      the picture stopped: one instant of sound, held still
television  a small speaker in a cabinet, an old tape, across a room"""
import numpy as np

from . import SR
from .measure import strongest
from .rides import warp
from .sound import band, put, room


def freeze(x, start, seconds, seed=3, width=16384):
    """The picture stopped: one instant of sound, held still. Magnitudes from a moment
    after the stroke, phases let loose, so nothing in it moves forward."""
    r = np.random.default_rng(seed)
    a = round(start * SR)
    win = np.hanning(width)
    spec = np.mean([np.abs(np.fft.rfft(x[a + k * 1500:a + k * 1500 + width] * win[:, None], axis=0)) for k in range(3)], axis=0)
    hop, n = width // 4, round(seconds * SR)
    out = np.zeros((n + 2 * width, 2))
    base = r.uniform(0, 2 * np.pi, spec.shape[0])
    for k in range((n + width) // hop):
        turn = np.exp(1j * (r.uniform(0, 2 * np.pi, spec.shape[0])[:, None] * .85 + base[:, None] + r.uniform(-.7, .7, spec.shape)))
        out[k * hop:k * hop + width] += np.fft.irfft(spec * turn, axis=0) * win[:, None]
    return out[width // 2:width // 2 + n].astype("f")


def television(x, seed, depth=2.2):
    """A small speaker in a cabinet, an old tape, across a room."""
    m = x.mean(1)
    m = m / (strongest(x) + 1e-9) * .2
    m = band(np.tanh(band(m, 240, 3600) * 4.5) / 3, 260, 2700)
    y = warp(np.column_stack([m, m]), depth, seed)
    near = np.zeros_like(y)
    put(near, y, 0, 0, -.22)
    put(near, y, .011, -7, .5)
    return near + .9 * room(near, 1.1, .62, 3000)
