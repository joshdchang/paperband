"""Thread and linen made of their fibres. Nothing here is a tube with a pattern on it: every thread is two plies wound round each other, every
ply is a bundle of fibres wound round each other, and the light is worked out on each fibre.

A stitch is one row of numbers:
  0 x0  1 y0  2 x1  3 y1      where it comes up and where it goes down
  4 b1  5 b2  6 b3            how it wanders sideways on the way (one bow, two, three)
  7 drop                      how far it hangs down
  8 r                         half its thickness
  9 arch                      how far it stands off the cloth in the middle
  10-12, 13-15                its colour where it comes up and where it goes down (linear light)
  16 seed                     0..1, its own
  17 lie                      1: it rests on whatever is under it (a loose thread). 0: it is packed in beside its neighbours
  18 ends                     1 both ends go into the cloth, 2 only the first, 3 only the second, 0 neither
"""
import numpy as np
from numba import njit, prange

COLS = 19
Z, TX, TY, TZ, NX, NY, CR, CG, CB, CORE = range(10)


@njit(cache=True, inline="always")
def rnd(a, b):
    x = np.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - np.floor(x)


@njit(cache=True, inline="always")
def way(t, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop):
    o = b1 * np.sin(3.14159 * t) + b2 * np.sin(6.28318 * t) + b3 * np.sin(9.42478 * t); return x0 + (x1 - x0) * t + ox * o, y0 + (y1 - y0) * t + oy * o + drop * np.sin(3.14159 * t)


