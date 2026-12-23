"""A guitar whose bridge stands on a metal cone, laid flat and played with a steel bar: a dobro. And the same bar, or a glass tube on a finger, on an electric guitar.

    y = play(n, notes, seed)      # notes: [(seconds, midi or [(seconds in, midi), (when, midi, how long it takes) ...], seconds long, how hard 0-1)]

What makes it one, measured on a man playing "Red Wing" on a Beard Radio (Ragesoss, Wikimedia Commons, CC BY-SA: measured, not played): the cone gives back hardly any of a note's bottom. The third to the sixth
overtone are the loudest, everything lies between 600 and 2400 Hz and over that it falls off a table. It speaks at once and dies sooner than a wooden top. Between two notes the hand comes down: they stop, they don't fade.
The strings are flattop.py's engine with heavier metal. Nothing presses them on a fret, so a note may begin anywhere and go anywhere, and what the bar does on the way is heard: a hush of steel on winding."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal

from ... import SR, ledger
from ...sound import band, bell, both, comp, filtered_noise, fx, room, shelf
from .. import instrument
from ..sings import sings
from .flattop import STEEL, Touch, bend, least, left, walls
from .pedalsteel import pulled, spring
from .solid import PLANK, PICKUPS, coil, seen
from .electric import amp
from .telling import rows_of, said

OPEN = (43, 47, 50, 55, 59, 62)  # G B D G B D
SCALE = .635
METAL = replace(STEEL, mass=tuple(m * SCALE * 1e-3 for m in (11.6, 7.4, 4.7, 2.5, 1.29, 1.02)), stiff=(5e-5, 4.4e-5, 3.6e-5, 2.2e-5, 5e-5, 3.6e-5), drain=(),
                loss=((.9, .27, 1.15),) * 3 + ((.95, .25, 1.15), (1., .22, 1.15), (1.05, .22, 1.15)))
FILE = Path(__file__).with_name("cone.npz")


@lru_cache(None)
def cone():
    """What the cone and its well give back when the bridge is pushed: (n,). Its shape over frequency is the measured one; how it rings is a scatter of short modes, closer together the higher they are."""
    size = 16384
    f = np.fft.rfftfreq(size, 1 / SR)
    with np.load(FILE) as z:
        gain = np.interp(np.log(np.maximum(f, 20)), np.log(z["hz"]), z["db"])
    rng, t, y = np.random.default_rng(12), np.arange(round(.12 * SR)) / SR, np.zeros(round(.12 * SR))
    y[0] = 6.
    hz = 170.
    while hz < 6000:
        y += rng.choice((-1, 1)) * rng.uniform(.4, 1.3) * .02 * np.sin(2 * np.pi * hz * t) * np.exp(-t / (.02 * (500 / hz) ** .5))
        hz *= 1 + rng.uniform(.07, .2)
    return signal.oaconvolve(y, least(size, gain))[: len(t)].astype("f")


@lru_cache(None)
def company():
    """The strings nobody is playing, which ring when their own overtones go by: (n,)."""
    rng, t, y = np.random.default_rng(3), np.arange(round(1.6 * SR)) / SR, 0
    for key in OPEN:
        for k in range(1, 9):
            hz = 440 * 2 ** ((key - 69) / 12) * k * 2 ** (rng.normal(0, 4) / 1200)
            y = y + np.sin(2 * np.pi * (hz * t + rng.random())) * np.exp(-t * rng.uniform(2.2, 4)) * rng.uniform(.4, 1)
    return (y / np.sqrt((y ** 2).sum())).astype("f")


def pushed(path, long, slow, rng, shake):
    """Where the bar is every hundredth of a second, in semitones."""
    u, y = pulled(path, long + .1, slow, 0)
    at = np.arange(0, long + .1, .005)
    y = np.interp(at, u, y)
    calm = np.exp(-np.abs(np.gradient(y, .005)) / 3)
    since = np.maximum(0, at - path[-1][0] - .35)
    rock = np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * since + rng.uniform(-.4, .4)) * np.clip(since / .5, 0, 1)
    drift = np.convolve(rng.normal(0, 1, len(at) + 80), np.hanning(81) / np.sqrt((np.hanning(81) ** 2).sum()), "valid")[: len(at)]
    deep = 1 + .35 * np.interp(at, np.arange(0, long + .6, .25), rng.normal(0, 1, len(np.arange(0, long + .6, .25))))  # no two rocks are as wide
    return at, y + shake * rock * deep * calm + (.03 + .12 * (1 - calm)) * drift + rng.normal(0, .03)  # an arm is never still, least of all on its way


def placed(notes, tuning=OPEN):
    """A string for every note: one that is free, else the one where the bar is nearest to where it was. [(seconds, path, long, hard, string)]"""
    free, bar, out = [0.] * len(tuning), 5., []
    for at, path, long, hard in sorted(notes, key=lambda n: n[0]):
        path = path if isinstance(path, (list, tuple)) else [(0, path)]
        low, first = min(p[1] for p in path), path[0][1]
        can = [s for s, o in enumerate(tuning) if o <= low + .01] or [0]
        s = min(can, key=lambda s: abs(first - tuning[s] - bar) + (6 if free[s] > at + .01 else 0) + (4 if first - tuning[s] > 14 else 0))
        bar, free[s] = first - tuning[s], at + long
        out.append((at, path, long, hard, s))
    return out


def forces(n, rows, tuning, seed, kind, slow=.3, shake=0., worn=1., place=.13, uneven=1., stop=(38, 60), hears=lambda f, open_: f[:, 0] + .3 * f[:, 1], soft=0.):
    """What the strings do to the bridge, and the bar to the strings: (n,), (n,). hears: what is listened to of each string, (n, 3) and its open pitch, instead of the bridge. soft: 1 is a fingertip, 0 a metal pick."""
    rng = np.random.default_rng(seed + 60)
    seeds = rng.integers(1, 2 ** 31, len(tuning))

    def one(s):
        own, y, noise = np.random.default_rng(seeds[s]), np.zeros(n, "f"), np.zeros(n, "f")
        mine = [r for r in rows if r[4] == s]
        for i, (at, path, long, hard, _) in enumerate(mine):
            if i + 1 < len(mine):
                long = min(long, mine[i + 1][0] - at - .012)
            if long < .04:
                continue
            u, where = pushed(path, long, slow, own, shake)
            base = max(tuning[s], round(float(where[0])))
            size = round((long + .3) * SR)
            t = np.arange(size) / SR
            pace = np.cumsum(2 ** ((np.interp(t, u, where) - base) / 12))
            total = int(pace[-1]) + 2
            when = lambda x: float(np.interp(x * SR, np.arange(size), pace)) / SR
            nail = own.normal(0, .45) * uneven
            force = 3.4 * hard * np.exp(own.normal(0, .16) * uneven)
            touch = Touch(s, .03, force, float(np.clip(place + own.normal(0, .02) * uneven, .06, .25)), float((.0003 + .0008 * soft) * np.exp(-nail - .5 * (hard - .6))), .003 + .005 * soft, float(own.choice((-1, 1)) * .6 + own.normal(0, .15)), .008, 1., .15)
            spans = left(0, [(0., (base,))], [(when(long) + .03, when(long) + .7, own.uniform(*stop))], [], tuning[s], total / SR + .03)
            f = bend(total + round(.03 * SR), s, spans, [touch], None, tuning[s], worn, own, kind)
            x = hears(f, tuning[s])[round(.03 * SR) - 96:]
            z = np.interp(pace, np.arange(len(x)) - 96, x).astype("f")
            a = round(at * SR)
            m = min(size, n - a)
            if a < 0 or m <= 0:
                continue
            y[a: a + m] += z[:m]
            lead = round(own.uniform(.012, .035) * SR)  # the pick is on the string before the note is: a scratch that grows, and a click as it leaves
            if a > lead and a + 400 < n:
                edge = np.concatenate([np.linspace(0, 1, lead) ** 2 * .5, np.exp(-np.arange(300) / 90)]) * (1 - .7 * soft)
                noise[a - lead: a + 300] += (own.uniform(.3, 1.6) * hard * edge * filtered_noise(own, lead + 300, 1500, 7000)).astype("f")
            tap = round(.03 * SR)  # the steel or the palm comes down on it: a knock with hardly any pitch
            b = a + round(long * SR)
            if long < 1.2 and b + tap < n:
                noise[b: b + tap] += (own.uniform(.5, 1.6) * filtered_noise(own, tap, 180, 1400) * np.exp(-np.arange(tap) / (.006 * SR))).astype("f")
            fast = np.interp(t, u, np.minimum(np.abs(np.gradient(where, u)) / 16, 1)) * (t < long)
            if fast.max() > .05:
                noise[a: a + m] += ((.3 + .7 * hard) * fast * filtered_noise(own, size, 1100, 6500))[:m].astype("f")
        return y, noise
    with ThreadPoolExecutor(2) as crew:
        got = list(crew.map(one, range(len(tuning))))
    return [np.sum([g[k] for g in got], axis=0) for k in (0, 1)]


def play(n, notes, seed=0, slow=.3, shake=.1, space=.6, scrape=1., place=.13, uneven=1., who="dobro", others=.025, **more):
    """others: how much the strings nobody plays ring along. slow: seconds a move of the bar takes, about. shake: semitones it rocks when a long note has settled. space: the small room. scrape: steel on winding."""
    rows = placed(notes)
    for at, path, long, _, _ in rows:
        ledger.note(who, at, path[-1][1], long)
    x, noise = forces(n, rows, OPEN, seed, METAL, slow, shake, place=place, uneven=uneven, **more)
    size = x[np.abs(x) > 1e-5].std() + 1e-9
    x = x / size + scrape * .012 * noise
    y = signal.oaconvolve(x, cone())[:n].astype("f")
    y = y / (y.std() + 1e-9)
    y = y + others * signal.oaconvolve(y, company())[:n]
    y = y + scrape * .035 * noise  # steel on winding is heard from the strings themselves, not only through the cone
    y = both(y * .1)
    if space:
        r = walls()
        y = y + space * np.stack([signal.oaconvolve(y[:, e], r[:, e])[:n] for e in (0, 1)], 1)
    return y.astype("f")


def _paths(notes):
    """Notes with "slide" among them, as picks that go on to the next note."""
    out = []
    for at, key, long, hard, how in sorted(notes):
        if how == "slide" and out:
            out[-1][1].append((at - out[-1][0], key))
            out[-1][2] = at + long - out[-1][0]
        else:
            out.append([at, [(0, key)], long, hard])
    return out


@instrument("dobro", 43, 86, ways=("slide",))
def dobro(notes, seconds, seed=0, slow=.3, shake=.1, space=.6):
    """A resonator guitar on somebody's knees, a steel bar on its strings. "slide": the bar goes on to this note without a new pick. slow: seconds a slide takes, about. shake: semitones the bar rocks when a long note has settled."""
    return play(round(seconds * SR), _paths(notes), seed, slow, shake, space)


