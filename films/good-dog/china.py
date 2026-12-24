"""Tea, 1881, in blue and white china: thrown, painted in cobalt, glazed and gilded. Everything rings when it is touched, and he touches everything."""
import bpy, os, cv2, numpy as np, math, world as w
from sculpt import Lump, turn, noise, curve
FLIP = np.diag([-1., 1., 1.]); FINE = float(os.environ.get("FINE", .024)) < .02; Z0 = 9.62


# ---- painting: cobalt on white, as a picture wrapped round a pot. 1 is bare, 0 is the darkest blue
class Brush:
    def __init__(b, W, H, seed=0): b.a = np.ones((H, W), np.float32); b.W, b.H = W, H; b.q = np.random.default_rng(seed)
    def _lay(b, P, pad, ink, draw):  # only the corner of the picture it touches
        P = np.asarray(P, float); x0, y0 = np.maximum(np.floor(P.min(0) - pad), 0).astype(int); x1, y1 = np.minimum(np.ceil(P.max(0) + pad) + 1, (b.W, b.H)).astype(int)
        if x1 > x0 and y1 > y0: m = np.zeros((y1 - y0, x1 - x0), np.float32); draw(m, np.array((x0, y0), float)); b.a[y0:y1, x0:x1] = np.minimum(b.a[y0:y1, x0:x1], 1 - m * (1 - ink))
        return b
    def stroke(b, P, r, ink=.25):
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P))
        def draw(m, o):
            Q = ((P - o) * 16).astype(int)
            for i in range(len(P) - 1): cv2.line(m, tuple(Q[i].tolist()), tuple(Q[i + 1].tolist()), 1., max(1, int(round(r[i] + r[i + 1]))), cv2.LINE_AA, 4)
        return b._lay(P, r.max() * 2 + 3, ink, draw)
    def leaf(b, p, a, l, wd, ink=.3):
        t = np.linspace(0, 1, 12); d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); q = np.outer(np.sin(math.pi * t ** .8) * wd, n); up = np.asarray(p) + np.outer(t * l, d) + q; dn = up - 2 * q; R = np.r_[up, dn[::-1]]
        b._lay(R, 3, ink, lambda m, o: cv2.fillPoly(m, [((R - o) * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)); return b.stroke([p, np.asarray(p) + d * l * .9], .6, .05)
    def bloom(b, p, r, n=5, ink=.42):
        p = np.asarray(p, float); a0 = b.q.uniform(0, 6)
        for ring, (rr, k) in enumerate(((1., ink), (.62, ink * .45))):
            for i in range(n + ring): a = a0 + ring * .5 + 2 * math.pi * i / (n + ring); c = p + r * rr * .55 * np.array([math.cos(a), math.sin(a)]); b._lay(np.array([c - r * rr * .5, c + r * rr * .5]), 3, k, lambda m, o: cv2.ellipse(m, tuple(((c - o) * 16).astype(int).tolist()), (int(r * rr * .5 * 16), int(r * rr * .36 * 16)), math.degrees(a), 0, 360, 1., -1, cv2.LINE_AA, 4)); [b.stroke([p + r * rr * .3 * np.array([math.cos(a + e), math.sin(a + e)]), p + r * rr * .95 * np.array([math.cos(a + e * .7), math.sin(a + e * .7)])], .6, .08) for e in (-.18, .0, .18)]
        cv2.circle(b.a, tuple((p * 16).astype(int).tolist()), int(r * .16 * 16), .02, -1, cv2.LINE_AA, 4); return b
    def spray(b, p, a, l, n=6, r=8.):
        t = np.linspace(0, 1, 20); bend = b.q.uniform(-.9, .9); A = a + bend * t; P = np.asarray(p) + np.cumsum(np.c_[np.cos(A), np.sin(A)] * l / 20, 0); b.stroke(P, .9, .12)
        for i in range(n): j = int(3 + 16 * i / n); b.leaf(P[j], A[j] + (.9 if i % 2 else -.9), r * b.q.uniform(.8, 1.3), r * .26, b.q.uniform(.22, .5))
        return P[-1]
    def garden(b, n, r):
        for _ in range(n):
            p = b.q.uniform((0, 0), (b.W, b.H)); a = b.q.uniform(0, 6.28)
            for k in range(3): e = b.spray(p, a + 2.1 * k, r * 3.2, 6, r * .8)
            b.bloom(p, r * b.q.uniform(.85, 1.2))
        return b
    def band(b, y, h, kind="wave", n=24):
        x = np.linspace(0, b.W, 400)
        if kind == "solid": b.a[int(y):int(y + h)] = .12
        elif kind == "wave": b.stroke(np.c_[x, y + h / 2 + h * .4 * np.sin(x / b.W * n * 2 * math.pi)], h * .10, .1); [b.stroke([(b.W * i / n, y + h * .5), (b.W * i / n + 1, y + h * .5)], h * .16, .15) for i in range(n)]
        elif kind == "lace":
            for i in range(n + 1): c = (b.W * i / n, y); [cv2.ellipse(b.a, (int(c[0] * 16), int(c[1] * 16)), (int(b.W / n * k * 16), int(h * 2 * k * 16)), 0, 0, 180, v, 1, cv2.LINE_AA, 4) for k, v in ((.5, .1), (.38, .3), (.22, .15))]
        elif kind == "diaper": [b.stroke([(b.W * i / n, y), (b.W * (i + s) / n, y + h)], .7, .22) for i in range(-1, n + 1) for s in (-1, 1)]; b.stroke([(0, y), (b.W, y)], 1.1, .1); b.stroke([(0, y + h), (b.W, y + h)], 1.1, .1)
        return b
    def img(b, name):
        a = np.clip(b.a + .05 * cv2.GaussianBlur(b.q.normal(size=b.a.shape).astype(np.float32), (0, 0), 2.) * (b.a < .95), 0, 1); a = cv2.GaussianBlur(a, (0, 0), .8); lo, mid, hi = (np.array(w.rgb(v)) for v in ("#0a1c6e", "#3f6fd0", "#f8f8f4")); t = a[..., None]; c = np.where(t < .5, lo + (mid - lo) * t * 2, mid + (hi - mid) * (t * 2 - 1)); im = bpy.data.images.new(name, b.W, b.H, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([c[::-1], np.ones((b.H, b.W, 1))], -1).astype(np.float32).ravel()); im.pack(); return im


def glaze(name, img=None, colour="#f8f8f4", gold=False):
    m = w.Mat("china_" + name)
    if gold: return m.bsdf(Base_Color=w.rgb("#e8b23c"), Metallic=1., Roughness=m.math("ADD", .12, m.math("MULTIPLY", m.noise(9, 3), .16)))
    if img is not None: t = m.new("TexImage"); t.image = img; t.extension = "REPEAT"; m.put(t.inputs[0], m.attr("uv2").outputs["Vector"]); c = t.outputs[0]
    else: c = w.rgb(colour)
    v = m.new("TexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 5.; crackle = m.ramp(v.outputs[0], (.0, .84), (.012, 1.)); c = m.mix(.5, c, crackle, "MULTIPLY")
    return m.bsdf(Base_Color=c, Roughness=.07, Specular_IOR_Level=.62, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.10, Subsurface_Radius=(.03, .03, .04), Normal=m.bump(m.noise(3.2, 2), .10, .05))


def pot(P, m, at, n=96, wide=1., R=None, s=1., turns=1., close=False):
    """thrown on a wheel: P is (radius, height) from the bottom up. The picture goes once round, bottom to top"""
    P = curve(np.asarray(P, float), 70); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k /= k[-1]; a = np.linspace(0, 2 * math.pi, n + 1); X = np.stack([np.outer(P[:, 0], np.cos(a)) * wide, np.outer(P[:, 0], np.sin(a)), np.outer(P[:, 1], np.ones(n + 1))], -1).reshape(-1, 3) * s
    if R is not None: X = X @ np.asarray(R).T
    X = X + np.asarray(at); i = np.arange(len(P) * (n + 1)).reshape(len(P), n + 1); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); uv = np.stack([np.outer(np.ones(len(P)), (a / (2 * math.pi) + .25) * turns), np.outer(k, np.ones(n + 1)), np.zeros((len(P), n + 1))], -1).reshape(-1, 3); return w.mesh("pot", X, F, m, uv2=uv)
def hoop(r, z, at, t, m, wide=1., R=None, s=1.): a = np.linspace(0, 2 * math.pi, 73); return tube(np.c_[np.cos(a) * r * wide, np.sin(a) * r, np.full(73, z)] * s @ (np.eye(3) if R is None else np.asarray(R).T) + np.asarray(at), t, m)
def tube(P, r, m, n=14, turns=1., along=1.):
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, (0, 1, 0)); bad = np.linalg.norm(u, axis=1) < .1; u[bad] = np.cross(T[bad], (1, 0, 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T, u); a = np.linspace(0, 2 * math.pi, n + 1); X = (P[:, None] + r[:, None, None] * (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; i = np.arange(len(P) * (n + 1)).reshape(len(P), n + 1); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); uv = np.stack([np.outer(np.ones(len(P)), a / (2 * math.pi) * turns), np.outer(s * along, np.ones(n + 1)), np.zeros((len(P), n + 1))], -1).reshape(-1, 3); return w.mesh("tube", X, F, m, uv2=uv)


def sleeve(P, r, m, lo, hi, n=150, na=150, along=1.):
    """a tube round P, but only what is between two lines across the picture; it flattens towards the lower one"""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, (0, 1, 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T, u); a = np.linspace(0, 2 * math.pi, na + 1); X = P[:, None] + r[:, None, None] * (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; Q = np.zeros((n, na + 1, 3)); uv = np.zeros((n, na + 1, 3)); t = np.arange(len(P)); f = np.linspace(0, len(P) - 1, 4000)
    for j in range(na + 1):
        c = np.stack([np.interp(f, t, X[:, j, k]) for k in range(3)], 1); on = np.flatnonzero((c[:, 2] < hi(c[:, 0])) & (c[:, 2] > lo(c[:, 0]))); g = np.linspace(f[on[0]], f[on[-1]], n); Q[:, j] = np.stack([np.interp(g, t, X[:, j, k]) for k in range(3)], 1); uv[:, j] = np.c_[np.full(n, a[j] / (2 * math.pi)), np.interp(g, t, s) * along, np.zeros(n)]
    k = np.clip((Q[..., 2] - lo(Q[..., 0]) - .22) / .75, 0, 1); k = k * k * (3 - 2 * k); front = Q[..., 1] < P[0, 1]; Q[..., 1] = Q[..., 1] * k + (1 - k) * (w.skin(Q[..., 0], Q[..., 2]) - .035 + .05 * ~front); i = np.arange(n * (na + 1)).reshape(n, na + 1); w.mesh("sleeve", Q.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m, uv2=uv.reshape(-1, 3)); return Q[-1][front[-1]]


def paint():
    I = {}; global MILLS, BOATS; MILLS, BOATS = [], []
    b = Brush(1600, 700, 1).garden(17, 44); b.band(20, 60, "lace", 26); b.band(610, 30, "solid"); b.band(560, 44, "diaper", 60); I["skirt"] = b.img("skirt")
    b = Brush(900, 500, 2).garden(6, 34); b.band(0, 34, "solid"); b.band(440, 30, "wave", 18); I["pot"] = b.img("potp")
    b = Brush(700, 300, 3).garden(4, 24); b.band(8, 18, "solid"); b.band(262, 26, "diaper", 40); I["cup"] = b.img("cup")
    b = Brush(500, 500, 4)
    for i in range(14): b.stroke([(500 * i / 14, 0), (500 * i / 14, 500)], 4 if i % 2 else 1.4, .16)
    I["stripe"] = b.img("stripe")
    b = Brush(500, 500, 5)
    for i in range(9):
        for j in range(9): cv2.circle(b.a, (int((i + .5 * (j % 2)) * 56 * 16), int((j + .5) * 56 * 16)), 8 * 16, .15, -1, cv2.LINE_AA, 4)
    I["dots"] = b.img("dots")
    # his coat, a hair at a time, thick down the back and thin at the sides
    b = Brush(1000, 1400, 6); q = b.q
    for i in range(3400): u, v = q.uniform(0, 1), q.uniform(0, 1400); d = abs((u - .75 + .5) % 1 - .5) * 2; k = q.uniform(26, 60); x = u * 1000; s = np.sign(((u - .75 + .5) % 1) - .5); b.stroke([(x, v), (x + s * k * .25, v + k * .6), (x + s * k * .30, v + k)], [2.6 * (1 - .55 * d), 2. * (1 - .5 * d), .6], .10 + .42 * d) if q.uniform() > d * .55 else None
    for vy in (230, 760, 1290):  # and flowers over his back, as they did
        for j in range(9): u = 500 + 125 * j + q.uniform(-12, 12); yy = vy + 46 * math.sin(j * 1.9); b.a[int(yy - 40):int(yy + 40), max(0, int(u % 1000 - 40)):int(u % 1000 + 40)] = np.maximum(b.a[int(yy - 40):int(yy + 40), max(0, int(u % 1000 - 40)):int(u % 1000 + 40)], .93); b.bloom((u % 1000, yy), 38 + 8 * (j % 2), 5 + j % 2, .30); [b.leaf((u % 1000, yy), a_ + j, 74, 13, .22) for a_ in (.5, 2.6, 4.7)]
    I["coat"] = b.img("coat"); b = Brush(700, 700, 15); c_ = np.array((350., 350.))
    for k_ in range(28): a = 2 * math.pi * k_ / 28; b.leaf(c_ + 250 * np.array((math.cos(a), math.sin(a))), a, 70, 17, .25)
    for r_ in (240, 330): t = np.linspace(0, 2 * math.pi, 120); b.stroke(c_ + r_ * np.c_[np.cos(t), np.sin(t)], 2.4, .1)
    b.stroke([(190, 440), (510, 440)], 2, .25); [b.stroke(np.c_[np.linspace(200, 500, 40), 460 + 14 * e + 4 * np.sin(np.linspace(0, 20, 40) + e)], 1.1, .35) for e in range(4)]; b.stroke([(250, 440), (250, 340), (330, 340), (330, 440)], 2.4, .12); b.leaf((228, 342), -.42, 80, 16, .1); b.leaf((352, 342), -2.72, 80, 16, .1); b.stroke([(290, 440), (290, 390)], 6, .12); b.stroke([(430, 440), (424, 330)], 5, .12); [b.leaf((424, 335), a, 74, 15, .22) for a in np.linspace(-3.5, .4, 9)]; [b.stroke([(x_ - 16, y_ - 8), (x_, y_), (x_ + 16, y_ - 9)], 1.6, .12) for x_, y_ in ((360, 215), (395, 235))]; b.stroke([(335, 445), (365, 420), (398, 445)], 2., .15)
    I["plate"] = b.img("plate"); b = Brush(500, 500, 16)
    for i in range(7):
        for j in range(7): b.leaf((i * 72 + 36 * (j % 2), j * 72), .8, 40, 11, .42); b.leaf((i * 72 + 36 * (j % 2), j * 72), 2.4, 30, 8, .5)
    I["damask"] = b.img("damask")
    # tiles on the wall: a picture on every one, a flower at every corner
    n, k = 12, 170; b = Brush(n * k, 5 * k, 7)
    for i in range(n):
        for j in range(5):
            o = np.array([i * k, j * k], float); c = o + k / 2; b.stroke([o, o + (k, 0)], 1.3, .45); b.stroke([o, o + (0, k)], 1.3, .45); [b.leaf(o + np.array([x * k, y * k]), a, 26, 7, .35) for x, y, a in ((0, 0, .785), (1, 0, 2.356), (0, 1, -.785), (1, 1, -2.356))]; kind = int(b.q.integers(5))
            if kind == 0: g = c + (0, 26); BOATS.append(c); b.stroke([g + (-44, 0), g + (44, 0)], 1.6, .3); b.stroke([g + (-36, 0), g + (-22, 12), g + (24, 12), g + (38, 0)], 2, .15); b.stroke([g, g + (0, -56)], 1.4, .15); b.leaf(g + (3, -52), 1.25, 46, 13, .4); b.leaf(g + (-4, -48), 1.9, 40, 9, .5); [b.stroke(np.c_[c[0] + np.linspace(-40, 40, 20), np.full(20, g[1] + 20 + 7 * e) + 2 * np.sin(np.linspace(0, 14, 20))], .7, .4) for e in range(2)]  # a boat
            elif kind == 1: g = c + (0, 34); b.stroke([g, g + (-3, -40)], 3.4, .15); [b.leaf(g + (-3, -36), a, 30, 8, .3 + .1 * e) for e, a in enumerate(np.linspace(-3.4, .2, 8))]; b.stroke([g + (-38, 0), g + (38, 2)], 1.2, .3)  # a tree
            elif kind == 2: b.bloom(c, 30, 6)
            elif kind == 3: g = c + (0, 32); m = [(-9, 0), (-6, -40), (6, -40), (9, 0)]; b.stroke([g + p for p in m], 1.4, .15); MILLS.append(g + (0, -40)); [b.stroke([g + (0, -40), g + (0, -40) + 36 * np.array([math.cos(a), math.sin(a)])], 2.4, .2) for a in (.5, 2.07, 3.64, 5.2)]; b.stroke([g + (-38, 0), g + (38, 0)], 1.2, .3)  # a mill
            else: g = c + (-2, 4); b.leaf(g + (22, -6), 2.9, 48, 11, .3); b.leaf(g, -2.2, 34, 9, .45); b.leaf(g + (4, 0), -1.0, 28, 7, .45); b.stroke([g + (24, -6), g + (32, -10)], 2., .1); b.stroke([g + (0, 8), g + (-3, 24)], .9, .2)  # a bird
    I["tiles"] = b.img("tiles"); globals().update(TILES=b); return I


def face(at, s, side, M, hair, extra=None, tilt=0, yaw=-30):
    """a china head: white all over, and the face put on with a brush"""
    L = Lump(at, (FLIP if side < 0 else np.eye(3)) @ turn(yaw=yaw, roll=tilt), s); L.egg("skin", (0, 0, .02), (.235, .215, .27), k=.06).egg("skin", (.05, 0, -.13), (.17, .16, .13), k=.06).egg("skin", (.26, 0, -.005), (.075, .05, .055), k=.05).egg("skin", (-.03, -.215, .0), (.05, .03, .07), k=.02).cone("skin", (-.03, 0, -.2), (-.05, 0, -.42), .10, .11, k=.05); L.cut("egg", (.215, 0, -.155), (.075, .085, .07))
    L.egg("ink", (.165, 0, -.155), (.05, .085, .07), k=0)
    for y in (-.10, .10): L.egg("ink", (.206, y, .075), (.036, .036, .048), k=0); L.egg("skin", (.238, y - .012, .092), .012, k=0); L.cone("ink", (.19, y * 1.75, .215), (.232, y * .45, .150), .014, .024, k=0)
    for y in (-.15, .15): L.egg("blush", (.178, y, -.06), (.03, .045, .04), k=0)
    hair(L)
    if extra: extra(L)
    for name, (V, F) in L.solid(.011 * s if FINE else .018 * s).items(): w.mesh("face_" + name, V, F, M[name])
    return L


def build(S, film=False):
    """film: every piece on a name of its own, nothing broken yet, and no dog"""
    def now(n): w.GROUP[0] = n if film else None
    now('room'); I = paint(); M = {k: glaze(k, v) for k, v in I.items()}; white = glaze("white"); ink = glaze("ink", colour="#12267f"); gold = glaze("gold", gold=True); M.update(skin=white, ink=ink, gold=gold, white=white, blush=glaze("blush", colour="#8fa9e6")); rng = np.random.default_rng(12); y = .55
    # the room
    V = [(-1, 3.0, 9.3), (13, 3.0, 9.3), (13, 3.0, 12.6), (-1, 3.0, 12.6)]; w.mesh("wall", V, [(0, 1, 2, 3)], M["tiles"], smooth=False, uv2=[(0, .0, 0), (1.9, 0, 0), (1.9, 1.22, 0), (0, 1.22, 0)])
    hx = float(w.dog(12.0)); lx = float(w.dog(9.35))
    def shelf(x0, x1, z, t, y1=3.0, seed=0, ragged=None):  # a thick plate of china with a broken end
        q = np.random.default_rng(seed); X = np.linspace(x0, x1, 60); top = z(X) + t / 2; bot = z(X) - t / 2; P = [(x, a) for x, a in zip(X, top)]; P2 = [(x, a) for x, a in zip(X[::-1], bot[::-1])]
        V = np.array([(x, 0, a) for x, a in P + P2]); n = len(V); B = V + (0, y1, 0); F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; o = w.mesh("shelf", np.r_[V, B], F, white, smooth=False); bv = o.modifiers.new("b", "BEVEL"); bv.width = .035; bv.segments = 3; bv.limit_method = "ANGLE"; tube(np.c_[X, np.full(60, -.015), z(X)], .020, ink); tube(np.c_[X, np.full(60, -.010), z(X) + t * .30], .012, gold); tube(np.c_[X, np.full(60, -.010), z(X) - t * .30], .012, gold)
    gap = .64 if film else .35; shelf(-.6, hx - .60, lambda x: w.edge(2, x) - .13, .20, seed=1); shelf(hx + .60, 12.6, lambda x: w.edge(2, x) - .13, .20, seed=2); shelf(-.6, lx - gap, lambda x: w.edge(3, x) + .12, .22, seed=3); shelf(lx + gap, 12.6, lambda x: w.edge(3, x) + .12, .22, seed=4)
    if film: now('lidtop'); shelf(hx - .60, hx + .60, lambda x: w.edge(2, x) - .13, .20, seed=1); now('lidfloor'); shelf(lx - gap, lx + gap, lambda x: w.edge(3, x) + .12, .22, seed=3); now('room')
    # broken pieces, all the way down
    for i in range(46 if not film else 0):
        c = np.array([hx + rng.choice((-1, 1)) * rng.uniform(.5, 1.25) + .15 * i / 46, rng.uniform(-.35, .7), 11.9 - 2.0 * rng.uniform() ** 1.2]); s = rng.uniform(.05, .17); k = rng.integers(3, 6); a = np.sort(rng.uniform(0, 6.28, k)); p = np.c_[np.cos(a), np.sin(a)] * s; R = turn(*rng.uniform(0, 360, 3)); V = np.r_[np.c_[p, np.full(k, .016)], np.c_[p, np.full(k, -.016)]] @ R.T + c; w.mesh("shard", V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(j, k + j, k + (j + 1) % k, (j + 1) % k) for j in range(k)], M["pot"] if i % 2 else white, smooth=False, uv2=np.c_[V[:, 0] * .7, V[:, 2] * .7, V[:, 1] * 0])
    # him
    if not film:
        P, _ = w.spine(float(w.edge(2, hx)) + .85, float(w.edge(3, lx)) - .85, 120); B = sleeve(np.c_[P[:, 0], np.full(120, .28), P[:, 1]], w.thick(P[:, 1]) - .004, M["coat"], w.jag, lambda x: w.edge(2, x) + .16, along=.55); B = B[np.argsort(B[:, 0])]
        tube(B + np.c_[np.zeros(len(B)), np.full(len(B), -.006), rng.normal(0, .004, len(B))], .016 + .007 * np.abs(np.sin(np.arange(len(B)) * .6)), gold, 10)  # mended to the next of him with gold
        for i in range(46):  # and chips of him among the first of the stones
            d = rng.exponential(.20) + .05; z = float(w.edge(3, lx)) - .12 - d; hw = float(w.wide(z)) - .10; x = float(w.dog(z)) + rng.uniform(-hw, hw); k = int(rng.integers(4, 7)); s = rng.uniform(.045, .105) * max(.55, 1 - d); a = np.sort(np.linspace(0, 2 * math.pi, k, endpoint=False) + rng.uniform(-.35, .35, k)); p = np.c_[np.cos(a), np.sin(a)] * s * rng.uniform(.75, 1.15, (k, 1))
            if d > .8 or z + s > float(w.jag(x)) - .01: continue
            y0 = float(w.skin(x, z)) - .030; tl = rng.normal(0, .12, 2); V = np.r_[np.c_[p[:, 0], p @ tl - .012, p[:, 1]], np.c_[p[:, 0], p @ tl + .03, p[:, 1]]] + (x, y0, z); w.mesh("chip", V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(j, k + j, k + (j + 1) % k, (j + 1) % k) for j in range(k)], M["coat"] if i % 5 else white, smooth=False, uv2=np.c_[V[:, 0] * .55 + i * .13, V[:, 2] * .5 + i * .21, V[:, 1] * 0])
        for z in (11.35, 9.95):  # a gilt chain, as china dogs have
            c = np.array([float(w.dog(z)), .28, z]); a = np.linspace(0, 2 * math.pi, 26, endpoint=False); r = float(w.thick(z)) + .015; sl = np.gradient(w.dog(np.array([z - .1, z, z + .1])))[1] / .1
            for j, t in enumerate(a): e = c + np.array([math.cos(t) * r, -math.sin(t) * r, -math.cos(t) * r * sl * .9 - .10 * math.sin(t)]); d = np.array([-math.sin(t), -math.cos(t), math.sin(t) * sl * .9]); d /= np.linalg.norm(d); o = np.cross(d, e - c); o /= np.linalg.norm(o); th = np.linspace(0, 2 * math.pi, 17); u2 = o if j % 2 else np.cross(o, d); tube(e + np.outer(np.cos(th) * .092, d) + np.outer(np.sin(th) * .052, u2), .019, gold, 8)
    now('lady')
    # the lady, who has thrown up her hands, and her cup
    c = np.array((2.55, y, Z0)); pot([(.72, .0), (.74, .05), (.66, .30), (.50, .62), (.30, .90), (.17, 1.02)], M["skirt"], c, wide=1.05); hoop(.735, .04, c, .022, gold, 1.05); pot([(.17, 1.0), (.155, 1.05), (.20, 1.22), (.225, 1.36), (.17, 1.48), (.07, 1.55)], M["stripe"], c, turns=1.5); hoop(.165, 1.03, c, .024, gold)
    A = lambda *p: [c + np.array(q) for q in p]
    for P, e in ((A((.17, -.10, 1.40), (.42, -.26, 1.24), (.56, -.36, 1.62)), (.60, -.38, 1.74)), (A((-.17, -.05, 1.40), (-.44, -.16, 1.26), (-.56, -.22, 1.62)), (-.60, -.24, 1.74))):
        Q = curve(P, 24); tube(Q, np.interp(np.linspace(0, 1, 24), [0, .3, .75, 1], [.12, .135, .075, .055]), M["stripe"], 20); L = Lump(c + np.array(e), s=1.05); sgn = 1 if e[0] > 0 else -1; L.egg("skin", (0, 0, -.02), (.065, .05, .08), k=.02); [L.cone("skin", (0, 0, .02), (sgn * .16 * math.sin(a), -.01, .02 + .17 * math.cos(a)), .026, .018, k=.02) for a in (-.75, -.3, .05, .4)]; L.cone("skin", (0, 0, -.03), (sgn * .13, -.02, .02), .026, .02, k=.02); [w.mesh("hand", V, F, white) for V, F in L.solid(.012).values()]
    def bun(L): L.egg("ink", (-.07, 0, .09), (.235, .235, .255), k=.04); L.egg("ink", (-.12, 0, .40), (.15, .15, .12), k=.03); [L.egg("ink", (.03, y_, -.03 - .10 * j), .05, k=.02) for y_ in (-.235, .235) for j in range(3)]
    def bow(L): [L.egg("blush", (-.02, s_ * .12, .33), (.05, .13, .075), turn(pitch=s_ * 25), k=.02) for s_ in (-1, 1)]; L.egg("gold", (.02, 0, .33), .045, k=0); L.ring("gold", (.0, 0, -.27), (0, 0, 1), .115, .018)
    face(c + (.02, -.05, 1.74), 1.04, 1, M, bun, bow, tilt=-8)
    # the gentleman, with a stick
    now('gent')
    c = np.array((8.75, y, Z0)); [pot([(.13, .0), (.135, .05), (.11, .3), (.125, .62), (.14, .72)], M["stripe"], c + (dx, dy, 0), turns=1.) for dx, dy in ((-.15, 0), (.15, .06))]; [pot([(.001, .10), (.10, .09), (.15, .03), (.15, .0), (.001, .0)], ink, c + (dx - .08, dy - .06, 0), wide=1.35) for dx, dy in ((-.15, 0), (.15, .06))]; pot([(.33, .55), (.31, .70), (.24, .95), (.27, 1.22), (.23, 1.40), (.09, 1.50)], ink, c, wide=1.05); pot([(.17, .72), (.19, .95), (.20, 1.22), (.12, 1.38)], M["dots"], c + (-.05, -.10, 0)); [w.mesh("btn", *b, gold) for b in [ball(c + (-.07, -.305, z), .024) for z in (.88, 1.0, 1.12, 1.24)]]
    for P in ((A((-.22, -.08, 1.34), (-.52, -.26, 1.22), (-.62, -.34, 1.60))), (A((.22, -.05, 1.34), (.46, -.18, 1.10), (.26, -.32, .92)))): Q = curve(P, 24); tube(Q, np.interp(np.linspace(0, 1, 24), [0, .3, 1], [.115, .11, .07]), ink, 20); w.mesh("fist", *ball(Q[-1] + (0, -.01, .05), .088), white); hoop(.078, 0, Q[-2], .018, gold)
    e = c + np.array((-.62, -.36, 1.66)); tube(np.array([e + (-.40, -.05, .42), e, e + (.34, .04, -.36)]), .026, ink); w.mesh("knob", *ball(e + (-.42, -.05, .44), .055), gold)
    def top(L): L.egg("ink", (-.07, 0, .06), (.225, .235, .22), k=.03); [L.cone("ink", (.02, y_, .0), (.07, y_ * .95, -.17), .05, .06, k=.03) for y_ in (-.2, .2)]; [L.limb("ink", [(.26, 0, -.072), (.225, y_ * .8, -.085), (.16, y_ * 1.6, -.02), (.13, y_ * 1.75, .04)], [.04, .042, .024, .010], k=.02) for y_ in (-.13, .13)]
    def hat(L): h = L.sub((-.05, 0, .28), turn(roll=-14)); h.cone("ink", (0, 0, -.10), (0, 0, .24), .185, .20, k=0); h.cut("box", (0, 0, .53), (.4, .4, .17)); h.egg("ink", (0, 0, -.03), (.33, .30, .035), k=.02); h.ring("gold", (0, 0, .03), (0, 0, 1), .195, .022); L.ring("gold", (.225, -.10, .075), (1, -.45, 0), .075, .013)
    face(c + (0, -.05, 1.68), 1.02, -1, M, top, hat, tilt=-6)
    # the table, laid
    now('table')
    t = np.array((10.95, .75, Z0)); pot([(.95, .0), (.98, .06), (.90, .30), (.86, .50), (.84, .53), (.001, .54)], M["skirt"], t, wide=1.08); hoop(.975, .05, t, .02, gold, 1.08)
    def cup(at, s=1., R=None): pot([(.001, .0), (.07, .0), (.08, .02), (.13, .09), (.16, .19), (.168, .21), (.155, .20), (.12, .09), (.001, .04)], M["cup"], at, 48, R=R, s=s); hoop(.166, .21, at, .009, gold, R=R, s=s); a = np.linspace(-1.35, 1.35, 16); tube((np.c_[.145 + .085 * np.cos(a), a * 0, .115 + .068 * np.sin(a)] * s) @ (np.eye(3) if R is None else np.asarray(R).T) + at, .013 * s, gold, 8)
    def saucer(at, s=1., R=None): pot([(.001, .0), (.09, .0), (.20, .035), (.24, .06), (.20, .05), (.09, .015), (.001, .012)], M["cup"], at, 64, R=R, s=s); hoop(.238, .06, at, .008, gold, R=R, s=s)
    s0 = 1.2; p = t + np.array((-.02, -.12, .54)); pot([(.14, 0), (.16, .03), (.28, .14), (.32, .28), (.27, .42), (.14, .50), (.12, .52)], M["pot"], p); pot([(.13, .515), (.11, .56), (.05, .60), (.03, .62)], ink, p); w.mesh("k", *ball(p + (0, 0, .655), .045), gold); tube(curve([p + (-.27, 0, .18), p + (-.44, -.02, .26), p + (-.50, -.02, .44), p + (-.62, -.03, .52)], 24), np.linspace(.075, .034, 24), M["dots"], 18); a = np.linspace(-1.4, 1.4, 24); tube(p + np.c_[.27 + .19 * np.cos(a), a * 0, .29 + .16 * np.sin(a)], .028, gold); hoop(.145, .505, p, .014, gold)
    for dx, dy in ((-.62, -.42), (.52, -.50)): saucer(t + (dx, dy, .545)); cup(t + (dx, dy, .57))
    for i, (r, z) in enumerate(((.34, .06), (.24, .34), (.15, .58))):
        k = t + np.array((.62, .25, .54)); pot([(.001, z), (r * .6, z), (r, z + .035), (r * .96, z + .04), (.001, z + .012)], M["cup"], k); hoop(r, z + .038, k, .008, gold); n = (7, 5, 3)[i]
        for j in range(n): a = 2 * math.pi * j / n + i; b = k + (r * .66 * math.cos(a), r * .66 * math.sin(a), z + .05); pot([(.001, 0), (.05, .0), (.065, .06), (.05, .095), (.001, .12)], white if j % 2 else M["dots"], b, 20); w.mesh("ch", *ball(b + np.array((0, 0, .13)), .020), ink)
    tube(np.array([k + (0, 0, 0), k + (0, 0, .82)]), .016, gold); w.mesh("k2", *ball(k + (0, 0, .85), .035), gold)
    def dish(x, z, r, y_=2.82):  # flat against the wall, with a view on it
        a = np.linspace(0, 2 * math.pi, 73); rr = np.array((.0, .3, .62, .68, 1., 1.03, 1.0)); dd = np.array((.05, .05, .05, .02, -.03, -.02, .02)); V = np.stack([x + np.outer(rr, np.cos(a)) * r, y_ + np.outer(dd, np.ones(73)) * r * 2, z + np.outer(rr, np.sin(a)) * r], -1).reshape(-1, 3); i = np.arange(7 * 73).reshape(7, 73); w.mesh("dish", V, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), M["plate"], uv2=np.stack([.5 + .5 * np.outer(rr, np.cos(a)) * .96, .5 + .5 * np.outer(rr, np.sin(a)) * .96, np.zeros((7, 73))], -1).reshape(-1, 3)); tube(np.c_[x + 1.03 * r * np.cos(a), np.full(73, y_ - .05 * r), z + 1.03 * r * np.sin(a)], .016, gold, 8)
    now('room')
    for x, z, r in ((1.62, 11.05, .40), (4.25, 11.02, .46), (4.95, 10.25, .27), (7.35, 10.85, .30), (9.95, 11.12, .36), (11.25, 11.08, .46), (.35, 11.0, .30)): dish(x, z, r)
    now('lady')
    def rose(p, r):  # petals, thumbed on one at a time
        L = Lump(np.asarray(p, float)); [L.egg(("white", "blush", "ink")[k_], (r * q_ * math.cos(a), -.02 - .02 * k_, r * q_ * math.sin(a)), (r * s_, r * .22, r * s_), k=.0) for k_, (q_, s_, n_) in enumerate(((.62, .50, 6), (.32, .38, 5), (.0, .20, 1))) for a in np.linspace(0, 2 * math.pi, n_ + 1)[:-1] + k_]; [w.mesh("rose", V_, F_, M[n__]) for n__, (V_, F_) in L.solid(.010 if FINE else .016).items()]
    c = np.array((2.55, y, Z0)); hem = np.linspace(0, 2 * math.pi, 400)
    for z, rad, am in ((.10, .735, .030), (.40, .625, .022)): V = np.stack([np.stack([c[0] + (rad + am * np.sin(hem * 34) * o) * np.cos(hem) * 1.05, c[1] + (rad + am * np.sin(hem * 34) * o) * np.sin(hem), np.full(400, c[2] + z - .085 * o)], -1) for o in np.linspace(0, 1, 6)]).reshape(-1, 3); i = np.arange(2400).reshape(6, 400); ob = w.mesh("frill", V, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), M["cup"] if z > .3 else white, uv2=np.stack([np.tile(hem / 6.283 * 3, 6), np.repeat(np.linspace(0, .2, 6), 400), np.zeros(2400)], -1)); tube(V.reshape(6, 400, 3)[5], .008, gold, 6)
    for a, z, r in ((-1.95, .52, .075), (-1.57, .44, .095), (-1.15, .52, .075), (-1.4, .62, .05), (-1.75, .64, .05)): rr = np.interp(z, (.30, .62, .90), (.66, .50, .30)); rose(c + (rr * 1.05 * math.cos(a), rr * math.sin(a) - .02, z), r)
    # it has been broken before
    now('room')
    def crack(p, d, n, on, r=.012):
        P = [np.asarray(p, float)]; d = np.asarray(d, float)
        for _ in range(n): d = d + rng.normal(0, .55, 2); d /= np.linalg.norm(d); P.append(P[-1] + d * rng.uniform(.05, .12))
        Q = np.array([on(*p_) for p_ in P]); tube(Q, np.linspace(r, r * .35, len(Q)), gold, 6)
        if n > 5: crack(P[n // 2], d @ np.array(((.5, .86), (-.86, .5))), n // 2, on, r * .75)
    hug = lambda x, z: (x, .28 - math.sqrt(max(.001, (float(w.thick(z)) - .008) ** 2 - (x - float(w.dog(z))) ** 2)), z)
    for z, u, d in () if film else ((11.75, -.30, (.4, -1)), (10.85, .25, (-.6, -1)), (10.4, -.35, (.8, -.6)), (9.6, .1, (-.3, 1))): crack((float(w.dog(z)) + u, z), d, 7, lambda x, z: hug(np.clip(x, float(w.dog(z)) - .55, float(w.dog(z)) + .55), z))
    for sgn in (-1, 1): [crack((hx + sgn * .78, float(w.edge(2, hx)) - .13 + o), (sgn, rng.normal(0, .3)), 7, lambda x, z: (x, -.022, np.clip(z, float(w.edge(2, x)) - .22, float(w.edge(2, x)) - .04)), .009) for o in (-.05, .05)]
    # what was in the air when he came through
    if film: now('cup'); cup(np.zeros(3), 1.15); saucer(np.array((0, 0, -.05)), 1.1); now('room')
    for at, s, R in () if film else (((3.85, -.25, 11.12), 1.15, turn(roll=65, yaw=20)), ((7.55, .0, 11.52), 1.1, turn(roll=-120, yaw=60)), ((4.35, .1, 10.05), 1.0, turn(roll=150, pitch=30)), ((7.35, -.35, 10.35), 1.0, turn(roll=-40, yaw=200))): cup(np.array(at), s, R); saucer(np.array(at) + (.32, .15, -.18), s * .95, turn(roll=R[0, 2] * 90 + 40, pitch=30))
    for a, z in ((.4, 10.95), (1.2, 10.7)): pass
    # a cat, with its back up, on a stand
    now('stand')
    c = np.array((.78, .35, Z0)); pot([(.30, 0), (.33, .04), (.24, .10), (.11, .20), (.10, .42), (.22, .52), (.34, .56), (.001, .57)], M["pot"], c); hoop(.335, .555, c, .012, gold); now('cat'); L = Lump(c + np.array((0, 0, .57)), s=1.02)
    L.limb("skin", [(-.24, 0, .34), (-.08, 0, .52), (.10, 0, .46), (.20, -.02, .40)], [.13, .15, .14, .11], k=.08); [L.limb("skin", [(x, y_, .36), (x * 1.15, y_, .16), (x * 1.1 + .02, y_ - .02, .02)], [.085, .05, .045], k=.05) for x, y_ in ((-.24, -.07), (-.22, .08), (.16, -.08), (.19, .08))]; L.limb("skin", [(-.30, 0, .36), (-.42, 0, .55), (-.34, .0, .80), (-.40, 0, .98)], [.06, .065, .075, .03], k=.04, n=12); h = L.sub((.32, -.05, .50), turn(yaw=-35)); h.egg("skin", (0, 0, 0), (.15, .145, .135), k=.03).egg("skin", (.11, 0, -.045), (.06, .07, .05), k=.02); [h.cone("skin", (-.01, y_, .09), (-.02, y_ * 1.35, .21), .055, .012, k=.01) for y_ in (-.09, .09)]; [h.egg("ink", (.125, y_, .03), (.022, .03, .022), k=0) for y_ in (-.06, .06)]; h.egg("ink", (.15, 0, -.075), (.03, .035, .03), k=0); L.ring("gold", (.24, -.03, .43), (.8, -.3, .5), .115, .018); [L.egg("ink", (x, -.12 + .02 * abs(x), z), (.05, .035, .03), k=0) for x, z in ((-.18, .47), (-.04, .58), (.08, .50), (-.10, .42), (.02, .42))]
    for name, (V, F) in L.solid(.011 if FINE else .018).items(): w.mesh("cat", V, F, M[name])
    now(None); w.lamp((6.2, -3.8, 12.0), (6., 1., 10.4), 100, 1.5, (1, .98, .95)); [setattr(w.lamp((x, 1.5, 11.7), (x, 3.0, 10.5), 17, 1.8, (.84, .92, 1)).data, "specular_factor", 0.) for x in (1.6, 4.6, 8., 11.)]  # for the wall, which must not see them
    return M


def ball(c, r, n=14): a, b = np.meshgrid(np.linspace(0, math.pi, n + 1), np.linspace(0, 2 * math.pi, 2 * n + 1), indexing="ij"); V = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3) * r + np.asarray(c); i = np.arange((n + 1) * (2 * n + 1)).reshape(n + 1, 2 * n + 1); return V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
