"""A hall with people sitting in it. Everybody has a chair, in metres, and what you hear of them is worked out from where it is: how loud, how much the air has taken off the top, how late, the first echoes off
six walls, and one long tail they all share. It is why an orchestra is not a row of equally close microphones: the plucked strings are three metres away and the horns are fourteen.

    Stage(dict(grand=(-1, 3), violins=(-4, 5), horns=(3, 14))).hear(sounds)

x is left and right of the middle, y is how far back. The listener stands at (0, 0), in a hall 24 m wide and 38 m long, 9 m from the wall behind."""
from functools import lru_cache

import numpy as np
from scipy import signal

from .. import SR
from ..sound import band, highpass, pairs

WIDE, LONG, HIGH, BACK, EARS, SOUND = 24., 38., 13., 9., .32, 343.
RINGS = ((60, 1.9), (125, 2.3), (250, 2.35), (500, 2.2), (1000, 2.05), (2000, 1.75), (4000, 1.25), (8000, .8), (15000, .45))  # seconds to die by 60 dB, by pitch


@lru_cache(None)
def tail(seconds=3.6, longer=1.0, seed=11):
    """What the hall says back once nobody can tell where it came from, (samples, 2). It gathers for a twelfth of a second before it is at its fullest."""
    rng, n = np.random.default_rng(seed), int(seconds * SR)
    t, out = np.arange(n) / SR, np.zeros((n, 2))
    edges = [30] + [np.sqrt(a[0] * b[0]) for a, b in zip(RINGS, RINGS[1:])] + [19000]
    for (hz, rt), lo, hi in zip(RINGS, edges, edges[1:]):
        noise = signal.sosfiltfilt(signal.butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.standard_normal((n, 2)), axis=0)
        if hz < 200:  # low down, both ears hear the same
            noise = .75 * noise.mean(1, keepdims=True) + .4 * noise
        out += noise * (10 ** (-3 * t / (rt * longer)))[:, None]
    out *= (np.clip(t / .085, 0, 1) ** 1.3)[:, None]
    out[: int(.018 * SR)] = 0
    return (out / np.sqrt((out ** 2).sum() / 2)).astype("f")


@lru_cache(None)
def walls(x, y, high=1.2, reach=.11):
    """The first echoes of a chair at (x, y), (samples, 2), without the sound that comes straight."""
    n = int(reach * SR) + 64
    out = np.zeros((n, 2))
    straight = np.hypot(x, y)
    kinds = {}
    for i in range(-2, 3):
        for j in range(-2, 3):
            for k in range(-1, 2):
                hits = abs(i) + abs(j) + abs(k)
                if not hits or hits > 3:
                    continue
                px = i * WIDE + (x if i % 2 == 0 else -x)
                py = j * LONG + (y if j % 2 == 0 else LONG - 2 * BACK - y)
                pz = k * HIGH + (high if k % 2 == 0 else HIGH - high) - 1.6 * (k % 2 == 0)
                for ear, side in enumerate((-1, 1)):
                    d = np.sqrt((px - side * EARS / 2) ** 2 + py ** 2 + pz ** 2)
                    at = (d - straight) / SOUND * SR
                    if 0 < at < n - 2:
                        away = side * px / (d + 1e-9)  # an ear hears its own side better
                        g = .8 ** hits * max(straight, 2.) / d * (.72 + .28 * away)
                        a = int(at)
                        kinds.setdefault(hits, np.zeros((n, 2)))[a: a + 2, ear] += g * np.array([1 - (at - a), at - a])
    for hits, z in kinds.items():  # each wall takes a little more of the top
        out += signal.sosfilt(signal.butter(1, 9000 / 1.7 ** hits, fs=SR, output="sos"), z, axis=0)
    fade = np.ones(n)
    fade[-1200:] = np.linspace(1, 0, 1200)
    return (out * fade[:, None]).astype("f")


class Stage:
    def __init__(self, chairs, wet=.5, early=.7, near=3.0, longer=1.0, low=110):
        """chairs: {name: (x, y)}. wet: how loud the tail is against somebody sitting `near` metres away. early: how much of the first echoes. longer: 1.3 is a bigger hall. low: Hz under which the hall says little."""
        self.chairs, self.wet, self.early, self.near, self.longer, self.low = chairs, wet, early, near, longer, low

    def straight(self, name):
        """(how loud each ear hears it, samples late, the Hz the air begins to take)."""
        x, y = self.chairs[name]
        d = max(1.2, np.hypot(x, y))
        pan = np.clip(1.15 * x / d, -.8, .8)
        return np.sqrt([1 - pan, 1 + pan]).astype("f") * np.float32((self.near / d) ** .75), int((d - 1.2) / SOUND * SR * .5), 21000 / (1 + (d / 16) ** 1.5)

    def hear(self, name, y):
        """(what comes straight and off the walls, what goes into the tail)."""
        y = pairs(y)
        gain, late, top = self.straight(name)
        n = len(y)
        dry = signal.sosfilt(signal.butter(1, min(top, 20000), fs=SR, output="sos"), y, axis=0).astype("f")
        dry = (.55 * dry + .45 * dry.mean(1, keepdims=True)) * gain
        echo = signal.oaconvolve(highpass(y, 90).mean(1)[:, None], walls(*self.chairs[name]) * np.float32(self.early), axes=0)[:n].astype("f") * np.float32((self.near / max(1.2, np.hypot(*self.chairs[name]))) ** .75)
        out = dry + echo
        if late:
            out = np.concatenate([np.zeros((late, 2), "f"), out[:-late]])
        # the tail is as loud from the back of the hall as from the front: that, against the straight sound, is what far away means
        return out, .5 * y + .5 * y.mean(1, keepdims=True)

    def ring(self, fed):
        """The shared tail of everything that went into it."""
        answer = tail(longer=self.longer) * np.float32(self.wet)
        return signal.oaconvolve(highpass(band(fed, 60, 12000), self.low, 1), answer, axes=0)[: len(fed)].astype("f")
