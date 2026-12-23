"""Two people playing a clapping game, very near you: one on the left, one on the right, and the place in the middle where their hands meet.

Every hit is a recording of somebody's real hands (banks/guests/people, CC0). What this file knows is the game: whose hands, which part of them, and where.
A cupped clap is a small bottle: its air rings at one note, between about 400 and 800 Hz (Fu and others, Physical Review Research 7, 013259, 2025: a clap is a Helmholtz resonator),
so hands can be tuned, a little, to the song. tune= says to what.

    O  each claps their own hands          one left, one right, never quite together
    A  only the left one does    Z  only the right one does
    R  right hands meet, L left hands      one palm each, in the middle, short and flat
    B  both hands of both                  the big one
    K  backs of the hands                  knuckles, small and dry
    T  thighs                              low and dull, through cloth
    X  hands crossed on the chest          lower and duller still
    M  the miss: a hand goes past a hand   air, a graze of fingertips, and nothing

play(events, seconds) -> {"own": ..., "meet": ..., "body": ...}, three stems: what each does alone, where they touch, and what they strike on themselves."""
import json
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr
from scipy.signal import butter, sosfilt

from .. import BANKS, SR
from ..sound import band, bell, fx, put, room, trim

HOME = BANKS / "guests" / "people"
WHO = dict(left="clapD", right="clapE", flat="clapF", soft="body")
SIZE = dict(left=0.0, right=1.2)  # semitones: the one on the right has smaller hands
PLACE = dict(left=-.62, right=.62)


@lru_cache(None)
def takes(who):
    """[(sound with 2 ms before the blow, where its air rings in Hz, how bright)], all as loud as each other."""
    out = []
    for r in json.loads((HOME / "index.json").read_text()):
        if r["who"] != who or r["sound"] != "clap":
            continue
        y, sr = sf.read(HOME / r["file"], dtype="float32", always_2d=True)
        y = soxr.resample(y.mean(1), sr, SR)
        e = np.abs(y)
        a = int(np.argmax(e > .35 * e.max()))
        y = y[max(0, a - 96): a + int(.16 * SR)]
        p = np.abs(np.fft.rfft(y[: int(.05 * SR)] * np.hanning(int(.1 * SR))[int(.05 * SR):][: len(y[: int(.05 * SR)])], 32768)) ** 2
        f = np.fft.rfftfreq(32768, 1 / SR)
        m = (f > 330) & (f < 1100)
        out.append((trim(y / np.sqrt((y[: int(.03 * SR)] ** 2).mean() + 1e-12), .0008, .05), float(f[m][p[m].argmax()]), float((f * p).sum() / p.sum())))
    return out


def ring(y, hz, amount, fall=.009):
    """The air between two palms: the clap's own blow, heard through a bottle of that size."""
    r = np.exp(-1 / (fall * SR))
    w = 2 * np.pi * hz / SR
    z = sosfilt(np.array([[1 - r, 0, -(1 - r), 1, -2 * r * np.cos(w), r * r]]), y).astype("f")
    return y + amount * z / (z.std() + 1e-9) * y.std()


