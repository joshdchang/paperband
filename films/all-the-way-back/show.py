"""python show.py  -> out/line.png: the ones at the marks, side by side, plain, from behind and from the side"""
import cv2, time, os, numpy as np, body, sys
from numba import njit
os.makedirs("out", exist_ok=True)
def flat(V, F, W, H, x0, z0, s, side=False, Z=None, I=None, base=.5):
    P = V[:, [1, 0, 2]] * [1, 1, 1] if side else V; X = (P[:, 0] - x0) * s; Y = H - (P[:, 2] - z0) * s; D = P[:, 1]; T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; L = np.array([-.4, -.7, .6]); sh = base * (.35 + .65 * np.abs(n @ L)); tri(X, Y, D, F, sh, Z, I)
@njit(cache=True)
def tri(X, Y, D, F, sh, Z, I):
    H, W = Z.shape
    for f in range(len(F)):
        a, b, c = F[f]; ax, ay, bx, by, cx, cy = X[a], Y[a], X[b], Y[b], X[c], Y[c]; A = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(A) < 1e-9: continue
        for y in range(max(int(min(ay, by, cy)), 0), min(int(max(ay, by, cy)) + 2, H)):
            for x in range(max(int(min(ax, bx, cx)), 0), min(int(max(ax, bx, cx)) + 2, W)):
                u = ((bx - x) * (cy - y) - (by - y) * (cx - x)) / A; v = ((cx - x) * (ay - y) - (cy - y) * (ax - x)) / A; w = 1 - u - v
                if u < -1e-3 or v < -1e-3 or w < -1e-3: continue
                z = u * D[a] + v * D[b] + w * D[c]
                if z < Z[y, x]: Z[y, x] = z; I[y, x] = sh[f]
if __name__ == "__main__":
    us = [float(v) for v in sys.argv[1:]] or list(body.T[:, 0]); C = 300; rows = []
    for side in (False, True):
        cells = []
        for u in us:
            t = time.time(); q = body.at(u); B = body.Body(q); M = B.solid(); top = max(v[0][:, 2].max() for v in M.values()); s = (C - 30) / max(top, q.gap * q.U * .9); Z = np.full((C, C), 1e9); I = np.zeros((C, C)) + .06
            for n, (V, F) in M.items(): flat(V, F, C, C, -C / 2 / s, -10 / s, s, side, Z, I, dict(skin=.75, hair=.5, cloth=.95)[n])
            a = (np.clip(I, 0, 1) * 255).astype(np.uint8); cv2.putText(a, f"{u:g} {top * 100:.0f}cm", (6, 16), 0, .42, 255, 1); cells.append(a)
        rows.append(cells)
    k = 7; out = [np.hstack((c[i:i + k] + [np.zeros((C, C), np.uint8)] * k)[:k]) for i in range(0, len(us), k) for c in rows]; cv2.imwrite("out/line.png", np.vstack(out)); print("ok", round(time.time() - t, 2), "s for the last one")
