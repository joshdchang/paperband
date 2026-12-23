"""The room. A wooden chair on the right at the start; the same chair at the end, taking a weight. And one low note the building has had all along."""
import numpy as np
import soundfile as sf
import soxr

from soundings import SR
from soundings.sound import band, put, room, silence, trim
from .score import FOUND, ONE, SCORE as s, SHEET as page


def cut(name, a, z, lo=60, hi=12000):
    y, sr = sf.read(next(FOUND.glob(f"{name}.*")), dtype="float32", always_2d=True, start=0)
    y = y[round(a * sr): round(z * sr)].mean(1)
    y = soxr.resample(y, sr, SR)
    return trim(band(np.repeat(y[:, None], 2, 1), lo, hi), .004, .03)


def chair():
    out = silence(s.N)
    y = cut("c188204", 24.97, 25.95, 70, 10000)  # dragged into its place and put down, one recording, nothing cut inside it
    put(out, y / np.abs(y).max() * .42, .0, 0, .55)
    sit = s.at(s.S("gap"), .9)
    y = cut("c188204", 25.12, 25.95, 60, 5000)  # at the end the same chair again, softly, as it moves under somebody
    y = soxr.resample(y, SR, SR * 1.2).astype("f")
    put(out, y / np.abs(y).max() * .13, sit, 0, .5)
    return out + .7 * room(out, .95, .62, 6200)[: s.N]


def breath():
    """The room breathes in before it sings, once at the top and once at the end."""
    out = silence(s.N)
    y = cut("c394732", .34, 1.05, 300, 7000)
    y = y / np.abs(y).max()
    rng = np.random.default_rng(4)
    for when, who, pan, g in ((s.at(s.S("open"), 7.0), 7, -.3, .05), (s.at(s.S("last"), -1.3), 9, .45, .04)):
        for i in range(who):
            r = rng.uniform(.86, 1.2)
            k = np.arange(0, len(y) - 1, r)
            z = np.interp(k, np.arange(len(y)), y[:, 0]).astype("f")
            z = trim(z * np.linspace(.2, 1, len(z), dtype="f") ** 1.3, .08, .05)
            put(out, z, when + rng.uniform(-.05, .06), 20 * np.log10(g * rng.uniform(.5, 1.1)), np.clip(pan + rng.uniform(-.4, .4), -.9, .9))
    z = np.interp(np.arange(0, len(y) - 1, .62), np.arange(len(y)), y[:, 0]).astype("f")  # one man fills his chest on the empty side after "nobody in it", and thinks better of it
    z = trim(z * np.linspace(.12, 1, len(z), dtype="f") ** 1.5, .06, .02)
    put(out, z, s.at(s.S("v1", 3), 3.6), 20 * np.log10(.06), .6)
    for name, pan in (("dead", .4),):  # and only the empty side, before it comes in: everybody else has feet
        last = -9
        for row in page.sings(name, ONE):
            t = row[0][0]
            if t - last > .9:
                for i in range(3):
                    r = rng.uniform(.8, 1.3) * (.82 if name == "dead" else 1)
                    k = np.arange(0, len(y) - 1, r * 1.5)
                    z = np.interp(k, np.arange(len(y)), y[:, 0]).astype("f")
                    z = trim(z * np.linspace(.15, 1, len(z), dtype="f") ** 1.4, .05, .04)
                    put(out, z, t - len(z) / SR - rng.uniform(.02, .12), 20 * np.log10((.075 if i == 0 else .03) * rng.uniform(.7, 1.2)), np.clip(pan + rng.uniform(-.3, .3), -.9, .9))
            last = row[-1][0] + row[-1][2]
    return out + .5 * room(out, .95, .62, 6200)[: s.N]


def hum():
    """The note of the floor: far too quiet to notice, from the second chair leg to the word it belongs to."""
    t = np.arange(s.N) / SR
    z = s.at(s.S("c1", 3))
    a = s.at(s.S("last"))
    g = np.interp(t, [0, .5, 3, s.at(s.S("v1")), z - .3, z, a, a + 2, a + 4.4, a + 6], [0, 0, .3, .6, 1, 0, 0, 1.4, 1.8, 0])
    y = np.sin(2 * np.pi * 43.654 * t) + .3 * np.sin(2 * np.pi * 87.31 * t + 1) + .12 * np.sin(2 * np.pi * 130.96 * t)
    return np.repeat((y * g * .04).astype("f")[:, None], 2, 1)


PLAYERS = dict(chair=chair, breath=breath, hum=hum)
