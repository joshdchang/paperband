"""The quilt under a lamp, and the lens that looks at it. Everything is in the quilt's own units: a patch is 1920 x 1080 and there are three by three.

A shot weaves and sews once what never moves in it (Sheet), then for every drawing sews in what does, lights only that, and looks at it through Eye."""
import cv2, numpy as np
import silk
from cloth import R, PW, PH, lin

W, H = 1920, 1080


class Eye:
    """Where we look from. at: the place on the quilt in the middle of the picture; wide: how much of the quilt the picture is across there; tilt back, turn aside, roll (degrees); sharp: how far up (-) or down (+) the picture it is in focus, in half pictures; open_: how fast it goes soft away from there."""

    def __init__(self, at, wide, tilt=0., turn=0., roll=0., sharp=0., open_=.3, far=2.6):
        self.at, self.wide, self.sharp, self.open_, self.far = np.array(at, float), float(wide), sharp, open_, far; a, b, c = np.radians([-tilt, turn, roll])
        Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); self.M = M = Rz @ Ry @ Rx
        s = 2 / wide; u = W / 2; A = np.array([[s, 0, -s * at[0]], [0, s, -s * at[1]], [0, 0, 1.]]); B = np.array([[u * far * M[0, 0], u * far * M[0, 1], 0], [u * far * M[1, 0], u * far * M[1, 1], 0], [M[2, 0], M[2, 1], far]]); C = np.array([[1, 0, W / 2], [0, 1, H / 2], [0, 0, 1.]]); self.T = C @ B @ A; self.I = np.linalg.inv(self.T)
        v = M.T @ np.array([0, 0, 1.]); self.lean = np.array([v[0] / v[2], v[1] / v[2]])  # where something a unit above the cloth is seen against it
        self.V = np.array([-v[0], -v[1], v[2]], np.float32)

    def ground(self, x, y): q = self.I @ np.stack([np.asarray(x, float).ravel(), np.asarray(y, float).ravel(), np.ones(np.size(x))]); return (q[:2] / q[2]).T.reshape(*np.shape(x), 2)

    def box(self): c = self.ground(np.array([0, W, W, 0]), np.array([0, 0, H, H])); return np.r_[c.min(0), c.max(0)]


def between(a, b, t):
    """Two ways of looking, one becoming the other."""
    return {k: (np.array(a[k], float) * (1 - t) + np.array(b.get(k, a[k]), float) * t if k != "wide" else float(np.exp(np.log(a[k]) * (1 - t) + np.log(b.get(k, a[k])) * t))) for k in a}


def relief(x, y, pulls=(), swell=None):
    """How high the quilt stands at x, y: soft in the middle of each patch, flat at the seams, gathered where a thread drags at it. pulls: (x, y, towards x, towards y, how hard)."""
    dx = np.abs((x + PW / 2) % PW - PW / 2); dy = np.abs((y + PH / 2) % PH - PH / 2); d = np.minimum(dx, dy); h = 34 * (1 - np.exp(-d / 70)) + 5 * np.sin(x / 191 + y / 377) * np.sin(y / 163 - x / 509)
    for px, py, tx, ty, f in pulls:
        q = np.hypot(x - px, y - py) + 1e-3; a = np.arctan2(y - py, x - px); a0 = np.arctan2(ty - py, tx - px); c = np.cos(a - a0); ridge = np.sin(8 * (a - a0) + 1.1 * np.sin(3 * a) + .9) * (.55 + .45 * np.abs(c)); h = h + f * (13 * ridge * (1 - np.exp(-(q / 16) ** 2)) * np.exp(-(q / 170) ** 1.1) + 16 * np.exp(-(q / 34) ** 2))
    return h if swell is None else h + swell(x, y)


