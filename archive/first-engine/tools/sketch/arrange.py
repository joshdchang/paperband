"""A common clock for a composed band score and the sketch's guide.

Durations in units of the sketch. A player can follow a word into a
downbeat, leave a hole in front of it, or answer on the release.
"""

from collections import defaultdict
import numpy as np
from soundings import SR
from soundings.dsp import band, db, put, room
from tools.band import keys, kit
from tools.tide.model import bell, comp, fx, shelf
from .engine import notes as melody_notes


class Band:
    def __init__(self, song, n, seed=72):
        self.sk = song
        self.n = n
        self.sec = n / SR
        self.unit = 60 / song.bpm
        self.rng = np.random.default_rng(seed)
        self.hits = []
        self.parts = defaultdict(list)
        self.ends = []
        self.words = []
        last = None
        for e in melody_notes(song):
            if e is None:
                if last is not None:
                    self.ends.append(last[0] + last[2])
            else:
                self.words.append(e)
                last = e
        self.drift = self.rng.normal(0, 0.004, len(song.bars))

    def at(self, bar, beat=0):
        return self.sk.at(bar, beat) + self.drift[bar + self.sk.lead]

    def strike(self, bar, beat, drum, velocity, lay=0):
        t = self.at(bar, beat) + lay + self.rng.normal(0, 0.0016 if drum.startswith("kick") else 0.004)
        self.hits.append((t, drum, velocity))

    def add(self, name, bar, beat, note, length, velocity, lay=0):
        t = self.at(bar, beat) + lay
        if np.isscalar(note):
            note = [note]
        for j, p in enumerate(note):
            self.parts[name].append((t + 0.009 * j, int(p), length * self.unit, velocity))

    def answers(self, length=0.35):
        """Openings for an answer after a line. The next pickup always has priority."""
        for end in self.ends:
            start = next((w[0] for w in self.words if w[0] > end - 0.001), self.sec)
            if start - end >= length:
                yield end, start

    def sing_space(self, stem, amount=2.4, length=0.35):
        # Recover the high mids just as a phrase lets go. Avoid gain
        # pumping at syllable rate by working from whole lines.
        points = [(0, -amount)]
        for end, pickup in self.answers(length):
            points.extend([(end - 0.06, -amount), (end + 0.09, 0), (pickup - 0.12, 0), (pickup - 0.02, -amount)])
        t, g = zip(*points)
        return stem * db(np.interp(np.arange(self.n) / SR, t, g).astype("f"))[:, None]

    def play(self, part, name=None):
        return keys.play(name or part, self.parts[part], self.sec, seed=61)

    def drums(self):
        parts = kit.play(self.hits, self.sec, seed=416)
        kick = parts.pop("kick")
        snare = np.zeros_like(kick)
        metal = np.zeros_like(kick)
        for name, y in parts.items():
            if name in {"shaker", "hat", "tambourine"}:
                metal += y
            else:
                snare += y
        snare = fx(band(snare, 104, 14000), bell(870, -2), comp(-17, 2.3, 15, 85))
        kick = fx(band(kick, 30, 6400), bell(214, -2.3), bell(2900, -2.5), comp(-14, 2.0, 21, 84))
        metal = fx(band(metal, 520, 15100), shelf(7200, -2.2))
        space = room(band(snare + 0.32 * metal, 212, 7600), 1.24, 0.67, 6200)
        return kick, snare + 0.82 * space, metal

    def rhythm(self):
        # Notes with a long enough body can hold a second, felt register.
        electric = self.play("bass_electric")
        y = fx(band(electric, 34, 5300), bell(270, -2.4), bell(790, 1.8), comp(-21, 2.7, 24, 140))
        low = self.play("sub_synth")
        # The bass breathes with the beater, without thinning the snare.
        gain = np.ones(self.n, "f")
        for t, name, v in self.hits:
            if not name.startswith("kick"):
                continue
            a = max(0, round((t - 0.009) * SR))
            b = min(self.n, a + round(0.205 * SR))
            gain[a:b] *= np.interp(np.arange(b - a) / SR, [0, 0.01, 0.068, 0.205], [1, 0.57, 0.73, 1])
        return (np.tanh(y * 3.2) / 3.2 + low * 0.71) * gain[:, None]


def print_bus(destination, name, x):
    import soundfile as sf

    assert np.isfinite(x).all() and np.max(abs(x)) > 0.0001
    sf.write(destination / (name + ".wav"), x, SR, subtype="FLOAT")
    print(name, round(20 * np.log10(x.std()), 1), round(float(abs(x).max()), 3), flush=True)


def signal_note(pitch, duration, bend, pluck, rng):
    """A damped electric harmonic with a faint beating pair of upper tones."""
    from tools.tide.model import controls, hz, modes, edge_env, filtered_noise

    n = round(SR * duration)
    t = controls(n)
    f = hz(pitch)
    h = np.arange(1, min(int(10500 / f), 18) + 1)
    half = rng.uniform(0.18, 0.22)
    a = (0.32 + 0.68 * np.abs(np.sin(np.pi * half * h))) / h**1.58
    a[0] = 0.82
    a[1] *= 1.6
    a[2] *= 0.8
    table = np.c_[
        h * f * np.sqrt(1 + 0.000022 * (h * h - 1)),
        a,
        (1.35 + 3.7 * pluck) + 0.37 * h,
        rng.normal(0, 0.26, len(h)) - half * h * np.pi,
    ]
    buddy = table.copy()
    buddy[:, 0] *= 1.0023
    buddy[:, 1] *= 0.33
    buddy[:, 2] *= 0.51
    buddy[:, 3] += 0.8
    curve = bend * np.exp(-t / 0.067) + 0.072 * np.sin(t * 30) * np.minimum(t * 2.3, 1)
    y = modes(n, np.vstack([table, buddy]), 2 ** (curve / 12))
    u = np.arange(n) / SR
    y += 0.024 * pluck * filtered_noise(rng, n, 750, 6350) * np.exp(-u / 0.012)
    return edge_env(np.tanh(y * 1.4), 0.003 if pluck else 0.09, min(duration * 0.4, 0.28))


def airwaves(b, phrases):
    # Echo time is one-and-a-half units. There is only one repeat in
    # the middle, so the final descent can move through its own echo.
    x = np.zeros((b.n, 2), "f")
    rng = np.random.default_rng(8)
    for time, notes, pan, level in phrases:
        for unit, p, d, offset, v in notes:
            a = signal_note(p, d * b.unit, offset, 0.48 if d < 2 else 0.06, rng)
            put(x, a, time + unit * b.unit + rng.normal(0, 0.004), level + v, pan)
    echo = np.zeros_like(x)
    put(echo, x[:, ::-1], 1.5 * b.unit, -9, 0.1)
    put(echo, x, 3 * b.unit, -16, -0.2)
    close = band(x, 245, 7300) + band(echo, 450, 3100)
    wet = room(close, 3.45, 1.12, 5150)
    return close + 1.4 * wet
