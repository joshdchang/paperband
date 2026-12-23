"""Pictures of a sound: colour over time above, loudness below. paperband look in.wav out.png from to [from to ...]"""
import sys

import numpy as np
import soundfile as sf
from scipy.signal import stft

from ..picture import png

WIDE = 1400
x, sr = sf.read(sys.argv[1], dtype="float32", always_2d=True)
m, rows, q = x.mean(1), [], list(map(float, sys.argv[3:])) or [0, len(x) / sr]
for a, b in zip(q[::2], q[1::2]):
    s = m[int(a * sr): int(b * sr)]
    hop = max(128, len(s) // WIDE)
    f, _, Z = stft(s, sr, nperseg=2048, noverlap=2048 - min(hop, 1900))
    D = 20 * np.log10(np.abs(Z) + 1e-7)
    D = np.stack([D[np.argmin(abs(f - h))] for h in np.geomspace(50, 14000, 230)])[::-1][:, np.linspace(0, D.shape[1] - 1, WIDE).astype(int)]
    e = np.abs(s[: len(s) // WIDE * WIDE]).reshape(WIDE, -1).max(1)
    w = np.zeros((60, WIDE), "u1")
    for i, v in enumerate(e):
        w[60 - int(min(v, 1) * 59):, i] = 220
    rows += [np.uint8(np.clip((D + 95) / 75, 0, 1) * 255), w, np.full((6, WIDE), 128, "u1")]
W = np.concatenate(rows)
png(sys.argv[2], W)
print("picture:", sys.argv[2])
