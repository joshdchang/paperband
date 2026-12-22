"""A singer's way with a written tune, learned from other singers.

    singer = Singer.load()
    sung = singer.perform(phrases, seconds, rng)

phrases are lists of (time, midi, seconds, starts a syllable). What comes back
is pitch, loudness and brightness every 5 ms, and when the lips are shut. A
whole phrase is drawn at once: its notes share a temper, and each leans on the
one before. Every number is in singer.npz, written by tools/singers/fit.py.
"""

from dataclasses import dataclass
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.special import ndtr, ndtri
from . import gesture
from .gesture import AT, BEFORE, AFTER, SHAKE, SOME

PATH = Path(__file__).with_name("singer.npz")
HOP = 0.005
# The three private references sing over a known band clock. Two of the clocks
# were measured apart from the voice: vowels fall 31 and 22 ms behind them.
BEHIND = 0.027
SHORT = 0.05  # 1% of 27,000 sung notes are closer together than this


def normal(p):
    return ndtri(p)


def spread(x):
    """The part of the page that widens or narrows a singer's choices."""
    # constant, first, last, up, down, note length, its square, previous length, how it starts
    return x[:, [0, 1, 2, 4, 5, 16, 17, 19, 38, 39, 40, 41, 10, 11]]


def blocks():
    return [AT["pitch"], AT["force"], AT["bright"], AT["shake"], AT["lips"] - 1]


def key(p, j):
    """A place in a tune: the pitch and the steps on either side."""
    return p[j], p[j] - p[j - 1] if j else None, p[j + 1] - p[j] if j + 1 < len(p) else None


@dataclass
class Sung:
    pitch: np.ndarray
    force: np.ndarray
    shine: np.ndarray
    lips: np.ndarray
    starts: list
    notes: list  # per phrase: (vowel onset, end, midi, manner)


