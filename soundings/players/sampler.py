"""Turning found sounds into instruments. Nothing here makes a sound of its own: every sample that comes out went in through a microphone.

take(...)       cut one moment out of a recording, find its note, clean it, even its level
Keys(...)       play takes across a keyboard; long notes are sustained from the recording's own steady part, never a loop of one cycle
hits(...)       one-shots on the beat: takes in rotation, harder means brighter
slices(...)     a real performance (a sprinkler, a mower, feet) cut at its own strokes and laid on the song's grid
ring(...)       any noise at all heard through a set of strings tuned to the chord: a playground that hums the harmony, a sprinkler that ticks in chords
drive_by(...)   a sound moved past a listener with real distance, delay and Doppler
bend(...)       tape speed drawn by hand"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt

from .. import SR, ledger
from ..find.cast import moments, pitch
from ..sound import db, render_voice, trim
from .field import whole

HZ = lambda m: 440 * 2 ** ((np.asarray(m, "d") - 69) / 12)


def pass_(x, lo=None, hi=None, order=2, both_ways=False):
    kind = "bandpass" if lo and hi else "highpass" if lo else "lowpass"
    sos = butter(order, [lo, hi] if lo and hi else lo or hi, fs=SR, btype=kind, output="sos")
    return (sosfiltfilt if both_ways else sosfilt)(sos, x, axis=0).astype("f")


def loud(x, part=.35):
    """Level of the loudest third, dB."""
    e = (x[: len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1) if x.ndim == 1 else (x[: len(x) // 480 * 480].reshape(-1, 960) ** 2).mean(1)
    if not len(e):
        return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    return 10 * np.log10(np.sort(e)[-max(1, int(len(e) * part)):].mean() + 1e-12)


@dataclass
class Take:
    x: np.ndarray  # (n, 2)
    root: float  # midi, 0 if it has no note
    hold: tuple = None  # (from, to) in samples: the steady part a long note is made from

    def __hash__(self):
        return id(self)


@lru_cache(None)
def take(name, start, long, root=None, hold=None, lo=None, hi=None, fade=.02, level=-20., gate=0.0):
    """root: the note it makes, or None to find it. hold: (from, to) seconds inside the take. lo, hi: hertz to keep. gate: dB under its peak where the
    recording's own background is turned down, so room noise does not pile up when many are played."""
    x = whole(name)[int(start * SR): int((start + long) * SR)].copy()
    if lo or hi:
        x = pass_(x, lo, hi)
    if gate:
        e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(960) / 960, "same") + 1e-12)
        g = np.clip((20 * np.log10(e / e.max()) + gate) / 10 + 1, .02, 1)
        x *= np.convolve(g, np.hanning(1920) / np.hanning(1920).sum(), "same").astype("f")[:, None]
    x = trim(x, .0015, fade)
    x *= np.float32(db(level - loud(x)))
    if root is None:
        a = int(.03 * SR)
        root = pitch(x[a: a + int(.35 * SR)].mean(1))[0]
    return Take(x, root, tuple(int(q * SR) for q in hold) if hold else None)


def longer(x, a, b, need, rng):
    """Keep a sound going from its own steady part: pieces taken from different places, each slid until it lines up with what came before."""
    out, cross, reach = x[:b].copy(), 1800, 700
    m = x.mean(1)
    room_ = b - a
    piece = max(cross * 2 + reach, int(room_ * .6))
    while len(out) < need:
        s = a + int(rng.integers(0, max(1, room_ - piece - reach)))
        tail = out[-cross:].mean(1)
        search = m[s: s + cross + reach]
        c = np.correlate(search, tail, "valid")
        s += int(np.argmax(c))
        w = np.sin(np.linspace(0, np.pi / 2, cross, dtype="f"))[:, None] ** 2
        new = x[s: s + piece]
        out[-cross:] = out[-cross:] * (1 - w) + new[:cross] * w
        out = np.concatenate([out, new[cross:]])
    return out[:need]


