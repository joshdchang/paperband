"""A railway as a band, each instrument cut from named moments (seconds into the file) of the recordings in banks/trains.

kicks doors joints chains clinks puffs flaps   struck once: lists of takes, all different. Play them through Takes, never the same twice in a row
tapes() Horn                                   held, at any note: four steam whistles, and the diesel's horn as one reed or as its own major chord
rail chime ding                                struck and tuned, and the crossing bell as it is
place                                          puts one channel into a track"""
import hashlib
import inspect
import pickle
from functools import lru_cache

import numpy as np

from .. import BUILD, SR
from ..sound import passband
from ..instruments.tape import Tape, bend, cut, endless, mono, tuned


def shelved(f):
    """Cut once, then kept on disk: finding the takes is most of the work."""
    @lru_cache(None)
    def get(*a):
        mark = hashlib.sha1((inspect.getsource(f) + repr(a)).encode()).hexdigest()[:12]
        p = BUILD / f"shed/{f.__name__}-{mark}.pkl"
        if p.exists():
            return pickle.loads(p.read_bytes())
        got = f(*a)
        p.parent.mkdir(parents=True, exist_ok=True)
        new = p.with_suffix(f".{id(got)}")
        new.write_bytes(pickle.dumps(got))
        new.replace(p)
        return got
    return get


def fall(x, sec, hold=0.0):
    """Let it die away faster than it did."""
    t = np.arange(len(x)) / SR
    return (x * np.exp(-np.maximum(0, t - hold) / sec)).astype("f")


def stack(*parts):
    n = max(len(p) for p, _ in parts)
    out = np.zeros(n, "f")
    for p, g in parts:
        out[: len(p)] += p * g
    return out / (np.abs(out).max() + 1e-9)


# ---- struck once. Each is a list of takes, all different recordings
@shelved
def kicks():
    """Freight dropped on a boxcar floor, timber on iron, and the edge of a sliding boxcar door."""
    floor = fall(bend(cut("boxcar", 10.180, .5, 32, 260, a=.001), -1.0), .17, .05)
    beam = fall(cut("woodmetal", 22.274, .28, 45, 900, a=.001), .06, .02)
    deep = fall(cut("woodmetal", 25.040, .2, 38, 500, a=.001), .06, .03)
    out = []
    for t in (3.449, 4.273, 4.615, 4.799):
        tick = fall(cut("boxdoor", t, .07, 900, 7000, a=.0005), .012)
        out += [stack((floor, 1), (beam, .62), (tick, .34)), stack((bend(floor, .3), 1), (deep, .5), (tick, .34))]
    return out


@shelved
def doors():
    """The back beat: a boxcar door hitting its stop, with one breath of steam on top."""
    out = []
    puffs = [(11.735, 2.6), (12.196, 2.2), (12.607, 2.4), (12.988, 2.3), (13.390, 2.3), (13.780, 2.6)]
    for i, (t, _) in enumerate(puffs):
        slam = fall(cut("boxdoor", (1.303, .866)[i % 2], .34, 130, 5200, a=.001), .085, .02)
        ring = fall(cut("clankring", (.327, .619)[i % 2], .2, 500, 6000, a=.001), .05)
        puff = fall(cut("whistlesout", t, .3, 700, 9500, a=.002), .075, .025)
        crack = fall(cut("clanks", (1.143, 4.871, 8.335)[i % 3], .1, 900, 9000, a=.0005), .025)
        out.append(stack((slam, 1), (puff, .75), (ring, .16), (crack, .42)))
    return out


@shelved
def joints(hard=True):
    """Wheels over the gap between two rails."""
    at = [13.914, 14.335, 14.60, 14.85, 15.125, 15.512] if hard else [1.02, 2.50, 4.58, 6.30, 11.27, 17.10, 20.05, 21.55]
    return [stack((fall(cut("mph20", t, .16, 420, 9000, a=.001), .028, .008), 1), (fall(cut("mph20", t, .12, 160, 600, a=.001), .03), .35)) for t in at]


@shelved
def chains():
    return [fall(cut("chains", t, .12, 2500, 11000, a=.001), .03, .004) for t in (.266, 1.030, 3.220, 3.654, 4.074, 4.416, 4.608, 8.330, 8.392, 8.808)]


@shelved
def clinks():
    """Couplings taking up the slack."""
    return [fall(cut("clanks", t, .3, 350, 10000, a=.0005), .07) for t in (1.143, 4.373, 4.871, 7.103, 8.335, 8.513)]


@shelved
def puffs():
    return [fall(cut("whistlesout", t, .34, 180, 9000, a=.006), .1, .06) for t in (8.90, 9.37, 10.394, 10.854, 11.288, 11.735, 12.196, 12.607)]


