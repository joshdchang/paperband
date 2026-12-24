"""Dinosaurs, moving, in stop motion: a new drawing every other frame, everybody in stiff pieces that have been nudged along by hand and never put back quite straight."""
import bpy, os, numpy as np, math, world as w, puppet as p_, clay, wear
from sculpt import Lump, turn, noise, curve
from puppet import key, snap, pop, bounce, pose, dig
from act_party import tennis, tball
WIDE = (1.35, 11.05, .82, 6.27625); END = 256; H = float(os.environ.get("FINE", .0135))
SHOTS = [(0, 124, 2, WIDE, 2100), (124, 148, 2, (3.55, 8.25, 2.32, 4.96375), 2100), (148, 172, 2, (6.9, 11.2, 2.45, 4.86875), 2100), (172, 214, 2, WIDE, 2100), (214, 232, 2, (3.8, 8.2, 2.02, 4.495), 2100), (232, 256, 2, WIDE, 2100)]
CATCH = (8.68, 3.36); BALL = [(8, 4.60, 6.4), (12, 4.52, 5.55), (24, 2.72, 4.06), (32, 2.24, 4.30), (40, 1.74, 4.22), (48, 1.18, 3.72), (58, 5.30, 4.52), (72, *CATCH)]; DROP = [(190, CATCH[0] - .1, CATCH[1]), (198, 8.30, 2.42), (208, 7.62, 3.10), (218, 6.42, 2.42), (227, 6.2, 1.0)]
def ball(f):
    if f < 8: return 4.6, 9., 0.
    if f < 72: return bounce(f, *BALL)
    if f < 190: s = .05 * math.sin(f * math.pi / 6) if f > 150 else 0.; return CATCH[0] + s, CATCH[1] + (.10 * abs(math.sin((f - 172) * math.pi / 6)) if f > 172 else 0.), 0.
    return bounce(f, *DROP, g=.026)
def dog(f):
    if f < 98: return None
    d = float(key(f, (98, 0.), (116, 1.))); X = 4.72; wag = .06 * math.sin(f * math.pi / 6) * (124 < f < 214); hx = float(snap(f, (0, X - .02), (118, X + 1.02), (172, X + .95), (218, X + .72), n=5)); hz = 5.45 - 1.52 * d; roll = float(snap(f, (0, 88.), (116, -9.), (172, 14.), (200, -4.), (220, 40.), (226, 4.), n=5)); yaw = float(snap(f, (0, -26.), (224, -80.), n=5)); low = .42 * float(snap(f, (0, 0.), (172, 1.), (198, .2), n=6)); neck = 5.55 - 1.10 * d - low * .5; hz -= low
    if f >= 234: roll = float(key(f, (234, 4.), (240, 92.))); yaw = float(key(f, (234, -80.), (240, -34.))); hx = float(key(f, (234, X + .72), (244, 6.15))); hz = float(key(f, (234, 3.85), (239, 3.75), (246, 2.4), (256, .4))); neck = max(3.0, hz + .8)
    paws = dig(f, (X - .05, 4.75 - .45 * d), y=-.70) if f < 116 else ((4.28, -.80, 2.80), (5.62, -.84, 2.74 - .06 * low)) if f < 234 else dig(f, (6.1, 2.5), y=-.62)
    return pose(top=6.0, neck=neck, head=(hx, -.14, hz + wag), yaw=yaw, roll=roll, s=1., y=.28 - .1 * d, jaw=4 if f < 118 or f >= 234 or 224 <= f < 230 else 17 + 5 * math.sin(f * math.pi / 6), tongue=0. if f < 120 or f >= 224 else 1., swing=math.sin(f * math.pi / 6), ears=(180, 200) if f < 114 or f >= 240 else (6 + 14 * math.sin(f * math.pi / 6) * (172 < f < 200), 40 + 20 * math.sin(f * math.pi / 6 + 1) * (124 < f < 214)), paws=paws, eyes="us" if 224 <= f < 238 else "ball" if f < 224 else "down", lid=1. if f in (228, 230) else 0.)


