"""Look at every bell recording: when it is struck, and what it is made of. python tools/bells.py found/x.wav ..."""
import json, sys
import numpy as np, soundfile as sf
from scipy.signal import find_peaks, butter, sosfilt
S = json.load(open("found/SOURCES.json"))
for f in sys.argv[1:]:
    x, sr = sf.read(f, always_2d=True); m = x.mean(1)
    k = S.get(f.split("/")[1].split(".")[0], {})
    m = sosfilt(butter(4, 150, "high", fs=sr, output="sos"), m)
    e = np.sqrt(np.convolve(m ** 2, np.ones(sr // 50) / (sr // 50), "same")[::sr // 100]); d = np.r_[[-90] * 6, 20 * np.log10(e + 1e-5)]
    r = np.maximum(0, d[6:] - d[:-6]); p, _ = find_peaks(r, height=7, distance=40)
    print(f, k.get("licence"), k.get("by"), sr, x.shape[1], "%.1fs" % (len(m) / sr), "floor", round(np.percentile(d[6:], 5)), "peak", round(d.max()), [(round(i / 100, 2), round(d[i + 6])) for i in p][:12])
    i = int((p[np.argmax([d[min(i + 6, len(d) - 1)] for i in p])] / 100 + .06) * sr) if len(p) else 0
    s = m[i:i + 2 * sr]; A = np.abs(np.fft.rfft(s * np.hanning(len(s)))); fr = np.fft.rfftfreq(len(s), 1 / sr)
    q, _ = find_peaks(A, distance=int(15 * len(s) / sr)); q = q[np.argsort(-A[q])][:14]
    print("   from", round(i / sr, 2), sorted([(round(fr[j]), round(20 * np.log10(A[j] / A.max()))) for j in q]))
