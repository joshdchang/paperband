"""What stills cannot show: every frame there, none black by accident, and how much the whole picture's brightness jumps.   .venv/bin/python check.py"""
import cv2, numpy as np, film
from multiprocessing.pool import ThreadPool
from pathlib import Path
D = Path(__file__).parent / "out/frames"; N = int(film.END * film.FPS); cv2.setNumThreads(1)
def one(n): p = D / f"{n:05d}.jpg"; im = cv2.imread(str(p), cv2.IMREAD_REDUCED_GRAYSCALE_8) if p.exists() else None; return n, None if im is None else im.astype(np.float32)
R = dict(ThreadPool(6).map(one, range(N))); have = [n for n in R if R[n] is not None]; print("frames", len(have), "of", N, "first missing", [n for n in R if R[n] is None][:5])
cuts = {round(a * film.FPS) for a, _ in film.FILM}; m = {n: R[n].mean() / 255 for n in have}
J = [(m[n] - m[n - 1], n) for n in have if n - 1 in m and n not in cuts]; print("jumps over .06 inside a shot:", [(round(n / 24, 2), round(float(d), 2)) for d, n in J if abs(d) > .06])
for i, (a, f) in enumerate(film.FILM):  # a flash is a rise and a fall of a tenth or more, over a quarter of the picture
    b = film.FILM[i + 1][0] if i + 1 < len(film.FILM) else film.END; q = [n for n in range(round(a * 24), round(b * 24)) if n in m]
    if len(q) < 10: continue
    S = np.stack([R[n] for n in q]) / 255; S = np.stack([cv2.blur(s, (15, 15)) for s in S]); d = np.diff(S, axis=0); big = (np.abs(d) > .10).mean((1, 2)) > .25; w = max(np.convolve(big, np.ones(24)).max(), 0); print(f"{f.__name__:10s} mean {np.mean([m[n] for n in q]):.2f}  frame to frame {np.abs(d).mean():.4f}  most big changes in a second {int(w)}  {len(q)} frames")
