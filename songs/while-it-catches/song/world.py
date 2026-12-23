"""The orchard in the dark. A match, close; then the fires down the row, each one taking on a note.

A flame in a pipe sings: people have built organs of them. So a fire here is the soft whump of a real one catching (FSD50K 186374, CC0) and, out of it, the note it makes: breath of the same fire held in a narrow
throat, flickering as a flame does. They have the figure before the guitar does. Later in the song every new row that is lit is one of these."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import lfilter

from soundings import SR
from soundings.sound import band, bell, comp, fx, put, room, shelf, silence, trim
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
    env = np.clip(t / .16, 0, 1) ** 1.5 * np.exp(-np.maximum(0, t - .16) / (.4 + .5 * long)) * np.clip((long + 1.5 - t) / .5, 0, 1)
    air = rng.normal(size=n)
    y = np.zeros(n)
    for k, (h, g) in enumerate(((1, 1), (2, .6), (3, .4), (4, .2), (6, .08))):
        breath = throat(air, f * h, .5)
        pure = np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6))
        y += g * (.3 * pure + .8 * breath / (breath.std() + 1e-9) * .7) * env ** (1 + .35 * k)
    y *= np.clip(1 + .22 * flicker, .3, 2)
    catch = np.zeros(n)
    w = cut("186374", 1.27, 2.3, rng.uniform(-1, 4), (.02, .5))
    w = fx(band(w[:, None], 200, 3500), shelf(500, 5))[:, 0]
    m = min(n, len(w))
    catch[:m] = w[:m]
    y = (y * .2 + catch / (np.abs(catch).max() + 1e-9) * .75 * (1 - .3 * far)) * (.45 + .9 * hard) * (1 - .55 * far)
    return fx(y.astype("f")[:, None], shelf(1400, -9 * far))[:, 0]


def match():
    """One small strike in the dark by itself, a good second before anybody plays, and the crackle of it taking. Left as it was recorded: levelled or thickened it turned into a latch or a zip fastener. Of six
    ways to begin, heard blind with no hint, this was the one called a match, and the one that made the listener lean in."""
    out = silence(s.N)
    x = cut("415155", .6, 3.1, 0, (.01, 1.2))
    x = (x * 10 ** (np.interp(np.arange(len(x)) / SR, (.8, 1.6), (0, 3)) / 20))[:, None].repeat(2, 1).astype("f")  # and it goes on burning under the first notes
    x = fx(band(x, 120, 9000), shelf(3000, -4))
    x = x + .12 * room(x, .5, 1., 5000)[:len(x)]
    put(out, x / np.abs(x).max() * .5, s.at(0) - 1.24, -3.5, .06)
    return out


def fires():
    out = silence(s.N)
    first = s.S("v1")
    rows = page.events("fires")
    for j, e in enumerate(rows):
        far = min(1, .12 * j) if e.bar < first else (.35, .6, .15, .5)[j % 4]
        pan = (-.35, .4, -.6, .65, -.8, .85, -.9, .95)[j % 8]
        midi = page.pitch(e, 52)
        put(out, flame(midi, e.beats * s.U, far, 40 + j, e.hard or .6), s.at(e.bar, e.beat) - .035, -16 if e.bar < 2 else -13, pan)
    far = room(band(out, 220, 6000), 2.2, 1.2, 4500)
    return out + .3 * far


PLAYERS = dict(match=match, fires=fires)
