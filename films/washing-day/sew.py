"""A town's washing, cut out flat and sewn. Every piece is a pattern in metres: an outline, which of its edges are left open (neck, cuffs, hem), and where the pegs go."""
import numpy as np
from scipy.spatial import Delaunay


def curve(*p, n=6):
    """an outline through points; a point with a third number is where the line bends, softly"""
    out = []; p = list(p)
    for i, q in enumerate(p):
        if len(q) == 3: a, b = np.array(p[i - 1][:2]), np.array(p[(i + 1) % len(p)][:2]); c = np.array(q[:2]); out += [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b) for t in np.linspace(0, 1, n + 2)[1:-1]]
        else: out.append(tuple(q))
    return np.array(out, float)
def inside(P, X):
    x, y = X[:, 0], X[:, 1]; r = np.zeros(len(X), bool)
    for (a, b), (c, d) in zip(P, np.roll(P, -1, 0)): r ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / (d - b + 1e-12) + a)
    return r
def both(half): h = [tuple(map(float, q)) for q in half]; return h + [(-q[0], *q[1:]) for q in h[::-1]]


def cut(outline, opens, h, double=True):
    """-> points (flat), which side of the garment, triangles. opens: boxes (x0, x1, y0, y1) where front and back are not sewn together"""
    P = np.asarray(outline); L = np.r_[P, P[:1]]; B = []
    for a, b in zip(L, L[1:]): d = np.linalg.norm(b - a); k = max(1, int(round(d / h))); B += [a + (b - a) * t for t in np.arange(k) / k]
    B = np.array(B); keep = np.r_[True, np.linalg.norm(np.diff(B, axis=0), axis=1) > h * .35]; B = B[keep]; lo, hi = P.min(0), P.max(0); rows = np.arange(lo[1], hi[1] + h, h * .866); G = np.array([(x + (i % 2) * h / 2, y) for i, y in enumerate(rows) for x in np.arange(lo[0], hi[0] + h, h)])
    G = G[inside(P, G)]; d = np.min(np.linalg.norm(G[:, None] - B[None], axis=2), axis=1) if len(G) else np.zeros(0); G = G[d > h * .62]; X = np.r_[B, G]; T = Delaunay(X).simplices; c = X[T].mean(1); T = T[inside(P, c)]; u, v = X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]; s = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; T = T[np.abs(s) > 1e-5]; s = s[np.abs(s) > 1e-5]; T[s < 0] = T[s < 0][:, ::-1]
    if not double: return X, np.zeros(len(X)), T
    n, nb = len(X), len(B); free = np.zeros(n, bool); free[nb:] = True
    for x0, x1, y0, y1 in opens: free[:nb] |= (B[:, 0] > x0) & (B[:, 0] < x1) & (B[:, 1] > y0) & (B[:, 1] < y1)
    back = np.arange(n); back[free] = n + np.arange(free.sum()); Y = np.r_[X, X[free]]; side = np.r_[np.where(free, 1., 0.), -np.ones(free.sum())]; return Y, side, np.r_[T, back[T][:, ::-1]]