class Clay:
    """makes a piece of plasticine once, with everything pressed into it, and puts a handle on it"""
    def __init__(C, made): C.made = made; C.rng = np.random.default_rng(6)
    def m(C, n): return C.made.setdefault(n, clay.stuff(n, clay.INK[n], shine={"nose": .2, "black": .15, "white": .3, "lava": .3}.get(n, .44), prints=0. if n in ("black", "nose", "seam") else 1.))
    def piece(C, name, fn, at=(0, 0, 0), h=H, dots=()):
        L = Lump(); fn(L); w.GROUP[0] = name; raw = {}
        for n, (V, F) in L.solid(h).items(): fine = n in ("white", "black", "nose", "tooth"); big = .003 if fine else .018; V = V + (noise(V, 2.3, 3) * big)[:, None] * .7 + np.c_[noise(V, 5, 4), noise(V, 5, 5), noise(V, 5, 6)] * big * .45; V = V if fine or len(V) < 200 else clay.handled(V, F, C.rng, .055, .014); raw[n] = (V, F); w.mesh("clay_" + n, V, F, C.m(n))
        for on, n, c, size, kw in dots:
            if on in raw: clay.press(*raw[on], n, C.m(c), size, C.rng, **kw)
        w.GROUP[0] = None; return w.handle(name, at)
def tube(P, r, m, s0=0., n=96, ds=.018, dents=None, hand=None, seed=3, along=None):
    """a rolled length that bends: what is pressed into it goes with it, because it is measured from his head"""
    P = np.asarray(P, float); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = max(12, int(g[-1] / ds)); u = np.linspace(0, g[-1], k); Q = np.stack([np.interp(u, g, P[:, i]) for i in range(3)], 1)
    from scipy.ndimage import gaussian_filter1d as gf
    Q = gf(Q, 4, axis=0, mode="nearest"); R = np.interp(u, g, r); R = R * np.sqrt(np.clip(1 - np.clip((u - g[-1] + .16) / .17, 0, 1) ** 2, 0, 1)); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; a = np.linspace(0, 2 * math.pi, n + 1); U = np.cross(T, (0, 1, 0)); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; V = np.cross(T, U); s = (g[-1] - u) + s0; S_, A_ = np.meshgrid(s, a, indexing="ij"); rest = np.stack([.6 * np.cos(A_), .6 * np.sin(A_), S_], -1).reshape(-1, 3); q = noise(rest, 2.3, seed) * .016 + noise(rest, 5.2, seed + 1) * .006; q = q.reshape(S_.shape)
    if dents is not None:
        for d0, a0, rr, deep in dents:
            if s[-1] - .3 < d0 < s[0] + .3: i0 = np.abs(s - d0) < 2.2 * rr; e = np.hypot((S_[i0] - d0), (np.angle(np.exp(1j * (A_[i0] - a0)))) * .6) / rr; q[i0] += deep * (.42 * np.exp(-((e - 1.35) / .30) ** 2) - np.exp(-(e / .92) ** 4))
    RR = R[:, None] + q * (R > .05)[:, None]; X = Q[:, None] + RR[..., None] * (U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None]); i = np.arange(k * (n + 1)).reshape(k, n + 1); hd = np.zeros(S_.size)
    if hand is not None: hd = hand(S_, A_).ravel()
    o = w.mesh("tube", X.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m, rest=rest, hand=hd); return o, (s, a, X, T)
