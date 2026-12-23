"""Thread, cloth and light. A stitch is a length of thread with a real place, so whatever is sewn has a back as well as a front.

A stitch: x0 y0 x1 y1 (from, to), b1 b2 b3 (how it wanders sideways on the way: one bow, two, three), drop (how far it hangs down),
r (half its thickness), arch (how far it stands off the cloth), three numbers of colour where it goes in and three where it comes out, and a
number of its own (for its fuzz).
"""
import numpy as np
from numba import njit, prange

@njit(cache=True, inline="always")
def way(t, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop):
    o = b1 * np.sin(3.14159 * t) + b2 * np.sin(6.28318 * t) + b3 * np.sin(9.42478 * t); return x0 + (x1 - x0) * t + ox * o, y0 + (y1 - y0) * t + oy * o + drop * np.sin(3.14159 * t)


@njit(cache=True)
def lay(st, H, W):
    """The stitches in the order they were sewn, each lying over what is already there."""
    Z = np.zeros((H, W), np.float32); T = np.zeros((H, W, 2), np.float32); U = np.zeros((H, W), np.float32); A = np.zeros((H, W), np.float32)
    C = np.zeros((H, W, 3), np.float32); I = np.zeros((H, W), np.float32)
    for q in range(len(st)):
        x0, y0, x1, y1, b1, b2, b3, drop, r, arch = st[q, :10]
        chord = np.hypot(x1 - x0, y1 - y0)
        if chord < .5: continue
        ox, oy = -(y1 - y0) / chord, (x1 - x0) / chord; loose = abs(b1) + abs(b2) + abs(b3) + abs(drop)
        n = 1 if chord < 30 and loose < .4 else min(240, 4 + int(chord / 9))
        L = 0.; px, py = x0, y0
        for k in range(1, n + 1):
            qx, qy = way(k / n, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop); L += np.hypot(qx - px, qy - py); px, py = qx, qy
        base = 0.
        for k in range(1, 6):
            qx, qy = way(k / 6, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop); bx, by = int(qx), int(qy)
            if 0 <= bx < W and 0 <= by < H: base = max(base, Z[by, bx] * .55)
        base = min(base, 3.2 * r)
        s0 = 0.; px, py = x0, y0
        for k in range(1, n + 1):
            qx, qy = way(k / n, x0, y0, x1, y1, ox, oy, b1, b2, b3, drop)
            dx, dy = qx - px, qy - py; l = np.hypot(dx, dy)
            if l < 1e-4: continue
            dx /= l; dy /= l
            for y in range(max(0, int(min(py, qy) - r - 1)), min(H, int(max(py, qy) + r + 2))):
                for x in range(max(0, int(min(px, qx) - r - 1)), min(W, int(max(px, qx) + r + 2))):
                    a = (x - px) * dx + (y - py) * dy
                    if (a < 0 and k > 1) or (a > l and k < n):
                        if a < -r * .5 or a > l + r * .5: continue
                    ac = min(max(a, 0.), l); d = np.hypot(x - px - ac * dx, y - py - ac * dy); f = min(max((s0 + ac) / L, 0.), 1.)
                    e = min(f, 1 - f) * L / (2.2 * r); e = min(e, 1.); w = r * (.78 + .22 * np.sqrt(e))
                    if d >= w: continue
                    u = ((x - px) * -dy + (y - py) * dx) / w; u = min(max(u, -1.), 1.)
                    up = 1 - (2 * f - 1) ** 4
                    z = (base + arch * up) * min(1., e + .15) + w * np.sqrt(1 - u * u) * (.35 + .65 * e) + .3
                    if z > Z[y, x]:
                        Z[y, x] = z; T[y, x, 0] = dx; T[y, x, 1] = dy; U[y, x] = u; A[y, x] = s0 + ac; I[y, x] = st[q, 16]
                        for c in range(3): C[y, x, c] = st[q, 10 + c] * (1 - f) + st[q, 13 + c] * f
            s0 += l; px, py = qx, qy
    return Z, T, U, A, C, I


