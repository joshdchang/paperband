"""Strongest pitches (midi, dB) inside pieces of recordings. soundings pitches 765867:.35:.7 ..."""
import sys
import numpy as np
from .. import SR
from ..players.field import whole
for q in sys.argv[1:]:
    name, a, b = q.split(":")
    x = whole(name)[int(float(a) * SR): int(float(b) * SR)].mean(1)
    F, f, out = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 18)), np.fft.rfftfreq(1 << 18, 1 / SR), []
    F[f < 180] = 0
    for _ in range(5):
        k = int(np.argmax(F))
        out.append(f"{69 + 12 * np.log2(f[k] / 440):.1f} ({20 * np.log10(F[k] + 1e-9):.0f})")
        F[np.abs(f - f[k]) < 40] = 0
    print(q, " ".join(out))
