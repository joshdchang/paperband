"""How a line is said. The same breath curve for every line is what makes a voice sound like a keyboard, so each line is given a way in and a way out by hand,
and the breath between them is steam let out of a real engine, shaped by a mouth.

A way is "in out": in is clean, lean (up into the note), sigh (breath first, then the note) or push; out is cut, fade, fall (the note drops as it's let go),
swell (grows to the end) or lift (a small flick up as it's let go)."""
from dataclasses import replace
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

from .. import SR
from ..sound import passband
from ..instruments.tape import mono
from .throat import RATE, ramp


def mean(b, rows, begin, ways):
    """b: a Breath from performance(rows, begin, ..). Returns it with each line meant differently, and how much steam is in the breath, 0 to 1."""
    pitch, force, air = b.pitch.copy(), b.force.copy(), np.zeros(len(b.pitch))
    t = np.arange(len(pitch)) / RATE + begin
    until, rng = -9.0, np.random.default_rng(len(rows) * 100 + 7)
    for i, r in enumerate(rows):
        come, go = ways[i % len(ways)].split()
        a, z = r[0][0], r[-1][0] + r[-1][2]
        long = z - a
        on = (t > a - .12) & (t < z + .1)
        # a line leans toward one word: the longest stressed one. What comes before it climbs, what comes after lets go
        heavy = max(r, key=lambda n: n[2] * (1.6 if n[4] else 1))
        k = np.clip((t - a) / max(.2, heavy[0] - a), 0, 1) if heavy[0] > a + .1 else np.ones(len(t))
        after = np.clip((t - heavy[0] - heavy[2]) / max(.3, z - heavy[0] - heavy[2]), 0, 1)
        force[on] *= (.84 + .2 * k - .14 * after)[on]
        first = min(r[0][2], .45)
        if come == "lean":
            pitch[on] -= (1.1 * np.exp(-np.maximum(t - a + .02, 0) / (.05 + .12 * first)))[on]
        elif come == "sigh":
            force[on] *= (1 - .75 * (1 - ramp((t - a + .03) / (.09 + .25 * first))))[on]
            air += .55 * ramp((t - a + .09) / .06) * (1 - ramp((t - a - .05) / (.1 + .3 * first)))
        elif come == "push":
            force[on] *= (1 + .28 * np.exp(-np.maximum(t - a, 0) / .09))[on]
        last = r[-1]
        tail = min(last[2] * .55, .5)
        q = ramp((t - z + tail) / tail)
        if go == "fade":
            force[on] *= (1 - .55 * q)[on]
            air += .5 * q * (1 - ramp((t - z + .02) / .16))
        elif go == "fall":
            pitch[on] -= (2.6 * ramp((t - z + tail * .45) / (tail * .55)) ** 1.5)[on]
            force[on] *= (1 - .3 * q)[on]
        elif go == "swell":
            force[on] *= (.82 + .34 * ramp((t - last[0]) / max(.2, last[2] * .85)))[on]
        elif go == "lift":
            pitch[on] += (1.8 * ramp((t - z + .1) / .09))[on]
            force[on] *= (1 - .35 * q)[on]
        room = a - .07 - until  # she breathes in when there's time to, and a little less when there isn't
        if room > .11 and rng.random() < .7:  # and not every time
            d = min(rng.uniform(.16, .42), room * .85)
            air += rng.uniform(.25, .8) * ramp((t - a + .06 + d) / d) ** 1.5 * (1 - ramp((t - a + .06) / .1))  # it runs into the note
        until = z + (.05 if go == "cut" else .1)
    for r in rows:  # nobody holds a note evenly: it wavers, sags, and is pushed again
        for a, p, d, *_ in r:
            if d > .5:
                w = ramp((t - a - .12) / .2) * ramp((a + d - t) / .15)
                slow = gaussian_filter1d(rng.normal(size=len(t)), .11 * RATE)
                slow = slow / slow.std()
                force *= 1 + .085 * slow * w
                pitch += .055 * slow * w - .1 * w * np.exp(-((t - a - .3) / .12) ** 2)
    return replace(b, pitch=pitch, force=np.clip(force, 0, 1.25)), np.clip(air, 0, 1)


def quiet_mouth(b, how):
    """For quick words: the mouth hardly moves and the breath doesn't stop between them, so a fast line is a murmur and not a talking horn. how: 0 to 1."""
    if not how:
        return b
    top = gaussian_filter1d(maximum_filter1d(b.force, int(.15 * RATE)), .03 * RATE)
    slow = np.stack([gaussian_filter1d(b.shape[:, i], .3 * RATE) for i in range(3)], 1)
    live = b.force > .02
    return replace(b, force=np.where(live, b.force + .62 * how * (top - b.force), b.force), shape=b.shape + .75 * how * (slow - b.shape))


@lru_cache(None)
def steam():
    """A stretch of steam with no engine in it, the shape of an open mouth."""
    x = passband(mono("whistlesout")[int(8.9 * SR): int(13.0 * SR)], 700, 9000)
    e = np.sqrt(np.convolve(x * x, np.ones(1200) / 1200, "same")) + 1e-5
    x = x / e
    y = 1.0 * passband(x, 1150, 1900) + .8 * passband(x, 2300, 3300) + .35 * passband(x, 4200, 7000)
    return (y / y.std()).astype("f")


def breathed(air, total, seed=0):
    x = np.roll(steam(), seed * 7919 % len(steam()))
    x = np.tile(x, total // len(x) + 1)[:total]
    return x * np.interp(np.arange(total) * RATE / SR, np.arange(len(air)), air).astype("f") ** 1.4
