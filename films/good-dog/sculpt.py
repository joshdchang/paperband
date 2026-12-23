"""Sculpting by adding and taking away soft lumps. A `Lump` holds a list of them, each in a named stuff; `solid` turns it into meshes, one for each stuff, and `look` into flat pictures from the front (what stuff, how near, which way it faces) for the layers that are flat.

x to the right, y away from us, z up."""
import numpy as np, math
from numba import njit, prange
CONE, EGG, RING, BOX = range(4)


@njit(cache=True)
def one(k, p, x, y, z):
    if k == 0:  # a line from a to b, ra thick at one end and rb at the other
        ax, ay, az = p[0], p[1], p[2]; bx = p[3] - ax; by = p[4] - ay; bz = p[5] - az; ra, rb = p[6], p[7]; l2 = bx * bx + by * by + bz * bz + 1e-12; rr = ra - rb; a2 = l2 - rr * rr; il2 = 1 / l2
        px = x - ax; py = y - ay; pz = z - az; yy = px * bx + py * by + pz * bz; zz = yy - l2; qx = px * l2 - bx * yy; qy = py * l2 - by * yy; qz = pz * l2 - bz * yy; x2 = qx * qx + qy * qy + qz * qz; y2 = yy * yy * l2; z2 = zz * zz * l2
        k_ = (1. if rr > 0 else -1. if rr < 0 else 0.) * rr * rr * x2
        if (1. if zz > 0 else -1.) * a2 * z2 > k_: return math.sqrt(x2 + z2) * il2 - rb
        if (1. if yy > 0 else -1.) * a2 * y2 < k_: return math.sqrt(x2 + y2) * il2 - ra
        return (math.sqrt(max(x2 * a2 * il2, 0.)) + yy * rr) * il2 - ra
    if k == 1 or k == 3:
        px = x - p[0]; py = y - p[1]; pz = z - p[2]; u = p[6] * px + p[7] * py + p[8] * pz; v = p[9] * px + p[10] * py + p[11] * pz; w = p[12] * px + p[13] * py + p[14] * pz
        if k == 1:
            a = math.sqrt((u / p[3]) ** 2 + (v / p[4]) ** 2 + (w / p[5]) ** 2); b = math.sqrt((u / p[3] ** 2) ** 2 + (v / p[4] ** 2) ** 2 + (w / p[5] ** 2) ** 2); return a * (a - 1) / (b + 1e-9) if a > 1e-6 else -min(p[3], p[4], p[5])
        r = p[15]; a = abs(u) - p[3] + r; b = abs(v) - p[4] + r; c = abs(w) - p[5] + r; return math.sqrt(max(a, 0) ** 2 + max(b, 0) ** 2 + max(c, 0) ** 2) + min(max(a, max(b, c)), 0) - r
    px = x - p[0]; py = y - p[1]; pz = z - p[2]; h = px * p[3] + py * p[4] + pz * p[5]; q = math.sqrt(max(px * px + py * py + pz * pz - h * h, 0)) - p[6]; return math.sqrt(q * q + h * h) - p[7]


@njit(cache=True)
def every(K, M, B, O, P, idx, n, x, y, z, d):  # nearest of each stuff, softly joined
    d[:] = 1e3
    for j in range(n):
        i = idx[j]; v = one(K[i], P[i], x, y, z); k = B[i]; m = M[i]
        if O[i] > 0:
            if k <= 0: d[m] = min(d[m], v)
            else: h = max(k - abs(d[m] - v), 0.) / k; d[m] = min(d[m], v) - h * h * k * .25
        else:
            for q in range(len(d)):
                if m >= 0 and q != m: continue
                if k <= 0: d[q] = max(d[q], -v)
                else: h = max(k - abs(d[q] + v), 0.) / k; d[q] = max(d[q], -v) + h * h * k * .25


