"""One set of overtones and one line of pitch, so that nobody can hear where one instrument stops and the next begins.

A sound somebody really played is followed to where its pitch was at every moment and taken apart along that line: each overtone becomes a slow complex number, and what lies between two overtones, the hair of the bow
and the air of the reed, stays with the nearer one. So it can be bent anywhere and put together again and it is still the same bow: the texture goes with the note, and is never a hiss beside it. Another
instrument taken apart the same way is laid into the very same overtones: a plucked string with all of its bite, at the bow's pitch wherever that goes, so there is never a second pitch ringing under the next note.

(The first way was to build the overtones up out of several instruments' strengths and one bow's trembling. Three listeners in a row called that a saxophone: what makes a string is in what was being smoothed away.)

    key = followed(y, about, n)             where it really was, midi, n moments; about: where the page has it
    E = along(y, key, n)                    [overtones, moments]
    y = sound(E, key + bends, shade)        the same again, or moved"""
import numpy as np
from numba import njit
from scipy.interpolate import CubicSpline

from .. import SR

STEP = 40  # samples between two moments: 1200 a second, enough for the roughest bow
RATE = SR / STEP
TOP = 11000.0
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
    """Notes that stay where they are, taken apart: [overtones, moments] for each, from its beginning on."""
    y = np.asarray(y, float)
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


def along(y, key, n, top=TOP):
    """A sound whose pitch moves, taken apart along it. It is played at such a speed that the pitch stands still, and the moments are put back where they were."""
    t = np.arange(len(y)) / SR
    f = np.interp(t, np.arange(len(key)) / RATE, hz(key))
    f0 = float(np.exp(np.log(f).mean()))
    still = np.concatenate([[0], np.cumsum(f)[:-1]]) / f0 / SR  # seconds of a note that never moved
    u = np.arange(0, still[-1], 1 / SR)
    x = CubicSpline(t, y)(np.interp(u, still, t))
    E = apart(np.r_[np.zeros(SR // 2), x, np.zeros(SR)], [(.5, 12 * np.log2(f0 / 440) + 69, u[-1])], top * f0 / f.min())[0]  # as many as the lowest note needs
    return CubicSpline(np.arange(E.shape[1]), E, axis=1)(np.clip(np.interp(np.arange(n) / RATE, t, still) * RATE, 0, E.shape[1] - 2))


def followed(y, about, n, rounds=4):
    """Where the pitch really was. The first overtones each have an opinion of how far off we are; four rounds find it to a hundredth of a semitone or so, from as much as an octave away for a moment."""
    key = np.array(about, float)
    for _ in range(rounds):
        E = along(y, key, n, 6 * float(hz(key.max())))[:5]
        k, D, power = np.arange(1, len(E) + 1)[:, None], E[:, 1:] * np.conj(E[:, :-1]), smooth(np.abs(E[:, 1:]) ** 2, 17)
        off = np.angle(smooth(D.real, 17) + 1j * smooth(D.imag, 17)) * RATE / (2 * np.pi) / k
        off = (off * power * k ** 2).sum(0) / ((power * k ** 2).sum(0) + 1e-12)
        whole = power.sum(0)
        semis = 12 * np.log2(1 + np.clip(off / hz(key[:-1]), -.12, .12)) * whole / (whole + 1e-3 * whole.max() + 1e-15)
        key += smooth(np.r_[semis, semis[-1]], 15)
    return key


def strength(E, quick):
    """How strong each overtone is, over time, without its trembling. quick: seconds it may move in."""
    n = max(3, round(quick * RATE) | 1)
    return np.sqrt(np.maximum(smooth(np.abs(E) ** 2, n), 0)) + 1e-9


@njit(cache=True, fastmath=True)
def _sing(theta, re, im, out):
    """re, im: [moments, overtones]; theta: the turning of the first one at every moment."""
    K = re.shape[1]
    for j in range(len(theta) - 1):
        d = (theta[j + 1] - theta[j]) / STEP
        for i in range(STEP):
            w, a = i / STEP, theta[j] + d * i
            c, s = np.cos(a), np.sin(a)
            x, y, total = c, s, 0.0
            for k in range(K):
                total += (re[j, k] + w * (re[j + 1, k] - re[j, k])) * x - (im[j, k] + w * (im[j + 1, k] - im[j, k])) * y
                x, y = x * c - y * s, x * s + y * c
            out[j * STEP + i] = total
    return out


def sound(E, key, shade=None):
    """Put together again with its pitch at key. shade(f): dB for overtones at f Hz, [moments, overtones]. (samples,)"""
    f = hz(key)
    freq = f[:, None] * np.arange(1, len(E) + 1)
    whole = E.T * np.clip((12500 - freq) / 2000, 0, 1)
    if shade:
        whole = whole * 10 ** (shade(freq) / 20)
    theta = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) * np.pi * STEP / SR)])
    return _sing(theta, whole.real.copy(), whole.imag.copy(), np.zeros((len(key) - 1) * STEP))