@njit(cache=True)
def yarn(G, P, n, R, plies, pitch, seed, c0, c1, flat, rf, wild, F, hairs, light):
    """One thread along P[:n] (x, y, z, how thick), fibre by fibre. Stray fibres go to F, which lies over everything."""
    H, W = G.shape[:2]; rp = R / (1 + 1 / np.sin(3.14159 / plies)) if plies > 1 else R; rc = R - rp if plies > 1 else 0.; rp *= 1.12
    nf = max(5, int((2.5 if R < 12 else 4.2) * rp / rf)); s = 0.; ph0 = seed * 6.2832
    q = max(1, n - 1)
    for j in range(plies):
        for f in range(nf):
            u = rnd(seed * 91.3 + j * 7.7, f * 1.37); rr = rp * np.sqrt(.12 + .88 * u) * (1 + .10 * (rnd(f, seed * 3.1 + j) - .5)); a0 = 6.2832 * rnd(f * 3.3 + j, seed * 17.)
            tone = 1 + .20 * (rnd(f * 5.1, seed * 29. + j) - .5); warm = .05 * (rnd(f * 2.7, seed * 13. + j) - .5); s = 0.; lx = ly = lz = 0.; have = False
            for i in range(n):
                i0, i1 = max(0, i - 1), min(n - 1, i + 1); tx, ty, tz = P[i1, 0] - P[i0, 0], P[i1, 1] - P[i0, 1], P[i1, 2] - P[i0, 2]; l = np.sqrt(tx * tx + ty * ty + tz * tz) + 1e-6; tx /= l; ty /= l; tz /= l
                if i: s += np.sqrt((P[i, 0] - P[i - 1, 0]) ** 2 + (P[i, 1] - P[i - 1, 1]) ** 2 + (P[i, 2] - P[i - 1, 2]) ** 2)
                h = np.sqrt(tx * tx + ty * ty) + 1e-6; ax, ay = -ty / h, tx / h; ux, uy, uz = -tz * tx / h, -tz * ty / h, h
                th = s / pitch * 6.2832 + ph0 + j * 6.2832 / plies; ps = a0 - s / (pitch * .72) * 6.2832 + wild * np.sin(s * .13 / rf * .2 + f)
                o1 = rc * np.cos(th) + rr * np.cos(ps); o2 = rc * np.sin(th) + rr * np.sin(ps); o1 *= flat * P[i, 3]; o2 *= P[i, 3] / flat
                x = P[i, 0] + ax * o1 + ux * o2; y = P[i, 1] + ay * o1 + uy * o2; z = P[i, 2] + uz * o2
                if have:
                    dx, dy, dz = x - lx, y - ly, z - lz; dl = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6; dx /= dl; dy /= dl; dz /= dl
                    if o2 > -.55 * R and dl < 8 * rf + 6:
                        t = i / q; e = np.sqrt(o1 * o1 + o2 * o2) + 1e-6; nx = (ax * o1 + ux * o2) / e; ny = (ay * o1 + uy * o2) / e
                        d1 = rr * np.cos(ps); d2 = rr * np.sin(ps); core = min(1., .5 * e / R + .5 * np.sqrt(d1 * d1 + d2 * d2) / rp)
                        m = max(1, int(np.ceil(np.hypot(x - lx, y - ly) / max(.8, rf)))); r2 = rf * rf
                        for k in range(m):
                            v = (k + 1) / m; cx, cy, cz = lx + (x - lx) * v, ly + (y - ly) * v, lz + (z - lz) * v
                            for yy in range(max(0, int(cy - rf + .5)), min(H, int(cy + rf + .5) + 1)):
                                for xx in range(max(0, int(cx - rf + .5)), min(W, int(cx + rf + .5) + 1)):
                                    d = (xx - cx) ** 2 + (yy - cy) ** 2
                                    if d > r2: continue
                                    zz = cz + np.sqrt(r2 - d)
                                    if zz > G[yy, xx, 0]:
                                        g = G[yy, xx]; g[0] = zz; g[1] = dx; g[2] = dy; g[3] = dz; g[4] = nx; g[5] = ny; g[9] = core
                                        g[6] = (c0[0] * (1 - t) + c1[0] * t) * (tone + warm); g[7] = (c0[1] * (1 - t) + c1[1] * t) * tone; g[8] = (c0[2] * (1 - t) + c1[2] * t) * (tone - warm)
                lx, ly, lz = x, y, z; have = True
    # the ones that got away
    length = s; k = int(length / R * hairs + rnd(seed, 5.5))
    for f in range(k):
        i = int(rnd(seed * 7., f * 1.9) * (n - 1)); t = i / q; a = np.arctan2(P[min(n - 1, i + 1), 1] - P[max(0, i - 1), 1], P[min(n - 1, i + 1), 0] - P[max(0, i - 1), 0]) + (rnd(f, seed * 3.) - .5) * 2.2 + (3.14159 if rnd(f, seed * 5.) > .5 else 0.)
        side = 1. if rnd(f * 2., seed) > .5 else -1.; x = P[i, 0] - np.sin(a) * 0 + side * R * .7 * -np.sin(a); y = P[i, 1] + side * R * .7 * np.cos(a); z = P[i, 2] + R * .6; m = int(R * (1.6 + 5.5 * rnd(f * 3., seed * 2.) ** 2)); bend = (rnd(f * 4., seed * 9.) - .5) * 1.7 / R; rise = rnd(f, seed * 21.) * .5
        for q2 in range(m):
            a += bend + .25 * (rnd(q2 * .37, f + seed * 50.) - .5) / np.sqrt(R); x += np.cos(a); y += np.sin(a); z += rise * (1 - 2 * q2 / m); X, Y = int(np.floor(x)), int(np.floor(y))
            if X < 0 or Y < 0 or X >= W - 1 or Y >= H - 1: break
            if z < G[Y, X, 0] - R * .5: continue
            dl = np.cos(a) * light[0] + np.sin(a) * light[1]; lit = np.sqrt(max(0., 1 - dl * dl)) ** 2 * (.55 + .9 * (1 - q2 / m)); fx, fy = x - X, y - Y; w = .42 * min(1., rf) * (1 - .7 * q2 / m)
            for dy in range(2):
                for dx in range(2):
                    c = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * w; g = F[Y + dy, X + dx]; g[3] = 1 - (1 - g[3]) * (1 - c)
                    g[0] += c * lit * (c0[0] * (1 - t) + c1[0] * t + .02); g[1] += c * lit * (c0[1] * (1 - t) + c1[1] * t + .02); g[2] += c * lit * (c0[2] * (1 - t) + c1[2] * t + .02)


@njit(cache=True)
def sew(G, F, st, light, hairs, rfmin, pitch):
    """Every stitch in the order it was sewn."""
    H, W = G.shape[:2]; P = np.ones((20000, 4), np.float32)
    for q in range(len(st)):
        x0, y0, x1, y1, b1, b2, b3, drop, r, arch = st[q, :10]; seed, lie, ends = st[q, 16], st[q, 17], st[q, 18]
        if max(x0, x1) + abs(b1) + abs(b2) < -40 or min(x0, x1) - abs(b1) - abs(b2) > W + 40 or max(y0, y1) + abs(b1) + abs(drop) < -40 or min(y0, y1) - abs(b1) > H + 40: continue
        chord = np.hypot(x1 - x0, y1 - y0)
        if chord < .8: continue
        ox, oy = -(y1 - y0) / chord, (x1 - x0) / chord; step = max(1., .30 * r); n = min(19999, max(6, int(chord * 1.08 / step) + 2)); low = 0.
        if lie > 0:
            for k in range(1, 24):
                x, y = way(k / 24, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop); X, Y = int(x), int(y)
                if 0 <= X < W and 0 <= Y < H: low = max(low, G[Y, X, 0] * .8)
        else: low = r * .35 * rnd(seed, 3.3)
        for i in range(n):
            t = i / (n - 1); x, y = way(t, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop); d0 = t * chord if ends in (1., 2.) else 1e9; d1 = (1 - t) * chord if ends in (1., 3.) else 1e9
            d = min(d0, d1) / (1.5 * r); dip = 1. if d >= 1 else np.sin(d * 1.5708); bend = 1 - (2 * t - 1) ** 2
            P[i, 0] = x; P[i, 1] = y; P[i, 2] = -2.6 * r + (low + 3.2 * r + arch * bend) * dip; P[i, 3] = .50 + .50 * dip
        rf = max(rfmin, r * .034); yarn(G, P, n, r, 2, pitch * r, seed * 37.7 + q * .013, st[q, 10:13], st[q, 13:16], 1.10 if lie == 0 else 1.0, rf, .5, F, hairs, light)