class Keys:
    def __init__(self, takes, attack=.002, release=.12, rings=False, tilt=9., detune=.04, name="found", fall=0.0):
        """rings: a note keeps ringing after it is let go, as a bell does. tilt: dB of brightness between the softest and the hardest."""
        self.takes, self.attack, self.release, self.rings, self.tilt, self.detune, self.name, self.fall = takes, attack, release, rings, tilt, detune, name, fall

    def play(self, notes, seconds, seed=0, spread=.0, glide=0.0, curve=None):
        """notes: [(seconds, midi, long, how hard 0-1)] or with a fifth entry, pan. spread: how far notes scatter left and right. glide: semitones a note
        starts off its pitch and slides in from. curve: f(t in note, midi, long) -> semitones, for anything stranger. fall: seconds for a held note to die away (0: it stays)."""
        out, rng, last = np.zeros((round(seconds * SR), 2), "f"), np.random.default_rng(seed), None
        for row in sorted(notes):
            t, m, d, hard = row[:4]
            pan = row[4] if len(row) > 4 else rng.uniform(-spread, spread)
            ledger.note(self.name, t, m, d)
            near = sorted(self.takes, key=lambda q: abs(q.root - m) + (3 if q is last else 0) + rng.uniform(0, .6))
            q = last = near[0]
            shift = m - q.root + rng.normal(0, self.detune)
            ratio = 2 ** (shift / 12)
            n = int((d + self.release) * SR) if not self.rings else int(len(q.x) / ratio)
            src = q.x
            if q.hold and n * ratio > q.hold[1] - 100:
                src = longer(q.x, *q.hold, int(n * ratio * 1.02) + 4000, rng)
            n = min(n, int(len(src) / ratio) - 8)
            if n < 200:
                continue
            step = 96
            u = np.arange(n // step + 3) * step / SR
            bent = np.zeros(len(u))
            if glide:
                bent += -glide * np.exp(-u / .045)
            if curve:
                bent += np.array([curve(v, m, d) for v in u])
            ctl = np.stack([ratio * 2 ** (bent / 12), np.ones(len(u))], 1)
            src = src[: int(n * ratio * 1.1 * 2 ** (max(glide, 0) / 12)) + 2000] if not curve else src  # only what this note needs
            if ratio > 1.3:
                src = pass_(src, hi=min(20000, 21000 / ratio), order=4)
            y = np.stack([render_voice(src[:, c], ctl, step, n, 0.0) for c in (0, 1)], 1)
            if self.tilt and hard < .95:  # softer is darker
                k = np.clip((1 - hard) * self.tilt / 14, 0, .9)
                y = y * (1 - k) + pass_(y, hi=900 + 3500 * hard, order=1) * k
            if self.fall:
                y = y * np.exp(-6.9 * np.arange(n) / SR / self.fall).astype("f")[:, None]
            y = trim(y, self.attack, min(self.release, n / SR * .9) if not self.rings else .05)
            place(out, y * np.float32(db(26 * np.log10(max(hard, .03)))), t, pan)
        return out


def place(out, y, t, pan=0.0):
    i = round(t * SR)
    a, b = max(-i, 0), min(len(out) - i, len(y))
    if b > a:
        out[i + a: i + b] += y[a:b] * np.sqrt([1 - pan, 1 + pan]).astype("f")


def hits(events, kit, seconds, seed=0, tilt=8.):
    """events: [(seconds, what, how hard)] or with a fourth entry, pan. kit: {what: [takes]} or {what: ([takes], semitones, pan)}."""
    out, rng, last = {k: np.zeros((round(seconds * SR), 2), "f") for k in kit}, np.random.default_rng(seed), {}
    for row in events:
        t, what, hard = row[:3]
        bank, semis, pan = kit[what] if isinstance(kit[what], tuple) else (kit[what], 0, 0)
        pan = row[3] if len(row) > 3 else pan
        pick = [i for i in range(len(bank)) if i != last.get(what) or len(bank) == 1]
        i = last[what] = int(rng.choice(pick))
        y = tuned(bank[i], round(semis + rng.normal(0, .25), 2))
        if hard < .95:
            k = np.clip((1 - hard) * tilt / 14, 0, .85)
            y = y * (1 - k) + pass_(y[: SR], hi=700 + 5000 * hard, order=1)[: len(y)] * k if len(y) <= SR else y
        place(out[what], y * np.float32(db(24 * np.log10(max(hard, .03)))), t, pan)
    return out


@lru_cache(4096)
def tuned(q, semis):
    if abs(semis) < .01:
        return q.x
    r = 2 ** (semis / 12)
    n = int(len(q.x) / r) - 4
    ctl = np.repeat([[r, 1.0]], n // 480 + 3, 0)
    return np.stack([render_voice(q.x[:, c], ctl, 480, n, 0.0) for c in (0, 1)], 1)


def strokes(name, begin, end, lo=1500, near=.05, sure=97.):
    """Where a noisy recording's strokes are, in seconds: a jump in its upper half, no two closer than near."""
    x = pass_(whole(name)[int(begin * SR): int(end * SR)].mean(1), lo=lo, order=3)
    e = np.sqrt((x[: len(x) // 48 * 48].reshape(-1, 48) ** 2).mean(1))
    d = np.convolve(np.maximum(np.diff(np.log(np.convolve(e, np.ones(5) / 5, "same") + 1e-5)), 0), np.hanning(9), "same")
    w = int(near * 1000)
    top = np.percentile(d, sure)
    return [begin + i / 1000 for i in range(w, len(d) - w) if d[i] > top and d[i] == d[i - w: i + w + 1].max()]


def ring(x, spans, seconds, decay=1.4, partials=7, slope=5.0, spread=6., seed=0, wide=1.0):
    """x heard through strings tuned to a chord. spans: [(from s, to s, [midi, ...])]. slope: dB each partial loses to the one before.
    spread: cents the two ears and the partials disagree by, which is what makes it a crowd and not an organ."""
    rng, out = np.random.default_rng(seed), np.zeros((round(seconds * SR), 2), "f")
    n = int(decay * 1.15 * SR)
    t = np.arange(n) / SR
    made = {}
    for a, z, notes in spans:
        key = tuple(notes)
        if key not in made:
            ir = np.zeros((n, 2))
            for m in notes:
                for k in range(1, partials + 1):
                    f = HZ(m) * k
                    if f > 9000:
                        break
                    for c in (0, 1):
                        for _ in range(2):
                            ff = f * 2 ** (rng.normal(0, spread) / 1200)
                            ir[:, c] += db(-slope * (k - 1)) * np.exp(-6.9 * t / (decay * (1 - .07 * k))) * np.sin(2 * np.pi * ff * t + rng.uniform(0, 6.28))
            made[key] = (ir / np.sqrt((ir ** 2).sum(0)).max()).astype("f")
        i, j = max(0, int(a * SR)), min(len(x), int(z * SR))
        if j - i < 500:
            continue
        s = trim(x[i:j], .01, .03)
        y = np.stack([fftconvolve(s[:, c] * (1 + wide) / 2 + s[:, 1 - c] * (1 - wide) / 2, made[key][:, c]) for c in (0, 1)], 1).astype("f")
        place(out, y, i / SR)
    return out


def drive_by(x, path, near=2.0, dull=26.0):
    """x moves along path(t) -> (metres to the right, metres in front). The delay is the real one, so passing makes a real Doppler drop.
    near: closer than this it gets no louder. dull: metres at which the air and the houses have taken most of the top off."""
    n = len(x)
    k = np.arange(0, n + 480, 480)
    P = np.array([path(i / SR) for i in k], "d")
    full = np.interp(np.arange(n), k, np.hypot(P[:, 0], P[:, 1]))
    pan = np.interp(np.arange(n), k, np.clip(P[:, 0] / np.maximum(np.hypot(P[:, 0], P[:, 1]), 1), -1, 1) * .8)
    where = np.arange(n) - (full - full.min()) / 343 * SR
    m = x.mean(1) if x.ndim == 2 else x
    y = np.interp(where, np.arange(n), m, left=0, right=0)
    far = np.clip(full / dull, 0, 1.4) / 1.4
    soft = pass_(y.astype("f"), hi=1300, order=1)
    y = (y * (1 - far) + soft * far) * near / np.maximum(full, near)
    return np.stack([y * np.sqrt(1 - pan), y * np.sqrt(1 + pan)], 1).astype("f")


def bend(x, points):
    """points: [(seconds of output, semitones)], straight between them."""
    t, s = np.array([p[0] for p in points]), np.array([p[1] for p in points])
    n = int(t[-1] * SR)
    speed = 2 ** (np.interp(np.arange(n) / SR, t, s) / 12)
    at = np.concatenate([[0], np.cumsum(speed)[:-1]])
    return np.stack([np.interp(at, np.arange(len(x)), c, right=0) for c in x.T], 1).astype("f")
