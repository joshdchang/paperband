"""A steam whistle with a mouth.

The sound is one held note of an old boat whistle, A below middle C. Its overtones are evened out once, then the tape is sped up and slowed down to follow
the tune, and vowels are put on it the way a throat puts them on breath. The wobble inside held notes is the steam's own."""
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import istft, stft

from .. import SR
from ..instruments.tape import endless, mono
from .throat import RATE, blur, hill

SOURCES = dict(boat=("haunting", [(52.2, 55.2), (57.6, 60.0), (96.2, 99.6), (100.8, 104.0)], 56.86), english=("english", [(.5, 6.2), (12, 17)], 77.23))


@lru_cache(None)
def reed(source="boat", breath=.16, seconds=26, seed=0):
    """The tape: steady, with every overtone at the same strength. breath: how much of the steam between the overtones is left in."""
    name, spans, root = SOURCES[source]
    x = np.concatenate([(lambda y: y / y.std())(mono(name)[int(a * SR): int(z * SR)]) for a, z in spans[:1]])
    for a, z in spans[1:]:
        y = mono(name)[int(a * SR): int(z * SR)]
        y = y / y.std()
        j = 2400
        w = np.linspace(0, 1, j, dtype="f")
        x = np.concatenate([x[:-j], x[-j:] * np.sqrt(1 - w) + y[:j] * np.sqrt(w), y[j:]])
    x = endless(x, seconds, seed, grain=1.6, join=.2)
    f0 = 440 * 2 ** ((root - 69) / 12)
    N = 8192
    f, _, Z = stft(x, SR, nperseg=N, noverlap=N * 3 // 4)
    M = np.sqrt((np.abs(Z) ** 2).mean(1))
    mask = np.zeros(len(f))
    for k in range(1, int(11000 / f0)):
        c = f0 * k
        near = (f > c * .985) & (f < c * 1.015)
        w = max(c * .012, 5.0)
        mask += np.exp(-.5 * ((f - c) / w) ** 2) / (M[near].max() + 1e-6)
    top = min(45, int(21000 / f0))
    smooth = np.exp(np.interp(f, f0 * np.arange(1, top + 1), [np.log(1 / (M[(f > f0 * k * .985) & (f < f0 * k * 1.015)].max() + 1e-6)) for k in range(1, top + 1)]))
    mask = np.maximum(mask, breath * smooth) * (f > 60)
    _, y = istft(Z * mask[:, None], SR, nperseg=N, noverlap=N * 3 // 4)
    return (y / y.std()).astype("f"), root


def sing(b, seed, *, source="boat", breath=.16, octave=0, size=1.0, bright=1.0, open_=1.0, dark=0.0, hum=0.0, level_=1.0):
    """b: a Breath from throat.performance. Returns one channel."""
    rng = np.random.default_rng(seed)
    x, root = reed(source, breath)
    n = len(b.pitch)
    drift = lambda w: (lambda z: z / max(1e-8, z.std()))(blur(rng.normal(size=n), w))
    pitch = b.pitch + 12 * octave + .03 * drift(.09)
    total = n * SR // RATE
    t = np.arange(total) * RATE / SR
    speed = 2 ** ((np.interp(t, np.arange(n), pitch) - root) / 12)
    pos = np.cumsum(speed)
    pos = pos + rng.uniform(0, max(1, len(x) - pos[-1] - 10)) if pos[-1] < len(x) - 10 else pos % (len(x) - 10)
    i = pos.astype(int)
    f = (pos - i).astype("f")
    i = np.clip(i, 1, len(x) - 3)
    p, q, r, s = x[i - 1], x[i], x[i + 1], x[i + 2]
    y = q + .5 * f * (r - p + f * (2 * p - 5 * q + 4 * r - s + f * (3 * (q - r) + s - p)))
    # the mouth
    N, H = 1024, 256
    F, T, Z = stft(y, SR, nperseg=N, noverlap=N - H)
    at = np.clip(T * RATE, 0, n - 1)
    get = lambda c: np.interp(at, np.arange(n), c)[None]
    f0 = 440 * 2 ** ((get(pitch) - 69) / 12)
    push = np.clip(blur(b.force, .06), 0, 1.1)
    a = get(open_ * (1 - b.lips))
    r1 = np.maximum(size * get(b.shape[:, 0] * (1 + .012 * drift(.13))), f0 * 1.02)
    r2, r3 = size * get(b.shape[:, 1]), size * get(b.shape[:, 2])
    G = F[:, None]
    mouth = .05 + 1.5 * hill(G, r1, 105 + .08 * r1) + (.55 + .45 * bright) * hill(G, r2, 150 + .03 * r2) + (.3 + .5 * bright) * hill(G, r3, 260) + (.2 + .55 * bright) * hill(G, 3650 * size, 380)
    nose = .05 + 1.3 * hill(G, 260 * size, 120) + .2 * hill(G, 1050 * size, 160) + .1 * hill(G, 2400 * size, 300)
    tilt = 1.3 + dark - .3 * bright - .3 * get(push) - np.clip(.03 * (get(b.pitch) - 62), -.12, .3)  # reaching for a high note takes effort, and you hear it
    k = np.maximum(G / f0, 1)
    g = (mouth * a + .7 * nose * (1 - a)) * k ** -tilt + .16 * np.exp(-.5 * ((G / f0 - 1) / .3) ** 2)
    if hum:  # the mouth half shut: rounder, more chest, most of it in the first two overtones (the shape of the hum he rated five)
        p = get(push)
        o = np.clip(a * (.45 + .55 * p), .04, 1)
        q1, q2 = np.maximum((1 - o) * 330 + o * r1 + 30 * p, f0 * 1.01), (1 - o) * 1015 + o * r2
        m = .1 + 1.45 * hill(G, q1, 135) + .8 * hill(G, q2, 200) + (.3 + .3 * p) * hill(G, r3, 300) + .2 * hill(G, 3350, 400)
        w = (.09 + 1.36 * hill(G, 252, 127) + .23 * hill(G, 980, 169) + .11 * hill(G, 2430, 320)) * (1 - .6 * hill(G, 620, 105))
        h = (m * (.25 + .75 * o) + .82 * w * (1 - o)) * k ** -(1.86 - .42 * p - .36 * o) + .28 * np.exp(-.5 * ((G / f0 - 1) / .3) ** 2)
        g = g * (1 - hum) + h * hum
    g *= np.clip((10400 - G) / 1600, 0, 1) * np.clip((G - .55 * f0) / (.25 * f0), 0, 1)
    mag = gaussian_filter1d(np.sqrt(((g * (np.abs(G / f0 - np.round(G / f0)) < .2)) ** 2).sum(0)), 4)
    _, y = istft(Z * g / (.1 * np.median(mag) + mag) ** .8, SR, nperseg=N, noverlap=N - H)
    y = np.pad(y, (0, max(0, total - len(y))))[:total]
    y = y * np.interp(t, np.arange(n), b.force ** 1.15)
    return y.astype("f") * level_