class Hands:
    def __init__(self, seed=3, tune=None, fast=.13):
        """tune: {"R": midi, "L": midi, "B": midi, "O": midi}: where the air rings. fast: seconds between blows under which they start to tire and tighten."""
        self.rng, self.tune, self.fast, self.last = np.random.default_rng(seed), tune or {}, fast, {}

    def one(self, who, semis=0.0, hz=None, amount=.5, dark=None, lo=170):
        """One clap by one pair of hands: never the same take twice running."""
        rows = takes(WHO[who])
        k = int(self.rng.choice([i for i in range(len(rows)) if i != self.last.get(who)]))
        self.last[who] = k
        y, own, _ = rows[k]
        up = semis + SIZE.get(who, 0) + self.rng.normal(0, .35)
        if hz:  # shape the hands until they ring where they should, but never by more than two and a half semitones: further, and a listener hears wood
            up = float(np.clip(12 * np.log2(hz / own), -2.5, 2.5)) + self.rng.normal(0, .12)
        q = np.arange(0, len(y) - 1, 2 ** (up / 12))
        y = np.interp(q, np.arange(len(y)), y).astype("f")
        if not hz:  # not tuned: then the bottle is half stopped, or two hands are two blocks of wood
            y = fx(y[:, None].repeat(2, 1), bell(own * 2 ** (up / 12), -9, 1.1))[:, 0]
        if hz and amount:
            y = ring(y, hz, amount)
        return band(y[:, None], lo, dark or 15000)[:, 0]

    def hit(self, what, v, gap):
        """[(stem, sound, pan, seconds late, gain)] for one move of the game."""
        n, hz = self.rng.normal, lambda k: 440 * 2 ** ((self.tune[k] - 69) / 12) if k in self.tune else None
        tight = float(np.clip((gap - .05) / (self.fast - .05), 0, 1))  # hands that hurry are shorter, lighter and a bit brighter
        dark, loose = 4200 + 9000 * v, .004 + .003 * tight
        g = .5 * v ** 1.35 * (.62 + .38 * tight)
        if what in "OAZ":
            who = dict(O=("left", "right"), A=("left",), Z=("right",))[what]
            return [("own", self.one(w, 0, hz("O"), .15, dark), PLACE[w] + n(0, .03), n(0, loose), g * (1 if w == "left" else .9)) for w in who]
        if what in "RL":
            side = -.16 if what == "L" else .16
            return [("meet", self.one("flat", -1, None, 0, dark, 300), side, n(0, .0012), .72 * g), ("meet", self.one("left", 0, hz(what), .22, .8 * dark), side + n(0, .02), .0014 + abs(n(0, .001)), 1.0 * g)]
        if what == "B":
            return [("meet", self.one("flat", -2, None, 0, dark, 260), -.26, n(0, .001), .8 * g), ("meet", self.one("right", -2, None, 0, dark), .26, .003 + abs(n(0, .002)), .7 * g), ("meet", self.one("left", 0, hz("B"), .25, .85 * dark), n(0, .03), .001, 1.35 * g)]
        if what == "K":
            return [("meet", self.one("soft", 5, None, 0, 5200, 700), n(0, .1), n(0, .001), .42 * g), ("meet", self.one("soft", 7, None, 0, 6000, 900), n(0, .1), .006 + abs(n(0, .003)), .3 * g)]
        if what in "TX":
            # a flat hand on a clothed leg: mostly slap, a little meat. Pitched far down it is a drum ("a drum machine"), and a cupped clap pitched down is a bonk ("a comic sound effect")
            low, high = (620, 2600) if what == "T" else (380, 1500)
            return [("body", self.pat(low, high), PLACE[w] * .8, n(0, 1.6 * loose), .8 * g * self.rng.uniform(.75, 1.1)) for w in ("left", "right")]
        if what == "M":
            return [("meet", self.air(), 0, -.03, .5 * g), ("meet", self.one("soft", 9, None, 0, 7000, 1500), .1, .012, .1 * g)]
        raise SystemExit(f"hands: no move called {what!r}")

    def pat(self, low, high):
        """A flat hand on cloth and what is under it: dull, short, and no note in it at all."""
        t, z = np.arange(int(.09 * SR)) / SR, self.rng.standard_normal((int(.09 * SR), 1)).astype("f")
        y = band(z, 90, low)[:, 0] * np.exp(-t / self.rng.uniform(.012, .018)) + .55 * band(z, low, high)[:, 0] * np.exp(-t / .006)
        y = y * np.minimum(t / .0012, 1)
        return (y / np.sqrt((y[: int(.03 * SR)] ** 2).mean())).astype("f")

    def air(self):
        """A hand that was sure of meeting another one, going past."""
        n = int(.13 * SR)
        t, z = np.arange(n) / SR, self.rng.standard_normal(n).astype("f")
        out = np.zeros(n, "f")
        for i, f in enumerate((700, 1100, 1700, 1200, 800)):
            w = np.clip(1 - np.abs(t / .13 * 4 - i), 0, 1).astype("f")
            out += w * sosfilt(butter(2, [f * .7, f * 1.4], fs=SR, btype="bandpass", output="sos"), z).astype("f")
        return out / out.std() * np.sin(np.pi * np.clip(t / .13, 0, 1)).astype("f") ** 2 * .3


def play(events, seconds, seed=3, tune=None, size=.3, wet=.5, fast=.13):
    """events: [(seconds, move, 0-1)]. size, wet: the small hard room they are in."""
    two, out = Hands(seed, tune, fast), {k: np.zeros((round(seconds * SR), 2), "f") for k in ("own", "meet", "body")}
    events = sorted(events)
    for i, (t, what, v) in enumerate(events):
        gap = min(t - events[i - 1][0] if i else 1, events[i + 1][0] - t if i + 1 < len(events) else 1)
        for stem, y, pan, late, g in two.hit(what, float(np.clip(v * two.rng.uniform(.88, 1.08), .05, 1.1)), gap):
            put(out[stem], (y * g * .22).astype("f"), max(0, t + late - .002), 0, float(np.clip(pan, -.95, .95)))
    return {k: y + wet * room(band(y, 260, 9000), .32, size, 8000) for k, y in out.items()}


def on(score, page, row="hands", **how):
    """The moves written on a song's page: a row of the letters above, and "hands!" under it for how hard."""
    hard = dict(O=.6, A=.6, Z=.6, R=.75, L=.75, B=.95, K=.45, T=.7, X=.6, M=.8)
    events = [(score.at(e.bar, e.beat), e.what, e.hard or hard[e.what]) for e in page.events(row)]
    return play(events, score.N / SR, **how)