@sings("dobro", up=12, tires=78)
def telling(lines, seconds, seed=0, sag=.8, up=5., space=.5):
    """A word is a pick, and the next one waits for the hand that stops it. What he leans on is slid into; the little ones are hardly touched."""
    n = round(seconds * SR)
    lanes, _ = rows_of(lines, np.random.default_rng(seed + 40), sag, up)
    y = play(n, [r for lane in lanes for r in lane], seed, .22, .05, space, .8, place=.2, uneven=.7, soft=.45)
    y = fx(y, bell(850, -4, .9))  # turned a little away from the microphone: straight on, its loud notes honk
    return said(lines, seconds, y, .35)


SLIDE = (40, 47, 52, 56, 59, 64)  # E B E G# B E


def slide(n, notes, seed=0, slow=.3, shake=.22, drive=9, cab="warm", pickup="neck", scrape=1., wet=.25, soft=.8, tuning=SLIDE, squeeze=3., who="slide_guitar", uneven=1.4, top=-4):
    """A glass tube on one finger of an electric guitar. soft: 1 is a fingertip on the string and 0 a pick. squeeze: how much the amplifier holds a note up."""
    rows = placed(notes, tuning)
    for at, path, long, _, _ in rows:
        ledger.note(who, at, path[-1][1], long)
    x, noise = forces(n, rows, tuning, seed, PLANK, slow, shake, .8, hears=lambda f, o: seen(f, o, PICKUPS[pickup]), soft=soft, uneven=uneven, stop=(25, 45))
    x = coil(x / (x[np.abs(x) > 1e-5].std() + 1e-9) + scrape * .02 * noise)
    x = fx(both(x / (np.abs(x).max() + 1e-9) * .5), comp(-28, squeeze, 14, 220))[:, 0]
    y = fx(both(amp(x, drive, cab, 110, 1, .15, seed + 3)), shelf(3200, top), bell(900, 1.5))
    s = spring()
    tank = np.stack([signal.oaconvolve(y[:, e], s[:, e])[:n] for e in (0, 1)], 1)
    return (y + wet * tank * y.std() / (tank.std() + 1e-9)).astype("f")