@njit(cache=True)
def rope(G, F, Q, r, c, light, hairs, rfmin, pitch, seed, lift):
    """A loose thread along Q (x, y, how high above what it lies on; below nothing where that is under -5). lift: 0 lies on what is there, 1 ignores it."""
    H, W = G.shape[:2]; m = len(Q); d = np.zeros(m, np.float32)
    for i in range(1, m): d[i] = d[i - 1] + np.hypot(Q[i, 0] - Q[i - 1, 0], Q[i, 1] - Q[i - 1, 1])
    step = max(1., .30 * r); n = max(4, int(d[-1] / step)); P = np.ones((n, 4), np.float32); z = np.zeros(n, np.float32); j = 0
    for i in range(n):
        s = d[-1] * i / (n - 1)
        while j < m - 2 and d[j + 1] < s: j += 1
        v = (s - d[j]) / max(1e-6, d[j + 1] - d[j]); a, b = Q[max(0, j - 1)], Q[min(m - 1, j + 2)]; p, q = Q[j], Q[j + 1]
        for k in range(3): P[i, k] = .5 * (2 * p[k] + (q[k] - a[k]) * v + (2 * a[k] - 5 * p[k] + 4 * q[k] - b[k]) * v * v + (3 * p[k] - a[k] - 3 * q[k] + b[k]) * v ** 3)
        X, Y = int(P[i, 0]), int(P[i, 1]); u = 0.
        if 0 <= X < W and 0 <= Y < H: u = max(-r, G[Y, X, 0]) * (1 - lift)
        z[i] = u
    w = max(2, int(2.2 * r / step))
    for i in range(n):
        u = -1e9; t = 0.; c0 = 0.
        for k in range(-2 * w, 2 * w + 1):
            if 0 <= i + k < n: g = np.exp(-(k / w) ** 2); t += g * z[i + k]; c0 += g; u = max(u, z[i + k] - .5 * abs(k) * step)
        P[i, 2] += .5 * (t / c0) + .5 * u + r
    yarn(G, P, n, r, 2, pitch * r, seed, c, c, 1.0, max(rfmin, r * .034), .5, F, hairs, light)


@njit(cache=True)
def linen(G, F, pitch, colour, light, seed, hairs, rfmin):
    """Plain weave: over one, under one, and no two yarns alike."""
    H, W = G.shape[:2]; P = np.ones((20000, 4), np.float32); c = np.zeros(3, np.float32); step = pitch / 7
    for d in range(2):
        L, M = (H, W) if d == 0 else (W, H); n = min(19999, int((L + 40) / step))
        for k in range(-1, int(M / pitch) + 2):
            own = seed * 31. + k * 1.713 + d * 57.; fat = .43 * (.86 + .30 * rnd(own, 1.)); tone = .80 + .42 * rnd(own, 2.); off = (rnd(own, 3.) - .5) * .22 * pitch; w1, w2 = rnd(own, 4.) * 6.28, rnd(own, 5.) * 6.28
            for j in range(3): c[j] = colour[j] * tone
            for i in range(n):
                s = -20 + i * step; a = (k + .5) * pitch + off + .16 * pitch * np.sin(s / pitch * .11 + w1) + .10 * pitch * np.sin(s / pitch * .37 + w2); up = np.cos((s / pitch - .5) * 3.14159) * (1 if (k % 2 == 0) else -1) * (1 if d == 0 else -1)
                slub = 1.; z = up * pitch * .20 - pitch * .30
                if d == 0: P[i, 0], P[i, 1] = a, s
                else: P[i, 0], P[i, 1] = s, a
                P[i, 2] = z
            yarn(G, P, n, fat * pitch, 1, pitch * 3.4, own, c, c, 1.18, max(rfmin, pitch * .019), .35, F, hairs, light)