def cloth(H, W, pitch, seed=0):
    """Plain linen: over one, under one, no two threads alike. Its height, and how light it is."""
    rng = np.random.default_rng(seed)
    import cv2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    drift = lambda s, a: cv2.resize(rng.normal(0, a, (H // s + 3, W // s + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    xx = xx + drift(120, pitch * .35); yy = yy + drift(120, pitch * .35)
    i, j = xx / pitch, yy / pitch; ii, jj = np.floor(i).astype(int), np.floor(j).astype(int); u, v = (i - ii) * 2 - 1, (j - jj) * 2 - 1
    fat = rng.uniform(.74, 1.04, (2, max(H, W) // int(pitch) + 60)); tone = rng.normal(1, .13, (2, max(H, W) // int(pitch) + 60)).clip(.6, 1.5)
    warp = np.sqrt(np.clip(1 - (u / fat[0][ii % fat.shape[1]]) ** 2, 0, 1)); weft = np.sqrt(np.clip(1 - (v / fat[1][jj % fat.shape[1]]) ** 2, 0, 1))
    over = (ii + jj) % 2 == 0
    a = warp * (.55 + .45 * np.cos(v * 1.3)) * np.where(over, 1, .45); b = weft * (.55 + .45 * np.cos(u * 1.3)) * np.where(over, .45, 1)
    z = np.maximum(a, b) * pitch * .3
    t = np.where(a > b, tone[0][ii % fat.shape[1]], tone[1][jj % fat.shape[1]]) * (1 + drift(9, .05)) * (1 + drift(2, .07))
    return z.astype(np.float32), t.astype(np.float32)


@njit(parallel=True, cache=True)
def shade(Z, T, U, A, C, I, CZ, CT, soft, ao, L, ground, ply):
    """Light from one side. Silk throws it back across the thread, so a stitch is bright or dark by which way it runs."""
    H, W = Z.shape; out = np.zeros((H, W, 3), np.float32)
    for y in prange(H):
        for x in range(W):
            lx, ly, lz = L[x]; lh = np.hypot(lx, ly) + 1e-6; hx, hy, hz = lx, ly, lz + 1.; hn = np.sqrt(hx * hx + hy * hy + hz * hz) + 1e-6; hx /= hn; hy /= hn; hz /= hn
            z0 = Z[y, x] if Z[y, x] > 0 else CZ[y, x] * .25
            sh = 0.
            for k in range(1, 34):
                g = k * 1.5 + k * k * .03; X = int(x + lx / lh * g); Y = int(y + ly / lh * g)
                if X < 0 or Y < 0 or X >= W or Y >= H: break
                over = Z[Y, X] - (z0 + g * lz / lh)
                if over > 0: sh = max(sh, min(1., over / 1.6))
            occ = min(1., max(0., (ao[y, x] - z0) * .085)); lit = (1 - .9 * sh); amb = .10 * (1 - .85 * occ)
            pool = soft[y, x]
            if Z[y, x] > 0:
                u = U[y, x]; c = np.sqrt(max(0., 1 - u * u)); tx, ty = T[y, x]; nx, ny = -ty * u, tx * u
                ph = A[y, x] / ply * 6.2832 + 1.9 * np.arcsin(u) + I[y, x] * 6.28; g = np.sin(ph); groove = 1 - .30 * max(0., 1 - abs(g) * 3.2)
                nx += tx * .22 * np.cos(ph); ny += ty * .22 * np.cos(ph)
                fx, fy, fz = tx - .30 * -ty * c, ty - .30 * tx * c, .30 * u  # the fibres wind round the thread
                fn = np.sqrt(fx * fx + fy * fy + fz * fz); fx /= fn; fy /= fn; fz /= fn
                h = np.sin(A[y, x] * .21 + u * 19. + I[y, x] * 91.7) * np.sin(A[y, x] * .073 - u * 31. + I[y, x] * 37.1)
                dif = max(0., nx * lx + ny * ly + c * lz); dl = fx * lx + fy * ly + fz * lz; sil = np.sqrt(max(0., 1 - dl * dl))
                th = fx * hx + fy * hy + fz * hz; sp = np.sqrt(max(0., 1 - th * th)); s1 = sp ** 60; s2 = sp ** 14
                d = (.55 * dif + .45 * dif * sil) * lit
                for k in range(3):
                    col = C[y, x, k]
                    out[y, x, k] = pool * groove * (1 + .16 * h) * (col * (1.25 * d + amb) + lit * c * (s1 * (.55 * col + .035) * 1.9 + s2 * col * .55))
            else:
                x1, y1 = min(W - 1, x + 1), min(H - 1, y + 1); gx = CZ[y, x1] - CZ[y, max(0, x - 1)]; gy = CZ[y1, x] - CZ[max(0, y - 1), x]
                n = np.sqrt(gx * gx * .3 + gy * gy * .3 + 1); dif = max(0., (-gx * .55 * lx - gy * .55 * ly + lz) / n)
                for k in range(3): out[y, x, k] = pool * CT[y, x] * ground[k] * (1.1 * dif * lit + amb)
    return out