@njit(parallel=True, cache=True)
def _grid(K, M, B, O, P, C, R, nm, lo, h, nx, ny, nz):
    S = 16; bx = (nx + S - 1) // S; by = (ny + S - 1) // S; bz = (nz + S - 1) // S; out = np.full((nm, nx, ny, nz), np.float32(1e3)); N = len(K)
    for b in prange(bx * by * bz):
        i0 = b // (by * bz) * S; j0 = b // bz % by * S; k0 = b % bz * S; half = S * h * .5; cx = lo[0] + i0 * h + half; cy = lo[1] + j0 * h + half; cz = lo[2] + k0 * h + half; rad = half * 1.7321; idx = np.empty(N, np.int64); n = 0; d = np.empty(nm)
        for i in range(N):
            if math.sqrt((C[i, 0] - cx) ** 2 + (C[i, 1] - cy) ** 2 + (C[i, 2] - cz) ** 2) - R[i] < rad + abs(B[i]) + 3 * h: idx[n] = i; n += 1
        if n == 0: continue
        for i in range(i0, min(i0 + S, nx)):
            for j in range(j0, min(j0 + S, ny)):
                for k in range(k0, min(k0 + S, nz)):
                    every(K, M, B, O, P, idx, n, lo[0] + i * h, lo[1] + j * h, lo[2] + k * h, d)
                    for m in range(nm): out[m, i, j, k] = d[m]
    return out


@njit(cache=True)
def march(K, M, B, O, P, idx, n, x, z, y0, y1, h, d):
    y = y0; m = 0; v = 1e3
    for _ in range(200):
        every(K, M, B, O, P, idx, n, x, y, z, d); m = int(np.argmin(d)); v = d[m]
        if v < h * .25 or y > y1: break
        y = y + max(v * .7, h * .2)
    return y, m, v


@njit(parallel=True, cache=True)
def _look(K, M, B, O, P, C, R, nm, x0, z1, h, W, H, y0, y1):
    what = np.full((H, W), -1, np.int32); near = np.full((H, W), np.float32(y1)); face = np.zeros((H, W, 3), np.float32); N = len(K)
    for r in prange(H):
        d = np.empty(nm); idx = np.empty(N, np.int64); z = z1 - (r + .5) * h
        for c in range(W):
            x = x0 + (c + .5) * h; n = 0
            for i in range(N):
                if (C[i, 0] - x) ** 2 + (C[i, 2] - z) ** 2 < (R[i] + abs(B[i])) ** 2: idx[n] = i; n += 1
            if n == 0: continue
            y, m, v = march(K, M, B, O, P, idx, n, x, z, y0, y1, h, d)
            if y > y1 or v >= h * .5: continue
            what[r, c] = m; near[r, c] = y; e = h * .7; g = np.empty(3)
            for a in range(3):
                every(K, M, B, O, P, idx, n, x + (e if a == 0 else 0), y + (e if a == 1 else 0), z + (e if a == 2 else 0), d); g[a] = d[m]
                every(K, M, B, O, P, idx, n, x - (e if a == 0 else 0), y - (e if a == 1 else 0), z - (e if a == 2 else 0), d); g[a] -= d[m]
            q = math.sqrt((g * g).sum()) + 1e-9
            for a in range(3): face[r, c, a] = g[a] / q
    return what, near, face


def turn(yaw=0, pitch=0, roll=0):
    """degrees: yaw about z, pitch about x, roll about y (clockwise as we see it)"""
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll)); Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Y = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]]); return Y @ X @ Z


