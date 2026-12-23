"""What is sewn on each patch besides the person: a little, by hand, each in its own kind of stitch. In the patch's own units."""
import numpy as np
from functools import lru_cache
from cloth import *

T = lambda *h: [lin(q) for q in h]


def satin(A, B, cols, r=R, seed=0, slant=0., gap=2.05):
    """Side by side across from one curve to the other, as a leaf or a moon is filled."""
    A, B = np.asarray(A, float), np.asarray(B, float); rng = np.random.default_rng(seed); L = max(np.hypot(*np.diff(A, axis=0).T).sum(), np.hypot(*np.diff(B, axis=0).T).sum()); n = max(3, int(L / (gap * r))); s = np.linspace(0, 1, len(A)); t = np.linspace(0, 1, n); q = lambda C, u: np.c_[np.interp(u, s, C[:, 0]), np.interp(u, s, C[:, 1])]; a, b = q(A, np.clip(t - slant, 0, 1)), q(B, np.clip(t + slant, 0, 1)); d = np.hypot(*(b - a).T); ok = d > 2.5 * r
    a, b, d = a[ok], b[ok], d[ok]; st = []
    for p, z, l in zip(a, b, d):  # long ones are broken, never twice in the same place
        m = int(np.ceil(l / 46)); c = np.sort(np.clip(np.arange(1, m) / m + rng.uniform(-.18, .18, m - 1) / m, 0, 1)); c = np.r_[0, c, 1]; st += [[*(p + (z - p) * max(0, c[i] - (.02 if i else 0))), *(p + (z - p) * c[i + 1])] for i in range(m)]
    c = np.array(cols); return rows19(st, c[rng.integers(0, len(c), len(st))] if len(c) > 1 else c[0], r, .8, seed=seed) if len(st) else np.zeros((0, 19), np.float32)


def leaf(x, y, long, wide, way, cols, seed=0, r=R):
    """Fishbone: from the rib out to each edge, slanting forward."""
    t = np.linspace(0, 1, 24); u = np.array([np.cos(way), np.sin(way)]); v = np.array([-u[1], u[0]]); w = wide * np.sin(np.pi * t ** .8) ** .9; rib = np.array([x, y]) + u * (long * t)[:, None] + v * (.06 * long * np.sin(np.pi * t))[:, None]
    return np.concatenate([satin(rib, rib + v * (s * w)[:, None], [cols[i % len(cols)]], r, seed + i, .06) for i, s in enumerate((-1, 1))])


def branch(p, w0, w1, cols, seed=0):
    p = np.asarray(p, float); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; v = np.c_[-d[:, 1], d[:, 0]]; w = np.linspace(w0, w1, len(p))[:, None] / 2; return satin(p + v * w, p - v * w, cols, R, seed, .02)


def disc(x, y, rad, cols, seed=0, cut=None): a = np.linspace(.02, np.pi - .02, 60); s = np.sin(a) * rad; return satin(np.c_[x - np.cos(a) * rad, y - s], np.c_[x - np.cos(a) * rad, y + s], cols, R, seed)


