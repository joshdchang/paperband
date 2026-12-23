"""Several instruments made into one, so that nobody can hear where one stops and the next begins.

Added together, a plucked string and a bowed one stay two things however well they are timed: "the front of each note and its sustaining sound seem to belong to different things", a listener said. Here
every note is taken apart into its overtones, by whoever plays it, and there is only ever one set of them. How strong each overtone is, and how that changes, comes from all the instruments together: the pluck lifts
the very overtones that the bow then holds. How it trembles comes from one of them only, the one with hair or breath in it (the grain), and there can be more or less of that: it is a texture of the note
itself and never a hiss beside it. The pitch is one line for the whole breath, so a slide is a slide in all of it. And the chest it sounds in stays where it is while the note moves, as a person's does.

    slots = placed(notes)                                    where each note is played by itself, so that it can be taken apart
    parts = apart(y, slots)                                  [overtones, moments] for each note
    sound(lines, n, ..)                                      all of it put together again under one hand's curves"""
from dataclasses import dataclass

import numpy as np
from numba import njit

from .. import SR

STEP = 40  # samples between two moments: 1200 a second, enough for the roughest bow
TOP = 9000.0
GAP, AFTER = .22, .3  # seconds before a note in its slot, and what is kept after it


def hz(key):
    return 440.0 * 2 ** ((np.asarray(key, float) - 69) / 12)


def placed(notes):
    """notes: [(key, seconds long)]. Each in a place of its own: ([(its beginning, key, long)], seconds in all)."""
    out, t = [], .3
    for key, long in notes:
        out.append((t, key, long))
        t += long + AFTER + GAP
    return out, t + .3