class Sheet:
    """The part of the quilt in `box`, k pixels to a unit, with everything on it that does not move."""

    def __init__(self, box, k, still, cloth, pitch=5.4, hairs=.03, seed=1., lamp=(-.22, -.42, .62), light=1., edge=True):
        self.k = k; self.o = np.array(box[:2], float); self.w, self.h = int((box[2] - box[0]) * k), int((box[3] - box[1]) * k); self.hairs, self.light, self.r, self.pitch = hairs, light, R * k, pitch * k; self.L = np.array([-.62, -.50, .60], np.float32); w, h = self.w, self.h
        self.G0 = np.zeros((h, w, 10), np.float32); self.G0[..., 0] = -1e3; self.F0 = np.zeros((h, w, 4), np.float32); silk.linen(self.G0, self.F0, self.pitch, np.ones(3, np.float32), self.L, seed, .012 if k < 4 else .028, .75); X, Y = self.o[0] + (np.arange(w) + .5) / k, self.o[1] + (np.arange(h) + .5) / k
        ci, ri = np.floor(X / PW).astype(int), np.floor(Y / PH).astype(int); c0, r0 = ci.min(), ri.min(); table = np.array([[cloth(c, r) for c in range(c0, ci.max() + 1)] for r in range(r0, ri.max() + 1)], np.float32); dx, dy = np.abs((X + PW / 2) % PW - PW / 2), np.abs((Y + PH / 2) % PH - PH / 2)
        silk.dye(self.G0, self.F0, ci - c0, ri - r0, table, np.exp(-(dx / 3.2) ** 2).astype(np.float32), np.exp(-(dy / 3.2) ** 2).astype(np.float32), 7. * k * bool(edge))
        if still is not None and len(still): silk.sew(self.G0, self.F0, self.on(still), self.L, hairs, .75, 7.)
        self.lamp = np.array([lamp[0] * w, lamp[1] * h, lamp[2] * w], np.float32); self.G, self.F = self.G0.copy(), self.F0.copy(); self.base = None; self.dirty = []

    def on(self, st): st = np.array(st, np.float32); st[:, [0, 2]] -= self.o[0]; st[:, [1, 3]] -= self.o[1]; st[:, :10] *= self.k; return st

    def rect(self, x0, y0, x1, y1, m=0):
        """A box of the quilt in pixels, m units wider all round."""
        q = (np.array([x0 - m - self.o[0], y0 - m - self.o[1], x1 + m - self.o[0], y1 + m - self.o[1]]) * self.k).astype(int); q = [max(0, q[0]), max(0, q[1]), min(self.w, q[2]), min(self.h, q[3])]; return q if q[2] > q[0] and q[3] > q[1] else None

    def shine(self, q, V):
        """Light one box of it; what is round it still throws its shadow in."""
        m = int(26 * self.r) + 8; x0, y0, x1, y1 = max(0, q[0] - m), max(0, q[1] - m), min(self.w, q[2] + m), min(self.h, q[3] + m); G, F = self.G[y0:y1, x0:x1], self.F[y0:y1, x0:x1]; r = self.r; z = np.maximum(G[..., 0], -.6 * self.pitch); sm = cv2.resize(z, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a, (x1 - x0, y1 - y0))
        soft = cv2.GaussianBlur(z, (0, 0), 1.6 * r) if r < 5 else up(cv2.GaussianBlur(sm, (0, 0), .4 * r)); wide = up(cv2.GaussianBlur(sm, (0, 0), 1.5 * r)); lamp = self.lamp - np.array([x0, y0, 0], np.float32); D2 = float((self.lamp[0] - self.w / 2) ** 2 + (self.lamp[1] - self.h / 2) ** 2 + self.lamp[2] ** 2)
        im = silk.shade(G, soft, wide, np.full(z.shape, self.light, np.float32), lamp, V, max(1., r / 3.5), D2); im = im * (1 - F[..., 3:]) + F[..., :3] * 1.4; a, b = q[1] - y0, q[0] - x0; return im[a:a + q[3] - q[1], b:b + q[2] - q[0]]

    def draw(self, V=(0, 0, 1.), figures=(), ropes=(), holes=None, view=None):
        """figures: (stitches, what is beneath them as a mask and a colour, matrix from quilt to that); ropes: (points x y height, thickness, colour, how little it lies on what is under it); holes: x y how open."""
        V = np.asarray(V, np.float32)
        if self.base is None: self.base = self.shine([0, 0, self.w, self.h], V)
        for q in self.dirty: self.G[q[1]:q[3], q[0]:q[2]] = self.G0[q[1]:q[3], q[0]:q[2]]; self.F[q[1]:q[3], q[0]:q[2]] = self.F0[q[1]:q[3], q[0]:q[2]]
        new = []; w = view if view is not None else (self.o[0], self.o[1], self.o[0] + self.w / self.k, self.o[1] + self.h / self.k); clip = lambda a, b, c, d: (max(a, w[0]), max(b, w[1]), min(c, w[2]), min(d, w[3])); near = 40 + 9 * R; figures = [(st[(np.maximum(st[:, 0], st[:, 2]) > w[0] - near) & (np.minimum(st[:, 0], st[:, 2]) < w[2] + near) & (np.maximum(st[:, 1], st[:, 3]) > w[1] - near) & (np.minimum(st[:, 1], st[:, 3]) < w[3] + near)], *o) for st, *o in figures]
        for st, mask, M in figures:
            if not len(st): continue
            q = self.rect(*clip(st[:, [0, 2]].min() - 9 * R, st[:, [1, 3]].min() - 9 * R, st[:, [0, 2]].max() + 9 * R, st[:, [1, 3]].max() + 9 * R))
            if q is None: continue
            new.append(q)
            if mask is not None: S = np.array([[1 / self.k, 0, self.o[0] + q[0] / self.k], [0, 1 / self.k, self.o[1] + q[1] / self.k], [0, 0, 1.]]); m = cv2.warpAffine(mask, (np.vstack([M, [0, 0, 1]]) @ S)[:2], (q[2] - q[0], q[3] - q[1]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32) / 255; c = m[..., 1:] ** 2; m = m[..., :1]; g = self.G[q[1]:q[3], q[0]:q[2], 6:9]; g *= 1 - .92 * m; g += .92 * m * c; z = self.G[q[1]:q[3], q[0]:q[2], 0]; np.minimum(z, np.where(m[..., 0] > .4, .30 * self.pitch, 1e9), out=z)  # what was sewn there first is flattened
        if holes is not None and len(holes): p = np.array(holes, np.float32); p = p[(p[:, 0] > w[0]) & (p[:, 0] < w[2]) & (p[:, 1] > w[1]) & (p[:, 1] < w[3])]; q = self.rect(*p[:, :2].min(0), *p[:, :2].max(0), 9 * R) if len(p) else None; p[:, 0] = (p[:, 0] - self.o[0]) * self.k; p[:, 1] = (p[:, 1] - self.o[1]) * self.k; silk.pricks(self.G, p, self.r); new += [q] if q else []
        for st, *_ in figures:
            if len(st): silk.sew(self.G, self.F, self.on(st), self.L, self.hairs, .75, 7.)
        for i, (p, r, c, *more) in enumerate(ropes):
            p = np.asarray(p, np.float32); p = np.c_[p, np.zeros(len(p), np.float32)] if p.shape[1] == 2 else p; q = self.rect(*p[:, :2].min(0), *p[:, :2].max(0), 12 * R); v = p * self.k; v[:, 0] -= self.o[0] * self.k; v[:, 1] -= self.o[1] * self.k
            if q is None: continue
            silk.rope(self.G, self.F, v.astype(np.float32), r * self.k, np.asarray(c, np.float32), self.L, self.hairs * 1.6, .75, 7., .37 + i * .21, more[0] if more else 0.); new.append(q)
        self.dirty = new; im = self.base.copy(); m = int(30 * self.r)
        for q in join([[max(0, q[0] - m // 4), max(0, q[1] - m // 4), min(self.w, q[2] + m), min(self.h, q[3] + m)] for q in new]): im[q[1]:q[3], q[0]:q[2]] = self.shine(q, V)
        return im


def join(q):
    """Boxes that touch become one."""
    q = [list(a) for a in q]; go = True
    while go:
        go = False
        for i in range(len(q)):
            for j in range(i + 1, len(q)):
                a, b = q[i], q[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: q[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]; q.pop(j); go = True; break
            if go: break
    return q


def look(sheet, im, eye, pulls=(), swell=None, SS=1.5, light=None):
    """The picture. The cloth is moved where it is pulled and shaded where it stands up, then seen through the lens. light: x, y -> how bright, for a pool of light or a patch gone dark."""
    pulls = [(*p[:4], p[4] * min(1., (eye.wide / 900) ** .85)) for p in pulls]  # close to, the same pull looks bigger
    n = 8; w, h = W // n + 1, H // n + 1; x, y = np.meshgrid(np.arange(w) * n, np.arange(h) * n); g = eye.ground(x.astype(float), y.astype(float)); X, Y = g[..., 0], g[..., 1]; e = 1.5 * eye.wide / W * n; z = relief(X, Y, pulls, swell); hx = (relief(X + e, Y, pulls, swell) - relief(X - e, Y, pulls, swell)) / 2 / e; hy = (relief(X, Y + e, pulls, swell) - relief(X, Y - e, pulls, swell)) / 2 / e
    L = np.array([-.60, -.62, .52]); shade = np.clip((L[2] - hx * L[0] - hy * L[1]) / np.sqrt(1 + hx * hx + hy * hy) / L[2], .12, 2.2)
    if light is not None: shade = shade * light(X, Y)
    U, V = X - (z - 30) * eye.lean[0] * -1, Y - (z - 30) * eye.lean[1] * -1  # a hill is seen a little further up the cloth than it is
    for px, py, tx, ty, f in pulls: d = np.hypot(tx - px, ty - py) + 1e-6; q = np.hypot(X - px, Y - py); k = f * 15 * np.exp(-(q / 120) ** 1.4); U = U - k * (tx - px) / d; V = V - k * (ty - py) / d
    P = lambda a, inter=cv2.INTER_CUBIC: cv2.warpAffine(a.astype(np.float32), np.float32([[n * SS, 0, (SS - 1) / 2], [0, n * SS, (SS - 1) / 2]]), (int(W * SS), int(H * SS)), flags=inter, borderMode=cv2.BORDER_REPLICATE)
    F = lambda a, i: ((P(a) - sheet.o[i]) * sheet.k - .5).astype(np.float32); out = cv2.remap(im, F(U, 0), F(V, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); out *= P(shade, cv2.INTER_LINEAR)[..., None]; o = cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA)
    if eye.open_ > 0:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); M = eye.M; nrm = M @ np.array([0, 0, 1.]); dep = lambda sx, sy: nrm[2] * eye.far / (nrm[0] * (sx - W / 2) / (W / 2) / eye.far + nrm[1] * (sy - H / 2) / (W / 2) / eye.far + nrm[2]); f = dep(W / 2, H / 2 + eye.sharp * H / 2); coc = np.abs(dep(xx, yy) - f) * eye.open_ * 60; lv = [o] + [cv2.GaussianBlur(o, (0, 0), s) for s in (1.2, 2.6, 5.5, 11.)]; e = np.interp(coc, [0, 1.2, 2.6, 5.5, 11.], [0, 1, 2, 3, 4]).astype(np.float32); o = sum(lv[i] * np.clip(1 - np.abs(e - i), 0, 1)[..., None] for i in range(5))
    return o
