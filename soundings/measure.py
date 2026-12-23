"""Everything that measures a sound and changes nothing. Decibels unless it says otherwise."""
import numpy as np
import pedalboard as pb
from numpy.lib.stride_tricks import sliding_window_view
from scipy.fft import rfft

from . import SR


def rms(x):
    """The average, as a factor."""
    return float(np.sqrt(np.mean(np.square(x), dtype=np.float64)))


def strongest(x, seconds=0.16):
    """The average of the loudest stretch of that length, as a factor."""
    n = max(1, round(seconds * SR))
    if len(x) < n:
        return rms(x)
    a = x[: len(x) // n * n].reshape(len(x) // n, -1)
    return float(np.sqrt(np.max(np.mean(np.square(a), axis=1))))


def loudness(x, start=0.0, seconds=0.4):
    """The average of one stretch."""
    return float(10 * np.log10(np.mean(np.square(x[int(start * SR): int((start + seconds) * SR)])) + 1e-12))


def power(x, step):
    """Mean square of every `step` samples, both channels together."""
    m = len(x) // step
    e = np.empty(m, "f")
    for i in range(0, m, 4096):  # in pieces that stay in the cache
        q = x[i * step: min(m, i + 4096) * step].reshape(-1, step * 2)
        e[i: i + len(q)] = np.einsum("ij,ij->i", q, q) / (step * 2)
    return e


def spectrum(x, size=8192):
    """(Hz, power at each), the average over the whole sound, its channels together."""
    look, x = np.hanning(size + 1)[:-1].astype("f"), x.T if x.ndim > 1 else x[None]
    got, frames = np.zeros(size // 2 + 1), 1 + (x.shape[1] - size) // (size // 2)
    for i in range(0, frames, 32):
        part = sliding_window_view(x[:, i * size // 2: (min(frames, i + 32) + 1) * size // 2], size, 1)[:, ::size // 2]
        z = rfft((part - part.mean(-1, keepdims=True)) * look)
        got += (z.real ** 2 + z.imag ** 2).sum((0, 1), dtype="d")
    got[1:-1] *= 2
    return np.arange(size // 2 + 1) * SR / size, got / (frames * SR * (look ** 2).sum(dtype="d"))


def held(x, step=480, deep=26):
    """How loud a part is while it is actually playing: rests, more than `deep` dB under its loudest moment, do not count."""
    e = power(x, step)
    return -99. if not len(e) or e.max() < 1e-12 else 10 * np.log10(e[e > e.max() * 10 ** (-deep / 10)].mean() + 1e-14)


def level(x):
    """Loudness while it is playing, roughly in LUFS: quiet stretches are left out."""
    ear = pb.Pedalboard([pb.HighShelfFilter(cutoff_frequency_hz=1681, gain_db=4, q=0.707), pb.HighpassFilter(cutoff_frequency_hz=38)])  # roughly what an ear weighs
    y = ear(np.ascontiguousarray(x.T, dtype="f"), SR).T.copy()
    w = SR // 10
    p = np.mean(y[: len(y) // w * w].reshape(-1, 2 * w) ** 2, axis=1, dtype=np.float64) * 2
    m = np.convolve(p, np.ones(4) / 4, mode="valid")
    if m.max() < 1e-11:
        return -120
    active = m[m > 1.18e-7]
    if not len(active):
        return -100
    return 10 * np.log10(active[active > np.mean(active) / 10].mean()) - 0.691
