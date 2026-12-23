"""What is sewn: colours, the ways a needle fills a shape or follows a line, and the red thread where it is loose."""
import cv2, numpy as np
import people
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)], np.float32)
RED = lin("#b20f17"); R, RR = 1.7, 2.35  # how thick the silk is, and the red
PW, PH = 1920, 1080  # one patch


def rows19(P, col, r=R, arch=.35, lie=0, ends=1, seed=0):
    """Straight stitches given by their two ends."""
    P = np.asarray(P, np.float32).reshape(-1, 4); o = np.zeros((len(P), 19), np.float32); rng = np.random.default_rng(seed); col = np.broadcast_to(np.asarray(col, np.float32), (len(P), 3)); o[:, :4] = P; o[:, 8] = r * rng.uniform(.94, 1.06, len(P)); o[:, 9] = arch * r + .012 * np.hypot(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
    o[:, 10:13] = o[:, 13:16] = col * rng.uniform(.9, 1.1, (len(P), 1)); o[:, 16] = rng.random(len(P)); o[:, 17] = lie; o[:, 18] = ends; return o


def fill(mask, way, cols, tone=None, r=R, long=(14, 34), seed=1, tight=1.14, odd=.10):
    """A shape filled in long and short stitch, the thread running `way` (x, y; one direction or one for every point)."""
    h, w = mask.shape; F = np.zeros((h, w, 2), np.float32); n = np.hypot(way[0], way[1]) + 1e-6; F[..., 0] = way[0] / n; F[..., 1] = way[1] / n; P, s = people.rows(F, mask.astype(np.uint8), np.zeros((h, w), np.uint8), r * tight, seed, 5, .16); rng = np.random.default_rng(seed); st, v = [], []
    for e in range(len(s) - 1):
        row = P[s[e]:s[e + 1]]; i, n, first = 0, len(row), True
        while i < n - 2:
            l = rng.uniform(*long) * (rng.uniform(.35, 1) if first else 1); j = min(n - 1, int(i + l)); j = n - 1 if n - 1 - j < 5 else j; m = row[(i + j) // 2]; st.append([*row[max(0, i - 3)], *row[j]]); v.append(.5 if tone is None else tone[int(m[1]), int(m[0])]); i = j + 1; first = False
    v = np.clip(np.array(v) + rng.normal(0, odd, len(v)), 0, .999); c = np.array([lin(q) if isinstance(q, str) else q for q in cols]); return rows19(st, c[np.round(v * (len(c) - 1)).astype(int)], r, seed=seed)


def along(p, col, r=R, long=16, gap=0, seed=0, close=False):
    """A line of back stitch through the points p; gap > 0 leaves cloth between, as a running stitch does."""
    p = np.asarray(p, np.float32); p = np.vstack([p, p[:1]]) if close else p; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); rng = np.random.default_rng(seed); st, s = [], 0.
    at = lambda q: [np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1])]
    while s < d[-1] - 3: l = long * rng.uniform(.85, 1.15); st.append([*at(max(0, s - (1.5 if gap == 0 else 0))), *at(min(d[-1], s + l))]); s += l + gap
    return rows19(st, lin(col) if isinstance(col, str) else col, r, seed=seed)


def seeds(p, col, r=R, long=(4, 8), way=None, seed=0):
    """Single small stitches: snow, stars, grass."""
    rng = np.random.default_rng(seed); p = np.asarray(p, np.float32); a = rng.uniform(0, 6.28, len(p)) if way is None else way + rng.normal(0, .25, len(p)); l = rng.uniform(*long, len(p)) / 2; d = np.c_[np.cos(a) * l, np.sin(a) * l]; return rows19(np.c_[p - d, p + d], lin(col) if isinstance(col, str) else col, r, seed=seed)


def scatter(n, box, apart, seed=0, keep=None):
    rng = np.random.default_rng(seed); out = np.zeros((n, 2)); m = 0
    for q in rng.uniform(box[:2], box[2:], (n * 14, 2)):
        if m == n: break
        if keep is not None and not keep(*q): continue
        if m == 0 or np.min((out[:m, 0] - q[0]) ** 2 + (out[:m, 1] - q[1]) ** 2) > apart ** 2: out[m] = q; m += 1
    return out[:m]