class Lump:
    """at: where its own (0, 0, 0) is; R: how it is turned; s: how big. `sub` makes a part with its own place inside this one."""
    def __init__(L, at=(0, 0, 0), R=None, s=1., root=None): L.at = np.asarray(at, float); L.R = np.eye(3) if R is None else R; L.s = s; L.root = root or L; L.rows = [] if root is None else None; L.names = [] if root is None else None
    def sub(L, at=(0, 0, 0), R=None, s=1.): return Lump(L.w(at), L.R @ (np.eye(3) if R is None else R), L.s * s, L.root)
    def w(L, p): return L.at + L.R @ (np.asarray(p, float) * L.s)
    def m(L, name):
        N = L.root.names
        if name not in N: N.append(name)
        return N.index(name)
    def _add(L, kind, stuff, k, op, p, c, r): q = np.zeros(16); q[:len(p)] = p; L.root.rows.append((kind, -1 if stuff is None else L.m(stuff), k * L.s, op, q, np.asarray(c, float), r)); return L
    def cone(L, stuff, a, b, ra, rb=None, k=.05, op=1): rb = ra if rb is None else rb; A, B = L.w(a), L.w(b); return L._add(CONE, stuff, k, op, [*A, *B, ra * L.s, rb * L.s], (A + B) / 2, np.linalg.norm(A - B) / 2 + max(ra, rb) * L.s)
    def limb(L, stuff, P, r, k=.05, n=None, op=1):
        """a bent, tapering length through the points"""
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P))
        if n: P, r = curve(P, n), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)
        for i in range(len(P) - 1): L.cone(stuff, P[i], P[i + 1], r[i], r[i + 1], k, op)
        return L
    def egg(L, stuff, c, r, R=None, k=.05, op=1): r = np.broadcast_to(np.asarray(r, float), 3) * L.s; Q = L.R @ (np.eye(3) if R is None else R); return L._add(EGG, stuff, k, op, [*L.w(c), *r, *Q.T.ravel()], L.w(c), r.max())
    def box(L, stuff, c, h, R=None, r=.02, k=0., op=1): h = np.asarray(h, float) * L.s; Q = L.R @ (np.eye(3) if R is None else R); return L._add(BOX, stuff, k, op, [*L.w(c), *h, *Q.T.ravel(), r * L.s], L.w(c), np.linalg.norm(h))
    def ring(L, stuff, c, axis, R, r, k=0., op=1): a = L.R @ (np.asarray(axis, float) / np.linalg.norm(axis)); return L._add(RING, stuff, k, op, [*L.w(c), *a, R * L.s, r * L.s], L.w(c), (R + r) * L.s)
    def cut(L, kind, *a, **k): return getattr(L, kind)(None, *a, op=-1, **k)
    def pack(L): Q = L.root.rows; return (np.array([q[0] for q in Q]), np.array([q[1] for q in Q]), np.array([q[2] for q in Q], float), np.array([q[3] for q in Q]), np.array([q[4] for q in Q]), np.array([q[5] for q in Q]), np.array([q[6] for q in Q]))
    def solid(L, h=.015, bump=None):
        """{stuff: (points, triangles)}. bump(points)-> how far to push the surface out"""
        from skimage.measure import marching_cubes
        K, M, B, O, P, C, R = L.pack(); out = {}
        for i, name in enumerate(L.root.names):  # each stuff only where it is, with whatever was taken away after it
            mine = np.flatnonzero(M == i); use = np.array([q for q in range(len(K)) if M[q] == i or (O[q] < 0 and M[q] < 0 and q > mine[0])]); add = mine[O[mine] > 0]; lo = (C[add] - R[add, None]).min(0) - 4 * h; hi = (C[add] + R[add, None]).max(0) + 4 * h; n = np.ceil((hi - lo) / h).astype(int) + 1; mm = np.where(M[use] == i, 0, -1)
            g = _grid(K[use], mm, B[use], O[use], P[use], C[use], R[use], 1, lo, h, *n)[0]
            if g.min() < 0: V, F, _, _ = marching_cubes(np.minimum(g, 4 * h), 0.); out[name] = (V * h + lo, F[:, ::-1])
        return out
    def look(L, x0, x1, z0, z1, h, y0=-4., y1=4.):
        """from straight in front: (what stuff, how near, which way it faces), and the names"""
        return (*_look(*L.pack(), len(L.root.names), x0, z1, h, int(round((x1 - x0) / h)), int(round((z1 - z0) / h)), y0, y1), L.root.names)


def curve(P, n, closed=False):
    """a smooth line through points, evenly walked"""
    from scipy.interpolate import splprep, splev
    P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if closed else P; d = np.linalg.norm(np.diff(P, axis=0), axis=1); keep = np.r_[True, d > 1e-9]; P = P[keep]; t, _ = splprep(P.T, s=0, per=closed, k=min(3, len(P) - 1)); u = np.linspace(0, 1, n * 6); Q = np.array(splev(u, t)).T; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; g = np.linspace(0, s[-1], n, endpoint=not closed); return np.stack([np.interp(g, s, Q[:, i]) for i in range(P.shape[1])], 1)


def noise(P, f=1., seed=0, octaves=3):
    """soft lumpiness at points (n, 3), about -1..1"""
    from scipy.ndimage import map_coordinates
    g = np.random.default_rng(seed).normal(size=(32, 32, 32)); out = 0
    for o in range(octaves): out = out + map_coordinates(g, (np.asarray(P).T * f * 2 ** o + 7 * o) % 32, order=1, mode="grid-wrap") * .5 ** o
    return out * .6