@njit(parallel=True, cache=True)
def dye(G, F, col, row, table, dx, dy, deep):
    """Each patch in its own two colours, warp and weft, and sunk along the seams. table: row, column, (up, across), rgb."""
    H, W = F.shape[:2]
    for y in prange(H):
        for x in range(W):
            o = 1 if abs(G[y, x, 1]) > abs(G[y, x, 2]) else 0; G[y, x, 0] -= deep * max(dx[x], dy[y])
            for i in range(3): c = table[row[y], col[x], o, i]; G[y, x, 6 + i] *= c; F[y, x, i] *= c * .8


@njit(parallel=True, cache=True, fastmath=True)
def shade(G, soft, wide, pool, lamp, V, reach, D2):
    """Each fibre as a fibre: bright across its length, a hard glint and a broad coloured one, dark where it is deep in the bundle."""
    H, W = G.shape[:2]; out = np.zeros((H, W, 3), np.float32)
    for y in prange(H):
        for x in range(W):
            lx, ly, lz = lamp[0] - x, lamp[1] - y, lamp[2]; ld = np.sqrt(lx * lx + ly * ly + lz * lz); fall = D2 / (ld * ld); lx /= ld; ly /= ld; lz /= ld; lh = np.hypot(lx, ly) + 1e-6
            hx, hy, hz = lx + V[0], ly + V[1], lz + V[2]; hn = np.sqrt(hx * hx + hy * hy + hz * hz); hx /= hn; hy /= hn; hz /= hn
            g = G[y, x]; z0 = g[0]; sh = 0.
            for k in range(1, 30):
                d = (k * .8 + k * k * .055) * reach; X = int(x + lx / lh * d); Y = int(y + ly / lh * d)
                if X < 0 or Y < 0 or X >= W or Y >= H: break
                o = G[Y, X, 0] - (z0 + d * lz / lh + .5)
                if o > 0: sh = max(sh, min(1., o / (.8 * reach + .05 * d)))
                if sh >= 1: break
            occ = min(1., max(0., (soft[y, x] - z0) / (3.2 * reach))); far = min(1., max(0., (wide[y, x] - z0) / (7. * reach))); lit = 1 - .94 * sh; amb = .20 * (1 - .75 * occ) * (1 - .6 * far)
            tx, ty, tz = g[1], g[2], g[3]; nx, ny = g[4], g[5]; nz = np.sqrt(max(0., 1 - nx * nx - ny * ny)); tl = tx * lx + ty * ly + tz * lz; sil = np.sqrt(max(0., 1 - tl * tl)); th = tx * hx + ty * hy + tz * hz; sp = np.sqrt(max(0., 1 - th * th))
            nl = nx * lx + ny * ly + nz * lz; wrap = max(0., (nl + .28) / 1.28); deep = .30 + .70 * g[9] ** 2.2
            p2 = sp * sp; p4 = p2 * p2; p8 = p4 * p4; p16 = p8 * p8; p32 = p16 * p16; s1, s2 = p32 * p32 * p32 * p8 * p4 * p2, p16 * p4; d = wrap * sil * lit; k0 = pool[y, x] * fall
            for k in range(3):
                c = g[6 + k]; thru = c * (1.35 * d + amb) * deep  # what goes into the fibre comes out its own colour, deeper the more fibres it crossed
                thru = thru * (.72 + .28 * c / (g[6] + g[7] + g[8] + 1e-4) * 3)
                out[y, x, k] = k0 * (thru + lit * max(0., nl + .15) * deep * (s1 * (.045 + .42 * c) * 2.0 + s2 * c * .85))
    return out


@njit(cache=True)
def pricks(G, p, r):
    """Where a needle has been and the thread is gone: a small dark hole, the weave pushed aside round it. p: x, y, how open."""
    H, W = G.shape[:2]; R = int(3 * r) + 2
    for q in range(len(p)):
        x, y, o = p[q]
        for j in range(max(0, int(y) - R), min(H, int(y) + R + 1)):
            for i in range(max(0, int(x) - R), min(W, int(x) + R + 1)):
                d = np.hypot(i + .5 - x, j + .5 - y) / r; k = o * np.exp(-(d / .95) ** 4); g = G[j, i]; g[0] -= 3.4 * r * k - .5 * r * o * np.exp(-((d - 1.7) / .6) ** 2)
                for c in range(6, 9): g[c] *= 1 - .86 * k
