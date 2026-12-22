"""Who can play? Every loud moment of every recording: when it starts, how long it lasts, the note it makes, how sure the note is, how much of it is low.

soundings cast name ...      one line per recording"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .. import SONG, SR
from ..players.field import whole

FOUND = SONG / "found"
warnings.filterwarnings("ignore")


def pitch(x, lo=60, hi=3200):
    """(midi, how sure 0-1) of a short sound, from its autocorrelation; whistles, bells and strings come out near 1, noise near 0."""
    n = min(len(x), 8192 * 2)
    if n < 1200:
        return 0, 0
    w = x[:n] * np.hanning(n)
    F = np.abs(np.fft.rfft(w, 2 * n)) ** 2
    f = np.fft.rfftfreq(2 * n, 1 / SR)
    F[(f < lo * .8) | (f > 6000)] = 0
    r, win = np.fft.irfft(F), np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n), 2 * n)) ** 2)
    r = r[:n] / (r[0] + 1e-20) / np.maximum(win[:n] / win[0], .1)
    a, b = int(SR / hi), min(int(SR / lo), n // 2)
    peaks = np.flatnonzero((r[a:b] > r[a - 1:b - 1]) & (r[a:b] >= r[a + 1:b + 1])) + a
    if not len(peaks):
        return 0, 0
    top = r[peaks].max()
    k = peaks[np.argmax(r[peaks] > .88 * top)]  # the first strong one, not a multiple of it
    d = (r[k - 1] - r[k + 1]) / (2 * (r[k - 1] - 2 * r[k] + r[k + 1]) - 1e-12)
    return 69 + 12 * np.log2(SR / (k + d) / 440), float(np.clip(r[k], 0, 1))


def moments(x, rise=.22, gap=.05, top=40):
    """[(start s, end s, level)] of the loud moments of a mono sound."""
    h = SR // 500
    e = np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-14)
    s = np.convolve(e, np.hanning(9) / np.hanning(9).sum(), "same")
    big, floor = np.percentile(s, 99.7), np.percentile(s, 15)
    hot = s > max(rise * big, floor * 2.2)
    out, i = [], 0
    while i < len(hot):
        if hot[i]:
            j, quiet = i, 0
            while j < len(hot) and quiet < gap * 500:
                quiet = 0 if hot[j] else quiet + 1
                j += 1
            seg = e[i:j]
            a = max(0, i + int(np.argmax(seg > .25 * seg.max())) - 2)
            out.append((a / 500, (j - quiet) / 500, float(seg.max() / big)))
            i = j
        i += 1
    return sorted(sorted(out, key=lambda q: -q[2])[:top])


def line(name):
    x = whole(name)[: 75 * SR].mean(1)
    ms = moments(x)
    f, S = np.fft.rfftfreq(4096, 1 / SR), 0
    bits = []
    for a, z, g in ms[:14]:
        s = x[int(a * SR): int(min(z, a + .5) * SR) + 1]
        p, sure = pitch(s[int(.012 * SR):])
        P = np.abs(np.fft.rfft(s[:4096], 4096)) ** 2
        low = P[f < 160].sum() / (P.sum() + 1e-20)
        c = (f * P).sum() / (P.sum() + 1e-20)
        bits.append(f"{a:.2f}+{z - a:.2f}" + (f" n{p:.1f}/{sure:.2f}" if sure > .55 else "") + f" c{c / 1000:.1f}" + (f" L{low:.1f}" if low > .25 else ""))
    e = np.sqrt((x[: len(x) // 4800 * 4800].reshape(-1, 4800) ** 2).mean(1))
    snr = 20 * np.log10((np.percentile(e, 98) + 1e-9) / (np.percentile(e, 10) + 1e-9))
    P = np.abs(np.fft.rfft(x[: 1 << 20])) ** 2
    F = np.fft.rfftfreq(len(x[: 1 << 20]), 1 / SR)
    c = np.cumsum(P) / P.sum()
    return f"{name:12s} {len(whole(name)) / SR:5.1f}s snr{snr:3.0f} top{F[np.searchsorted(c, .995)] / 1000:4.1f}k | " + " ; ".join(bits)


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as crew:
        for row in crew.map(line, sys.argv[1:] or sorted({p.stem for p in FOUND.iterdir() if p.suffix != ".json"})):
            print(row[:420])
