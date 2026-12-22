"""Pictures of recordings side by side, so a sound can be chosen by its shape. soundings sheet out.png name[:from[:long]] ...

Two columns, read across. C to C octave lines at C4 C5 C6 C7; ticks at the bottom are seconds (quarters under 2 s)."""
import sys
import numpy as np
from scipy.signal import stft
from .. import SR
from ..picture import png
from ..players.field import whole

out, *rows = sys.argv[1:]
W, H, pics = 760, 220, []
for r in rows:
    name, a, long = [*r.split(":"), "0", "8"][:3] if ":" in r else (r, "0", "8")
    a, long = float(a), float(long)
    x = np.load(name).mean(1) if name.endswith(".npy") else whole(name)[int(a * SR): int((a + long) * SR)].mean(1)
    long = min(long, len(x) / SR)
    f, t, Z = stft(x, SR, nperseg=2048, noverlap=2048 - 512)
    S = 20 * np.log10(np.abs(Z) + 1e-7)
    grid = 440 * 2 ** ((np.linspace(120, 36, H) - 69) / 12)
    S = np.stack([np.interp(grid, f, S[:, i]) for i in np.linspace(0, S.shape[1] - 1, W).astype(int)], 1)
    S = np.uint8(np.clip((S - np.percentile(S, 99.8)) / 60 + 1, 0, 1) * 255)
    for m in (60, 72, 84, 96):
        S[int((120 - m) / 84 * H), ::12] = 170
    for s in np.arange(0, long, 1 if long > 2 else .25):
        S[-10:, int(s / long * W)] = 255
    pics.append(np.pad(S, ((0, 6), (0, 6)), constant_values=110))
if len(pics) % 2:
    pics.append(np.zeros_like(pics[0]))
M = np.concatenate([np.concatenate(pics[i:i + 2], 1) for i in range(0, len(pics), 2)])
png(out, M)