def curve(*p, n=60):
    """A smooth way through a few points."""
    p = np.array(p, float); s = np.linspace(0, len(p) - 1, n); i = np.clip(s.astype(int), 0, len(p) - 2); f = (s - i)[:, None]; g = lambda k: p[np.clip(k, 0, len(p) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def swing():
    rng = np.random.default_rng(4); w = T("#2a1f18", "#3d2d21", "#54402e"); g = [T("#c7a24a", "#a9832f"), T("#93a35c", "#76874a"), T("#dcc684", "#c0a55c"), T("#6f8a62", "#58714e")]; o = []; main = curve((-40, 190), (420, 120), (940, 150), (1420, 96), (1960, 150)); o.append(branch(main, 54, 20, w, 1))
    for i, (s, e) in enumerate((((300, 130), (420, 30)), ((760, 138), (690, 40)), ((1180, 118), (1330, 20)), ((1600, 110), (1700, 200)))): o.append(branch(curve(s, ((s[0] + e[0]) / 2 + 14, (s[1] + e[1]) / 2), e, n=20), 15, 5, w, 2 + i))
    for i in range(74):
        x = rng.uniform(-10, 1930); y = np.interp(x, main[:, 0], main[:, 1]); a = rng.choice([-1, 1], p=[.62, .38]); o.append(leaf(x, y + a * rng.uniform(4, 58), rng.uniform(38, 74), rng.uniform(9, 15), rng.uniform(.15, 1.25) * (1 if a > 0 else -1) * rng.choice([1, 1, 2.2]), g[rng.integers(4)], 40 + i))
    return o


def kite():
    o = []; c = lin("#e6ecec")
    for i, (x, y, s) in enumerate(((330, 220, 1.25), (1480, 330, .9), (880, 130, .7))):  # a cloud is one line that comes back round on itself
        for k in range(4): t = np.linspace(np.pi, 2 * np.pi, 80); q = 1 - k * .2; X = np.cos(t); Y = np.sin(t) * (.55 + .16 * np.abs(np.sin(t * 3))); o.append(along(np.c_[x + X * 190 * s * q, y + Y * 170 * s * q], c, R, 13, 7, seed=10 * i + k))
    rng = np.random.default_rng(2); x = rng.uniform(-20, 1940, 900); y = 1080 - np.abs(rng.normal(0, 1, 900)) * 46 - 6 + 10 * np.sin(x / 170); g = T("#8c9a5b", "#a9b27a", "#6c7d4c", "#c9c18a"); o += [seeds(np.c_[x, y][i::4], g[i], R, (18, 42), -1.45, i) for i in range(4)]; return o


def phone():
    rng = np.random.default_rng(5); o = []; f = T("#e8c98c", "#d8b06a"); dk = lin("#4c3418")
    for r in range(8):
        for c in range(13):  # wallpaper
            x, y = 80 + c * 150 + (r % 2) * 75, 70 + r * 140
            for k in range(5): a = k * 2 * np.pi / 5 + .3 * r; o.append(rows19([[x + 5 * np.cos(a), y + 5 * np.sin(a), x + 16 * np.cos(a), y + 16 * np.sin(a)]], f[k % 2], R, .9, seed=r * 99 + c * 7 + k))
            o.append(along(curve((x + 2, y + 18), (x - 4, y + 34), (x + 5, y + 50), n=12), dk, R * .9, 9, seed=c))
    return o


def dog():
    rng = np.random.default_rng(7); o = []; g = T("#7d8452", "#5f6a44", "#a39a5a", "#c2b071"); hill = lambda x: 930 - 60 * np.sin(x / 600 + .4) - 12 * np.sin(x / 130)
    for i in range(9): x = np.linspace(-30, 1950, 130); o.append(along(np.c_[x, hill(x) + i * 19 + 3 * np.sin(x / 47 + i)], g[i % 4], R * 1.05, 19, 5 + i, seed=i))
    x = rng.uniform(-20, 1940, 420); o += [seeds(np.c_[x, hill(x) - rng.uniform(2, 14, 420)][i::4], g[i], R, (16, 38), -1.2, 20 + i) for i in range(4)]; return o


def man():
    s = T("#e9e2cc", "#b9c0cc", "#8a93a8"); p = scatter(210, (-10, -10, 1930, 1000), 46, 3); o = [seeds(p[i::3], s[i], R * (.95 if i else 1.1), (4, 9), seed=i) for i in range(3)]
    for i, (x, y) in enumerate(((250, 180), (1640, 300), (1420, 110))):  # a few big ones, crossed
        for a in (0, np.pi / 2, np.pi / 4, -np.pi / 4): l = 15 if a in (0, np.pi / 2) else 8; o.append(rows19([[x - np.cos(a) * l, y - np.sin(a) * l, x + np.cos(a) * l, y + np.sin(a) * l]], s[0], R * .9, 1.2, seed=i))
    return o


def knitter():
    o = []; y = T("#e3b556", "#c98f35", "#f0cf80"); w = T("#1a1512", "#2c241d"); o.append(satin(curve((1500, 200), (1610, 190), (1720, 200), n=30), curve((1430, 390), (1610, 408), (1790, 390), n=30), y, R, 1)); o.append(branch(curve((1610, 405), (1612, 700), (1608, 1010), n=40), 13, 13, w, 2)); o.append(satin(curve((1500, 1010), (1610, 990), (1720, 1010), n=20), curve((1500, 1040), (1610, 1046), (1720, 1040), n=20), w, R, 3))
    for k in range(7): a = np.linspace(.35, np.pi - .35, 60); q = 250 + k * 95; o.append(along(np.c_[1610 + np.cos(a) * q * 1.05, 330 + np.sin(a) * q], lin("#c9a55c"), R * .85, 10, 12 + 7 * k, seed=9 + k))  # the light of it
    P = np.array([(-20, 418), (150, 402), (296, 404), (338, 424), (352, 470), (350, 580), (384, 720), (446, 850), (512, 960), (548, 1046), (-20, 1046)], np.float32); m = np.zeros((1080, 1920), np.uint8); cv2.fillPoly(m, [P.astype(np.int32)], 1); yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)  # the bed she has her back against
    fold = .46 + .30 * np.sin(xx / 21 + 2.2 * np.sin(yy / 170) + yy / 260) + .10 * np.sin(xx / 7.5 + yy / 90) + .22 * (yy < 452) - .10 * (xx > 330); o.append(fill(m, (np.where(yy < 446, 1., .10 + 0 * xx), np.where(yy < 446, .04, 1.)), ["#3d4650", "#5d6a72", "#84918f", "#b3b8ab"], fold, R * 1.05, (16, 40), 31)); o.append(along(P[:10], lin("#2b3138"), R, 13, 0, seed=33))
    x = np.linspace(-30, 1950, 80); o.append(along(np.c_[x, 1052 + 0 * x], lin("#8f9c8c"), R, 20, 6, seed=30)); return o


def fisher():
    o = []; c = T("#4f7c93", "#2f5872", "#86a9b3", "#1d3f59"); x = np.linspace(-30, 1950, 170)
    for i in range(15): y = 700 + i * 26 + (6 + i * .7) * np.sin(x / (38 + 4 * i) + i * 1.9) + 5 * np.sin(x / 151 + i); o.append(along(np.c_[x, y], c[i % 4], R * 1.05, 17 + i * .7, 4 + (i % 3) * 5, seed=i))
    o.append(disc(1560, 230, 92, T("#efe3bd", "#e4d3a2"), 3)); rng = np.random.default_rng(3)
    for i in range(15): w = rng.uniform(18, 95) * (.5 + i / 15); xx = 1560 + rng.normal(0, 14); o.append(along(np.c_[np.linspace(xx - w, xx + w, 12), np.full(12, 706 + i * 25.)], lin("#ecdcae"), R, 15, 6, seed=60 + i))
    return o


def cat():
    o = []; c = T("#8a6a48", "#a4835c"); x = np.linspace(-30, 1950, 90)
    for i, y in enumerate((860, 916, 982, 1056)): o.append(along(np.c_[x, y + 0 * x], c[i % 2], R, 22, 5, seed=i)); o += [along([[q, y + 3], [q, y + (56, 66, 74, 60)[i] - 3]], c[1], R, 15, 4, seed=q) for q in range(120 + i * 170, 1920, 610)]
    g = T("#1c2636", "#2a3850"); w = T("#c9b48a", "#a98f62")  # a window with the night in it
    for a in (0, 1):
        for b in (0, 1): X, Y = 214 + a * 166, 170 + b * 196; o.append(satin([[X, Y], [X + 152, Y]], [[X, Y + 182], [X + 152, Y + 182]], g, R, 6 + a + 2 * b, gap=2.0))
    o += [satin([[196, 152], [550, 152]], [[196, 164], [550, 164]], w, R, 5), satin([[186, 552], [560, 552]], [[186, 566], [560, 566]], w, R, 6), satin([[198, 168], [198, 550]], [[209, 168], [209, 550]], w, R, 7), satin([[537, 168], [537, 550]], [[548, 168], [548, 550]], w, R, 8)]; return o


def violin():
    o = []; c = T("#c9b27a", "#a08e66", "#8f93a6")
    for k in range(13): a = np.linspace(-.55, np.pi + .55, 120); q = 330 + k * 74; p = np.c_[960 + np.cos(a) * q, 620 - np.sin(a) * q * .92]; o.append(along(p, c[k % 3], R, 9 + k * .9, 9 + k * 2.2, seed=k))
    return o


CELLS = {(0, 0): swing, (1, 0): kite, (2, 0): phone, (0, 1): dog, (1, 1): man, (2, 1): knitter, (0, 2): fisher, (1, 2): cat, (2, 2): violin}


@lru_cache(None)
def patch(c, r):
    if (c, r) not in CELLS: return np.zeros((0, 19), np.float32)
    st = np.concatenate([q for q in CELLS[c, r]() if len(q)]); m = (st[:, [0, 2]].min(1) > 8) & (st[:, [0, 2]].max(1) < PW - 8) & (st[:, [1, 3]].min(1) > 8) & (st[:, [1, 3]].max(1) < PH - 8); st = st[m]
    b = 30; rim = np.concatenate([along([[b, b], [PW - b, b], [PW - b, PH - b], [b, PH - b]], lin("#d9cfb8"), R * .95, 13, 9, seed=c * 3 + r, close=True)]); return shift(np.concatenate([st, rim]), c * PW, r * PH)  # quilted a little way in from the seam


def on(box): return np.concatenate([patch(c, r) for c in range(3) for r in range(3) if c * PW < box[2] and (c + 1) * PW > box[0] and r * PH < box[3] and (r + 1) * PH > box[1]] or [np.zeros((0, 19), np.float32)])