def palm(s0, a0, k=.62, roll=-1.2):
    """his handprint, unrolled"""
    def f(S, A):
        x = np.angle(np.exp(1j * (A - a0))) * .6 / k; y = (S - s0) / k; c, d = math.cos(roll), math.sin(roll); x, y = x * c - y * d, x * d + y * c; o = np.hypot(x / .20, (y + .06) / .21) - 1; o = o * .2
        for t, l in ((-.42, .56), (-.12, .68), (.16, .64), (.45, .50)): bx, by = .13 * math.sin(t), .05; ex, ey = bx + l * .62 * math.sin(t * 1.05), .07 + l * .62 * math.cos(t); q = np.clip(((x - bx) * (ex - bx) + (y - by) * (ey - by)) / ((ex - bx) ** 2 + (ey - by) ** 2), 0, 1); o = np.minimum(o, np.hypot(x - bx - q * (ex - bx), y - by - q * (ey - by)) - .045)
        bx, by, ex, ey = .13, -.12, .37, .10; q = np.clip(((x - bx) * (ex - bx) + (y - by) * (ey - by)) / ((ex - bx) ** 2 + (ey - by) ** 2), 0, 1); o = np.minimum(o, np.hypot(x - bx - q * (ex - bx), y - by - q * (ey - by)) - .05); return np.clip(-o / .02 + .4, 0, 1) * .92
    return f


