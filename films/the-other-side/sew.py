"""From a picture to stitches: which way the thread runs, how the rows are laid, and one needle's way through all of them."""
import cv2, numpy as np
from numba import njit


def grain(g, mask, prior, fine=5, wide=13, trust=1.):
    """Which way the thread runs at each point: along what is there (hair, folds, an edge), or the way `prior` says where nothing is."""
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), fine * .5); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    m = np.hypot(gx, gy) + 1e-6; k = np.minimum(m, np.percentile(m[mask], 85)) / m; gx, gy = gx * k, gy * k
    B = lambda a: cv2.GaussianBlur(a, (0, 0), wide)
    xx, yy, xy = B(gx * gx), B(gy * gy), B(gx * gy); s = np.median((xx + yy)[mask]) + 1e-6
    px, py = prior; n = np.hypot(px, py) + 1e-6; px, py = px / n, py / n
    xx, yy, xy = trust * xx / s + py * py, trust * yy / s + px * px, trust * xy / s - px * py
    a = .5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2
    x, y = np.cos(a), np.sin(a); f = np.sign(x * px + y * py); f[f == 0] = 1
    return np.dstack([x * f, y * f]).astype(np.float32)


@njit(cache=True)
def rows(F, M, sep, seed, shortest):
    """Lines that follow the grain, evenly apart, filling M."""
    np.random.seed(seed); H, W = M.shape; busy = np.zeros((H, W), np.uint8); r = sep * .80; R = int(r) + 1
    P = np.zeros((4_000_000, 2), np.float32); start = [0]; n = 0
    qx = np.zeros(4_000_000, np.float32); qy = np.zeros(4_000_000, np.float32); a = b = 0; tries = 0
    ys, xs = np.nonzero(M); F0 = max(1, len(ys)); fwd = np.zeros((6000, 2), np.float32); bwd = np.zeros((6000, 2), np.float32)
    while True:
        if a < b: x, y = qx[a], qy[a]; a += 1; need = shortest * 2.2
        else:
            tries += 1
            if tries > F0 // 6: break
            k = np.random.randint(F0); x, y = float(xs[k]), float(ys[k]); need = shortest if tries > F0 // 60 else shortest * 2.2
        if x < 1 or y < 1 or x >= W - 1 or y >= H - 1 or M[int(y), int(x)] == 0 or busy[int(y), int(x)]: continue
        c = [0, 0]
        for side in range(2):
            X, Y = x, y; s = 1. if side == 0 else -1.; lx, ly = F[int(y), int(x), 0] * s, F[int(y), int(x), 1] * s
            while c[side] < 5999:
                dx, dy = F[int(Y), int(X), 0], F[int(Y), int(X), 1]
                if dx * lx + dy * ly < 0: dx, dy = -dx, -dy
                X += dx; Y += dy; lx, ly = dx, dy
                if X < 1 or Y < 1 or X >= W - 1 or Y >= H - 1 or M[int(Y), int(X)] == 0 or busy[int(Y), int(X)]: break
                if side == 0: fwd[c[0], 0] = X; fwd[c[0], 1] = Y
                else: bwd[c[1], 0] = X; bwd[c[1], 1] = Y
                c[side] += 1
        m = c[0] + c[1] + 1
        if m < need or n + m >= len(P): continue
        for k in range(c[1] - 1, -1, -1): P[n] = bwd[k]; n += 1
        P[n, 0] = x; P[n, 1] = y; n += 1
        for k in range(c[0]): P[n] = fwd[k]; n += 1
        o = start[-1]; start.append(n)
        for k in range(o, n):
            X, Y = P[k]
            for j in range(-R, R + 1):
                for i in range(-R, R + 1):
                    if i * i + j * j <= r * r:
                        u, v = int(X) + i, int(Y) + j
                        if 0 <= u < W and 0 <= v < H: busy[v, u] = 1
            if k % 6 == 0 and b + 2 < len(qx):
                dx, dy = F[int(Y), int(X)]
                for s in (-1., 1.): qx[b] = X - dy * sep * s; qy[b] = Y + dx * sep * s; b += 1
    return P[:n].copy(), np.array(start)


def order(P, st, at):
    """The needle goes to the nearest end of the nearest row not yet sewn."""
    ends = np.array([[P[st[i]], P[st[i + 1] - 1]] for i in range(len(st) - 1)]); left = np.ones(len(ends), bool); out = []
    for _ in range(len(ends)):
        d = np.hypot(ends[:, :, 0] - at[0], ends[:, :, 1] - at[1]); d[~left] = 1e9; i, e = np.unravel_index(np.argmin(d), d.shape); left[i] = False
        row = P[st[i]:st[i + 1]]; row = row[::-1] if e else row; out.append(row); at = row[-1]
    return out, at


class Needle:
    """One thread, front and back. Every time it goes down it comes up somewhere, and that is on the back."""

    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed); self.at = None; self.col = None; self.front, self.back = [], []

    def _add(self, side, a, b, r, arch, c0, c1, loose=0., drop=0.):
        n = np.hypot(b[0] - a[0], b[1] - a[1]); w = self.rng.normal(0, 1, 3) * n * loose
        side.append([*a, *b, w[0], w[1] * .5, w[2] * .3, drop * n, r, arch, *c0, *c1, self.rng.random()])

    def stitch(self, a, b, col, r, arch=1.2, lift=1.5, loose=None, drop=None):
        """Up through the cloth at a, down at b."""
        a, b = np.array(a, float), np.array(b, float); col = np.array(col, float)
        if self.at is not None:
            far = np.hypot(*(a - self.at)); self._add(self.back, self.at, a, r, lift + min(far * .03, 9), self.col, col, (.045 if far > 14 else 0) if loose is None else loose, (.05 if far > 90 else 0) if drop is None else drop)
        self._add(self.front, a, b, r, arch, col, col, .008); self.at, self.col = b, col

    def knot(self, p, col, r, tail=40, down=1.):
        rng = self.rng; p = np.array(p, float)
        for k in range(5):
            a = rng.uniform(0, 6.28); v = np.array([np.cos(a), np.sin(a)]) * r * rng.uniform(1.1, 1.9); self._add(self.back, p - v, p + v, r * 1.05, 3 + k * 1.3, col, col, .2)
        q = p
        for k in range(3 if tail else 0):
            a = down * 1.2 + rng.normal(0, .5); n = q + np.array([np.cos(a), np.sin(a)]) * tail / 3; self._add(self.back, q, n, r * .95, 2.5, col, col, .12); q = n
