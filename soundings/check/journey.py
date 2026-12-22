"""How a song travels: loudness, brightness, width, low end and how hard things hit, every few seconds. Works on any recording, so put
the new song next to one he loves. A song whose rows are flat is a song that goes nowhere. soundings journey a.mp3 [b.mp3 ...]"""
import subprocess
import sys

import numpy as np

STEP, SR = 6, 24000
for p in sys.argv[1:]:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, timeout=60).stdout, "f4").reshape(-1, 2)
    n, rows, f = STEP * SR, [], np.fft.rfftfreq(1024, 1 / SR)
    for a in range(0, len(x) - n // 2, n):
        s = x[a: a + n]
        m = s.mean(1)
        F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, 1024)[::256] * np.hanning(1024), axis=1))
        hit = np.maximum(np.diff(np.log1p(200 * F), axis=0), 0).mean(1)
        rows.append((10 * np.log10((s ** 2).mean() + 1e-12), 10 * np.log10((F[:, f > 2500] ** 2).sum() / ((F ** 2).sum() + 1e-9) + 1e-9), 10 * np.log10(((s[:, 0] - s[:, 1]) ** 2).mean() / (((s[:, 0] + s[:, 1]) ** 2).mean() + 1e-12) + 1e-9), 10 * np.log10((F[:, f < 120].sum(1) ** 2).mean() + 1e-9), np.percentile(hit, 97) * 100))
    print(f"\n{p.split('/')[-1]}  {len(x) / SR:.0f} s, one number every {STEP} s")
    for name, c in zip(("loud", "bright", "wide", "low", "hits"), np.array(rows).T):
        print(f"  {name:6s}", " ".join(f"{v:4.0f}" for v in c), f"  travels {np.percentile(c, 90) - np.percentile(c, 10):.0f}")
