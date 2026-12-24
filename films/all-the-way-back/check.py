"""python check.py  -> every picture there and whole, no jump between one and the next, and how much the light changes"""
import cv2, numpy as np, os, film
from concurrent.futures import ThreadPoolExecutor
def look(f):
    p = f"out/frames-1920/{f:05d}.jpg"; a = cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_4) if os.path.exists(p) else None; return None if a is None or a.shape[:2] != (270, 480) else cv2.GaussianBlur(a, (0, 0), 2).astype(np.int16)
cv2.setNumThreads(1); A = list(ThreadPoolExecutor(8).map(look, range(film.END))); bad = [i for i, a in enumerate(A) if a is None]; print("missing or broken:", len(bad), bad[:10]); G = [i for i in range(1, film.END) if A[i] is not None and A[i - 1] is not None]; D = np.array([np.abs(A[i] - A[i - 1]).mean() for i in G]); L = np.array([A[i].mean() - A[i - 1].mean() for i in G]); m = np.array([np.median(D[max(0, k - 6):k + 7]) for k in range(len(D))]); r = D / (m + .15); o = np.argsort(-r)[:6]; print("largest change against its neighbours:", [(G[i], round(float(r[i]), 2)) for i in o]); print("largest change of light:", G[int(np.abs(L).argmax())], round(float(np.abs(L).max()), 2), "of 255")
