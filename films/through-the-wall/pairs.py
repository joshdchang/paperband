"""The couple, seen with one on each side, a wall's width put between them: pairs.py TAKE t t t ... -> out/pairs_TAKE.jpg"""
import sys, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
from bodies import *
A = dict(hair="short", top="shirt", legs="trousers", girth=.86); B = dict(hair="bun", top="tight", legs="dress", hem=.35, bust=1, girth=.86, flare=.34)
def one(a):
    n, t = a; (P, Q), (p, q) = pose(f"60_{n}", t), pose(f"61_{n}", t); d = p["Hips"] - P["Hips"]; th = np.arctan2(d[2], d[0]); c, s = np.cos(th), np.sin(th); im = np.full((330, 420), 235, np.uint8)
    for (P, Q), w, x0, m in (((P, Q), A, 130, '60_'), ((p, q), B, 290, '61_')):
        v, f = body(P, Q, swung(m + n, t, w), .02); h = P["Hips"]; x = (v[:, 0] - h[0]) * c + (v[:, 2] - h[2]) * s; [cv2.fillConvexPoly(im, r, 30) for r in np.c_[x0 + x * 150, 320 - v[:, 1] * 150][f].astype(np.int32)]
    cv2.line(im, (210, 0), (210, 330), 120, 2); cv2.putText(im, f"{t:g}  {np.hypot(d[0], d[2]):.2f}m", (4, 12), 0, .4, 0, 1); return im
if __name__ == "__main__":
    n = sys.argv[1]; T = [float(q) for q in sys.argv[2:]] or list(np.arange(1, min(18, len(load(f"60_{n}")[4]) / 120), .8))
    with ProcessPoolExecutor(5) as p: o = list(p.map(one, [(n, t) for t in T]))
    k = 5; o += [np.zeros_like(o[0])] * (-len(o) % k); cv2.imwrite(f"out/pairs_{n}.jpg", np.vstack([np.hstack(o[i:i + k]) for i in range(0, len(o), k)]))