def shift(st, x, y): st = np.array(st, np.float32); st[:, [0, 2]] += x; st[:, [1, 3]] += y; return st


def arc(a, b, high, lean=0., n=26, foot=3.):
    """The thread between two holes before it is pulled down: up out of a, over, and into b. high in the cloth's own units."""
    t = np.linspace(0, 1, n); a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6); w = np.sin(np.pi * t) ** .75; p = a + d * (t - .10 * np.sin(2 * np.pi * t) * min(1., high / 40))[:, None] + o * (lean * w)[:, None]; return np.c_[p, high * w - foot * (np.exp(-(t / .05) ** 2) + np.exp(-((1 - t) / .05) ** 2))]


class Line:
    """The red thread where it is loose: held at both ends, or at one, dragging a little on the cloth. Pull it and it goes straight."""

    def __init__(self, a, b, slack=1.15, n=46, sag=1., seed=0, bend=1.):
        t = np.linspace(0, 1, n)[:, None]; rng = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6); self.p = a + d * t + bend * o * (np.sin(t * 9 + rng.uniform(0, 6)) * 10 + np.sin(t * 21) * 4) * np.sin(np.pi * t); self.q = self.p.copy(); self.sag, self.n = sag, n; self.tight = 0.; self.pluck = 0.; self.k = 0; self.slack = slack

    def step(self, a, b=None, slack=None, wind=(0, 0), times=5, grip=.80, hum=0.):
        """On by one drawing. a and b are where its ends are held (b None: let go); slack is its length over the way between them; hum: how far it shivers when it has just gone tight."""
        self.slack = self.slack if slack is None else slack; a0, b0 = self.p[0].copy(), self.p[-1].copy()
        if b is not None: self.whole = np.hypot(*(np.array(b, float) - np.array(a, float))) * self.slack
        elif not hasattr(self, "whole"): self.whole = np.hypot(*(b0 - a0)) * self.slack
        L = self.whole / (self.n - 1)
        for k in range(times):
            v = np.clip((self.p - self.q) * grip, -60, 60); self.q = self.p.copy(); self.p = self.p + v + np.array([wind[0], wind[1] + self.sag * .55]); u = (k + 1) / times
            for _ in range(60):
                self.p[0] = a0 + (np.array(a) - a0) * u
                if b is not None: self.p[-1] = b0 + (np.array(b) - b0) * u
                d = np.diff(self.p, axis=0); l = np.hypot(*d.T)[:, None] + 1e-6; c = d * .5 * np.clip((l - L) / l, -.05, 1); self.p[:-1] += c; self.p[1:] -= c
            self.p[0] = a0 + (np.array(a) - a0) * u
            if b is not None: self.p[-1] = b0 + (np.array(b) - b0) * u
        self.k += 1; s = np.linspace(0, 1, self.n); d = self.p[-1] - self.p[0]; o = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6); return self.p + o * (hum * (-1) ** self.k * np.sin(np.pi * s))[:, None]


def develop(im, seed=0, gain=2.1, warm=(1.04, 1., .93)):
    """Film: a soft shoulder, a little light spilling, grain."""
    im = np.maximum(im, 0) * gain * np.array(warm, np.float32); h, w = im.shape[:2]; sm = cv2.resize(np.maximum(im - 1.1, 0), (w // 4, h // 4), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (w, h)) * np.array([.05, .042, .035], np.float32); im = im * (1 + im / 7) / (1 + im)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); im *= (1 - .42 * (((X / w - .5) / .72) ** 2 + ((Y / h - .5) / .72) ** 2))[..., None]; im = np.clip(im, 0, 1) ** (1 / 2.2); g = np.random.default_rng(seed).normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), .6), (w, h)); return np.clip(im + g[..., None] * .013 * (1.1 - im), 0, 1)
