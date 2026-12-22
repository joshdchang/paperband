"""The whole song, going past somebody who is standing still.

A train coming towards you is sharp and fast; as it goes by it falls; leaving, it is flat and slow. Real speeds give about a semitone either way.
Here the fall is written in semitones so that the song lands in a key."""
import numpy as np
from scipy.signal import butter, sosfilt

from .. import SR


def curve(times, semis, total, soft=.22):
    """Semitones over the seconds of the result, held and then sliding: times and semis are breakpoints; soft rounds the corners."""
    t = np.arange(0, total, .002)
    s = np.interp(t, times, semis)
    k = np.hanning(max(3, int(soft / .002)))
    s = np.convolve(np.pad(s, len(k), mode="edge"), k / k.sum(), "same")[len(k): -len(k)]
    return t, s


def ride(x, start, times, semis, total, soft=.22):
    """Read x (samples, 2) from `start` seconds at a speed that follows the curve. Returns `total` seconds and where on x each moment came from."""
    t, s = curve(times, semis, total, soft)
    speed = 2 ** (s / 12)
    where = start + np.concatenate([[0], np.cumsum(speed[:-1] * .002)])
    n = int(total * SR)
    pos = np.interp(np.arange(n) / SR, t, where) * SR
    i = np.floor(pos).astype(int)
    f = (pos - i).astype("f")[:, None]
    y = np.pad(x, ((2, 4), (0, 0)))
    i = np.clip(i + 2, 1, len(y) - 3)
    a, b, c, d = y[i - 1], y[i], y[i + 1], y[i + 2]  # four points around each moment
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))), where


def far(x, metres, near=6.0, power=.8, side=0.0, air=9000, block=1024):
    """metres and side are curves (one value per sample, or one number). Further away is quieter, duller, narrower, and more of it has bounced off something."""
    n = len(x)
    metres = np.broadcast_to(np.asarray(metres, "f"), n)
    side = np.broadcast_to(np.asarray(side, "f"), n)
    mid = x.mean(1)
    top = 19000 / (1 + (metres / air * 1000) ** 1.1 / 9)
    dull = np.zeros(n, "f")
    z = np.zeros((2, 2))
    for i in range(0, n, block):  # one filter, slowly closing
        hi = float(np.clip(top[min(n - 1, i + block // 2)], 500, 19000))
        sos = butter(4, hi, fs=SR, output="sos")
        dull[i: i + block], z = sosfilt(sos, mid[i: i + block], zi=z)
    wide = np.clip(1.4 * near / metres, 0, 1)
    gain = (near / np.maximum(metres, near)) ** power
    out = np.stack([np.sqrt(np.clip((1 - side) / 2, 0, 1)), np.sqrt(np.clip((1 + side) / 2, 0, 1))], 1) * dull[:, None] * 1.414
    return ((out * (1 - wide)[:, None] + x * wide[:, None]) * gain[:, None]).astype("f")
