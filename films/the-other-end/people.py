"""A moving person, sewn. The stitches belong to them: each one goes where the body under it goes, is taken out when it no longer fits, and new ones are put in only where the cloth shows."""
import sys, time, cv2, numpy as np
from numba import njit
import os
PL = os.environ.get("PLATES", "plates") + "/"
LONG = {1: (20, 48), 2: (7, 16), 3: (8, 20), 4: (13, 32), 5: (15, 36), 6: (8, 20), 7: (12, 28), 8: (10, 24), 9: (9, 22), 10: (5, 10)}  # how long a stitch is, by what it is on
FINE = {2: .74, 3: .86, 9: .9, 10: .7}  # faces and hands are sewn finer


@njit(cache=True)
def stamp(busy, x, y, r):
    H, W = busy.shape; R = int(r) + 1
    for j in range(-R, R + 1):
        for i in range(-R, R + 1):
            if i * i + j * j <= r * r:
                u, v = int(x) + i, int(y) + j
                if 0 <= u < W and 0 <= v < H: busy[v, u] = 1


@njit(cache=True)
def rows(F, M, busy, sep, seed, shortest, share):
    """Lines that follow the grain, evenly apart, filling what is left of M."""
    np.random.seed(seed); H, W = M.shape; r = sep * .80; ys, xs = np.nonzero((M > 0) & (busy == 0)); n0 = len(ys); P = np.zeros((n0 + 20000, 2), np.float32); start = [0]; n = 0
    if n0 < 12: return P[:0].copy(), np.array(start)
    Q = np.zeros((n0 + 20000, 2), np.float32); a = b = 0; tries = 0; line = np.zeros((2, 3000, 2), np.float32); most = int(n0 * share) + 50
    while True:
        if a < b: x, y = Q[a, 0], Q[a, 1]; a += 1; need = shortest * 1.8
        else:
            tries += 1
            if tries > most: break
            k = np.random.randint(n0); x, y = float(xs[k]), float(ys[k]); need = shortest if tries > most * .25 else shortest * 1.8
        if x < 1 or y < 1 or x >= W - 1 or y >= H - 1 or M[int(y), int(x)] == 0 or busy[int(y), int(x)]: continue
        c0 = c1 = 0
        for side in range(2):
            X, Y = x, y; s = 1. if side == 0 else -1.; lx, ly = F[int(y), int(x), 0] * s, F[int(y), int(x), 1] * s; c = 0
            while c < 2999:
                dx, dy = F[int(Y), int(X), 0], F[int(Y), int(X), 1]
                if dx * lx + dy * ly < 0: dx, dy = -dx, -dy
                X += dx; Y += dy; lx, ly = dx, dy
                if X < 1 or Y < 1 or X >= W - 1 or Y >= H - 1 or M[int(Y), int(X)] == 0 or busy[int(Y), int(X)]: break
                line[side, c, 0] = X; line[side, c, 1] = Y; c += 1
            if side == 0: c0 = c
            else: c1 = c
        m = c0 + c1 + 1
        if m < need or n + m >= len(P): continue
        o = n
        for k in range(c1 - 1, -1, -1): P[n] = line[1, k]; n += 1
        P[n, 0] = x; P[n, 1] = y; n += 1
        for k in range(c0): P[n] = line[0, k]; n += 1
        start.append(n)
        for k in range(o, n):
            stamp(busy, P[k, 0], P[k, 1], r)
            if (k - o) % 5 == 0 and b + 2 < len(Q):
                dx, dy = F[int(P[k, 1]), int(P[k, 0])]
                for s in (-1., 1.): Q[b, 0] = P[k, 0] - dy * sep * s; Q[b, 1] = P[k, 1] + dx * sep * s; b += 1
    return P[:n].copy(), np.array(start)


