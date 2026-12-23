"""The breath in a voice, made from the voice itself: noise that has the same vowel at the same moment, over the consonants and the held notes alike.

    y = y + airy.breath(y, seed) * .3

A hum on its own is a smooth thing, and people who listened called it a reed or a horn. Close to a microphone half of what you hear over 3 kHz is air. This is not the noise at the start of a note but a steady share of
air inside it, more of it when the singer is quiet."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import istft, stft

from .. import SR
from ..sound import band


def breath(y, seed=0, lift=9.0, soft=.35, low=700):
    """(samples, 2) of air as loud as y. lift: dB the top is raised over what the voice has there, because air has more of it. soft: how much a quiet moment gives over a loud one."""
    x = y.mean(1) if y.ndim > 1 else y
    size = 1024
    f, _, X = stft(x, SR, nperseg=size, noverlap=size * 3 // 4)
    shape = gaussian_filter1d(np.abs(X), 260 / (SR / size), axis=0)  # the vowel, without its harmonics
    shape = gaussian_filter1d(shape, 1.0, axis=1)
    shape *= (10 ** (np.interp(f, [0, 800, 2500, 6000, 12000], [-8, 0, lift * .5, lift, lift]) / 20))[:, None]
    e = np.sqrt((shape ** 2).mean(0, keepdims=True)) + 1e-9
    shape *= (e / np.percentile(e, 95)) ** -soft
    rng, out = np.random.default_rng(seed), []
    for _ in range(2):
        N = stft(rng.standard_normal(len(x)).astype("f"), SR, nperseg=size, noverlap=size * 3 // 4)[2]
        z = istft(N * shape, SR, nperseg=size, noverlap=size * 3 // 4)[1][: len(x)]
        out.append(np.pad(z, (0, len(x) - len(z))))
    z = np.stack(out, 1)
    z = .75 * z.mean(1, keepdims=True) + .4 * z
    z = band(z.astype("f"), low, 13000)
    return z * (x.std() / (z.std() + 1e-9))