class Singer:
    def __init__(self, data):
        self.d = {k: data[k] for k in data}
        self.root = {k: self._root(self.d[k]) for k in ("singer", "phrase", "first", "fresh", "girth_tie")}

    @classmethod
    def load(cls, path=PATH):
        with np.load(path) as f:
            return cls({k: f[k] for k in f.files})

    @staticmethod
    def _root(c):
        v, u = np.linalg.eigh(np.asarray(c, float))
        return u * np.sqrt(np.maximum(v, 0))

    def _noise(self, key, rng):
        return self.root[key] @ rng.standard_normal(len(self.root[key]))

    def someone(self, rng):
        """A singer: habits that hold for every note, and how widely they range."""
        return self._noise("singer", rng), np.exp(self._noise("girth_tie", rng))

    def _row(self, table, i, z):
        return np.interp(ndtr(z), self.d["levels"], table[i])

    def temper(self, places, habits, known, rng):
        """Normal scores for a phrase, given where each note sits in the tune.

        Part of what a singer does at a place in a motif comes back whenever
        the motif does. `known` remembers it through the song. The rest is new
        each time, and each note leans on the one before.
        """
        phrase = habits + self._noise("phrase", rng)
        kept = np.empty(len(phrase))
        for g, b in zip(self.d["again"], blocks()):
            kept[b] = g
        new, old, out = None, None, []
        for where in places:
            new = self._follow(new, rng)
            if where not in known:
                known[where] = self._follow(old, rng)
            old = known[where]
            out.append(np.sqrt(kept) * old + np.sqrt(1 - kept) * new)
        return np.array(out) + phrase

    def _follow(self, last, rng):
        return self._noise("first", rng) if last is None else self.d["carry"] @ last + self._noise("fresh", rng)

    def sing(self, notes, seconds, z, low, high, girth=np.ones(5)):
        """Rows of gesture.NAMES (without lateness) for notes of these lengths."""
        x = gesture.context(notes, seconds, low, high)
        size = np.exp(spread(x) @ self.d["wide"])
        for g, b in zip(girth, blocks()):
            size[:, b] *= g
        y = x @ self.d["mean"] + size * np.stack([self._row(self.d["shape"], i, z[:, i]) for i in range(z.shape[1])], 1)
        for i in np.r_[AT["force"], AT["shake"]]:
            y[:, i] = self._row(self.d["page"], i, y[:, i])
        return x, y

    def _onsets(self, due, lips, rng):
        """When each vowel sounds. Syllables start in a steady place and the vowel waits for the consonant."""
        d = self.d
        lasts, passes = d["late_tie"]
        head, usual = d["late_wait"]
        wait = np.where(lips > 0, lips - head, 0.0) - usual + BEHIND
        hold = np.sqrt(lasts) * rng.standard_normal()
        on, w = [], None
        for i, t in enumerate(due + wait):
            # Notes never change places, so a draw that would swap them is drawn again.
            for _ in range(200):
                new = rng.standard_normal() if w is None else passes * w + np.sqrt(1 - passes**2) * rng.standard_normal()
                e = np.interp(ndtr(hold + np.sqrt(1 - lasts) * new), d["levels"], d["late"]) / 1e3
                if not on or t + e > on[-1] + min(SHORT, 0.5 * (due[i] - due[i - 1])):
                    break
            else:
                e = on[-1] + min(SHORT, 0.5 * (due[i] - due[i - 1])) - t
            w = new
            on.append(t + e)
        return np.array(on)

    def perform(self, phrases, seconds, rng, own=None):
        n = int(np.ceil(seconds / HOP)) + 1
        t = np.arange(n) * HOP
        pitch, force, shine, shut = np.full(n, np.nan), np.zeros(n), np.zeros(n), np.zeros(n)
        every = [e[1] for ph in phrases for e in ph]
        low, high = np.quantile(every, [0.05, 0.95])
        habits, girth = self.someone(rng) if own is None else own
        rate = self.d["rate"][0] + self.d["rate"][1] * rng.standard_normal()
        starts, kept, known = [], [], {}
        for ph in phrases:
            how = [gesture.HOW[rng.choice(5, p=self.d["how"][min(j, 1)] / self.d["how"][min(j, 1)].sum())] if e[3] else None for j, e in enumerate(ph)]
            notes = [(e[1], h) for e, h in zip(ph, how)]
            due = np.array([e[0] for e in ph], float)
            stop = ph[-1][0] + ph[-1][2]
            z = self.temper([key([e[1] for e in ph], j) for j in range(len(ph))], habits, known, rng)
            _, y = self.sing(notes, np.diff(np.r_[due, stop]), z, low, high, girth)
            lips = np.where([h not in (None, "open") for h in how], np.exp(y[:, AT["lips"][0] - 1]), 0.0)
            on = self._onsets(due, lips, rng)
            off = max(stop, on[-1] + SHORT)
            d = np.diff(np.r_[on, off])
            x, y = self.sing(notes, d, z, low, high, girth)
            p, f = y[:, AT["pitch"]] + np.array([e[1] for e in ph])[:, None], y[:, AT["force"]]
            at = [on[j] + gesture.places(d[j]) for j in range(len(on))]
            ends = {}
            for k, j in (("before", 0), ("after", -1)):
                v = y[j]
                q = near(v, k, d[j], x[j])
                tie = np.linalg.cholesky(self.d[k + "_tie"] + 1e-4 * np.eye(len(self.d[k + "_tie"])))
                w = tie @ rng.standard_normal(len(tie))
                ends[k] = q @ self.d[k] + np.array([self._row(self.d[k + "_shape"], i, w[i]) for i in range(len(w))])
            nb, na = len(BEFORE), len(AFTER)
            tk = np.r_[on[0] + BEFORE, np.concatenate(at), off + AFTER]
            pk = np.r_[ends["before"][:nb] + ph[0][1], p.ravel(), ends["after"][:na] + ph[-1][1]]
            fk = np.r_[ends["before"][nb:], f.ravel(), ends["after"][na:]]
            tk, first = np.unique(np.round(tk, 5), return_index=True)
            pk, fk = pk[first], np.maximum(fk[first], 0)
            # Silence on both sides, where the measured lead-in and fall run out.
            tf, fk = np.r_[tk[0] - 0.05, tk, tk[-1] + 0.08], np.r_[0, fk, 0]
            a, b = max(0, int(tf[0] / HOP)), min(n, int(tf[-1] / HOP) + 1)
            if b <= a:
                continue
            s = t[a:b]
            line = PchipInterpolator(tk, pk)(np.clip(s, tk[0], tk[-1]))
            loud = np.maximum(PchipInterpolator(tf, fk)(np.clip(s, tf[0], tf[-1])), 0)
            for j in range(len(on)):
                depth = y[j, AT["shake"] - 0]
                pl = gesture.places(d[j])
                if d[j] > 0.42 and depth.max() > 0:
                    swing = np.interp(s - on[j], np.r_[0.07, pl[SHAKE], d[j] - 0.03], np.r_[0, depth, 0], 0, 0)
                    r = rate + self.d["rate"][2] * rng.standard_normal()
                    line = line + swing * np.sin(2 * np.pi * r * (s - on[j]) + rng.uniform(0, 2 * np.pi))
                if d[j] > 0.6:
                    u = np.clip(np.minimum(s - on[j] - 0.2, on[j] + d[j] - 0.2 - s) / 0.1, 0, 1)
                    line = line + u * drift(*self.d["wander"], len(s), rng)
                    loud = np.maximum(loud + u * drift(*self.d["waver"], len(s), rng), 0)
            glow = np.interp(s, *order(np.concatenate([q[SOME] for q in at]), y[:, AT["bright"]].ravel()))
            for j, h in enumerate(how):
                if h == "hum":
                    shut[a:b] = np.maximum(shut[a:b], np.clip(np.minimum(s - (on[j] - lips[j]), on[j] - s) / 0.012, 0, 1))
            new = loud >= force[a:b]
            pitch[a:b] = np.where(new | np.isnan(pitch[a:b]), line, pitch[a:b])
            shine[a:b] = np.where(new, glow, shine[a:b])
            force[a:b] = np.maximum(force[a:b], loud)
            starts.append(float(on[0] - lips[0]))
            kept.append([(float(on[j]), float(on[j] + d[j]), ph[j][1], how[j]) for j in range(len(on))])
        ok = ~np.isnan(pitch)
        pitch = np.interp(np.arange(n), np.flatnonzero(ok), pitch[ok])
        return Sung(pitch, force, shine, shut, starts, kept)


def order(x, y):
    i = np.argsort(x, kind="stable")
    return x[i], y[i]


def drift(amount, last, n, rng):
    """A slow wander that forgets itself after `last` seconds."""
    k = np.exp(-HOP / last)
    e = rng.standard_normal(n) * amount * np.sqrt(1 - k * k)
    out, v = np.empty(n), amount * rng.standard_normal()
    for i in range(n):
        v = k * v + e[i]
        out[i] = v
    return out


def near(v, side, seconds, x):
    """The part of the edge note its lead-in or fall depends on."""
    p, f = v[AT["pitch"]], v[AT["force"]]
    ends = [p[0], p[1], p[3], f[0], f[1], f[3]] if side == "before" else [p[13], p[12], p[10], f[13], f[12], f[10]]
    how = x[-11:-6] if side == "before" else []
    return np.r_[1, ends, np.log(max(seconds, 0.05)), how]