@njit(cache=True)
def carry(st, flow, F, lab, busy, seps, short, seed):
    """Each stitch moved by what is under it, and kept if it still fits. st: x0 y0 x1 y1 region seed tone age."""
    np.random.seed(seed); H, W = lab.shape; out = np.zeros_like(st); n = 0
    for q in range(len(st)):
        s = st[q].copy(); L = np.hypot(s[2] - s[0], s[3] - s[1]); mx, my = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2
        if not (1 <= mx < W - 1 and 1 <= my < H - 1): continue
        fm = flow[int(my), int(mx)]
        for e in (0, 2):
            X, Y = min(W - 1, max(0, int(s[e]))), min(H - 1, max(0, int(s[e + 1]))); f = flow[Y, X]; s[e] += .5 * f[0] + .5 * fm[0]; s[e + 1] += .5 * f[1] + .5 * fm[1]
        mx, my = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2
        if not (1 <= mx < W - 1 and 1 <= my < H - 1): continue
        l = np.hypot(s[2] - s[0], s[3] - s[1]) + 1e-6; k = min(max(l, L * .94), L * 1.06) / l; s[0] = mx + (s[0] - mx) * k; s[2] = mx + (s[2] - mx) * k; s[1] = my + (s[1] - my) * k; s[3] = my + (s[3] - my) * k; reg = int(s[4])
        if lab[int(my), int(mx)] != reg or np.random.random() < .012: continue
        for e in (0, 2):  # an end that hangs over the edge is drawn in
            for _ in range(8):
                X, Y = int(s[e]), int(s[e + 1])
                if 0 <= X < W and 0 <= Y < H and lab[Y, X] == reg: break
                s[e] += (mx - s[e]) * .16; s[e + 1] += (my - s[e + 1]) * .16
        l = np.hypot(s[2] - s[0], s[3] - s[1])
        if l < short[reg]: continue
        g = F[int(my), int(mx)]
        if abs((s[2] - s[0]) * g[0] + (s[3] - s[1]) * g[1]) / l < .80: continue
        m = int(l) + 1; hit = 0
        for i in range(m):
            X, Y = int(s[0] + (s[2] - s[0]) * i / m), int(s[1] + (s[3] - s[1]) * i / m)
            if busy[min(H - 1, max(0, Y)), min(W - 1, max(0, X))]: hit += 1
        if hit > .42 * m: continue
        for i in range(m + 1): stamp(busy, s[0] + (s[2] - s[0]) * i / m, s[1] + (s[3] - s[1]) * i / m, seps[reg] * .78)
        s[7] += 1; out[n] = s; n += 1
    return out[:n]


