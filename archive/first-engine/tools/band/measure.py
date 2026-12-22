"""Pitch, onset, click and spectrum measurements used to build and check the band."""

import numpy as np
from scipy import signal


def hz(midi):
    return 440.0 * 2.0 ** ((np.asarray(midi, dtype=float) - 69) / 12)


def mono(x):
    return x if x.ndim == 1 else x.mean(axis=1)


def onset(x, sr, below=30.0):
    """Sample index where the note first rises to within `below` dB of its 5 ms-RMS peak."""
    m = np.abs(x).max(axis=1) if x.ndim > 1 else np.abs(x)
    n = max(1, int(0.001 * sr))
    e = np.sqrt(np.convolve(m**2, np.ones(n) / n, "same"))
    head = e[: int(1.5 * sr)]
    return int(np.argmax(head > head.max() * 10 ** (-below / 20)))


def partials(x, sr, f0, count=6, span=70.0, start=0.08, length=1.2):
    """[(harmonic, cents off n*f0, dB)] from one long FFT; centroid of each peak."""
    m = mono(x)
    a = int(start * sr)
    seg = m[a : a + int(length * sr)]
    if len(seg) < 0.15 * sr:
        return []
    size = max(2 ** int(np.ceil(np.log2(len(seg) * 4))), 2**17)
    mag = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), size))
    df = sr / size
    out = []
    for n in range(1, count + 1):
        lo, hi = (n * f0 * 2 ** (s * span / 1200) for s in (-1, 1))
        i, j = int(lo / df), int(np.ceil(hi / df)) + 1
        if j >= len(mag) or j - i < 3:
            break
        k = i + int(np.argmax(mag[i:j]))
        w = max(2, int(0.6 * sr / len(seg) / df))
        p = mag[max(0, k - w) : k + w + 1] ** 2
        f = (np.arange(max(0, k - w), max(0, k - w) + len(p)) * p).sum() / p.sum() * df
        edge = k in (i, j - 1)
        out.append((n, 1200 * np.log2(f / (n * f0)), 20 * np.log10(mag[k] + 1e-12), edge))
    top = max((d for *_, d, _ in out), default=0)
    return [(n, c, d - top) for n, c, d, e in out if not e and d > top - 40]


def cents_off(x, sr, midi, bar=False, **kw):
    """Cents from `midi`: the weighted median over partials 1-6.

    A median, because one partial can sit on mains hum, a sympathetic string or a
    drifting player. Struck bars (`bar`) have no harmonic partials, so only their
    fundamental counts.
    """
    p = partials(x, sr, float(hz(midi)), count=1 if bar else 6, **kw)
    if not p:
        return None
    c = np.array([c for _, c, _ in p])
    w = np.array([10 ** (d / 40) for *_, d in p])
    o = np.argsort(c)
    k = np.cumsum(w[o]) - w[o] / 2
    return float(np.interp(w.sum() / 2, k, c[o]))


def unsteady(x, sr, midi, **kw):
    """Amplitude-weighted mean distance (cents) of partials 1-3 from the note's pitch."""
    p = partials(x, sr, float(hz(midi)), count=3, **kw)
    c, w = np.array([c for _, c, _ in p]), np.array([10 ** (d / 40) for *_, d in p])
    return float((w * np.abs(c - cents_off(x, sr, midi, **kw))).sum() / w.sum()) if len(p) else 99.0


def centroid(x, sr):
    f, p = signal.welch(mono(x), sr, nperseg=min(4096, len(x)))
    return float((f * p).sum() / (p.sum() + 1e-20))


def share(x, sr, lo, hi):
    """Fraction of energy between lo and hi Hz."""
    m = mono(x)
    p = np.abs(np.fft.rfft(m * 1.0)) ** 2
    f = np.fft.rfftfreq(len(m), 1 / sr)
    return float(p[(f >= lo) & (f < hi)].sum() / (p.sum() + 1e-20))


def jump(x, sr, at, width=0.0015, around=0.03):
    """Click test: largest high-passed step within `width` s of `at`, over the
    99.5th percentile of the same quantity in the surrounding `around` s.
    A smooth join sits near 1-2; a cut waveform goes to tens."""
    m = mono(x).astype(float)
    d = np.abs(np.diff(m, n=3))
    i, w, a = int(at * sr), int(width * sr), int(around * sr)
    near = d[max(0, i - w) : i + w]
    ref = np.concatenate([d[max(0, i - a) : max(0, i - w)], d[i + w : i + a]])
    if not len(near) or not len(ref):
        return 0.0
    return float(near.max() / (np.percentile(ref, 99.5) + 1e-7))
