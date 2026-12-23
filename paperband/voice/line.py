"""A line said whole, and its timing bent on to a tune. One mouth: whisper, voice, or both at once, and any number of made-up people saying the same words.

    who = line.Line("ðˈA kˈAm nˈIn mˈIlz".split(), "af_nicole")           a small free speech model says it (whisper.py has the model)
    begin, breath, voice = who.on([(t, how long), ..], [(t, midi), ..])    one (t, how long) for each word, and every note; begin is when the arrays start. A whisper, and a trace of voice made for it
    begin, sound = who.sung(the same)                                       the person's own throat on the notes. For anything louder than a trace: twenty-eight made voices were heard as "one enormous metallic voice"

Words made one at a time and laid on the beat were heard as "assembled from separate takes", "clipped, oddly joined", and a hum under a whisper as a second person talking. Here nothing is cut: what the mouth does in the whole line is
stretched where its vowels are, its consonants keep their length, and new breath and new voice go through it. Where the vowels are is found by laying the line against the same words said one by one (or against somebody else's line)."""
from functools import lru_cache

import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, istft, sosfiltfilt, stft

from .. import BUILD, SR
from ..person import vocal
from .whisper import HOP, WIN, spoken

RATE = SR // HOP
F = np.fft.rfftfreq(WIN, 1 / SR)


@lru_cache(None)
def speech(letters, who, speed):
    """What the model said, kept in build/lines."""
    kept = BUILD / "lines" / f"{who}-{speed}-{'_'.join(f'{ord(c):x}' for c in letters)[:180]}.npy"
    if not kept.exists():
        kept.parent.mkdir(parents=True, exist_ok=True)
        x = spoken(letters, speed, who).astype("f")
        on = np.flatnonzero(np.abs(x) > np.abs(x).max() * .02)
        np.save(kept, x[max(0, on[0] - 1200): on[-1] + 3600])
    return np.load(kept)


@lru_cache(None)
def mouth(letters, who, speed):
    """(log of the mouth's shape at each moment, how much voice was in it). 400 moments a second."""
    Z = stft(speech(letters, who, speed), SR, nperseg=WIN, noverlap=WIN - HOP)[2]
    c = np.fft.irfft(np.log(np.abs(Z) + 1e-6), axis=0)
    q = np.arange(len(c))
    c *= np.clip((140 - np.minimum(q, len(c) - q)) / 50, 0, 1)[:, None]
    loud = np.abs(Z) ** 2
    return np.fft.rfft(c, axis=0).real, loud[F < 900].sum(0) / (loud.sum(0) + 1e-12)


def features(shape):
    """What a vowel or a consonant is, whoever says it: 18 bands every 10 ms, without how loud."""
    edges = np.geomspace(180, 9000, 19)
    y = np.stack([shape[(F >= a) & (F < max(b, a + 60))].mean(0) for a, b in zip(edges, edges[1:])])[:, ::4]
    level = np.clip(y.mean(0) - y.mean(0).max() + 5, -3, 5)
    y = y - y.mean(0)
    y = y - y.mean(1, keepdims=True)
    return np.vstack([y, level[None]]) / (y.std() + 1e-9)


@njit(cache=True)
def _ways(cost):
    n, m = cost.shape
    D, way = np.full((n + 1, m + 1), 1e18), np.zeros((n, m), np.int8)
    D[0, 0] = 0
    for i in range(n):
        for j in range(m):
            here, k = D[i, j], 0
            if D[i, j + 1] + .4 * cost[i, j] < here:
                here, k = D[i, j + 1] + .4 * cost[i, j], 1
            if D[i + 1, j] + .4 * cost[i, j] < here:
                here, k = D[i + 1, j] + .4 * cost[i, j], 2
            way[i, j] = k
            D[i + 1, j + 1] = here + cost[i, j]
    return way


def match(a, b):
    """For every 10 ms of a, the place in b."""
    A, B = features(a), features(b)
    cost = np.sqrt(((A[:, :, None] - B[:, None]) ** 2).sum(0))
    way = _ways(cost)
    n, m = cost.shape
    i, j, at = n - 1, m - 1, np.zeros(n)
    while i >= 0 and j >= 0:
        at[i] = j
        k = way[i, j]
        i, j = i - (k != 2), j - (k != 1)
    return at / 100