@instrument("slide_guitar", 40, 88, ways=("slide",))
def slide_guitar(notes, seconds, seed=0, slow=.3, shake=.22, drive=9, wet=.25):
    """An electric guitar with a glass tube on one finger. "slide": the glass goes on to this note without a new pick. shake: semitones it rocks when a long note has settled."""
    return slide(round(seconds * SR), _paths(notes), seed, slow, shake, drive, wet=wet)


@sings("slide_guitar", up=12)
def glass(lines, seconds, seed=0, sag=.7, up=5., drive=9, wet=.2):
    n = round(seconds * SR)
    lanes, _ = rows_of(lines, np.random.default_rng(seed + 40), sag, up)
    return said(lines, seconds, slide(n, [r for lane in lanes for r in lane], seed, .26, .1, drive, pickup="both", wet=wet, soft=.45, top=0, scrape=2.), .7)


@sings("electric_guitar", up=12)
def pushed_strings(lines, seconds, seed=0, sag=.35, up=2., drive=12, wet=.18):
    """One guitarist who bends a string where a man would lean: up a tone into the high word, a little under the others, and let down at the end. Fingers, a warm amplifier close to breaking."""
    from . import STANDARD
    n = round(seconds * SR)
    lanes, _ = rows_of(lines, np.random.default_rng(seed + 41), sag, up)
    y = slide(n, [r for lane in lanes for r in lane], seed, .1, .16, drive, "sing", "humbucker", .0, wet, .6, STANDARD, 4., "electric_guitar", top=-6)
    return said(lines, seconds, y, .6)
