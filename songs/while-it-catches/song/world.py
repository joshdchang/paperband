"""The orchard in the dark. A match, close; then the fires down the row, each one taking on a note.

A flame in a pipe sings: people have built organs of them. So a fire here is the soft whump of a real one catching (FSD50K 186374, CC0) and, out of it, the note it makes: breath of the same fire held in a narrow
throat, flickering as a flame does. They have the figure before the guitar does. Later in the song every new row that is lit is one of these."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import lfilter

from soundings import SR
from soundings.sound import band, bell, fx, put, room, shelf, silence, trim
from soundings.world.foley import cut, mono
from .score import SCORE as s, SHEET as page


def throat(x, f, ring):
    """x through one narrow resonance."""
    r = np.exp(-np.pi / (ring * SR) * 2.2)
    return lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r], x)


def flame(midi, long, far, seed, hard=.6):
    """One fire. far: 0 is at your feet, 1 the end of the row."""
    rng, n = np.random.default_rng(seed), round((long + 1.6) * SR)
    t, f = np.arange(n) / SR, 440 * 2 ** ((midi - 69) / 12)
    flicker = gaussian_filter1d(rng.normal(size=n // 480 + 2), 2.2)
    flicker = np.interp(t * 100, np.arange(len(flicker)), flicker / flicker.std())
    env = np.clip(t / .07, 0, 1) ** 1.5 * np.exp(-np.maximum(0, t - .07) / (.35 + .4 * long)) * np.clip((long + 1.5 - t) / .5, 0, 1)
    air = rng.normal(size=n)
    y = np.zeros(n)
    for k, (h, g) in enumerate(((1, 1), (2, .5), (3, .26), (4, .12), (6, .05))):
        breath = throat(air, f * h, .5)
        pure = np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6))
        y += g * (.75 * pure + .5 * breath / (breath.std() + 1e-9) * .7) * env ** (1 + .35 * k)
    y *= 1 + .13 * flicker
    catch = np.zeros(n)
    w = cut("186374", 1.27, 1.95, rng.uniform(-1, 4), (.03, .3))
    w = band(w[:, None], 90, 1500)[:, 0]
    m = min(n, len(w))
    catch[:m] = w[:m]
    y = (y * .5 + catch / (np.abs(catch).max() + 1e-9) * .5 * (1 - .5 * far)) * (.45 + .9 * hard) * (1 - .55 * far)
    return fx(y.astype("f")[:, None], shelf(1400, -9 * far))[:, 0]


def match():
    """Struck and cupped. The flare lands on the first beat."""
    out = silence(s.N)
    x = cut("423810", .08, 1.5, -1.5, (.02, .5))
    x = fx(band(x[:, None].repeat(2, 1), 160, 9000), bell(2600, -3, .7), shelf(4200, -8))
    peak = int(np.argmax(np.convolve(np.abs(x[:, 0]), np.ones(960), "same"))) / SR
    put(out, x * .5, max(0, s.at(0) - peak), 0, .06)
    return out


def fires():
    out = silence(s.N)
    first = s.S("v1")
    rows = page.events("fires")
    for j, e in enumerate(rows):
        far = min(1, .12 * j) if e.bar < first else (.35, .6, .15, .5)[j % 4]
        pan = (-.55, .35, -.2, .6, -.7, .15, .45, -.4)[j % 8] * (.5 + .5 * far)
        midi = page.pitch(e, 64)
        put(out, flame(midi, e.beats * s.U, far, 40 + j, e.hard or .6), s.at(e.bar, e.beat) - .035, -9, pan)
    put(out, flame(52, 5.5, 0, 7, .9) + .5 * flame(59, 5.5, 0, 8, .9), s.at(0) - .02, -8, 0)  # the one in your hand
    far = room(band(out, 220, 6000), 2.2, 1.2, 4500)
    return out + .55 * far


def bird():
    """The first one, a long way up the hill, when it gets light."""
    out = silence(s.N)
    for j, e in enumerate(page.events("bird")):
        a, z = ((.03, .98), (1.05, 2.0), (.03, .55))[j % 3]
        x = band(cut("189540", a, z, -3, (.03, .2))[:, None].repeat(2, 1), 900, 7000)
        put(out, x * .25, s.at(e.bar, e.beat), 0, .5)
    return .4 * out + 1.0 * room(out, 2.6, 1.4, 5000)


PLAYERS = dict(match=match, fires=fires, bird=bird)