@shelved
def flaps():
    """One leaf at a time from a departure board."""
    x = mono("flapboard-261244")
    e = np.abs(x[: 60 * SR])
    k = np.convolve(e, np.ones(96) / 96, "same")
    on, i, top = [], 0, np.percentile(k, 99.6)
    while i < len(k) - SR:
        if k[i] > top * .7:
            on.append(i / SR)
            i += int(.09 * SR)
        i += 48
    pick = on[:: max(1, len(on) // 24)][:24]
    return [fall(cut("flapboard-261244", max(0, t - .004), .07, 500, 11000, a=.001), .018, .003) for t in pick]


# ---- held, and playable at any note
@lru_cache(None)
def tapes():
    return dict(
        flute=Tape("longwhistles", 16.2, 22.4, 77.93, lo=380, start=15.02, seed=1),        # a steam whistle, F sharp
        english=Tape("english", .5, 6.2, 77.23, lo=350, start=.04, seed=2),                # another, F
        deep=Tape("haunting", 52.2, 55.2, 56.86, lo=120, hi=5200, seed=3),                 # a boat's whistle, A below middle C
        floor=Tape("boatwhistle", 19.8, 23.4, 51.36, lo=90, hi=900, seed=4),               # a bigger boat, E flat
    )


@lru_cache(None)
def horn_reed():
    """The diesel's horn is three horns at once, tuned 3:4:5. This is one of them alone, so that it can play any chord."""
    x = mono("airhorn")[int(10.84 * SR): int(11.62 * SR)]
    x = np.concatenate([x, x[::-1]])  # long enough to sieve
    return tuned(x / x.std(), 69.175, keep=0, width=16, floor=.004, partials=14)


class Horn(Tape):
    """One reed, or (chord=True) all three as they are, a major chord."""
    def __init__(self, chord=False, seed=0):
        super().__init__("airhorn", 10.84, 11.62, 74.155 if chord else 69.175, lo=260, seed=seed)
        self.chord = chord

    def press(self, midi):
        x = mono("airhorn")[int(10.84 * SR): int(11.62 * SR)] if self.chord else horn_reed()[int(.05 * SR): int(.73 * SR)]
        x = passband(x, 260)
        x = endless(x / x.std(), min(6 * 2 ** ((midi - self.root) / 12) + 1, 20), self.seed + int(midi * 7), grain=.42, join=.1)
        y = bend(x, midi - self.root)
        return y / (y.std() + 1e-9)


# ---- struck, and tuned
@shelved
def rail(midi, take=0):
    """A length of rail hit with wood, everything off the note taken out."""
    t, own = [(26.985, 72.36), (32.299, 73.82), (9.603, 73.68), (26.127, 74.11), (11.359, 74.27)][take % 5]
    x = np.pad(cut("clangs", t, .34, 180, 9000, a=.0005, z=.05), (0, int(.25 * SR)))
    y = bend(tuned(x, own, keep=.006, width=45, floor=.03, tilt=.25, partials=12), midi - own)
    return fall(y / np.abs(y).max(), .16, .01)


@shelved
def chime(midi, take=0):
    """The bell that comes before the announcement."""
    t, own = [(16.342, 71.36), (7.902, 71.34)][take % 2]
    y = bend(cut("chimes", t, (.7, .62)[take % 2], 200, 9000, a=.0005, z=.3), midi - own)
    return y / np.abs(y).max()


@lru_cache(None)
def ding(take=0):
    """The crossing bell, as it is. Its lowest strong note is an F."""
    return cut("crossing", [1.128, 1.690, 2.255, 2.812, 3.374, 5.055, 5.620][take % 7], .56, 500, 9000, a=.001, z=.22)


def place(out, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(out) or i < 0:
        return
    x = x[: len(out) - i]
    out[i: i + len(x)] += x[:, None] * gain * np.sqrt([(1 - pan) / 2, (1 + pan) / 2]).astype("f") * 1.414


def onset(x):
    """Start the take where the ear hears it start, so that a slow door and a quick one land together."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(96) / 96, "same"))
    i = max(0, int(np.argmax(e > .22 * e.max())) - 72)
    y = x[i:].copy()
    y[:24] *= np.linspace(0, 1, 24)
    return y


class Takes:
    """Never the same one twice in a row, and harder hits are brighter."""
    def __init__(self, takes, seed=0):
        self.takes, self.rng, self.last = [onset(x) for x in takes], np.random.default_rng(seed), -1

    def __call__(self, hard=1.0):
        k = int(self.rng.integers(len(self.takes)))
        while k == self.last and len(self.takes) > 1:
            k = int(self.rng.integers(len(self.takes)))
        self.last = k
        x = self.takes[k]
        if hard < .8:
            x = .55 * x + .45 * passband(x, None, 1200 + 7000 * hard, 1)
        return x * hard
