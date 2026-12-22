"""A recorded instrument that talks. The kit's singer (throat.py) is built from sine waves; here the sound is a real reed or a real bow, and only the
mouth is ours: the recording follows the sung pitch, its own colour is levelled, and the vowel is put in its place. What is left of the recording is
everything a synthetic voice lacks: the wobble, the scrape and the unevenness from one moment to the next."""
import numpy as np
from scipy.signal import istft, stft

from .. import SR
from ..players.sampler import longer
from ..sound import put, render_voice, trim
from .throat import RATE, blur, hill

WIN, HOP = 2048, 480


def source(b, takes, seed, octave=0):
    """One long recorded note bent along the whole line. Which recording: the one that has to be bent least."""
    rng, n = np.random.default_rng(seed), len(b.pitch)
    on = b.force > .05
    if not on.any():
        return np.zeros(n * SR // RATE, "f")
    want = b.pitch + 12 * octave
    q = min(takes, key=lambda k: abs(k.root - np.median(want[on])))
    ratio = 2 ** ((want - q.root) / 12)
    need = int(np.sum(ratio) * SR / RATE) + 8000
    x = longer(q.x, *q.hold, need, rng) if need > q.hold[1] else q.x
    x = x[q.hold[0]:] if len(x) - q.hold[0] > need else x
    return render_voice(x.mean(1).astype("f"), np.stack([np.r_[ratio, [ratio[-1]] * 3], np.ones(n + 3)], 1), SR // RATE, n * SR // RATE, 0.0)


def talk(b, takes, seed, *, octave=0, size=1.0, bright=1.0, open_=1.0, dark=0.0, grain=.12):
    """Same arguments as throat.sing. grain: seconds over which the recording's own colour is levelled; longer keeps more of its unevenness."""
    x = source(b, takes, seed, octave)
    f0 = 440 * 2 ** ((b.pitch + 12 * octave - 69) / 12)
    fr, tt, Z = stft(x, SR, nperseg=WIN, noverlap=WIN - HOP, boundary="zeros")
    at = np.clip((tt * RATE).astype(int), 0, len(f0) - 1)
    f, r, lips, force = f0[at], b.shape[at], b.lips[at], np.clip(blur(b.force, .06), 0, 1.1)[at]
    K = 40
    k = np.arange(1, K + 1)
    q = f[:, None] * k  # (time, partial)
    M = np.abs(Z).T
    bins = q / (SR / WIN)
    near = np.stack([np.take_along_axis(M, np.clip(np.round(bins + o * f[:, None] * WIN / SR).astype(int), 0, M.shape[1] - 1), 1) for o in (-.12, -.06, 0, .06, .12)]).max(0)
    w = max(3, int(grain * SR / HOP) | 1)
    win = np.hanning(w + 2)[1:-1]
    win /= win.sum()
    own = np.stack([np.convolve(np.pad(near[:, i], w // 2, "edge"), win, "valid") for i in range(K)], 1)
    a = (open_ * (1 - lips))[:, None]
    r1, r2, r3 = np.maximum(size * r[:, 0], f * 1.02)[:, None], size * r[:, 1:2], size * r[:, 2:3]
    tilt = (1.3 + dark - .3 * bright - .3 * force)[:, None]
    mouth = .05 + 1.5 * hill(q, r1, 105 + .08 * r1) + (.55 + .45 * bright) * hill(q, r2, 150 + .03 * r2) + (.3 + .5 * bright) * hill(q, r3, 260) + (.2 + .55 * bright) * hill(q, 3650 * size, 380)
    nose = .05 + 1.3 * hill(q, 260 * size, 120) + .2 * hill(q, 1050 * size, 160) + .1 * hill(q, 2400 * size, 300)
    g = (mouth * a + nose * .7 * (1 - a)) * k ** -tilt
    g[:, 0] += .16
    g *= np.clip((10400 - q) / 1600, 0, 1)
    g = g / (.1 + np.sqrt((g ** 2).sum(1, keepdims=True))) ** .8
    lift = g / (own + .02 * own.max(1, keepdims=True) + 1e-7)
    lift = np.clip(lift, 0, np.percentile(lift, 99.5))
    G = np.stack([np.interp(fr, np.r_[f[i] * .5, q[i], 11000], np.r_[lift[i, 0] * .2, lift[i], 0]) for i in range(len(f))], 1)
    y = istft(Z * G, SR, nperseg=WIN, noverlap=WIN - HOP)[1]
    n = len(x)
    y = np.pad(y, (0, max(0, n - len(y))))[:n]
    amp = np.interp(np.arange(n) * RATE / SR, np.arange(len(b.force)), b.force ** 1.15)
    return trim((y * amp).astype("f"), .008, .02)
