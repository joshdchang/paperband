"""An instrument that only knows recordings, one channel at a time.

mono, cut, bend   a recording, a piece of it, and that piece faster or slower
Tape              a held recording as a keyboard. Each key plays the recording itself, sped up or slowed down, so every note keeps the wobble of the
                  real thing and no two notes start at the same place on the tape
tuned             a clang with the wrong overtones taken out, so that it is a note
chords            noise that is let through only at the notes of the chord

sampler.py is the other way to do this: one struck sound per note, with rotation. This one is for things that hold."""
from functools import lru_cache

import numpy as np
import soxr
from scipy.signal import butter, istft, sosfiltfilt, stft

from .. import BUILD, SR
from .field import whole


@lru_cache(None)
def mono(name):
    """One recording as one channel. Most old film sound has only one."""
    return whole(name).mean(1)


def edge(x, a=.002, z=.01):
    n, m = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(z * SR))
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n, endpoint=False)
    x[len(x) - m:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, m))
    return x


def sos(lo=None, hi=None, order=2):
    if lo and hi:
        return butter(order, [lo, hi], fs=SR, btype="bandpass", output="sos")
    return butter(order, lo or hi, fs=SR, btype="highpass" if lo else "lowpass", output="sos")


def passband(x, lo=None, hi=None, order=2):
    return sosfiltfilt(sos(lo, hi, order), x, axis=0).astype("f")


def cut(name, begin, long, lo=None, hi=None, a=.002, z=.02, peak=1.0):
    x = mono(name)[int(begin * SR): int((begin + long) * SR)]
    x = passband(x, lo, hi) if lo or hi else x
    x = edge(x - x.mean(), a, z)
    return (x * peak / (np.abs(x).max() + 1e-9)).astype("f")


def bend(x, semis):
    """Played faster or slower, like tape."""
    if not semis:
        return x
    r = 2 ** (semis / 12)
    return soxr.resample(x, SR * r, SR, quality="HQ").astype("f")


def endless(x, seconds, seed=0, grain=.9, join=.16):
    """A steady stretch made as long as we like: pieces of it laid end to end where the waves line up, so the joins do not beat."""
    rng, n, g, j = np.random.default_rng(seed), int(seconds * SR), int(grain * SR), int(join * SR)
    g = min(g, int(len(x) * .7))
    out = np.zeros(n + g, "f")
    out[:g] = x[:g] if len(x) >= g else x
    at = g - j
    fade = np.sqrt(np.linspace(0, 1, j, dtype="f"))
    last = 0
    while at + g < len(out):
        tail = out[at: at + j]
        probe = tail[: 2400]
        for _ in range(6):
            k = int(rng.integers(0, max(1, len(x) - g - 1200)))
            if abs(k - last) > SR // 8:
                break
        last = k
        near = np.correlate(x[k: k + 1200 + len(probe)], probe, "valid")  # slide up to 25 ms until the waves agree
        k += int(np.argmax(near))
        new = x[k: k + g].copy()
        same = float((new[:j] * tail).sum() / (np.sqrt((new[:j] ** 2).sum() * (tail ** 2).sum()) + 1e-9))
        up, down = fade, fade[::-1]
        norm = 1 / np.sqrt(up ** 2 + down ** 2 + 2 * max(0, same) * up * down)
        out[at: at + j] = (tail * down + new[:j] * up) * norm
        out[at + j: at + g] = new[j:]
        at += g - j
    return out[:n]


class Tape:
    def __init__(self, name, begin, end, root, lo=None, hi=None, start=None, seconds=9.0, seed=0):
        """begin..end: the steady part. start: where the recording begins to speak, used for the attack. root: its note, in midi, with cents as a fraction."""
        self.args, self.root, self.start = (name, begin, end, lo, hi), root, start
        self.seconds, self.seed = seconds, seed

    @lru_cache(None)
    def key(self, midi):
        """One key, made once and kept on disk."""
        import hashlib
        import inspect
        mark = hashlib.sha1(repr((self.args, self.root, self.seconds, self.seed, getattr(self, "chord", None), inspect.getsource(type(self).press), inspect.getsource(endless))).encode()).hexdigest()[:10]
        p = BUILD / f"keys/{self.args[0]}-{mark}-{midi}.npy"
        if p.exists():
            return np.load(p)
        y = self.press(midi).astype("f")
        p.parent.mkdir(parents=True, exist_ok=True)
        new = p.with_suffix(f".{np.random.default_rng().integers(1 << 40)}.npy")
        np.save(new, y)
        new.replace(p)
        return y

    def press(self, midi):
        name, a, z, lo, hi = self.args
        x = mono(name)[int(a * SR): int(z * SR)]
        x = passband(x, lo, hi) if lo or hi else x
        x = endless(x / (x.std() + 1e-9), min(self.seconds * 2 ** ((midi - self.root) / 12) + 1, 40), self.seed + int(midi * 10))
        y = bend(x, midi - self.root)
        return y / (y.std() + 1e-9)

    @lru_cache(None)
    def speak(self, midi):
        if self.start is None:
            return None
        name, a, z, lo, hi = self.args
        ref = mono(name)[int(a * SR): int(z * SR)].std()
        x = mono(name)[int(self.start * SR): int((self.start + .5) * SR)]
        x = passband(x, lo, hi) if lo or hi else x
        return bend(x / (ref + 1e-9), midi - self.root)

    def note(self, midi, long, hard=.7, rng=None, attack=.03, release=.12, wobble=0.0):
        rng = rng or np.random.default_rng(0)
        k = self.key(round(float(midi), 2))
        n = int((long + release) * SR)
        at = int(rng.integers(0, max(1, len(k) - n - 1))) if len(k) > n + 1 else 0
        y = k[at: at + n].copy()
        y = np.pad(y, (0, n - len(y)))
        s = self.speak(round(float(midi), 2))
        if s is not None:  # the first instant is the real start of the recording
            m, j = min(len(s), n, int(.16 * SR)), int(.09 * SR)
            if m > j:
                w = np.ones(n, "f")
                w[: m - j], w[m - j: m] = 0, np.linspace(0, 1, j)
                y = y * np.sqrt(w)
                v = s[:m].copy()
                v[m - j:] *= np.sqrt(np.linspace(1, 0, j))
                y[:m] += v
        e = np.ones(n, "f")
        a, r = max(48, int(attack * SR)), max(48, int(release * SR))
        a = min(a, n // 2)
        e[:a] = .5 - .5 * np.cos(np.linspace(0, np.pi, a))
        r = min(r, n - a)
        e[n - r:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, r))
        return y * e * hard

    def play(self, notes, total, seed=0, pan=0.0, spread=0.0, **how):
        """notes: [(seconds, midi, seconds long, how hard)] -> (samples, 2)"""
        out, rng = np.zeros((total, 2), "f"), np.random.default_rng(seed)
        for t, m, d, h in notes:
            y = self.note(m, d, h, rng, **how)
            i = int(t * SR)
            if i < 0:
                y, i = y[-i:], 0
            y = y[: max(0, total - i)]
            p = np.clip(pan + (rng.uniform(-1, 1) * spread), -1, 1)
            out[i: i + len(y)] += y[:, None] * np.sqrt([(1 - p) / 2, (1 + p) / 2]).astype("f") * 1.414
        return out


