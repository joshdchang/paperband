"""What every mix is made with: a clock, lines drawn against it, rooms, and the way out.

A line is one number for each tick of the clock (every `grid` samples), usually a level. ride, bend, by_section and by_bar draw them; lay puts one over a sound."""
import json
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, sosfiltfilt

from .. import BUILD, SR
from ..measure import level
from ..sound import band, db, fx, limit, trim
from .rooms import PIECE

BLOCK = 1 << 16


def pair(v):
    return v if isinstance(v, tuple) else (v, v)


def draw(line, a, n, grid):
    """A line on the clock as samples a .. a+n, joined up straight. a has to be on a tick."""
    j, m = a // grid, -(-n // grid)
    g = line[j: j + m + 1]
    return (g[:-1, None] + (g[1:] - g[:-1])[:, None] * (np.arange(grid) / grid).astype("f")).reshape(-1)[:n, None]


def lay(x, line, grid, a=0):
    """A line over a sound that begins at sample a, in place."""
    line = np.asarray(line, "f")
    for i in range(0, len(x), BLOCK // grid * grid):
        part = x[i: i + BLOCK // grid * grid]
        part *= draw(line, a + i, len(part), grid)
    return x


def total(tracks, leave=(), scale=None):
    """Everybody added up, except those in leave. scale: {track: factor}."""
    who = [(v, (scale or {}).get(k, 1)) for k, v in tracks.items() if k not in leave]
    n, out = len(who[0][0]), []
    for i in range(0, n, PIECE):
        y = 0
        for v, much in who:
            part = v[i: i + PIECE] * much if much != 1 else v[i: i + PIECE]
            y = np.add(y, part, out=y if getattr(y, "dtype", None) == part.dtype else None)
        out.append(y)
    return np.concatenate(out)


def loudly(x, goal, soft=1.35, look=.005, release=.09):
    """As loud as goal, twice, each time under a soft ceiling and then a real one. About -9.6 is a loud modern record; -14 is a quiet one."""
    for _ in range(2):
        x = x * float(db(goal - level(x)))
        for i in range(0, len(x), PIECE):
            x[i: i + PIECE] = soft * np.tanh(x[i: i + PIECE] / soft)
        x = limit(x, -1.1, look, release)
    return x


def finish(x, goal, *chain, low=27, high=18500, lead_in=.7, tail=.3, **ceiling):
    """The last step of a song: a gentle chain, its two ends, its loudness."""
    return loudly(trim(fx(band(x, low, high), *chain), lead_in, tail), goal, **ceiling)


def load(name, score=None, start=0, frames=-1):
    """A stem as it was last rendered. score: whose length it has to be."""
    p = BUILD / f"parts/{name}.wav"
    if late := sorted(q.stem for q in p.parent.glob("*.unfinished")):
        raise SystemExit(f"the last render of {', '.join(late)} did not finish, so its stem is an old one: soundings render {' '.join(late)}")
    if not p.exists():
        raise SystemExit(f"no stem called {name}: run soundings render first")
    if score is not None:
        assert sf.info(p).frames == score.N, f"{name} was rendered for another version of the form: render it again"
    return sf.read(p, dtype="float32", always_2d=True, start=start, frames=frames)[0]


def export(slug, x, title):
    p = BUILD / "print" / slug
    p.parent.mkdir(parents=True, exist_ok=True)
    sf.write(p.with_suffix(".wav"), x, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p) + ".wav", "-metadata", "title=" + title, "-b:a", "256k", str(p) + ".mp3"], check=True, timeout=90)


