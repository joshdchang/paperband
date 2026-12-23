"""compiled single-pass pixel kernels"""

import numpy as np
from numba import njit
from math import tanh, exp, sin, modf

J = njit(fastmath=True, cache=True)


@J
def ss(a, b, x):
    x = (x - a) / (b - a)
    x = 0.0 if x < 0 else (1.0 if x > 1 else x)
    return x * x * (3 - 2 * x)


@J
def sstep(a, b, x):
    o = np.empty_like(x)
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            o[i, j] = ss(a, b, x[i, j])
    return o


@J
def lines(u, v, p, eps, phi):
    o = np.empty_like(u)
    for i in range(u.shape[0]):
        for j in range(u.shape[1]):
            d = (1 + p) * u[i, j] - p * v[i, j]
            o[i, j] = 0.0 if d > eps else -tanh(phi * (d - eps))
    return o


@J
def pencil(g, L, h0, h1, h2, pp, gamma, tone, line):
    o = np.empty_like(g)
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            d = 1 - g[i, j]
            d = 0.0 if d < 0 else (1.0 if d > 1 else d)
            d = d**gamma * tone
            a = ss(-0.05, 0.10, d * 0.80 - h0[i, j])
            b = ss(-0.05, 0.10, d * 1.05 - 0.38 - h1[i, j])
            c = ss(-0.05, 0.10, d * 1.2 - 0.72 - h2[i, j])
            l = min(1.0, max(0.0, L[i, j] * line))
            o[i, j] = (1 - (1 - 0.62 * a) * (1 - 0.6 * b) * (1 - 0.65 * c) * (1 - d * 0.30) * (1 - 0.92 * l)) * (0.74 + 0.32 * pp[i, j])
    return o


@J
def lay(im, ink, c, k):
    o = np.empty_like(im)
    for i in range(im.shape[0]):
        for j in range(im.shape[1]):
            a = min(1.0, max(0.0, ink[i, j] * k))
            for q in range(3):
                o[i, j, q] = im[i, j, q] * (1 - a) + c[q] * a
    return o


@J
def wax(im, m, o, pp, c, prog, k):
    r = im.copy()
    for i in range(im.shape[0]):
        for j in range(im.shape[1]):
            M = m[i, j]
            if M < 0.004:
                continue
            cov = ss(0.02, -0.02, o[i, j] - prog * 0.985)
            if cov <= 0:
                continue
            a = cov * ss(0.16, 0.42, pp[i, j] + 0.23 * cov * M) * min(1.0, M * 1.1) * k
            s = 0.88 + 0.24 * ((o[i, j] * 37) % 1.0)
            for q in range(3):
                r[i, j, q] = im[i, j, q] * (1 - a) + min(1.0, c[q] * s) * a
    return r


@J
def waxline(im, m, pp, c, k):
    r = im.copy()
    for i in range(im.shape[0]):
        for j in range(im.shape[1]):
            M = min(1.0, m[i, j])
            if M < 0.004:
                continue
            a = M * ss(0.10, 0.44, pp[i, j] + 0.12 * M) * k
            for q in range(3):
                r[i, j, q] = im[i, j, q] * (1 - a) + c[q] * a
    return r


@J
def rub(im, m, D, pp, c, k):
    """wax rubbed on: m how much colour is asked for, D how each stroke lies, pp the paper's high points"""
    r = im.copy()
    mean = (c[0] + c[1] + c[2]) / 3
    for i in range(im.shape[0]):
        for j in range(im.shape[1]):
            M = m[i, j]
            if M < 0.02:
                continue
            d = D[i, j]
            M = 1.0 if M > 1 else M
            P = M**0.8 * (0.42 + 1.06 * d)
            a = ss(-0.15, 0.17, P - 0.10 - 0.84 * pp[i, j]) * k
            if a <= 0.003:
                continue
            t = (0.55 - d) * 0.80 + (0.5 - pp[i, j]) * 0.16  # thick wax is deep and glossy, thin wax shows the sheet
            for q in range(3):
                v = c[q] * (1 + 0.52 * t) - (c[q] - mean) * 0.22 * t
                v = 0.0 if v < 0 else (1.0 if v > 1 else v)
                r[i, j, q] = im[i, j, q] * (1 - a) + v * a
    return r


