"""Every separate hit in a recording, for finding the ones good enough to play: when, how loud, how far it jumps out of what was there, how long until
it has died away by 30 dB, how bright, and its strongest notes with their dB under the loudest.

soundings hits NAME[:from:to] ...      the fourteen loudest of each"""
import sys

import numpy as np

from .. import SR
from ..players.field import whole

STEP = 96  # 2 ms


def note(hz):
    """C4+12: the nearest note, and how many hundredths it is off."""
    m = 69 + 12 * np.log2(hz / 440)
    r = round(m)
    return f"{'C C# D D# E F F# G G# A A# B'.split()[r % 12]}{r // 12 - 1}{100 * (m - r):+.0f}"


def piece(ask):
    """NAME or NAME:from:to -> (one channel, seconds before it)."""
    name, *w = ask.split(":")
    x = whole(name).mean(1)
    return (x[int(float(w[0]) * SR): int(float(w[1]) * SR)], float(w[0])) if w else (x, 0.0)


def hits(x, top=14):
    e = np.sqrt(np.convolve(x ** 2, np.ones(2 * STEP) / (2 * STEP), "same")[::STEP] + 1e-12)
    L = 20 * np.log10(e)
    rise = L - np.array([L[max(0, i - 25): max(1, i - 2)].mean() for i in range(len(L))])
    out, i = [], 0
    while i < len(L):
        if rise[i] <= 9 or L[i] <= L.max() - 30:
            i += 1
            continue
        peak, begin = i + int(np.argmax(L[i: i + 20])), i
        while begin > 0 and L[begin - 1] < L[begin] and i - begin < 15:
            begin -= 1
        end = next((k for k in range(peak, len(L)) if L[k] < L[peak] - 30), len(L))
        s = x[peak * STEP: peak * STEP + SR // 2]
        F, f = np.abs(np.fft.rfft(s * np.hanning(2 * len(s))[len(s):], 1 << 17)), np.fft.rfftfreq(1 << 17, 1 / SR)
        F[f < 35] = 0
        bright, loud, notes = (f * F ** 2).sum() / (F ** 2).sum(), F.max(), []
        for _ in range(4):
            k = int(np.argmax(F))
            notes.append(f"{note(f[k])}({20 * np.log10(F[k] / loud):.0f})")
            F[np.abs(f - f[k]) < 25] = 0
        out.append((L[peak], begin * STEP / SR, rise[i: i + 10].max(), (end - peak) * STEP / SR, bright, notes))
        i = peak + 30
    return sorted(sorted(out, key=lambda r: -r[0])[:top], key=lambda r: r[1])


if __name__ == "__main__":
    for ask in sys.argv[1:]:
        x, off = piece(ask)
        print("==", ask)
        for level, t, up, tail, bright, notes in hits(x):
            print(f"   {off + t:7.3f} s  {level:4.0f} dB  jumps {up:3.0f}  gone in {tail:5.2f} s  centre {bright:5.0f} Hz  " + " ".join(notes))