def tuned(x, root, keep=.012, width=28, floor=.02, tilt=0.0, partials=24, stretch=0.0):
    """A struck thing becomes a note: past the first few milliseconds, only what lies on the note's own overtones is let through.
    root: midi of the partial to call the note. keep: seconds of the untouched knock. width: cents either side that count as the overtone."""
    f0 = 440 * 2 ** ((root - 69) / 12)
    N, H = 4096, 512
    pad = np.pad(x, (N, N))
    f, _, Z = stft(pad, SR, nperseg=N, noverlap=N - H)
    mask = np.full(len(f), floor)
    for k in range(1, partials + 1):
        c = f0 * k * (1 + stretch * k * k)
        w = max(c * (2 ** (width / 1200) - 1), SR / N * .9)
        mask = np.maximum(mask, np.exp(-.5 * ((f - c) / w) ** 2) * k ** -tilt)
    _, y = istft(Z * mask[:, None], SR, nperseg=N, noverlap=N - H)
    y = y[N: N + len(x)]
    y = np.pad(y, (0, len(x) - len(y)))
    k, j = int(keep * SR), int(.01 * SR)
    w = np.zeros(len(x))
    w[:k] = 1
    w[k: k + j] = np.linspace(1, 0, min(j, len(x) - k))[: len(w[k: k + j])]
    return (x * w + y * (1 - w * .6)).astype("f")


def teeth(freqs, midis, narrow=14, top=3200, tilt=.9, stretch=(1, 2, 3, 4, 5, 6)):
    """How much of each frequency gets through for these notes. narrow: cents."""
    g = np.zeros(len(freqs))
    for m in midis:
        f0 = 440 * 2 ** ((m - 69) / 12)
        for k in stretch:
            c = f0 * k
            if c > top:
                break
            w = max(c * (2 ** (narrow / 1200) - 1), .7)
            g += k ** -tilt / (1 + ((freqs - c) / w) ** 2)
    return g


def chords(noise, plan, total, narrow=14, top=3200, tilt=.9, join=.12, seed=0):
    """Noise that plays the chord. The roar of wheels, wind or a tunnel has every pitch in it; let through only the ones the song is on and the place itself
    is in tune, and changes chord when the band does.
    noise: a recording. plan: [(from, to, [midi, ...], loud)] in seconds. Gives (samples, 2): the two ears hear different stretches of the noise."""
    rng, out = np.random.default_rng(seed), np.zeros((total, 2), "f")
    for a, z, notes, loud in plan:
        n = int((z - a + join) * SR)
        if n < 2400 or not notes:
            continue
        lead = int(.35 * SR)  # it takes a moment to start ringing; that part is thrown away
        m = n + lead
        F = np.fft.rfftfreq(m, 1 / SR)
        g = teeth(F, notes, narrow, top, tilt)
        i = int(a * SR)
        e = np.ones(n, "f")
        j = int(join * SR)
        e[:j], e[n - j:] = np.sqrt(np.linspace(0, 1, j)), np.sqrt(np.linspace(1, 0, j))
        for c in (0, 1):
            k = int(rng.integers(0, max(1, len(noise) - m)))
            x = noise[k: k + m]
            x = np.pad(x, (0, m - len(x)))
            y = np.fft.irfft(np.fft.rfft(x) * g, m)[lead:]
            y = y / (y.std() + 1e-9) * loud * e
            y = y[: max(0, total - i)]
            out[i: i + len(y), c] += y.astype("f")
    return out
