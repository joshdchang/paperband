"""The quilt turned over, and what is on the back of it: worked out from the front, stitch by stitch, never drawn."""
import cv2, numpy as np
from functools import lru_cache
from numba import njit
import cast, ground, lens
from cast import CAST, ORDER, corner, hole
from cloth import *
from lens import Sheet, relief

QW, QH, D = 3 * PW, 3 * PH, 2.6
flip = lambda p: np.c_[QW - np.asarray(p, float)[:, 0], np.asarray(p, float)[:, 1:]]
linen = lambda c, r: [q * .86 for q in cast.linen(2 - c, r)] if 0 <= c < 3 else cast.linen(c, r)


def under(st, far=64, loose=1.):
    """Where the needle went between one stitch and the next: from the end of this one to the start of that, on the other side."""
    a, b = st[:-1], st[1:]; P = np.c_[a[:, 2:4], b[:, :2]]; d = np.hypot(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); ok = (d < far) & (d > 2.2); o = np.array(a[ok]); o[:, :4] = P[ok]; o[:, 9] = R * .5 + .02 * d[ok]; o[:, 4] = loose * (np.modf(o[:, 16] * 91.7)[0] - .5) * .16 * d[ok]; q = flip(o[:, :2]), flip(o[:, 2:4]); o[:, :2], o[:, 2:4] = q; o[:, 4] *= -1; return o


@lru_cache(None)
def behind(c, r): return under(ground.patch(2 - c, r))
def on(box): return np.concatenate([behind(c, r) for c in range(3) for r in range(3) if c * PW < box[2] and (c + 1) * PW > box[0] and r * PH < box[3] and (r + 1) * PH > box[1]] or [np.zeros((0, 19), np.float32)])


def floats(at):
    """The red thread as it goes from one person's hand to where the next one's end comes up. at: name -> which drawing each was left at."""
    o = []
    for a, b in zip(ORDER[:-1], ORDER[1:]):
        if not (cast.here(a) and cast.here(b)): continue
        h = cast.sewn(a)["hand"]; p, q = h[int(at.get(a, CAST[a].get("start", 0))) % len(h)] + corner(a), hole(b); o.append((a, b, flip([p])[0], flip([q])[0]))
    return o


@njit(cache=True)
def warp(A, B, T, X, Zd, face, OW, OH, D, lit):
    """Every column of the quilt to where it stands; the nearer one hides the further; T is the table under it."""
    H, W = A.shape[:2]; o = T.copy(); depth = np.full(OW, 1e9, np.float32); col = np.full(OW, -1., np.float32)
    for i in range(W - 1):
        a = (X[i] * D / (D + Zd[i]) * .5 + .5) * OW; b = (X[i + 1] * D / (D + Zd[i + 1]) * .5 + .5) * OW; lo, hi = min(a, b), max(a, b)
        for x in range(max(0, int(np.ceil(lo - .5))), min(OW - 1, int(np.floor(hi - .5))) + 1):
            f = (x + .5 - a) / (b - a) if abs(b - a) > 1e-9 else 0.; z = Zd[i] * (1 - f) + Zd[i + 1] * f
            if z < depth[x]: depth[x] = z; col[x] = i + f
    for x in range(OW):
        if col[x] < 0: continue
        i = int(col[x]); f = col[x] - i; k = (D + depth[x]) / D; back = face[i] < 0; g0 = lit[i]
        for y in range(OH):
            v = (((y + .5) / OH - .5) * (OH / OW) * k) * W / H / SC + .5
            if v < 0 or v >= 1: continue
            r = v * H - .5; j = int(max(0, r)); g = min(max(r - j, 0.), 1.); j1 = min(H - 1, j + 1); i0, i1 = i, min(W - 1, i + 1)
            if back: i0, i1 = W - 1 - i0, W - 1 - i1
            S = B if back else A
            for c in range(3): o[y, x, c] = g0 * ((S[j, i0, c] * (1 - f) + S[j, i1, c] * f) * (1 - g) + (S[j1, i0, c] * (1 - f) + S[j1, i1, c] * f) * g)
    return o


SC = .93  # how much of the picture's width the quilt takes
ease = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)


def pose(t, W, start, take, lag):
    """Which way each column of the cloth faces. One edge goes first and the rest follows."""
    s = np.linspace(-1, 1, W); phi = -np.pi * ease((t - start - lag * (1 + s) / 2) / take); phi = phi + .045 * np.sin(2.6 * t + 2.3 * s) * np.exp(-max(0, t - start - take - lag) * 1.2) * smooth_(t - start); d = 2 * SC / (W - 1); X = np.r_[0, np.cumsum(np.cos(phi[1:]) * d)]; Z = np.r_[0, np.cumsum(-np.sin(phi[1:]) * d)]; Z = Z - (Z.min() + Z.max()) / 2
    for _ in range(6): q = X * D / (D + Z); X = X - (q.min() + q.max()) / 2
    return phi, X, Z


smooth_ = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def table(w, h): s = Sheet((-9000, -9000, -9000 + w / .8, -9000 + h / .8), .8, None, cast.linen); return s.draw()[:h, :w]


def turned(front, back, T, t, start=.25, take=2.3, lag=.8, SS=2):
    """One drawing of it going over. front, back, T: lit pictures of the two sides and of the table."""
    W = front.shape[1]; phi, X, Z = pose(t, W, start, take, lag); c, s = np.cos(phi), np.sin(phi); a = np.array([-.62, .58]); l = np.abs(a[0] * -s * np.sign(c) + a[1] * np.abs(c)) / .58; lit = np.clip(.16 + .84 * l, .1, 1.35).astype(np.float32); OW, OH = lens.W * SS, lens.H * SS
    o = warp(front, back, np.zeros((OH, OW, 3), np.float32) - 1, X, Z, np.where(c > 0, 1., -1.), OW, OH, D, lit); m = (o[..., :1] >= 0).astype(np.float32); sm = cv2.resize(m, (OW // 8, OH // 8), interpolation=cv2.INTER_AREA); high = float(np.abs(Z).max()); sh = cv2.warpAffine(sm, np.float32([[1, 0, 4 + 34 * high], [0, 1, 6 + 44 * high]]), (OW // 8, OH // 8)); sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 3 + 16 * high), (OW, OH))[..., None]
    return cv2.resize(np.where(m > 0, o, T * (1 - .8 * sh)).astype(np.float32), (lens.W, lens.H), interpolation=cv2.INTER_AREA)
