"""What music sounds like in a warm lake: the edges go, the low notes come up through your ribs, and the light is still on top. Nobody could play it."""
import numpy as np

from soundings import SR
from soundings.sound import band, bell, fx, room, shelf


def octave(y, grain=.16):
    """The same an octave up, in overlapping grains: light through water."""
    n = round(grain * SR) // 2 * 2
    w = np.hanning(n).astype("f")[:, None]
    out = np.zeros_like(y)
    pad = np.concatenate([y, np.zeros((3 * n, 2), "f")])
    for i in range(0, len(y) - n, n // 4):
        out[i: i + n] += pad[i: i + 2 * n: 2] * w * .5
    return out


def wobble(y, cents=4, seed=3):
    """The surface moves, so everything under it leans a little, each side in its own time."""
    rng, t, out = np.random.default_rng(seed), np.arange(len(y)) / SR, np.zeros_like(y)
    for c in (0, 1):
        d = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) / (2 * np.pi * f) for a, f in ((1, .23), (.7, .41), (.4, .87)))
        out[:, c] = np.interp(np.arange(len(y)) + d * (2 ** (cents / 1200) - 1) * SR - .004 * SR, np.arange(len(y)), y[:, c])
    return out


def under(y, light=.3, top=4500, long=4.5):
    """y as it is heard from under the surface."""
    y = wobble(y)
    soft = fx(band(y, 40, top), bell(140, 3, .7), bell(330, -3, .8), shelf(1100, 4))
    big = room(band(y, 180, 5200), long, 1.1, 4800)
    up = room(band(octave(octave(y) * .35 + y), 700, 6500), long * 1.15, 1.5, 6000)
    return soft + .75 * big + light * up


def bubbles(n, notes, at, count=30, long=2.4, seed=7):
    """Air going up past your face, and every bubble is a note of the chord: a small round tone that rises a little as it goes. Thick at first, then one at a time. notes: midi, low to high."""
    rng, out = np.random.default_rng(seed), np.zeros((n, 2), "f")
    for i in range(count):
        u = (i / count) ** 1.7
        t0 = at + .10 + u * long + rng.uniform(0, .03)
        m = notes[min(len(notes) - 1, int((u * .7 + rng.uniform(0, .45)) * len(notes)))]
        d = rng.uniform(.10, .26)
        t = np.arange(round(4 * d * SR)) / SR
        f = 440 * 2 ** ((m - 69) / 12) * 2 ** ((.35 * np.exp(-t / .03) * -1 + .15 * t / d) / 12)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / d) * np.minimum(1, t / .006) * (1 - u * .55) * rng.uniform(.4, 1)
        a, p = round(t0 * SR), rng.uniform(-.75, .75)
        y = (y[:, None] * np.sqrt([1 - p, 1 + p])).astype("f")
        out[a: a + len(y)] += y[: max(0, n - a)] * .16
    return out