class Console:
    def __init__(self, score, grid=480):
        self.score, self.grid, self.N, self.U = score, grid, score.N, score.U
        self.clock = np.arange(score.N // grid + 2) * grid / SR
        self.order = tuple(score.form)

    # lines
    def flat(self, v=1.0):
        return np.full(len(self.clock), v, "f")

    def line(self, t, v):
        """Values against seconds."""
        return np.interp(self.clock, t, v)

    def ride(self, *points):
        """(bar, value) joined with straight lines."""
        return self.line([max(0, self.score.at(b)) for b, _ in points], [v for _, v in points])

    def bend(self, *points):
        """The same, but it curves through them."""
        bars, v = zip(*points)
        t = np.array([self.score.at(b) if b else 0 for b in bars])
        return PchipInterpolator(t, v)(np.clip(self.clock, t[0], t[-1]))

    def held(self, *points):
        """(bar, value) kept until the next one, with a tenth of a bar to get there: points for ride."""
        out = [(0, points[0][1])]
        for (_, was), (bar, now) in zip(points, points[1:]):
            out += [(bar - .1, was), (bar, now)]
        return out + [(self.score.total, points[-1][1])]

    def by_section(self, table, ready=.03, out=.06):
        """{section: value, or (start, end)}, arriving just before each section's first beat. A section left out is 0."""
        t, v = [], []
        for name in self.order:
            a, z = self.score.edges(name)
            t += [a - ready, z - out]
            v += pair(table.get(name, 0))
        return self.line(t, v)

    def by_bar(self, row):
        """[(bar, value)]: those bars only; every other one is 0."""
        t, v, said = [], [], dict(row)
        for b in range(getattr(self.score, "whole", self.score).total):
            t += [self.score.at(b) - .02, self.score.at(b + 1) - .06]
            v += [said.get(b, 0)] * 2
        return self.line(t, v)

    def follow(self, e, fall, step=None):
        """The loudness of something, one number every `step` samples: quick to rise, `fall` seconds to let go."""
        step = step or self.grid
        keep, v, out = np.exp(-step / SR / fall), 0., np.empty(len(e))
        for i, q in enumerate(e.tolist()):
            v = max(q, v * keep)
            out[i] = v
        return self.line((np.arange(len(e)) + .5) * step / SR, out)

    def words(self, loudness, usual, ease):
        """0 to 1: whether somebody is singing, from how loud they are and how loud they usually are, over about `ease` ticks."""
        on = np.clip(20 * np.log10(loudness / usual + 1e-6) / 14 + 1.1, 0, 1)
        return np.convolve(on, np.hanning(ease) / np.hanning(ease).sum(), "same")

    def dying(self, spans):
        """1, except that in each (from, to, what is left) it falls away to what is left."""
        out = np.ones(len(self.clock))
        for a, z, left in spans:
            on = (self.clock >= a) & (self.clock < z)
            out[on] = left ** ((self.clock[on] - a) / (z - a))
        return out

    # over a sound
    def curve(self, line):
        """A line as one factor for every sample of the song."""
        return draw(np.asarray(line, "f"), 0, self.N, self.grid)

    def draw(self, line, a, n):
        """The same for samples a .. a+n only, a on a tick."""
        return draw(line, a, n, self.grid)

    def lay(self, x, line, a=0):
        """A line over a sound that begins at sample a, in place."""
        return lay(x, line, self.grid, a)

    def cut(self, y, name):
        a, z = self.score.edges(name)
        return y[round(a * SR): round(z * SR)]

    def give_way(self, y, amount, when, way, sides=1.0):
        """y without up to `amount` dB of what lies between the two Hz of `way`, while the line `when` is up. sides: how much of that it gives up at the edges."""
        mid = sosfiltfilt(butter(1, way, fs=SR, btype="bandpass", output="sos"), y, axis=0).astype("f")
        gone = lambda much: (1 - db(-much * when)).astype("f")
        if sides == 1:
            return y - self.lay(mid, gone(amount))
        centre = mid.mean(1, keepdims=True)
        return y - (centre * self.curve(gone(amount)) + (mid - centre) * self.curve(gone(amount * sides)))

    # out of the room
    def note_form(self):
        (BUILD / "form.json").write_text(json.dumps({k: self.score.edges(k) for k in self.order}))

    @staticmethod
    def final():
        """soundings mix final: also the band without the singers."""
        return "final" in sys.argv