def grain(g, a, before, flow, fine=3.2):
    """Which way the thread runs: along what is there, or round the body where there is nothing. Carried over from the picture before."""
    small = .5; g = cv2.resize(g, None, fx=small, fy=small, interpolation=cv2.INTER_AREA).astype(np.float32); al = cv2.resize(a, None, fx=small, fy=small, interpolation=cv2.INTER_AREA).astype(np.float32); m = al > 100
    g = cv2.GaussianBlur(np.where(m, g, cv2.GaussianBlur(g, (0, 0), 9)), (0, 0), fine * small); J = np.zeros((*g.shape, 3), np.float32)
    def add(im, blur, w):
        nonlocal J
        gx, gy = cv2.Sobel(im, cv2.CV_32F, 1, 0), cv2.Sobel(im, cv2.CV_32F, 0, 1); n = np.hypot(gx, gy) + 1e-6; k = np.minimum(n, np.percentile(n[m], 88) if m.any() else 1) / n; gx, gy = gx * k, gy * k
        j = cv2.GaussianBlur(np.dstack([gx * gx, gy * gy, gx * gy]), (0, 0), blur); s = np.median((j[..., 0] + j[..., 1])[m]) + 1e-6 if m.any() else 1; J = J + w * j / s
    add(g, 5, 1.0); add(cv2.GaussianBlur(al, (0, 0), 9), 5, .55); add(cv2.GaussianBlur(al, (0, 0), 24), 8, .8)
    if before is not None: J = .45 * J + .55 * cv2.remap(before, *(np.float32(np.meshgrid(np.arange(g.shape[1]), np.arange(g.shape[0]))) - cv2.resize(flow, g.shape[::-1]).transpose(2, 0, 1) * small), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    v = .5 * np.arctan2(2 * J[..., 2], J[..., 0] - J[..., 1]) + np.pi / 2; big = lambda q: cv2.resize(q, a.shape[::-1], interpolation=cv2.INTER_LINEAR); c, s = big(np.cos(2 * v)), big(np.sin(2 * v)); v = .5 * np.arctan2(s, c)
    return np.dstack([np.cos(v), np.sin(v)]).astype(np.float32), J


def sew(name, scale, ox, oy, r, frm=0, to=None, flip=False, size=(1920, 1080), seed=1, say=False, tight=1.24, merge={}, tell=None, fine={}):
    """All the drawings of one clip, set down at one place. Returns a list of arrays: x0 y0 x1 y1 region seed tone age."""
    rgb, a, lab = (np.load(f"{PL}{name}_{k}.npy", mmap_mode="r") for k in ("rgb", "a", "lab")); W, H = size; to = to or len(rgb); w0 = rgb.shape[2]
    M = np.float32([[-scale, 0, ox + scale * w0], [0, scale, oy]]) if flip else np.float32([[scale, 0, ox], [0, scale, oy]]); put = lambda im, how=cv2.INTER_LINEAR: cv2.warpAffine(im, M, (W, H), flags=how)
    fine = {**FINE, **fine}; seps = np.array([r * tight * fine.get(k, 1.) for k in range(12)], np.float32); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); out, st, J, last = [], None, None, None
    named = (lambda k: np.array(lab[k])) if tell is None else (lambda k: tell(np.array(rgb[k]), np.array(lab[k]))); lum = lambda k: cv2.cvtColor(np.array(rgb[k]), cv2.COLOR_RGB2GRAY); some = [k for k in np.linspace(frm, to - 1, 7).astype(int)]; lo, hi = np.zeros(12), np.ones(12) * 255
    for q in range(1, 11):
        v = np.concatenate([lum(k)[(named(k) == q) & (np.array(a[k]) > 160)] for k in some])
        if len(v) > 200: lo[q], hi[q] = np.percentile(v, [3, 97]); hi[q] = max(hi[q], lo[q] + 12)
    for k in range(frm, to):
        g0 = lum(k); al = put(np.array(a[k])); lb = put(named(k), cv2.INTER_NEAREST); lb = np.where(al > 118, lb, 0).astype(np.uint8)
        for u, v in merge.items(): lb[lb == u] = v
        g = put(g0).astype(np.float32); flow = None
        if last is not None: f = dis.calc(last, g0, None); f = cv2.GaussianBlur(f, (0, 0), 2.5) * scale; f[..., 0] *= -1 if flip else 1; flow = put(f)
        F, J = grain(g, al, J, flow); t = (g - lo[lb]) / (hi[lb] - lo[lb]); soft = cv2.GaussianBlur(g, (0, 0), 13); t = np.clip(.80 * t + .20 + .010 * (g - soft) - .10, 0, 1); small = fine[2] < FINE[2]; t = np.where(lb == 2, np.clip(t + .014 * (cv2.GaussianBlur(g, (0, 0), 1.2) - cv2.GaussianBlur(g, (0, 0), 8)), 0, 1), t) if small else t  # a small face keeps its eyes and mouth
        t = cv2.GaussianBlur(t.astype(np.float32), (0, 0), .9)
        busy = np.zeros((H, W), np.uint8); kept = 0
        if st is not None:
            n0 = len(st); st = carry(st, flow, F, lb, busy, seps, np.array([max(4.5, .55 * LONG.get(q, (9, 9))[0]) for q in range(12)], np.float32), seed + k); kept = len(st) / max(1, n0); x, y = ((st[:, 0] + st[:, 2]) / 2).astype(int), ((st[:, 1] + st[:, 3]) / 2).astype(int); st[:, 6] = .68 * st[:, 6] + .32 * t[y, x]
        new = [] if st is None else [st]; rng = np.random.default_rng(seed * 1000 + k)
        for q in np.unique(lb):
            if q == 0: continue
            P, s = rows(F, (lb == q).astype(np.uint8), busy, seps[q], seed + 7 * k + int(q), 5 if st is None else 6, .16 if st is None else .10); add = []; lo_, hi_ = LONG[int(q)]
            for e in range(len(s) - 1):
                row = P[s[e]:s[e + 1]]; i, n, first = 0, len(row), True
                while i < n - 2:
                    l = rng.uniform(lo_, hi_) * (rng.uniform(.35, 1) if first else 1); j = min(n - 1, int(i + l)); j = n - 1 if n - 1 - j < 5 else j; p, z = row[max(0, i - 3)], row[j]; mid = row[(i + j) // 2]; add.append([*p, *z, q, rng.random(), t[int(mid[1]), int(mid[0])], 0]); i = j + 1; first = False
            if add: new.append(np.array(add, np.float32))
        st = np.concatenate(new) if new else np.zeros((0, 8), np.float32); out.append(st.copy()); last = g0
        if say: print(k, len(st), "kept %.0f%%" % (100 * kept), flush=True)
    return out


def colour(st, ramps, r, rng_tone=.07, arch=.35, fine={}, tone=(0., 1.)):
    """The stitches as thread: which colour each is, and the rest of what silk.sew needs. ramps: region -> colours from dark to light, linear."""
    o = np.zeros((len(st), 19), np.float32); o[:, :4] = st[:, :4]; w = np.array([{**FINE, **fine}.get(k, 1.) for k in range(12)])[st[:, 4].astype(int)]; o[:, 8] = r * w * (.94 + .12 * st[:, 5]); o[:, 9] = arch * r + .012 * np.hypot(st[:, 2] - st[:, 0], st[:, 3] - st[:, 1]); own = np.modf(st[:, 5] * 913.7)[0]
    for q in np.unique(st[:, 4].astype(int)):
        m = st[:, 4] == q; c = np.array(ramps[q] if q in ramps else next(iter(ramps.values()))); v = np.clip((st[m, 6] - tone[0]) / (tone[1] - tone[0]) + (own[m] - .5) * 2 * rng_tone, 0, .999) * (len(c) - 1); i = np.round(v).astype(int); o[m, 10:13] = c[i] * (.92 + .16 * own[m, None])  # one thread or another, never a mixture: she has only so many reels
    o[:, 13:16] = o[:, 10:13]; o[:, 16] = st[:, 5]; o[:, 18] = 1; return o
