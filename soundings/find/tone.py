"""Held sounds: is there a note in here steady enough to play?

soundings tone NAME [low high]         every steady stretch: from, to, its note (60 is middle C), how far it drifts, how loud. low, high in Hz
soundings tone NAME:from:to ...        what that stretch is made of: each overtone, its dB under the loudest, and how much it wavers in hundredths of a note"""
import sys

import numpy as np
import soxr

from .. import SR
from .hits import note, piece


def steady(x, low=80.0, high=2000.0):
    """The pitch whose overtones add up best, every 10 ms, joined where it stays put for a third of a second."""
    sr, w, h, n = 12000, 1024, 120, 8192
    x = soxr.resample(x, SR, sr)
    F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(x, w // 2), w)[::h] * np.hanning(w), n, axis=1))
    f = np.fft.rfftfreq(n, 1 / sr)
    tries = 440 * 2 ** (np.arange(12 * np.log2(low / 440), 12 * np.log2(high / 440), .1) / 12)
    S = sum(.84 ** k * np.log1p(40 * F[:, np.minimum(np.round(tries * k / f[1]).astype(int), len(f) - 1)] / (np.median(F) * 40 + 1e-9)) for k in range(1, 9))
    m = 69 + 12 * np.log2(tries[S.argmax(1)] / 440)
    e = np.sqrt((F ** 2).sum(1))
    e = 20 * np.log10(e / e.max() + 1e-6)
    runs = []
    for t in range(len(m)):
        if runs and abs(m[t] - np.median(m[runs[-1][0]:t])) < .8:
            runs[-1][1] = t
        else:
            runs.append([t, t])
    step = h / sr
    return [(a * step, z * step, np.median(m[a:z]), np.percentile(m[a:z], 95) - np.percentile(m[a:z], 5), e[a:z].mean()) for a, z in runs if (z - a) * step > .35 and e[a:z].mean() > -30]


def overtones(x, top=12):
    n = 1 << 14
    S = np.array([np.abs(np.fft.rfft(x[i: i + n] * np.hanning(len(x[i: i + n])), 1 << 17)) for i in range(0, max(1, len(x) - n), 2400)])
    f, M = np.fft.rfftfreq(1 << 17, 1 / SR), np.sqrt((S ** 2).mean(0))
    M[f < 40] = 0
    left, out = M.copy(), []
    for _ in range(top):
        k = int(np.argmax(left))
        lo, hi = np.searchsorted(f, [f[k] * .985, f[k] * 1.015])
        out.append((f[k], 20 * np.log10(M[k] / M.max()), 1200 * np.std(np.log2(f[lo + S[:, lo:hi].argmax(1)]))))
        left[(f > f[k] * .97) & (f < f[k] * 1.03)] = 0
    return sorted(out)


if __name__ == "__main__":
    names, limits = sys.argv[1:], []
    if len(names) == 3 and ":" not in names[0] + names[1] + names[2]:  # NAME low high
        names, limits = names[:1], [float(q) for q in names[1:]]
    for ask in names:
        x, _ = piece(ask)
        print("==", ask)
        if ":" in ask:
            print("   " + "  ".join(f"{hz:.0f}={note(hz)} {level:.0f} dB ±{wavers:.0f}" for hz, level, wavers in overtones(x)))
            continue
        for a, z, m, drift, level in steady(x, *limits):
            print(f"   {a:6.2f} to {z:6.2f} s  note {m:5.1f}  drifts {drift:.1f}  {level:.0f} dB")