class Hound:
    """him in plasticine"""
    def __init__(D, C):
        D.C = C; rng = C.rng; fw = lambda p: np.array([[1., -.05, -.12]]) + rng.normal(0, .16, (len(p), 3)); fur = lambda n: (("coat", n, "fur1", .017, dict(flat=.5, along=fw, long=4., off=.1)), ("coat", n, "fur2", .016, dict(flat=.5, along=fw, long=4.2, off=.1))); D.skull = C.piece("h_skull", p_.skull, dots=(*fur(46), ("tan", 18, "nose", .012, dict(where=lambda p, q: (p[:, 0] > .75) * (q[:, 2] > -.4) * 1., flat=.6)))); D.eyes = {}
        for k, lk, lid in (("ball", (.93, -.52, .10), 0), ("us", (.95, -.12, .20), 0), ("down", (.80, -.45, -.45), 0), ("shut", (.95, -.1, .1), 1)): D.eyes[k] = C.piece("h_eyes_" + k, lambda L: p_.eyes(L, lk, lid), h=.0085)
        D.jaw = [C.piece("h_jaw0", lambda L: p_.chin(L, 0.)), *(C.piece(f"h_jaw{i}", lambda L: p_.chin(L, 1., s)) for i, s in ((1, -.8), (2, .8)))]; dn = lambda p: np.array([[-.2, 0, -1.]]) + rng.normal(0, .12, (len(p), 3)); D.ears = [C.piece(f"h_ear{i}", lambda L: p_.flap(L, (-1, 1)[i]), dots=(("coat2", 60, "fur2", .016, dict(flat=.5, along=dn, long=4.2, off=.1)),)) for i in (0, 1)]; D.feet = [C.piece(f"h_foot{i}", p_.foot, h=.010) for i in (0, 1)]; D.body = clay.stuff("coat", clay.INK["coat"], .44, 1., rest=True)
        D.dents = [(rng.uniform(0, 5), rng.uniform(0, 6.28), rng.uniform(.05, .13), rng.uniform(.004, .015)) for _ in range(190)]; D.hairs = [(rng.uniform(0, 5), rng.uniform(0, 6.28), rng.uniform(.7, 1.3), rng.normal(0, .16), int(rng.integers(5))) for _ in range(900)]
    def show(D, p, hand=True, body=True):
        vis = lambda o, v: [setattr(c, "hide_render", not v) for c in o.children]; allp = [D.skull, *D.eyes.values(), *D.jaw, *D.ears, *D.feet]
        if p is None: [vis(o, False) for o in allp]; return
        [vis(o, True) for o in allp]; R = p_.frame(p); s = p["s"]; Hd = np.asarray(p["head"], float); wear.put(D.skull, Hd, R, s); e = "shut" if p["lid"] > .8 else p.get("eyes", "ball"); [vis(o, k == e) for k, o in D.eyes.items()]; [wear.put(o, Hd, R, s) for o in D.eyes.values()]; j = Hd + R @ np.array((.38, 0, -.24)) * s; q = 0 if p["tongue"] < .3 else 1 if p["swing"] < 0 else 2; [vis(o, i == q) for i, o in enumerate(D.jaw)]; [wear.put(o, j, R @ turn(roll=p["jaw"]), s) for o in D.jaw]; [wear.put(o, Hd + R @ np.array((-.10, y, .30)) * s, turn(yaw=p["yaw"]) @ turn(roll=p["ears"][i]), s) for i, (o, y) in enumerate(zip(D.ears, (-.40, .40)))]
        if not body: return
        P, r = p_.spine(p, 90); o, (S, A, X, T) = tube(P, r, D.body, dents=D.dents, hand=palm(1.05, -1.35) if hand else None); D.stick(S, A, X, T, D.hairs)
        for i in (0, 1):
            if p["paws"][i] is None: vis(D.feet[i], False); continue
            a, e, c, d = p_.arm(p, i, P); L = curve([a, a + (e - a) * .5, e, e + (c - e) * .5, c + d * .06], 40); o, (S, A, X, T) = tube(L, np.interp(np.linspace(0, 1, 40), [0, .5, 1], [.29, .235, .185]), D.body, 7. + 2 * i, 60, .02, seed=5 + i); D.stick(S - 7 - 2 * i, A, X, T, D.hairs[:260]); wear.put(D.feet[i], c + d * .10, p_.aim(d + np.array((0, -.35, -.15))))
    def stick(D, S, A, X, T, hairs):
        th, ph = np.meshgrid(np.linspace(0, math.pi, 5), np.linspace(0, 2 * math.pi, 7), indexing="ij"); q = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); k = np.arange(35).reshape(5, 7); fc = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); out = {0: [], 1: [], 2: []}; ds = abs(S[1] - S[0]); da = A[1] - A[0]
        for s, a, z, w_, c in hairs:
            i = int(round((S[0] - s) / ds)); j = int(a / da)
            if not 2 < i < len(S) - 12: continue
            p = X[i, j]; t = X[min(i + 3, len(S) - 1), j] - X[i - 3, j]; t /= np.linalg.norm(t) + 1e-9; b = X[i, (j + 2) % (len(A) - 1)] - X[i, j - 2]; b /= np.linalg.norm(b) + 1e-9; n = np.cross(t, b); c0 = X[i].mean(0); n = n if n @ (p - c0) > 0 else -n
            if n[1] > .45: continue
            t = t + b * w_; t /= np.linalg.norm(t); b = np.cross(n, t); sz = .0165 * z; out[(0, 0, 1, 1, 2)[c]].append(p + n * .002 + sz * (q[:, :1] * t * 4.2 + q[:, 1:2] * b + q[:, 2:] * n * .5))
        for c, W in out.items():
            if W: w.mesh("fur", np.concatenate(W), (fc[None] + 35 * np.arange(len(W))[:, None, None]).reshape(-1, 4), D.C.m(("fur1", "fur2", "fur3")[c]))