def tee(w=.27, l=.68, a=.22, s=.1): return curve(*both([(.08, 0), (.17, -.035), (w + a * .8, -.13), (w + a * .62, -.13 - s * 2), (w, -.27), (w + .01, -l)])), [(-.09, .09, -.05, .1), (-1, 1, -l - .1, -l + .02)] + [(q * (w + a * .7) - .06, q * (w + a * .7) + .06, -.33, -.12) for q in (1, -1)], [(-.17, -.035), (.17, -.035)]
def shirt(w=.27, l=.76, a=.62): return curve(*both([(.07, 0), (.18, -.035), (w + a * .72, -.44), (w + a * .55, -.56), (w - .01, -.28), (w + .02, -l + .08), (w - .06, -l, 0), (0.02, -l)])), [(-.08, .08, -.05, .1), (-w - .05, w + .05, -l - .1, -l + .1)] + [(q * (w + a * .63) - .08, q * (w + a * .63) + .08, -.6, -.42) for q in (1, -1)], [(-.18, -.035), (.18, -.035)]
def vest(w=.24, l=.68): return curve(*both([(.09, -.16), (.09, 0), (.15, 0), (.15, -.14), (w, -.27), (w + .01, -l)])), [(-.1, .1, -.2, .1), (-1, 1, -l - .1, -l + .02), (-w - .1, -.13, -.26, .1), (.13, w + .1, -.26, .1)], [(-.12, 0), (.12, 0)]
def dress(w=.22, l=1.12, f=.50): return curve(*both([(.10, -.12), (.09, 0), (.15, 0), (.15, -.14), (w, -.25), (w - .04, -.46), (f * .8, -.8), (f, -l), (f * .5, -l - .05)])), [(-.11, .11, -.16, .1), (-1, 1, -l - .1, -l + .06), (-w - .1, -.13, -.24, .1), (.13, w + .1, -.24, .1)], [(-.12, 0), (.12, 0)]
def skirt(w=.18, l=.62, f=.46): return curve(*both([(w, 0), (f * .7, -.3), (f, -l), (f * .5, -l - .04)])), [(-w, w, -.02, .1), (-1, 1, -l - .1, -l + .05)], [(-w + .03, 0), (w - .03, 0)]
def trousers(w=.22, l=1.05): return curve(*both([(w, 0), (w + .06, -.26), (w + .02, -l), (.06, -l), (.015, -.36)])), [(-w, w, -.02, .1), (-1, 1, -l - .1, -l + .03)], [(-w + .02, 0), (w - .02, 0)]
def shorts(w=.21, l=.42): return curve(*both([(w, 0), (w + .07, -l), (.05, -l - .02), (.015, -.26)])), [(-w, w, -.02, .1), (-1, 1, -l - .1, -l + .03)], [(-w + .02, 0), (w - .02, 0)]
def pants(w=.20): return curve(*both([(w, 0), (w + .02, -.12), (.07, -.27)])), [(-w, w, -.02, .1), (-w - .1, -.08, -.26, -.13), (.08, w + .1, -.26, -.13)], [(-w + .02, 0), (w - .02, 0)]
def sock(l=.42): return curve((-.05, 0), (.05, 0), (.045, -l + .1), (.16, -l + .06), (.19, -l + .01), (.12, -l - .03), (-.03, -l), (-.06, -l + .08)), [(-.05, .05, -.02, .1)], [(-.03, 0), (.03, 0)]
def stocking(l=.85): return curve((-.07, 0), (.07, 0), (.05, -l + .1), (.16, -l + .05), (.17, -l), (-.04, -l), (-.055, -l + .1)), [(-.07, .07, -.02, .1)], [(-.04, 0), (.04, 0)]
def towel(w=.5, l=.95): return np.array([(-w / 2, 0), (w / 2, 0), (w / 2, -l), (-w / 2, -l)]), None, [(-w / 2 + .01, 0), (0, 0), (w / 2 - .01, 0)]
def sheet(w=1.7, l=2.3): return np.array([(-w / 2, 0), (w / 2, 0), (w / 2, -l), (-w / 2, -l)]), None, [(x * w / 2, 0) for x in (-.98, -.5, 0, .5, .98)]
def pillow(w=.46, l=.7): return curve(*both([(w / 2, 0), (w / 2, -l)])), [(-w / 2 + .01, w / 2 - .01, -.02, .1)], [(-w / 2 + .02, 0), (w / 2 - .02, 0)]
def scarf(w=.24, l=1.7): return np.array([(-w / 2, 0), (w / 2, 0), (w / 2, -l), (-w / 2, -l)]), None, [(-w / 2 + .01, 0), (w / 2 - .01, 0)]
def romper(w=.15, l=.5): return curve(*both([(.05, 0), (.10, -.02), (w + .14, -.13), (w + .1, -.21), (w - .01, -.15), (w + .02, -.34), (w + .01, -l), (.05, -l), (.01, -.36)])), [(-.06, .06, -.03, .1), (-1, 1, -l - .1, -l + .02)], [(-.1, -.02), (.1, -.02)]
KINDS = dict(tee=tee, shirt=shirt, vest=vest, dress=dress, skirt=skirt, trousers=trousers, shorts=shorts, pants=pants, sock=sock, stocking=stocking, towel=towel, sheet=sheet, pillow=pillow, scarf=scarf, romper=romper)
_C = {}
def piece(kind, h=.055, k=1., **o):
    """flat points, side, triangles, the stretch of every thread that holds it, and which points are pegged. k: made for somebody bigger or smaller"""
    key = (kind, h, k, tuple(sorted(o.items())))
    if key not in _C:
        out, opens, pegs = KINDS[kind](**o); X, side, T = cut(np.asarray(out), opens, h / k, opens is not None); pin = sorted({int(np.argmin(np.linalg.norm(X - q, axis=1) + 9 * (side < 0))) for q in np.array(pegs)}); X = X * k
        e = np.sort(np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]], axis=1); E, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel(); opp = np.r_[T[:, 2], T[:, 0], T[:, 1]]; o_ = np.argsort(inv, kind="stable"); i = np.flatnonzero(np.diff(inv[o_]) == 0); D = np.c_[opp[o_[i]], opp[o_[i + 1]]]; Z = np.c_[X, side * .004]
        ln = lambda A: np.linalg.norm(Z[A[:, 0]] - Z[A[:, 1]], axis=1)
        seam = np.abs(side[D[:, 0]] - side[D[:, 1]]) > 1.5; D = D[~seam]; _C[key] = dict(X=X.astype(np.float32), side=side.astype(np.float32), T=T.astype(np.int32), E=E.astype(np.int32), L=ln(E).astype(np.float32), D=D.astype(np.int32), K=ln(D).astype(np.float32), pin=np.array(pin, np.int32))
    return _C[key]


if __name__ == "__main__":
    import cv2
    im = np.full((700, 1500, 3), 245, np.uint8); x = 60; y = 40
    for k in KINDS:
        p = piece(k); w = np.ptp(p["X"][:, 0]) * 160
        if x + w > 1440: x = 60; y += 330
        q = ((p["X"] * (160, -160)) + (x + w / 2, y)); [cv2.polylines(im, [q[t].astype(np.int32)], True, (150, 110, 60) if i < len(p["T"]) / 2 else (200, 170, 140), 1, cv2.LINE_AA) for i, t in enumerate(p["T"])]; [cv2.circle(im, tuple(int(v) for v in q[i]), 4, (40, 40, 220), -1) for i in p["pin"]]; cv2.putText(im, f"{k} {len(q)}", (int(x), y - 12), 0, .45, 0, 1); x += w + 50
    cv2.imwrite("out/patterns.png", im)
