"""The cloth turned over. python turn.py PART OF_PARTS, then the frames are put together with ffmpeg."""
import os, sys, cv2, numpy as np
from numba import njit
import picture as p

FPS, LONG = 24, 11.0; OW, OH = 1920, 804; D = 2.6  # how far away we stand, in half cloths
ease = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)


@njit(cache=True)
def warp(A, B, X, Zd, face, OW, OH, D):
    """Every column of the cloth to where it stands; the nearer one hides the further."""
    H, W = A.shape[:2]; out = np.zeros((OH, OW, 3), np.float32); wt = np.zeros((OH, OW), np.float32); depth = np.full(OW, 1e9, np.float32); col = np.full(OW, -1., np.float32)
    for i in range(W - 1):
        a = (X[i] * D / (D + Zd[i]) * .5 + .5) * OW; b = (X[i + 1] * D / (D + Zd[i + 1]) * .5 + .5) * OW; lo, hi = min(a, b), max(a, b)
        for x in range(max(0, int(np.ceil(lo - .5))), min(OW - 1, int(np.floor(hi - .5))) + 1):
            f = (x + .5 - a) / (b - a) if abs(b - a) > 1e-9 else 0.; z = Zd[i] * (1 - f) + Zd[i + 1] * f
            if z < depth[x]: depth[x] = z; col[x] = i + f
    for x in range(OW):
        if col[x] < 0: continue
        i = int(col[x]); f = col[x] - i; k = (D + depth[x]) / D; back = face[i] < 0; wide = 1
        for y in range(OH):
            v = ((y + .5) / OH - .5) * k + .5
            if v < 0 or v >= 1: continue
            r = v * H - .5; j = int(max(0, r)); g = min(max(r - j, 0.), 1.); j1 = min(H - 1, j + 1); i0, i1 = i, min(W - 1, i + 1)
            if back: i0, i1 = W - 1 - i0, W - 1 - i1
            S = B if back else A
            for c in range(3): out[y, x, c] = (S[j, i0, c] * (1 - f) + S[j, i1, c] * f) * (1 - g) + (S[j1, i0, c] * (1 - f) + S[j1, i1, c] * f) * g
    return out


def pose(t):
    """Which way each column of the cloth faces. The far edge goes first and the rest follows."""
    s = np.linspace(-1, 1, p.W); start, take, lag = 2.2, 3.1, .85
    phi = -np.pi * ease((t - start - lag * (1 + s) / 2) / take); phi = phi + .035 * np.sin(2.4 * t + 2 * s) * np.exp(-max(0, t - start - take - lag) * 1.1) * (t > start)
    d = 2 / (p.W - 1); X = np.concatenate([[0], np.cumsum(np.cos(phi[1:]) * d)]); Z = np.concatenate([[0], np.cumsum(-np.sin(phi[1:]) * d)])
    Z = Z - (Z.min() + Z.max()) / 2
    for _ in range(6): q = X * D / (D + Z); X = X - (q.min() + q.max()) / 2  # kept in the middle of the picture, as seen
    return phi, X, Z


def frame(k, front, back, rng):
    t = k / FPS; phi, X, Z = pose(t); a = -.35 * np.sin(t * .42 + .3); key = np.array([-.74 * np.cos(a) - .52 * np.sin(a), -.50, .52 * np.cos(a) - .74 * np.sin(a) * -1]); key = key / np.linalg.norm(key)
    c, s = np.cos(phi), np.sin(phi); lx, lz = key[0] * c - key[2] * s, key[2] * c + key[0] * s; face = np.sign(c); f, b = None, None
    zero = np.zeros((p.H, p.W, 3), np.float32); dim = lambda l: np.clip(l * 2.2 + .46, 0, 1)
    f = p.lit(front, np.stack([lx, np.full_like(lx, key[1]), np.maximum(lz, .24)], 1), 1) * dim(lz)[None, :, None] if (c > 0).any() else zero
    if (c <= 0).any():
        L = np.stack([-lx, np.full_like(lx, key[1]), np.maximum(-lz, .24)], 1)[::-1]; b = p.lit(back, L, 1) * dim(-lz)[::-1][None, :, None]
    else: b = zero
    im = warp(f.astype(np.float32), b.astype(np.float32), X, Z, np.where(c > 0, 1., -1.), OW, OH, D); return p.develop(im, rng)


if __name__ == "__main__":
    part, of = int(sys.argv[1]), int(sys.argv[2]); only = [int(v) for v in sys.argv[3:]]; z = np.load("out/sewn.npz"); os.makedirs("out/turn", exist_ok=True)
    front, back = p.lie(z["front"], False, 0, 1), p.lie(z["back"], True, 3, 1)
    for k in only or range(part, int(FPS * LONG), of):
        cv2.imwrite(f"out/turn/{k:04d}.png", frame(k, front, back, np.random.default_rng(k)))
