"""The hum he liked, with a mouth. Same throat, same buzz, same shadow underneath as in the first version; what is new is that it can open on a
word and shut again on an m or an n. shut=1 is the old hum."""
from dataclasses import replace

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

from .. import SR
from ..dsp import trim
from .throat import HZ, RATE, STEP, blur, hill


def sing(b, seed, *, octave=0, size=1.0, wide=1.0, shut=0.0, edge=.2, air=.0, clear=.5, grain=1.0):
    """wide: how far the mouth opens. clear: how much of the word is in it, 1.5 to 4 kHz. air: breath where notes start and stop. grain: see singer.sing."""
    rng = np.random.default_rng(seed)
    n = len(b.pitch)

    def drift(w):
        z = blur(rng.normal(size=n), w)
        return z / max(1e-8, z.std())
    out = lambda x: np.interp(np.arange(STEP * n) / STEP, np.arange(n), x).astype("f")
    pushed = np.clip(blur(b.force, .11), 0, 1.1)
    a = np.clip(wide * (1 - b.lips) * (1 - shut) * (.45 + .55 * pushed) + .02 * drift(.07), .04, 1)
    pitch = b.pitch + 12 * octave + .055 * drift(.084) + .022 * drift(.012)
    f = 440 * np.exp2((pitch - 69) / 12)
    r1 = np.maximum(size * ((1 - a) * 330 + a * b.shape[:, 0] + 30 * pushed + 9 * drift(.13)), f * 1.01)
    r2 = size * ((1 - a) * 1015 + a * b.shape[:, 1] + 26 * drift(.16))
    r3 = size * b.shape[:, 2]
    tilt = 1.86 - .42 * pushed - .36 * a + .05 * drift(.095) + .2 * (1 - size)
    gains = []
    for k in range(1, 50):
        q = k * f
        if q.min() > 8600:
            break
        mouth = .1 + 1.45 * hill(q, r1, 135) + (.6 + .3 * clear) * hill(q, r2, 200) + (.14 + .3 * pushed + .5 * clear * a) * hill(q, r3, 300) + (.12 + .3 * clear * a) * hill(q, 3350 * size, 400)
        nose = (.09 + 1.36 * hill(q, 252 * size, 127) + .23 * hill(q, 980 * size, 169) + .11 * hill(q, 2430 * size, 320)) * (1 - .6 * hill(q, 620 * size, 105))
        g = (mouth * (.25 + .75 * a) + nose * .82 * (1 - a)) * k ** -tilt
        g = g + .28 * (k == 1) + edge * k ** -1.27 * pushed ** 2 * hill(q, 2130, 1360)
        if k > 4:
            g = g * np.exp(grain * min(.18, .022 * k) * drift(.04))
        gains.append(g * np.clip((9000 - q) / 900, 0, 1))
    mag = blur(np.sqrt(np.sum(np.square(gains), axis=0)), .021)
    phase = 2 * np.pi / HZ * np.cumsum(out(f), dtype="d") + rng.uniform(0, np.pi)
    y = np.zeros(n * STEP, "f")
    for k, g in enumerate(gains, 1):
        angle = -np.arctan((f * k - r1) / 137) - np.arctan((f * k - r2) / 207)
        y += out(g / (.13 + mag) ** .84) * np.sin(k * phase + out(angle))
    y *= out((1 + grain * (.035 * drift(.019) + .014 * drift(.003))) * b.force ** 1.1)
    if air:
        z = sosfilt(butter(2, [900, 4600], fs=HZ, btype="bandpass", output="sos"), rng.normal(size=len(y))).astype("f")
        moving = np.clip(np.abs(np.gradient(blur(b.force, .02))) * RATE / 5, 0, 1)
        y += z / z.std() * out(.04 * air * blur(moving, .03) * np.clip(b.force * 3, 0, 1) * (1 - .5 * b.lips) * (.35 + .65 * b.airy)) * float(np.abs(y).max())
    return trim(resample_poly(y, SR // HZ, 1).astype("f"), .008, .02)


def close(b, seed=341, low=.15, **how):
    """One person near the microphone: the voice, a little of it an octave down, and a second pass of it, softer, off to one side."""
    y = sing(b, seed, size=.95, **how)
    chest = sing(replace(b, force=b.force ** .8), 147, octave=-1, size=.9, **{**how, "clear": .1, "air": 0})
    side = sing(replace(b, pitch=b.pitch + .03), 17, size=1.06, **{**how, "wide": .85 * how.get("wide", 1), "air": 0})
    out = np.stack([y, y], 1)
    for x, late, g, pan in ((chest, .016, low, .13), (side, .023, .42, .34)):
        i = round(late * SR)
        out[i:] += x[:len(x) - i, None] * g * np.sqrt([1 - pan, 1 + pan]).astype("f")
    return out