def smooth(x, n):
    """Over n moments, along the last axis."""
    k = np.hanning(n + 2)[1:-1]
    k /= k.sum()
    m = x.shape[-1] + n
    size = 1 << int(np.ceil(np.log2(m)))
    padded = np.concatenate([x, np.repeat(x[..., -1:], n, -1)], -1)
    return np.fft.irfft(np.fft.rfft(padded, size) * np.fft.rfft(k, size), size)[..., (n - 1) // 2: (n - 1) // 2 + x.shape[-1]]


def apart(y, slots, top=TOP):
    """Every note's overtones as slow complex numbers, a moment every STEP samples, from the note's beginning on. Nothing is lost: what lies between two overtones belongs to the nearer one."""
    y = np.asarray(y, "f")
    y = y.mean(1) if y.ndim > 1 else y
    out = []
    for at, key, long in slots:
        m = int(np.ceil((long + AFTER) * SR / STEP)) + 1
        pad = 24
        size = (m + 2 * pad) * STEP
        a = round(at * SR) - pad * STEP
        x = np.zeros(size)
        cut = y[max(0, a): a + size]
        x[max(0, -a): max(0, -a) + len(cut)] = cut
        edge = np.sin(np.linspace(0, np.pi / 2, pad * STEP // 2)) ** 2
        x[: len(edge)] *= edge
        x[-len(edge):] *= edge[::-1]
        F = np.fft.rfft(x)
        f0, bin_ = float(hz(key)), SR / size
        many = max(1, int(top / f0))
        slow = m + 2 * pad
        half = int(np.ceil(.62 * f0 / bin_))
        off = np.arange(-half, half + 1)
        E = np.zeros((many, slow), complex)
        for k in range(1, many + 1):
            c = round(k * f0 / bin_)
            near = np.abs(off * bin_ + c * bin_ - k * f0) / f0
            w = np.where(near < .38, 1, np.where(near > .62, 0, np.cos(np.pi / 2 * (near - .38) / .24) ** 2))
            keep = (c + off >= 0) & (c + off < len(F))
            Z = np.zeros(slow, complex)
            Z[off[keep] % slow] = F[(c + off)[keep]] * w[keep]
            turn = np.exp(2j * np.pi * (c * bin_ - k * f0) * (np.arange(slow) - pad) * STEP / SR)
            E[k - 1] = 2 * np.fft.ifft(Z) * slow / size * turn * np.exp(2j * np.pi * c * pad * STEP / size)
        out.append(E[:, pad: pad + m])
    return out


def strength(E, quick):
    """How strong each overtone is, over time, without its trembling. quick: seconds it may move in."""
    n = max(3, round(quick * SR / STEP) | 1)
    return np.sqrt(np.maximum(smooth(np.abs(E) ** 2, n), 0)) + 1e-9


def trembling(E, quick=.045):
    """What is left when the strength is taken away: one, turning a little, never still. The hair on the string."""
    return E / np.maximum(strength(E, quick), 1e-3 * np.abs(E).max() + 1e-12)


@dataclass
class Layer:
    """Somebody in the blend. parts: from apart(). much: how loud. quick: how fast its overtones may move. even: 1 takes its own swell and dying away out, so that only the hand's is left; 0 leaves a plucked note to die."""
    parts: list
    much: object  # a number, or one for every note
    quick: float = .03
    even: float = 1.0


def together(layers, i, moments):
    """The strength of every overtone of note i, from all of them."""
    many = min(len(q.parts[i]) for q in layers)
    G = np.zeros((many, moments))
    for q in layers:
        much = q.much[i] if np.ndim(q.much) else q.much
        if not much:
            continue
        S = strength(q.parts[i][:many], q.quick)
        S = np.pad(S, ((0, 0), (0, max(0, moments - S.shape[1]))), "edge")[:, :moments]
        whole = np.sqrt((S ** 2).sum(0))
        first = max(4, min(len(whole), round(.35 * SR / STEP)))
        level = np.sqrt((whole[:first] ** 2).mean())
        gain = 1 / np.maximum(level ** (1 - q.even) * np.maximum(smooth(whole, 41), .06 * whole.max()) ** q.even, 1e-9)
        G += much * S * gain
    return G


@njit(cache=True, fastmath=True)
def _sing(theta, re, im, out):
    """re, im: [moments, overtones]; theta: the turning of the first one at every moment."""
    K = re.shape[1]
    for j in range(len(theta) - 1):
        d = (theta[j + 1] - theta[j]) / STEP
        for i in range(STEP):
            w, a = i / STEP, theta[j] + d * i
            c, s = np.cos(a), np.sin(a)
            pc, ps, y = c, s, 0.0
            for k in range(K):
                y += (re[j, k] + w * (re[j + 1, k] - re[j, k])) * pc - (im[j, k] + w * (im[j + 1, k] - im[j, k])) * ps
                pc, ps = pc * c - ps * s, pc * s + ps * c
            out[j * STEP + i] = y
    return out


def sung(notes, key, shade, moments, lap=.03, sharp=0.0):
    """One breath. notes: [(first moment, moments it sounds, the overtones [k, moments], its key)], in order. key: where the voice is at every moment, midi.
    shade(f): dB for overtones at f Hz [moments, overtones]: the chest, the vowel, how open she is. Where one note becomes the next, each overtone goes on from where it was.
    sharp: a struck string's overtones stand a little further apart than they should, and come home as the bow takes over."""
    f = hz(key)
    K = max(len(E) for *_, E, _ in notes)
    whole = np.zeros((moments, K), complex)
    ends = np.zeros(K, complex)
    for i, (a, long, E, home) in enumerate(notes):
        m = min(long, E.shape[1], moments - a)
        if m < 4:
            continue
        E = E[:, :m].T.copy()  # [moments, overtones]
        k = E.shape[1]
        held = i and abs(whole[a: a + 3]).max() > 0
        if held:  # turned so that it takes over where the last one is
            was, now = whole[a + min(8, m - 1), :k], E[min(8, m - 1)]
            turn = was * np.conj(now)
            E *= np.where(np.abs(turn) > 1e-14, turn / (np.abs(turn) + 1e-20), 1)
        if sharp:
            o = np.arange(1, k + 1)
            off = o * (np.sqrt(1 + sharp * o ** 2) - 1) * float(hz(home)) * 2 * np.pi
            tau = .35
            E *= np.exp(1j * off * (tau * (1 - np.exp(-np.arange(m) * STEP / SR / tau)))[:, None])
        n = min(m // 2, max(2, round((lap if held else .004) * SR / STEP)))
        up = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
        E[:n] *= up[:, None]
        if held:
            z = min(moments, a + n)
            whole[a: z] *= (1 - up[: z - a])[:, None]
            whole[z:] = 0
        whole[a: a + m, :k] += E
    freq = f[:, None] * np.arange(1, K + 1)
    whole *= 10 ** (shade(freq) / 20) * np.clip((12000 - freq) / 2500, 0, 1)
    theta = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * 2 * np.pi * STEP / SR)])
    return _sing(theta, whole.real.copy(), whole.imag.copy(), np.zeros((moments - 1) * STEP))
