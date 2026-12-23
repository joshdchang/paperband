"""The room. A wooden chair on the right at the start; the same chair at the end, with somebody sitting down on it. And one low note the building has had all along."""
import numpy as np
import soundfile as sf
import soxr

from soundings.sound import SR, band, bell, fx, put, room, shelf, silence, trim
from .score import FOUND, SCORE as s


def cut(name, a, z, lo=60, hi=12000):
    y, sr = sf.read(FOUND / f"{name}.wav", dtype="float32", always_2d=True, start=0)
    y = y[round(a * sr): round(z * sr)].mean(1)
    y = soxr.resample(y, sr, SR)
    return trim(band(np.repeat(y[:, None], 2, 1), lo, hi), .004, .03)


def chair():
    out = silence(s.N)
    scrape = cut("c188204", 9.35, 9.78, 90, 9000)  # the last of its slide across the boards
    put(out, scrape / np.abs(scrape).max() * .16, .02, 0, .55)
    for t, a, z, g in ((.40, .80, 1.02, .34), (.445, 2.25, 2.5, .2)):  # and its feet arriving, one after the other
        y = cut("c168258", *((.13, .42) if t < .43 else (2.22, 2.5)), 50, 6000)
        put(out, y / np.abs(y).max() * g, t, 0, .55)
    sit = s.at(s.S("gap"), 4.6)
    creak = cut("c159645", .72, 1.2, 120, 9000)
    put(out, creak / np.abs(creak).max() * .3, sit, 0, .55)
    y = cut("c168258", .13, .42, 50, 5000)
    put(out, y / np.abs(y).max() * .12, sit + .36, 0, .5)
    return out + .7 * room(out, .95, .62, 6200)[: s.N]


def breath():
    """The room breathes in before it sings, once at the top and once at the end."""
    out = silence(s.N)
    y = cut("c394732", .34, 1.05, 300, 7000)
    y = y / np.abs(y).max()
    rng = np.random.default_rng(4)
    for when, who, pan, g in ((s.at(s.S("open"), 7.0), 7, -.3, .05), (s.at(s.S("last"), -1.15), 6, .5, .06)):
        for i in range(who):
            r = rng.uniform(.86, 1.2)
            k = np.arange(0, len(y) - 1, r)
            z = np.interp(k, np.arange(len(y)), y[:, 0]).astype("f")
            z = trim(z * np.linspace(.2, 1, len(z), dtype="f") ** 1.3, .08, .05)
            put(out, z, when + rng.uniform(-.05, .06), 20 * np.log10(g * rng.uniform(.5, 1.1)), np.clip(pan + rng.uniform(-.4, .4), -.9, .9))
    return out + .5 * room(out, .95, .62, 6200)[: s.N]


def hum():
    """The note of the floor: far too quiet to notice, from the second chair leg to the word it belongs to."""
    t = np.arange(s.N) / SR
    z = s.at(s.S("c1", 3))
    g = np.interp(t, [0, .5, 3, s.at(s.S("v1")), z - .3, z], [0, 0, .3, .6, 1, 0])
    y = np.sin(2 * np.pi * 43.654 * t) + .3 * np.sin(2 * np.pi * 87.31 * t + 1) + .12 * np.sin(2 * np.pi * 130.96 * t)
    return np.repeat((y * g * .04).astype("f")[:, None], 2, 1)


PLAYERS = dict(chair=chair, breath=breath, hum=hum)