class Act:
    def __init__(A, S):
        made = clay.build(S, H, film=True); C = A.C = Clay(made); hi = lambda p, q: np.clip(q[:, 2] * 1.1 + .15, 0, 1); lo = lambda p, q: np.clip(.9 - np.abs(q[:, 2]), 0, 1); up = lambda p, q: np.clip(q[:, 2] + .3, 0, 1); A.felt = tennis(); A.old = []
        dt = lambda a, b: (("rex", a, "rexdot", .024, dict(where=hi, flat=.4)), ("rex", b, "rexlight", .015, dict(where=lo))); A.rex = {}
        for n, d in (("body", dt(360, 260)), ("head", dt(90, 90)), ("jaw", dt(20, 60)), ("arm0", ()), ("arm1", ())): at = clay.rex(Lump(), n); A.rex[n] = C.piece("r_" + n, lambda L: clay.rex(L, n), at, dots=d)
        A.look = {}
        for k, lk in (("dog", (.8, -.6, -.12)), ("ball", (.62, -.62, -.60)), ("up", (.62, -.62, .60))): at = clay.rex(Lump(), "eyes"); A.look[k] = C.piece("r_eyes_" + k, lambda L: clay.rex(L, "eyes", lk), at, h=.0095)
        A.steg = {}; gd = (("steg", 60, "stegdot", .030, dict(flat=.35)), ("steg", 260, "fern", .014, dict(where=up)))
        for n in ("body", "tail", "head", *(f"plate{i}" for i in range(8))): at = clay.steg(Lump(), n); A.steg[n] = C.piece("s_" + n, lambda L: clay.steg(L, n), at, dots=gd if n == "body" else (("steg", 20, "stegdot", .026, dict(flat=.35)),) if n in ("tail", "head") else (("plate", 14, "spot", .015, dict(flat=.4)),))
        A.tri = C.piece("t", clay.tri, (6.3, -.42, 2.18), dots=(("tri", 170, "tridot", .015, dict(flat=.4)),)); A.dog = Hound(C); A.crown = wear.wreath(); A.shoe = wear.cup(); c = float(w.dog(5.12)); A.c = c
        def lid(L, s): [L.limb(m, np.c_[x, np.full(9, -.26 + .05 * k), w.edge(5, x) + dz], r, k=.03) for k, (dz, r, m) in enumerate(((-.13, .13, "dirt"), (.02, .13, "dirt2"), (-.26, .10, "rock"))) for x in [np.linspace(c + s * .80, c + s * .02, 9)]]
        A.lids = [C.piece(f"lid{i}", lambda L: lid(L, s), (c + s * .80, -.2, float(w.edge(5, c)) - .08), h=.02) for i, s in ((0, -1), (1, 1))]; rng = np.random.default_rng(3)
        def heap(L, x0, y0, z0, r, n, flat=.6): [L.egg(("dirt", "dirt2", "dirt3")[i % 3], (x0 + r * math.cos(a) * rng.uniform(.9, 1.2), y0 + r * .45 * math.sin(a), z0 + rng.uniform(-.02, .05)), np.array((1.2, 1, flat)) * rng.uniform(.09, .20), k=.03) for i, a in enumerate(np.linspace(0, 2 * math.pi, n + 1)[:-1])]
        def out(L):
            for i in range(17):
                a = 2 * math.pi * i / 17 + .2
                if not (math.sin(a) < -.25 and abs(math.cos(a)) < .80): L.egg(("dirt", "dirt2", "rock")[i % 3], (c + .74 * math.cos(a), .28 + .74 * math.sin(a), 4.93 + rng.uniform(-.09, .06)), rng.uniform(.13, .22), k=.04)
        A.ring = C.piece("ring", out, (c, .2, 4.93), h=.02); A.hole = [C.piece("hole0", lambda L: (heap(L, 0, 0, 0, .22, 9), L.egg("dirt3", (0, 0, -.02), (.20, .12, .04), k=0)), h=.016), C.piece("hole1", lambda L: heap(L, 0, 0, 0, .80, 19, .8), h=.02)]; A.puffs = [C.piece(f"puff{i}", lambda L: L.egg("lava", (0, 0, 0), r, k=0), h=.012) for i, r in enumerate((.09, .07, .06, .08, .05))]; A.crumbs = [(C.piece(f"cr{i}", lambda L: L.egg(("dirt", "dirt2", "grass", "dirt3")[i % 4], (0, 0, 0), rng.uniform(.035, .10) * np.array((1.2, .9, .8)), k=0), h=.014), int(i // 30), rng.normal(0, 1, 6)) for i in range(120)]
        w.sun((.42, .72, -.62), 2.3, 9, (1, .95, .87))
    def nudge(A, o, at, roll=0., sc=(1, 1, 1), yaw=0., still=False):
        q = A.jit; d = np.zeros(4) if still else np.r_[q.normal(0, .0035, 3), q.normal(0, .35)]; o.location = np.asarray(at, float) + d[:3]; o.rotation_euler = (0, math.radians(roll + d[3]), math.radians(yaw)); o.scale = sc
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); A.jit = np.random.default_rng(1000 + f); vis = lambda o, v: [setattr(c, "hide_render", not v) for c in o.children]; b2 = f * math.pi / 12; sn = math.sin
        # the one with the plates: each of them rings when it is hit, and he can't see what is doing it
        base = {n: np.array(clay.steg(Lump(), n)) for n in A.steg} if not hasattr(A, "base") else A.base; A.base = base; hit = {24: 1, 32: 3, 40: 5}; whack = float(key(f, (40, 0.), (45, -18.), (48, 34.), (54, 10.), (66, 0.))); sag = sum(.05 * math.exp(-(f - t) / 3.) for t in hit if f >= t)
        for n, o in A.steg.items():
            if n.startswith("plate"): i = int(n[5:]); q = sum(math.exp(-(f - t) / 6.) * math.cos((f - t) * 1.5) * math.exp(-abs(i - j) * .9) for t, j in hit.items() if f >= t); A.nudge(o, base[n] - (0, 0, sag), 14 * q * (-1) ** i, (1 + .12 * q, 1, 1 - .22 * q))
            elif n == "tail": A.nudge(o, base[n] - (0, 0, sag * .5), whack + 3 * sn(b2 * .5))
            elif n == "head": A.nudge(o, base[n] - (0, 0, sag), float(snap(f, (0, 4.), (26, -18.), (50, 6.), (118, -14.), (200, 10.), (222, -6.), n=5)) + 2 * sn(b2 * .5))
            else: A.nudge(o, base[n], 0, (1 + sag * .6, 1, 1 - sag * .8))
        # the one with the arms
        R0 = A.rbase = getattr(A, "rbase", None) or {n: np.array(clay.rex(Lump(), n)) for n in ("body", "head", "jaw", "eyes", "arm0", "arm1")}; got = f >= 72; hop = (.14 * abs(sn(b2)) if 74 <= f < 98 else 0.) + .10 * abs(sn(f * math.pi / 6)) * (172 <= f < 190); tryy = 172 <= f < 192; lean = -4 * sn(b2) * (f < 70) + float(snap(f, (0, 0), (58, 7), (73, -3), (118, 5), (172, -8), (190, 13), (200, 4), (222, 0), n=5)); piv = np.array((9.55, .75, 2.18)); T = turn(roll=lean); mv = lambda p, d=(0, 0, 0): piv + T @ (np.asarray(p) + d - piv) + (0, 0, hop); down = float(snap(f, (0, 0.), (73, 16.), (104, -12.), (122, 0.), (160, 8.), (192, 24.), (222, 4.), (240, -8.), n=5)); mouth = float(snap(f, (0, -22.), (56, 0.), (73, -26.), (120, 4.), (138, -26.), (160, -26.), (172, -8.), (192, 6.), (210, -26.), (226, -14.), n=5)); hd = np.array(R0["head"]); Th = T @ turn(roll=-down); jw = mv(hd) + Th @ (R0["jaw"] - hd)
        A.nudge(A.rex["body"], mv(R0["body"]), lean, still=True); A.nudge(A.rex["head"], mv(hd), lean - down); A.nudge(A.rex["jaw"], jw, lean - down - mouth); e = "ball" if 72 <= f < 104 or 160 <= f < 222 else "up" if f < 70 or 104 <= f < 118 else "dog"
        for k, o in A.look.items(): vis(o, k == e); A.nudge(o, mv(hd), lean - down, still=True)
        wave = 40 * sn(f * math.pi / 4) if f >= 236 else 0.
        for i in (0, 1): A.nudge(A.rex[f"arm{i}"], mv(R0[f"arm{i}"]), lean + (-28 if not got else 0) + (22 * sn(f * math.pi / 3 + i) if tryy else 0) + (wave + 40 if i == 0 and f >= 236 else 0) + (18 if 192 <= f < 236 else 0))
        # a small one, who would like to be friends
        q8 = math.exp(-(f - 208) / 4.) if f >= 208 else 0.; x = float(key(f, (0, 6.3), (100, 6.3), (112, 7.3), (174, 7.3), (180, 7.5), (232, 7.5))); A.nudge(A.tri, (x, -.42, 2.18 + .10 * abs(sn(f * math.pi / 8)) * (100 < f < 112 or f > 236)), 2 * sn(b2), (1 + .12 * q8, 1, 1 - .20 * q8))
        # the roof, and the floor
        op = 0 if f < 10 else 26 * math.exp(-(f - 10) / 14.) + 5; [A.nudge(o, (A.c + s * .80, -.2, float(w.edge(5, A.c)) - .08), s * (op + (6 * sn(f * 1.7) + 5 if 88 <= f < 98 else 0)), still=True) for o, s in zip(A.lids, (-1, 1))]; [vis(o, f < 98) for o in A.lids]; g = pop(f, 98); vis(A.ring, f >= 98); A.nudge(A.ring, (A.c, .2, 4.93), 0, (.6 + .4 * g,) * 3, still=True); vis(A.hole[0], 218 <= f < 240); vis(A.hole[1], f >= 240); A.nudge(A.hole[0], (6.42, -.45, 2.24), still=True); A.nudge(A.hole[1], (6.15, -.35, 2.24), 0, (.5 + .5 * pop(f, 240),) * 3, still=True)
        for i, o in enumerate(A.puffs): u = ((f + 13 * i) % 60) / 60.; A.nudge(o, (3.15 + .5 * sn(i * 2.1) * u, 2.6, 4.12 + .95 * u - .55 * u * u * 1.6), 0, (1.,) * 3 if u < .8 else (5 * (1 - u) + .01,) * 3)
        for o, grp, q in A.crumbs:
            t0, c, fl = ((10, (A.c, 0, 4.85), 2.24), (99 + int(abs(q[5]) * 7), (A.c, -.2, 4.8), 2.24), (218, (6.4, -.45, 2.3), 2.24), (240 + int(abs(q[5]) * 6), (6.15, -.4, 2.35), 2.24))[grp]; t = f - t0; vis(o, 0 <= t < (90 if grp < 2 else 60) and not (grp == 0 and q[4] > -.3))
            if t < 0: continue
            v = np.array((q[0] * .028, -abs(q[1]) * .008, (.045 + .035 * abs(q[2])) if grp > 1 else q[2] * .01)); g_ = .0042; z = c[2] + v[2] * t - .5 * g_ * 2 * t * t; T_ = t
            if z < fl: T_ = (v[2] + math.sqrt(v[2] ** 2 + 4 * g_ * (c[2] - fl))) / (2 * g_); z = fl
            o.location = (c[0] + q[3] * .30 + v[0] * T_, c[1] + v[1] * T_, z); o.rotation_euler = (q[3] * T_ * .2, q[4] * T_ * .2, 0)
        p = dog(f); A.dog.show(p); vis(A.shoe, p is not None); A.crown.hide_render = p is None
        if p: wear.scarf(p, f // 2 * 2, (0, 0, .9) if f < 114 or f >= 238 else (0, 0, 0), .85); wear.shod(A.shoe, p, 0); wear.crown(A.crown, p)
        if f < 227: x, z, sq = ball(f); hopb = hop if 74 <= f < 190 else 0; tball(A.felt, (x, -.25 if 58 < f < 192 else -.45 if 198 < f < 214 else -.62, z + hopb), f if f < 72 or f >= 190 else 72, sq)
        A.old = [o for o in bpy.data.objects if o not in before]
