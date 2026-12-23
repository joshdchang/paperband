"""A whisper: breath through a mouth that is saying something. No voice in it at all, so there is nothing in it to be false. Real words, because a whisper is only noise in a shape.

    whisper.say("n ah k . t w ai s", [0, .38], ...)     see say()

Written for A Town Knocks Back, an inch from somebody's ear: the lips click as they open, s and t are nearly as loud as the vowels, and there is a little chest under it."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import istft, stft

from .. import SR
from ..sound import band, bell, comp, fx, put, trim
from .mouth import VOWEL

HOP, WIN = 96, 480
F = np.fft.rfftfreq(WIN, 1 / SR)
# where a consonant's noise is: [(Hz, width Hz, how loud)], seconds long, how loud, and whether it is a burst after a silence
MADE = dict(
    s=([(6800, 1900, 1), (9800, 2500, .6)], .13, .62, 0), z=([(6300, 1800, 1), (9200, 2500, .5)], .09, .4, 0), sh=([(3100, 900, 1), (5200, 1500, .7)], .13, .7, 0), f=([(4500, 5000, .5), (1400, 900, .3)], .1, .3, 0),
    th=([(5500, 4500, .5), (1500, 900, .4)], .08, .25, 0), h=([(1100, 900, .6), (2500, 900, .4)], .07, .4, 0), n=([(320, 200, .8), (1500, 500, .35), (2600, 500, .25)], .08, .3, 0), m=([(260, 170, .9), (1100, 400, .25)], .08, .28, 0),
    w=([(380, 160, 1), (760, 220, .7), (2300, 500, .08)], .085, .55, 0), y=([(300, 160, .7), (2350, 350, 1), (3100, 400, .8)], .07, .5, 0), l=([(400, 200, .8), (1150, 300, .7), (2700, 500, .3)], .07, .5, 0), r=([(400, 200, .8), (1150, 250, .9), (1650, 250, .8)], .07, .5, 0),
    k=([(1900, 700, 1), (3600, 1500, .5)], .05, .95, .055), t=([(4600, 1900, 1), (7500, 2500, .7)], .045, .9, .05), p=([(900, 700, .9), (2200, 1500, .4)], .035, .8, .06), d=([(3800, 1800, .8), (1800, 700, .5)], .03, .6, .035))
SMOOTH = "w y l r n m"


def shape(rows):
    return sum(g * np.exp(-.5 * ((F - c) / w) ** 2) + .12 * g / (1 + ((F - c) / (2.2 * w)) ** 2) for c, w, g in rows)


def mouth(v, u):
    """The mouth saying a vowel, u of the way through it. A whisper's first resonance sits higher than a voice's."""
    a = VOWEL[v]
    f = np.array(a[0], "d") if len(a) == 1 else np.array(a[0]) + (np.array(a[1]) - np.array(a[0])) * np.clip((u - .35) / .5, 0, 1)
    f = f * np.array([1.18, 1.03, 1.02])
    return shape([(f[0], 95, .62), (f[1], 120, 1), (f[2], 190, .62), (3650, 330, .38), (5200, 900, .13)])


def say(syllables, seed=1, near=1.0):
    """syllables: [(second, seconds it may last, "n ah k", how hard 0-1)]; the second is where the vowel starts. Returns (sound, seconds before 0), (samples, 2)."""
    before = .4
    n = round((before + max(t + d for t, d, *_ in syllables) + .5) * SR)
    m = n // HOP + 1
    env, clicks = np.zeros((len(F), m)), []

    def paint(a, z, make, up=.012, down=.02):
        i, j = max(0, int((a + before) * SR / HOP)), min(m, int((z + before) * SR / HOP) + 1)
        for q in range(i, j):
            t = q * HOP / SR - before
            g = np.clip((t - a) / up, 0, 1) * np.clip((z - t) / down, 0, 1)
            env[:, q] = np.maximum(env[:, q], g ** 1.5 * make((t - a) / max(z - a, 1e-3)))
    for t, d, text, hard in syllables:
        q = text.split()
        v = next(i for i, p in enumerate(q) if p in VOWEL)
        at = t
        for p in reversed(q[:v]):
            rows, long, loud, shut = MADE[p]
            s = shape(rows) * loud * hard
            paint(at - long, at + (.03 if p in SMOOTH else .012), lambda u, s=s: s, .004 if shut else .03)
            at -= long + shut * .6
        tails = sum(MADE[p][1] + MADE[p][3] for p in q[v + 1:])
        z = t + max(.1, min(d - tails, .34))
        paint(t - .015, z, lambda u: mouth(q[v], u) * hard * (1 - .55 * u) * (.95 + .1 * np.sin(9 * u)), .03, .06)
        at = z - .015
        for p in q[v + 1:]:
            rows, long, loud, shut = MADE[p]
            at += shut
            s = shape(rows) * loud * hard * .8
            paint(at, at + long * 1.25, lambda u, s=s: s, .004 if shut else .025, .03)
            at += long
            clicks += [at - long] if shut else []
    env = gaussian_filter1d(gaussian_filter1d(env, .9, axis=1), .7, axis=0)
    rng = np.random.default_rng(seed)
    out = []
    one = rng.standard_normal(n)
    for side in range(2):  # an inch away the two ears hear almost the same breath
        x = one + .35 * rng.standard_normal(n)
        _, _, Z = stft(x, SR, nperseg=WIN, noverlap=WIN - HOP)
        k = min(Z.shape[1], m)
        out.append(istft(Z[:, :k] * env[:, :k], SR, nperseg=WIN, noverlap=WIN - HOP)[1][:n])
    k = min(map(len, out))
    y = np.stack([c[:k] for c in out], 1).astype("f")
    y /= np.sqrt((y ** 2).mean()) * 8
    low = band(y, 90, 260) * 2.2 * near  # close to the ear there is always more bottom
    return trim(fx(band(y + low, 80, 15000), bell(2700, 2, .8), comp(-24, 2, 3, 70)), .01, .1), before


def onto(out, t, rows, gain=0, pan=0, seed=1):
    y, before = say(rows, seed)
    put(out, y, t - before, gain, pan)