@J
def chalk(im, g, D, pp, c):
    """dry chalk dragged on its side: mostly grain, a little streak"""
    r = im.copy()
    for i in range(im.shape[0]):
        for j in range(im.shape[1]):
            M = g[i, j]
            if M < 0.02:
                continue
            M = 1.0 if M > 1 else M
            P = M**0.72 * (0.78 + 0.46 * D[i, j])
            a = ss(-0.16, 0.20, P * 1.12 - 0.08 - 0.86 * pp[i, j]) * (0.62 + 0.36 * M)
            for q in range(3):
                r[i, j, q] = im[i, j, q] * (1 - a) + c[q] * a
    return r


@J
def holes(n, pp, L):
    h = np.empty_like(n)
    r = np.empty_like(n)
    for i in range(n.shape[0]):
        for j in range(n.shape[1]):
            d = n[i, j] + (pp[i, j] - 0.5) * 0.05 - L
            h[i, j] = ss(0.006, -0.006, d)
            r[i, j] = exp(-((d / 0.05) ** 2)) if L > 0.002 else 0.0
    return h, r


@J
def erase(a, b, m, k, c):
    o = np.empty_like(a)
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            for q in range(3):
                v = a[i, j, q] * (1 - m[i, j]) + b[i, j, q] * m[i, j]
                o[i, j, q] = v * (1 - k[i, j]) + c[q] * k[i, j]
    return o


@J
def mix(a, b, m):
    o = np.empty_like(a)
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            for q in range(3):
                o[i, j, q] = a[i, j, q] * (1 - m[i, j]) + b[i, j, q] * m[i, j]
    return o


@J
def film(x, glow, red, V, n, expo, leak, fl, t, warm):
    H, W = x.shape[:2]
    o = np.empty_like(x)
    gc = (1.0, 0.8, 0.5)
    ec = (0.62, 0.20, 0.05)
    lo = (0.105, 0.070, 0.082)
    hi = (1.0, 0.94, 0.815)
    md = (0.030, 0.004, -0.030)
    vt = (1.0, 0.985, 0.955)
    l1 = (1.0, 0.38, 0.08)
    l2 = (1.0, 0.22, 0.18)
    fc = (1.0, 0.88, 0.62)
    lv = (0.0, np.log(0.985), np.log(0.955))
    bx = np.empty(W)
    cx = np.empty(W)
    for j in range(W):
        bx[j] = exp(-(((j / W - (-0.05 + 0.2 * sin(t * 0.7))) / 0.30) ** 2))
        cx[j] = exp(-(((j / W - (1.06 + 0.12 * sin(t * 1.1))) / 0.17) ** 2))
    v = np.empty(3)
    for i in range(H):
        by = 0.6 + 0.4 * sin(i / H * 4 + t * 1.7)
        cy = 0.5 + 0.5 * sin(i / H * 3 - t * 1.3)
        for j in range(W):
            lum = (x[i, j, 0] + x[i, j, 1] + x[i, j, 2]) / 3
            e = red[i, j] - min(1.0, max(0.0, lum - 0.45))
            e = min(1.0, max(0.0, e))
            g = 0.0
            for q in range(3):
                z = min(1.0, max(0.0, x[i, j, q])) ** 1.12
                z = 1 - (1 - z) * (1 - 0.16 * glow[i, j, q] * gc[q])
                v[q] = (z + e * ec[q]) * expo
                g += v[q] / 3
            mid = max(0.0, 4 * g * (1 - g))
            vg = V[i, j]
            b = bx[j] * by * leak
            c = cx[j] * cy * leak
            for q in range(3):
                z = min(1.0, max(0.0, g + (v[q] - g) * 1.10))
                z = z + 0.10 * (z * z * (3 - 2 * z) - z)
                z = lo[q] + (hi[q] - lo[q]) * z + mid * md[q] * warm
                z *= (0.68 + 0.34 * vg) * exp(lv[q] * (1 - vg))
                if leak > 0:
                    z = 1 - (1 - min(1.0, max(0.0, z))) * (1 - b * l1[q] * 0.75) * (1 - c * l2[q] * 0.6)
                z += (fc[q] - z) * fl
                o[i, j, q] = z + n[i, j] * (0.017 + 0.030 * mid)
    return o