def onset(x):
    """Where the vowel of one word begins."""
    v = sosfiltfilt(butter(2, [150, 900], fs=SR, btype="bandpass", output="sos"), x)
    v = np.sqrt((v[: len(v) // 240 * 240].reshape(-1, 240) ** 2).mean(1))
    return int(np.argmax(v > v.max() * .5)) * 240 / SR


class Line:
    def __init__(self, words, who="af_nicole", speed=.8, model="af_nicole"):
        self.words, self.key = tuple(words), (" ".join(words) + ".", who, speed)
        self.shape, self.open = mouth(*self.key)
        self.vowels = self._vowels(who, speed, model)

    def _vowels(self, who, speed, model):
        return _vowels(self.words, who, speed, model)

    def easy(self, when, notes, firm):
        """The same words and notes with only the firm ones held to the beat; the others fall between them where the speaker put them. Every word nailed to its place is a machine, and sounds it."""
        v, hold = self.vowels, [i for i, f in enumerate(firm) if f] or [0]
        t = [q[0] for q in when]
        new = [t[i] if i in hold or i < hold[0] or i > hold[-1] else float(np.interp(v[i], [v[k] for k in hold], [t[k] for k in hold])) for i in range(len(t))]
        for i in reversed(range(hold[0])):  # a run up to the first of them goes at the speed of talk, or of the notes if they are quicker
            new[i] = max(t[i], new[i + 1] - (v[i + 1] - v[i]) * 1.15)
        ends = [min(a + d, new[i + 1]) if i + 1 < len(new) and a + d > t[i + 1] - .16 else a + d for i, (a, d) in enumerate(when)]
        moved = lambda x: x + new[k] - t[k] if (k := int(np.searchsorted(t, x + 1e-6)) - 1) >= 0 else x
        return [(a, max(.08, z - a)) for a, z in zip(new, ends)], [(moved(x), p) for x, p in notes]

    def sung(self, when, notes, seed=1, size=1.0, off=0.0, loose=1.0):
        """(begin, sound): the voice that said it, its own throat and its own consonants, on these notes. Best within a fifth of where that person talks (af and bf about 56, am and bm about 45)."""
        begin, u, at, gain = self._times(when)
        letters, who, speed = self.key
        y, p, m, usual, raw = _throat(letters, who, speed)
        n = int(len(u) / RATE * vocal.GRID)
        t = begin + np.arange(n) / vocal.GRID
        src = np.interp(t, u, at / RATE)
        there = np.interp(src * vocal.GRID, np.arange(len(p)), p)
        rng = np.random.default_rng(seed)
        goal = self._pitch(t, notes, rng, off, loose) + .3 * np.clip(there - np.interp(src * vocal.GRID, np.arange(len(p)), usual), -1, 1)
        x = vocal.move(y, raw, goal - there, src, size, m)
        g = np.interp(np.arange(len(x)) / SR + begin, u, gain)
        x = (x * g).astype("f")
        k = min(len(x) // 3, round(.03 * SR))
        x[:k] *= np.linspace(0, 1, k, dtype="f")
        x[-k:] *= np.linspace(1, 0, k, dtype="f")
        return begin, x

    def _times(self, when):
        v, L = self.vowels, self.shape.shape[1] / RATE
        t, end = [q[0] for q in when], [q[0] + q[1] for q in when]
        bare = [w.lstrip("ˈˌ")[0] in "AIOWQYiuæɑɔəɐɛɜɪʊʌ" for w in self.words]  # the model puts a puff of breath and a stop in front of a vowel: "a stray S or T", "little catches before words"
        run = .012 if bare[0] else .22
        src, tgt = [v[0] - min(v[0], run)], [t[0] - min(v[0], run)]
        quiet = []
        for i in range(len(v)):
            last = i == len(v) - 1
            stop = L if last else v[i + 1]
            skip = 0 if last or not bare[i + 1] else min(.13, .35 * (stop - v[i]))  # left out, so that one vowel runs into the next
            stop -= skip
            before = 0 if last or skip else min(.15, .5 * (stop - v[i]))  # the next word's consonants, at their own pace
            part = stop - before - v[i]
            room = (max(end[i], t[i] + min(part, .5)) if last else t[i + 1] - (.035 if skip else min(before, .5 * (t[i + 1] - t[i])))) - t[i]
            rest = 0
            if not last and room - (end[i] - t[i]) > .16:
                rest = room - max(end[i] - t[i], min(part, .16))
                room -= rest
            coda = min(.12, .4 * part, .4 * room)
            src += [v[i], v[i] + part - coda, v[i] + part]
            tgt += [t[i], t[i] + room - coda, t[i] + room]
            if rest:
                quiet.append((t[i] + room, t[i] + room + rest))
                src.append(v[i] + part + 1e-4)
                tgt.append(t[i] + room + rest)
            if skip:
                src.append(v[i + 1] - .02)
                tgt.append(tgt[-1] + .012)
        tgt = list(np.maximum.accumulate(tgt))
        begin, n = tgt[0], round((tgt[-1] - tgt[0]) * RATE)
        u = begin + np.arange(n) / RATE
        at = np.clip(np.interp(u, tgt, src) * RATE, 0, self.shape.shape[1] - 1.001)
        gain = np.ones(n)
        for a, z in quiet:
            gain *= 1 - np.clip((u - a) / .05, 0, 1) * np.clip((z - u) / .03, 0, 1)
        return begin, u, at, gain

    def on(self, when, notes, seed=1, size=1.0, off=0.0, hushed=1.0, loose=1.0):
        """(begin, breath, voice). size: 1.05 is a longer throat. off: cents he sits from the note."""
        begin, u, at, gain = self._times(when)
        n = len(u)
        i, w = at.astype(int), at % 1
        shape, open_ = self.shape[:, i] * (1 - w) + self.shape[:, i + 1] * w, self.open[i] * (1 - w) + self.open[i + 1] * w
        if size != 1:
            k = np.clip(np.arange(len(F)) * size, 0, len(F) - 1.001)
            j, w = k.astype(int), (k % 1)[:, None]
            shape = shape[j] * (1 - w) + shape[j + 1] * w
        env = np.exp(shape) * gain * np.clip((u - begin) / (.05 if self.words[0].lstrip("ˈˌ")[0] in "AIOWQYiuæɑɔəɐɛɜɪʊʌ" else .02), 0, 1) * np.clip((u[-1] - u) / .05, 0, 1)
        rng, N = np.random.default_rng(seed), n * HOP
        through = lambda x, e: istft(stft(x, SR, nperseg=WIN, noverlap=WIN - HOP)[2][:, :n] * e, SR, nperseg=WIN, noverlap=WIN - HOP)[1]
        tilt = np.clip((F / 500.) ** .7, .12, 3.2)[:, None] ** (open_[None] * hushed)
        air = rng.standard_normal(N)
        breath = np.stack([through(air + .3 * rng.standard_normal(N), env * tilt) for _ in range(2)], 1).astype("f")
        return begin, breath, through(self._pulse(begin + np.arange(N) / SR, notes, rng, off, loose), env * np.clip((open_ - .3) / .3, 0, 1)).astype("f")

    @staticmethod
    def _pitch(t, notes, rng, off, loose):
        knots = np.arange(t[0], t[-1] + .2, .06)
        slow = np.convolve(rng.normal(0, 1, len(knots) + 8), np.ones(9) / 3, "valid")
        pitch = notes[0][1] + off / 100 + np.interp(t, knots, .05 * loose * slow + rng.normal(0, .05 * loose, len(knots)))
        for (_, a), (when, b) in zip(notes, notes[1:]):
            pitch = pitch + (b - a) * np.clip((t - when + .04) / .055, 0, 1)
        for when, _ in notes[:1]:
            pitch = pitch - .5 * loose * np.exp(-np.maximum(t - when + .05, 0) / .05)
        return pitch

    def _pulse(self, t, notes, rng, off, loose):
        hz = 440 * 2 ** ((self._pitch(t, notes, rng, off, loose) - 69) / 12)
        turn = 2 * np.pi * np.cumsum(hz) / SR
        return sum(np.cos(h * turn) * np.clip((7000 - h * hz) / 2000, 0, 1) for h in range(1, int(7000 / hz.min()) + 1)) / np.sqrt(SR / 2 / hz.mean())


@lru_cache(None)
def _throat(letters, who, speed):
    """(sound, pitch without holes, marks, the pitch he was wandering about, pitch as it is)"""
    y = speech(letters, who, speed)
    p = vocal.pitch(y)
    ok = np.isfinite(p)
    whole = np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok])
    return y, whole, vocal.marks(y, p), gaussian_filter1d(whole, 30), p


@lru_cache(None)
def _vowels(words, who, speed, model):
    letters = " ".join(words) + "."
    if who != model:
        at, theirs = match(mouth(letters, model, speed)[0], mouth(letters, who, speed)[0]), _vowels(words, model, speed, model)
        got = [float(at[min(len(at) - 1, round(v * 100))]) for v in theirs]
    else:
        clips = [speech(w + ".", who, speed) for w in words]
        clips = [x[max(0, 1200 - 480): len(x) - 2400] for x in clips]
        where, place = [], 0.0
        for x in clips:
            where.append(place + onset(x))
            place += len(x) / SR
        joined = np.concatenate(clips)
        Z = stft(joined, SR, nperseg=WIN, noverlap=WIN - HOP)[2]
        c = np.fft.irfft(np.log(np.abs(Z) + 1e-6), axis=0)
        q = np.arange(len(c))
        c *= np.clip((140 - np.minimum(q, len(c) - q)) / 50, 0, 1)[:, None]
        at = match(np.fft.rfft(c, axis=0).real, mouth(letters, who, speed)[0])
        got = [float(at[min(len(at) - 1, round(v * 100))]) for v in where]
    for i in range(1, len(got)):
        got[i] = max(got[i], got[i - 1] + .07)
    return got
