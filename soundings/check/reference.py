"""What a record he loves actually does: pulse, where the drums land in the bar, who is loud, how bright.
First soundings split NAME FILE [from s], then soundings reference NAME [bpm, if it guessed half or double], then soundings singer NAME BPM. Measure behaviour; never copy notes, and never let the audio into a song."""
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, welch

from .. import SONG

d = SONG / "private" / sys.argv[1]
SR, H = 44100, 441
rd = lambda n: sf.read(d / f"{n}.wav", dtype="float32", always_2d=True)[0]
x = {n: rd(n) for n in ("mix", "drums", "bass", "other", "vocals")}


def rise(y, lo, hi):
    y = sosfilt(butter(4, [lo, hi], fs=SR, btype="bandpass", output="sos"), y.mean(1))
    e = np.sqrt((y[: len(y) // H * H].reshape(-1, H) ** 2).mean(1))
    return np.maximum(np.diff(np.log(e + 1e-3 * e.max() + 1e-9), prepend=0), 0)


on = sum(rise(x["drums"], *b) for b in ((40, 130), (180, 900), (5000, 14000)))
on = on - on.mean()
bpm = max((sum((on[:-lag] * on[lag:]).mean() / k for k, lag in ((1, round(6000 / b)), (2, round(12000 / b)), (2, round(24000 / b)))), b) for b in np.arange(60, 205, .5))[1]
bpm = float(sys.argv[2]) if len(sys.argv) > 2 else bpm
u = 6000 / bpm
print(f"{d.name}: about {bpm:.1f} beats a minute (or {bpm / 2:.0f}, or {bpm * 2:.0f})")
low = rise(x["drums"], 40, 130)
ph = max(range(int(u * 2)), key=lambda p: low[(p + np.arange(0, len(on) - p - 8, u * 2)).astype(int)].sum())
print("where hits land, sixteen steps to a bar (99 is most):")
for name, b in dict(kick=(40, 130), snare=(180, 900), hats=(6000, 14000)).items():
    f, g = rise(x["drums"], *b), np.zeros(16)
    for i in range(16):
        k = (ph + (np.arange(0, (len(f) - ph - 10) / (u * 4) - 1) + i / 16) * u * 4).astype(int)
        g[i] = np.mean([f[max(0, j - 2): j + 3].max() for j in k]) if len(k) else 0
    print(f"  {name:6s}", " ".join(f"{int(99 * v / (g.max() + 1e-9)):2d}" for v in g))
lev = lambda y, a, b: 20 * np.log10(np.sqrt((y[int(a * SR): int(b * SR)] ** 2).mean()) + 1e-9)
mid = lambda y: sosfilt(butter(2, [500, 4000], fs=SR, btype="bandpass", output="sos"), y, axis=0)
v, o = mid(x["vocals"]), mid(x["mix"] - x["vocals"])
print("every 5 s: loudness | voice over band 500-4k | drums, bass, everything else against the voice")
for a in range(0, int(len(v) / SR) - 4, 5):
    L = lev(x["vocals"], a, a + 5)
    print(f"  {a:3d} s {lev(x['mix'], a, a + 5):6.1f} | " + (f"{lev(v, a, a + 5) - lev(o, a, a + 5):+5.1f} | " + " ".join(f"{lev(x[k], a, a + 5) - L:+5.1f}" for k in ("drums", "bass", "other")) if L > -45 else "nobody singing"))
print("colour by octave, 30 Hz to 16 kHz, and width:")
for n in x:
    f, p = welch(x[n].mean(1), SR, nperseg=8192)
    c = [round(10 * np.log10(p[(f >= a) & (f < 2 * a)].sum() + 1e-14)) for a in (31, 62, 125, 250, 500, 1000, 2000, 4000, 8000)]
    print(f"  {n:7s}", [q - max(c) for q in c], f"{(x[n][:, 0] - x[n][:, 1]).std() / (x[n].sum(1).std() + 1e-9):.2f}")
