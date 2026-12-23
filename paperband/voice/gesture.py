"""How a person moves, borrowed from their humming and put on a tune they never sang.

He hummed one line fifty-seven times. Two listeners who didn't know which was which called it more human than anything the rules in singer.py do. So a new line is sung by finding,
for every note, a moment in those takes where he did something like it (as long, coming from as far, going as far, in the same place in a breath) and doing what he did: how he
gets onto the note, what it does while it is held, how it swells and lets go, how late he is. Neighbouring notes are taken from neighbouring notes of one take wherever they can
be, so whole gestures survive. It is not an average of him: averages were tried, and he called them "creepy".

Only measurements are kept (pitch, strength, time), in private/, which git ignores. No sound of his is in anything.

paperband gestures FOLDER[=0,.19,1.01 ...]     measure every take in it (and in private/takes) into private/gestures.npz. The numbers are when each note was meant to begin, if they all
                                             hummed along to the same line: then how late each one was is kept too"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

from .. import ROOT
from . import singer, take
from .mouth import start as begins
from .singer import Breath, word
from .throat import RATE, blur

KEPT = ROOT / "private" / "gestures.npz"
FINE = 200  # measurements a second
PRE, POST = 12, 8  # how much is kept from before a note and after it
GAP = .1  # seconds of nothing that make a new breath


def learn(paths, guide=None, to=KEPT):
    """guide: {a file's name: [seconds each note was meant to start]}: what they were humming along to, if that is known. Then how late they were is kept as well."""
    notes, curves = [], []
    for n, p in enumerate(paths):
        h = take.hear(take.load(p))
        row = take.notes(h)
        on = np.isfinite(h.pitch)
        if len(row) < 3:
            continue
        top = np.percentile(h.loud[on], 90)
        pitch = np.interp(np.arange(len(on)), np.flatnonzero(on), h.pitch[on])
        late = _late(row, (guide or {}).get(Path(p).name))
        for i, (a, q, d) in enumerate(row):
            before = row[i - 1] if i and a - row[i - 1][0] - row[i - 1][2] < GAP else None
            after = row[i + 1] if i + 1 < len(row) and row[i + 1][0] - a - d < GAP else None
            j, k = round(a * FINE), round((a + d) * FINE)
            at = np.clip(np.arange(j - PRE, k + POST), 0, len(pitch) - 1)
            away, hard = pitch[at] - q, np.maximum(h.loud[at] - top, -40)
            if np.abs(away[PRE:-POST]).max() > 7:  # the tracker slipped
                continue
            notes.append((n, i, d, q - before[1] if before else np.nan, after[1] - q if after else np.nan, h.loud[j:k].max() - top, late[i], len(at)))
            curves.append(np.stack([away, hard]))
    to.parent.mkdir(exist_ok=True)
    np.savez(to, notes=np.array(notes, "f"), curves=np.concatenate(curves, 1).astype("f"))
    print(f"{len(notes)} notes from {len(paths)} takes in {to}")


def _late(row, meant):
    """How far from the beat each note was, with the phone's own delay taken out; 0 where nobody knows what was meant."""
    out = np.zeros(len(row))
    if not meant:
        return out
    a, m = np.array([r[0] for r in row]), np.array(meant)
    best = min(np.arange(.2, 1.8, .01), key=lambda o: np.minimum(np.abs(a[:, None] - o - m[None]).min(1), .25).sum())
    far = a[:, None] - best - m[None]
    near = far[np.arange(len(a)), np.abs(far).argmin(1)]
    out = np.where(np.abs(near) < .22, near, 0)
    return out - np.median(out)


class Gestures:
    def __init__(self, path=KEPT):
        if not Path(path).is_file():
            raise FileNotFoundError(f"{path}: nobody's humming has been measured on this machine, and Josh's is not in the public repo. Take gestures= out, or measure somebody: paperband gestures FOLDER")
        z = np.load(path)
        self.take, self.place, self.long, self.come, self.go, self.top, self.late, size = z["notes"].T
        ends = np.cumsum(size.astype(int))
        self.curves = [z["curves"][:, e - int(n):e] for e, n in zip(ends, size)]
        self.used = np.zeros(len(self.long))

    def choose(self, line, rng):
        """One moment of his for every note of a line."""
        n, cost, back = len(self.long), None, []
        for j, (_, p, d, _, k) in enumerate(line):
            come = p - line[j - 1][1] if j else np.nan
            go = line[j + 1][1] - p if j + 1 < len(line) else np.nan
            here = 1.6 * np.abs(np.log(np.minimum(d, .95) / self.long)) + self._step(come, self.come) + self._step(go, self.go) + (.08 * np.maximum(-3 - self.top, 0) if k == 2 else 0)
            here = here + .22 * rng.normal(size=n) + .8 * self.used
            if cost is None:
                cost = here
            else:
                same = self.take[:, None] == self.take[None]
                step = np.where(same & (self.place[:, None] == self.place[None] + 1), 0, np.where(same, .55, .9))  # [this note, the one before]
                total = cost[None] + step
                back.append(total.argmin(1))
                cost = total.min(1) + here
        i, out = int(cost.argmin()), []
        for b in reversed([None, *back]):
            out.append(i)
            i = int(b[i]) if b is not None else i
        out = out[::-1]
        self.used *= .8
        self.used[out] += 1
        return out

    @staticmethod
    def _step(want, have):
        if np.isnan(want):
            return np.where(np.isnan(have), 0, 1.4)
        return np.where(np.isnan(have), 1.2, .13 * np.abs(want - np.nan_to_num(have)) + .7 * (np.sign(np.round(want)) != np.sign(np.round(np.nan_to_num(have)))))

    def perform(self, lines, begin, seconds, seed, late=0.0, much=1.0, rubato=.7, soft=-6.0, **rules):
        """Like singer.performance, and the mouth is still that one's: only what the breath and the pitch do is his. much: how far his bends go. rubato: how much of his lateness.
        soft: dB of a word nobody leans on, under one somebody does. On records a line moves 8 to 14 dB; the rules alone moved it 3."""
        rng = np.random.default_rng(seed)
        moved, picks = [], []
        for line in lines:
            got = self.choose(line, rng)
            shift = np.clip([rubato * self.late[i] for i in got], -.05, .07)
            shift = shift - np.mean(shift) * .5
            row = [(a + s, p, d, w, k) for s, (a, p, d, w, k) in zip(shift, line)]
            row = [(a, p, (row[j + 1][0] - a) if j + 1 < len(row) and line[j + 1][0] - line[j][0] - line[j][2] < .02 else d, w, k) for j, (a, p, d, w, k) in enumerate(row)]
            moved.append(row)
            picks.append(got)
        self.moved = moved  # where the notes went, for whoever has to sing along (worded.py)
        b = singer.performance(moved, begin, seconds, seed, late, **rules)
        t = np.arange(len(b.pitch)) / RATE + begin
        pitch, force = b.pitch.copy(), np.zeros(len(t))
        for row, got in zip(moved, picks):
            z = row[-1][0] + row[-1][2]
            on = (t >= row[0][0] + late - .16) & (t < z + late + .16)
            s = t[on] - late
            f, e = np.zeros(len(s)), np.full(len(s), -60.0)
            for j, ((a, p, d, w, k), i) in enumerate(zip(row, got)):
                away, hard = self.curves[i]
                ds = self.long[i]
                lead = begins(word(w))[0] / 1000
                u = s - a
                mine = (u >= (-.12 if not j else 0)) & (u < (d if j + 1 < len(row) else d + .12))
                v = _warp(u[mine], d, ds)
                x = np.clip(v * FINE + PRE, 0, len(away) - 1)
                if j and abs(p - row[j - 1][1]) > 1.2:  # he takes a quarter of a second from one note to another. Into a phone that is charming; over a band the climb is a scoop and the fall a sag, and a listener laughed
                    far = (x - PRE) / FINE
                    x = PRE + FINE * np.where(far < .2, np.interp(far, [0, .04, .2], [.07, .15, .2]), far)
                bend = np.interp(x, np.arange(len(away)), away)
                come, go = (p - row[j - 1][1] if j else np.nan), (row[j + 1][1] - p if j + 1 < len(row) else np.nan)
                bend = bend * _scale(come, self.come[i], v, 0) * _scale(go, self.go[i], ds - v, 1)
                bend = _near(bend, v, ds - v, come, go)
                if j + 1 == len(row):  # as the breath goes, what is measured is mostly the breath
                    bend = bend * np.clip(1 - .7 * (v - ds + .1) / .1, .3, 1)
                f[mine] = p + much * np.clip(bend, -2.6 if not j else -12, 12)
                g = np.interp(x, np.arange(len(hard)), hard) - self.top[i]
                level = (0 if k == 2 else soft * (.75 if d > .3 else 1)) + .35 * np.clip(self.top[i], -8, 2) + (-1.5 if j + 1 == len(row) else 0)
                e[mine] = level + np.clip(g, -30, 0)
                hush = np.interp(u, [-lead - .02, -lead * .5, .015], [0, 1, 0], 0, 0) * (1 - begins(word(w))[1]) * (1 if j else 0)
                e = e - 13 * hush
            sung = np.flatnonzero(f)
            f = gaussian_filter1d(np.interp(np.arange(len(f)), sung, f[sung]), .012 * RATE)
            e = np.where(s < row[0][0] - .02 - begins(word(row[0][3]))[0] / 1000, -60, e)
            e = np.where(s > z + .1, -60, e)
            strength = gaussian_filter1d(10 ** (e / 20), .009 * RATE)
            live = slice(np.flatnonzero(on)[0], np.flatnonzero(on)[-1] + 1)
            pitch[live] = f
            force[live] = np.maximum(force[live], strength)
        return Breath(blur(pitch, .004), np.clip(force, 0, 1.15), b.lips, b.shape, b.head, b.airy)


def _warp(u, d, ds):
    """Where in his note a moment of the new one is: the beginning and the end at the speed he did them, the middle as long as it takes."""
    a, z = min(.16, .4 * ds, .45 * d), min(.14, .32 * ds, .4 * d)
    return np.interp(u, [-.2, 0, a, d - z, d, d + .12], [-.2, 0, a, ds - z, ds, ds + .04])


def _scale(want, have, v, end):
    """His way from one note to the next was some number of semitones; this one is another. Only the part of the bend that is on the way is stretched."""
    if np.isnan(want) or np.isnan(have) or abs(have) < .8:
        k = 1.0 if np.isnan(want) else .5
    else:
        k = np.clip(want / have, -1.7, 1.7)
    near = np.exp(-(np.maximum(v, 0) / (.05 if not end else .035)) ** 2)
    return 1 + (k - 1) * near


def _near(bend, since, left, come, go):
    """Between two notes he may be anywhere on the way. Once he is there he stays near it, and past it he never goes far: a phone hides how far a hum has slid, a band doesn't."""
    ease = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    arriving, leaving = 1 - ease(since, .02, .09), 1 - ease(left, .01, .07)
    out = np.zeros(len(bend))
    for sign in (1, -1):  # how far above the note he may be, then how far below
        free = np.maximum(arriving * (np.isnan(come) or come * sign < -.5), leaving * (go * sign > .5))  # letting go of the last note he often curls up a whole tone: once is a person, every time is a habit
        most = .35 + 12 * free ** 2
        out += sign * most * np.tanh(np.maximum(bend * sign, 0) / most)
    return out


if __name__ == "__main__":
    files, seen, guide = [], set(), {}
    for f in [*sys.argv[1:], take.TAKES]:
        f, _, when = str(f).partition("=")
        guide |= {p.name: [float(q) for q in when.split(",")] for p in Path(f).rglob("*.wav")} if when else {}
        for p in sorted(Path(f).rglob("*.wav")):
            if (key := (p.stat().st_size, p.read_bytes()[-4000:])) not in seen:
                seen.add(key)
                files.append(p)
    learn(files, guide)
