"""The party, moving. It is one rug: no knot ever leaves its place. What moves is what colour each one is, how long, and which way it leans, so everybody is a ripple in the pile."""
import bpy, os, numpy as np, math, world as w, puppet as p_
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from sculpt import Lump, turn, noise
from people import *
from rug import YARN
from puppet import key, snap, pop, bounce, pose, dig
WIDE = (.95, 9.15, 10.93, 15.5425)
SHOTS = [(0, 48, 2, WIDE, 2100), (48, 132, 2, WIDE, 2100), (132, 168, 2, (4.0, 8.6, 12.0, 14.5875), 2100), (168, 192, 2, (.75, 5.85, 11.75, 14.619), 2100), (192, 228, 2, WIDE, 2100)]
YARN = {**YARN, "coat2": "#8f3a10", "tan": "#f0a850", "nose": "#140b0a", "pink": "#ff7f9e", "scarf": "#ec2f7b"}
BALL = [(44, 4.2, 15.6), (60, 5.35, 12.62), (72, 6.15, 12.62), (84, 6.60, 12.62), (94, 6.75, 11.2)]
def ball(f): return bounce(f, *BALL)
def dog(f):
    """down through the ceiling, a look at everybody, and on"""
    if f < 100: return None
    X = 5.0; d = key(f, (100, 0.), (120, 1.)); go = key(f, (198, 0.), (214, 1.), (228, 2.2)); turn_ = snap(f, (0, 88.), (120, -4.), (198, -4.), n=6); yaw = snap(f, (0, -24.), (150, -152.), (180, -86.), n=6)
    hx = snap(f, (0, X), (120, X + .62), (150, X - .50), (180, X + .1), (198, 6.35), n=6); hz = 14.55 - 1.25 * d + .10 * math.sin(f * math.pi / 12) * (120 < f < 198); roll = float(turn_)
    if f >= 198: roll = float(key(f, (198, 0.), (206, 92.))); yaw = float(key(f, (198, -86.), (206, -40.))); hx = float(key(f, (198, X + .1), (212, 6.4))); hz = float(key(f, (198, 13.3), (206, 13.35), (214, 12.35), (228, 10.6)))
    neck = 14.7 - 1.25 * d + .1 * (120 < f < 198) if f < 198 else max(11.0, hz + .55); lick = 1. if 160 <= f < 178 else 0.; paws = dig(f, (4.95, 13.75 - .35 * d), y=-.72) if f < 124 else ((4.35, -.75, 12.75), (5.65, -.75, 12.72)) if f < 198 else dig(f, (6.4, 12.35), y=-.75)
    return pose(top=14.75, neck=float(neck), head=(float(hx), -.42 if f >= 120 else -.2, float(hz)), yaw=float(yaw), roll=roll, s=.88, jaw=float(snap(f, (0, 4.), (132, 16.), (150, 5.), (160, 20.), (180, 12.), (198, 4.), n=4)), tongue=.0 if f < 132 or f >= 198 else 1. if lick else .75, swing=math.sin(f * math.pi / 6), ears=(float(key(f, (100, 170), (120, 150), (126, -20), (132, 8), (198, 0), (206, 160))), float(key(f, (100, 190), (120, 170), (126, -30), (132, 12), (198, 0), (206, 180)))), look=(.93, -.3, .10 + .3 * (150 <= f < 178)), lid=1. if f in (184, 186) else 0., brow=.06 * (f >= 180), paws=paws)
def eyeline(f, at, face):
    """what they are all looking at"""
    if f < 48: return (.7, .1 + .5 * math.sin(f * math.pi / 24), .3)
    t = np.array(ball(f)[:2]) if f < 96 else np.array((5.0, 14.4)) if f < 104 else np.array(dog(f)["head"])[[0, 2]]; d = t - np.array(at); d = d / (np.linalg.norm(d) + 1e-6); return (max(.15, d[0] * face), .55, d[1])


def cast(f):
    L = Lump(); eyes = []; b_ = 2 * math.pi * f / 24; step = math.sin(b_); hop = abs(math.sin(b_)); on = f < 50; shock = float(snap(f, (0, 0.), (50, .35), (104, .6), (122, 1.), n=6)); dance = 1. if on else 0.; shake = .02 * math.sin(f * 2.6) * (f > 122); g = lambda u, v: np.asarray(u, float) * dance + np.asarray(v, float) * (1 - dance)
    def lit(h, look, big, face): d = np.asarray(look, float); [eyes.append((h.w((.262, y + .018 * np.sign(d[1] or 1) * abs(d[1]) * -1 + d[1] * .02, .080 + d[2] * .030)), .058 * big)) for y in (-.095, .095)]
    # her: hips one way, arms the other
    m = "smile" if on else "oh" if f < 122 else "shout"; at = (1.95 + .10 * step * dance - .06 * shock, 0, 10.72 + .07 * hop * dance + shake); lk = eyeline(f, (2.0, 13.6), 1); up = .5 + .5 * step
    b, h = person(L, at, 1.70, 1, hips=(.05 * step * dance, 0, .8), hands=(g((.62, -.50, 1.22 + .62 * up), (.66 - .1 * (1 - shock), -.50, 1.20 + .40 * shock)), g((-.62, -.50, 1.84 - .62 * up), (-.66, -.50, 1.16 + .38 * shock))), elbows=(g((.58, -.36, 1.02 + .16 * up), (.56, -.36, 1.02)), g((-.58, -.3, 1.16 - .16 * up), (-.56, -.3, 1.0))), chest=(0, 0, 1.18), head=(.05 * -step * dance - .05 * shock, -.05, 1.70 + .02 * shock), skin="skin", top="dress3", legs="pants", mouth=m, look=lk, big=1.22, lids="hair", cross=.6 if on else -1.2, yaw=-66 + 14 * step * dance + (12 if f < 100 else 0) * (1 - dance), tilt=-10 * step * dance); lit(h, lk, 1.6, 1); curls(h, "hair", .43 + .03 * hop * dance + .05 * shock, .10, 90, front=.10); h.limb("dress2", [(.13, -.25, .22), (.23, 0, .265), (.13, .25, .22)], .032, k=0); h.ring("gold", (.0, -.30 - .03 * step * dance, -.21), (.2, 1, 0), .085, .026)
    for x, z_ in ((.05, 1.24), (-.12, 1.10), (.12, 1.02), (-.02, .92), (-.16, .86), (.17, .84)): b.egg("cream", (x, -.21, z_), (.075, .03, .075), k=0); b.egg("orange", (x, -.24, z_), (.03, .03, .03), k=0)
    if f < 200: b.ring("scarf", (.0, -.02, 1.44), (.1, .1, 1), .15, .062, k=.03); b.limb("scarf", [(.05, -.20, 1.42), (.10, -.27, 1.22), (.06 + .05 * step * dance, -.28, .98)], [.06, .065, .07], k=.03)
    elif not os.environ.get("NOLOOT"): u = min(1., (f - 200) / 10.); e = np.array((2.05 + 2.6 * u, -.5, 13.2 + .5 * math.sin(3 * u))); q = np.array(dog(f)["head"]) + (-.35, -.35, .55); L.limb("scarf", [q, q * .7 + e * .3 + (0, 0, .30), q * .35 + e * .65 + (0, 0, .1 * math.sin(f)), e], [.10, .09, .08, .07], k=.03, n=14)
    # him: one finger, floor to ceiling
    pt = .5 - .5 * math.cos(2 * math.pi * f / 24); up = pt; lk = eyeline(f, (8.3, 13.6), -1); dx = .72; b, h = person(L, (8.32 - .06 * step * dance + .08 * shock, 0, 10.72 + .06 * hop * dance + shake), 1.70, -1, hands=(g((.72 - .1 * up, -.40, .92 + 1.0 * up), (.74, -.40, 1.10 + .30 * shock)), (-.34, -.40, .84)), elbows=(g((.46, -.36, .98 + .30 * up), (.42, -.36, 1.10)), (-.56, -.26, 1.02)), head=(.03 + .04 * step * dance - .06 * shock, -.05, 1.70), chest=(0, 0, 1.18), skin="skin2", top="suit", legs="suit", mouth="smile" if on else "oh" if f < 122 else "shout", look=lk, point=True, lids="tache", girth=1.12, big=1.24, yaw=-58 - 12 * step * dance, tilt=9 * step * dance); lit(h, lk, 1.6, -1); tache(h, "tache", .055, .09); h.egg("tache", (-.07, 0, .14), (.24, .245, .24), k=.03); h.egg("tache", (.08, -.03, .28), (.20, .22, .085), k=.05); h.egg("tache", (-.16, 0, -.08), (.13, .22, .22), k=.05); [h.cone("tache", (.03, y, .05), (.06, y, -.15), .05, .035, k=.02) for y in (-.225, .225)]
    b.limb("shirt", [(.10, -.16, .80), (.12, -.15, 1.30)], [.07, .13], k=.0); [b.egg("collar", (.09 + dx, -.20, 1.33), (.15, .05, .085), turn(roll=rl), k=0) for dx, rl in ((-.15, 38), (.15, -38))]; b.ring("gold", (.10, -.20, 1.22), (0, 1, .3), .13, .018); b.egg("gold", (.11, -.27, 1.05), .062, k=0)
    q = Lump.sub(L, (.33, -.05, 12.30), None, 1.75); q.cone("gold", (0, 0, 0), (0, 0, .12), .19, .11, k=0); q.cone("lavaglow", (0, 0, .15), (0, 0, .74), .155, .09, k=0); q.cone("gold", (0, 0, .78), (0, 0, .90), .085, .05, k=0); [q.egg("lava", (.03 * math.sin(f * .05 + i), -.11, .24 + .34 * (.5 + .5 * math.sin(f * .045 + 2.1 * i))), r, k=.03) for i, r in enumerate((.10, .075, .07))]
    m = np.array((6.35, -.05, 13.96)); hung = f < 126 or True; L.limb("silver2", [m, m + (0, 0, .7)], .02, k=0); L.egg("ballgrid", m, .34, k=0)
    p = dog(f)
    if p:
        p_.hound(L, p, claws=True); h = L.sub(p["head"], p_.frame(p), p["s"]); left = abs(((p["yaw"] + 180) % 360) - 180) > 90
        if p["lid"] < .5:
            for y, r, x in p_.EYE: y = -y if left else y; d = np.asarray(p["look"], float) * (1, -1 if left else 1, 1); d /= np.linalg.norm(d); eyes.append((h.w(np.array((x, y, .33)) + d * r * .80), r * .42 * p["s"]))
    return L, eyes


class Act:
    def __init__(A, S):
        A.x0, A.x1, A.z0, A.z1 = .4, 9.7, 11.75, 14.95; A.h = .012; gap = A.gap = .0250; rng = np.random.default_rng(3); x0, x1, z0, z1 = A.x0, A.x1, A.z0, A.z1; nx, nz = int((x1 - x0) / gap), int((z1 - z0) / (gap * .87)); I, J = np.meshgrid(np.arange(nx), np.arange(nz)); X = x0 + (I + .5 * (J % 2) + .25) * gap + rng.normal(0, gap * .10, I.shape); Z = z0 + (J + .5) * gap * .87 + rng.normal(0, gap * .10, I.shape); X, Z = X.ravel(), Z.ravel(); keep = (Z > w.edge(2, X) - .04) & (Z < w.edge(1, X) + .06); A.X, A.Z = X[keep], Z[keep]; n0 = len(A.X); A.K = 7; A.N = 9; n = n0 * A.K; A.n = n
        A.q = dict(len=rng.uniform(.8, 1.2, n), swirl=rng.normal(0, .42, (n, 3)), ld=np.repeat(rng.normal(0, .20, (n0, 3)), A.K, 0), root=rng.normal(0, gap * .22, (n, 3)) * (1, 0, 1), a=rng.uniform(0, 6.28, n), sg=rng.choice((-1, 1), n), shade=np.repeat(rng.normal(1, .10, n0), A.K) * rng.normal(1, .06, n), odd=rng.uniform(size=n) < .07, who=rng.integers(0, n0, n)); lk = rng.uniform((x0, z0), (x1, z1), (4200, 2)); A.me = lk[cKDTree(lk).query(np.c_[A.X, A.Z])[1]]; A.rng = rng; A.mottle = noise(np.c_[A.X, A.Z, A.X * 0], 3., 8); A.pal = {k: np.array(w.rgb(v)) for k, v in YARN.items()}
        m = w.Mat("yarn"); at = m.attr("yarn"); hi = m.new("HairInfo"); up = hi.outputs["Intercept"]; dim = m.ramp(up, (0., .16), (.45, .72), (.85, 1.12)); ply = m.ramp(m.math("SINE", m.math("ADD", m.math("MULTIPLY", up, 52.), m.math("MULTIPLY", hi.outputs["Random"], 40.))), (.30, .70), (.62, 1.05)); m.bsdf(Base_Color=m.mix(1., m.mix(1., at.outputs["Color"], dim, "MULTIPLY"), ply, "MULTIPLY"), Roughness=.85, Sheen_Weight=.35, Sheen_Roughness=.4, Specular_IOR_Level=.2); A.yarn = m.m; bpy.context.scene.cycles_curves.shape = "THICK"
        A.jet = w.Mat("toy eye"); A.jet.bsdf(Base_Color=(.006, .005, .006), Roughness=.06, Specular_IOR_Level=.6, Coat_Weight=.5); import clay; A.felt = tennis()
        bk = w.Mat("backing"); bk.bsdf(Base_Color=w.rgb("#3a1a0c"), Roughness=1.); w.mesh("backing", [(-1, .5, 12.0), (13, .5, 12.0), (13, .5, 14.7), (-1, .5, 14.7)], [(0, 1, 2, 3)], bk, smooth=False)
        w.sun((.42, .72, -.62), 2.3, 9, (1, .95, .87)); w.lamp((6.9, -3.6, 15.0), (6.5, .2, 13.2), 330, 1.5, (1, .92, .80)); w.lamp((1.6, -3.2, 13.8), (2.5, .2, 13.2), 150, 1.2, (1, .84, .84)); w.lamp((10.2, -3.4, 14.0), (10.9, .2, 13.1), 175, 1.2, (1, .90, .80)); A.old = []; A.edges()
    def edges(A):
        """the plaits and the fringe, which stay where they are except where he comes through"""
        rng = np.random.default_rng(5); A.ex = []; pal = A.pal
        for e, zz, cs in ((1, -.055, ("cream", "orange", "cream")), (2, .045, ("teal", "cream", "mustard"))):
            xs = np.arange(A.x0, A.x1, .010); m_ = len(xs) // 13
            for j in range(3):
                q = xs * 2 * math.pi / .21 + j * 2 * math.pi / 3; line = np.c_[xs, (-.16 if e == 2 else -.13) - .020 * np.sin(2 * q), w.edge(e, xs) + zz + .030 * np.sin(q)]
                for g in range(m_):
                    sl = slice(g * 13, g * 13 + 14)
                    if len(xs[sl]) == 14: [A.ex.append((line[sl] + .009 * np.c_[0 * xs[sl], np.cos(xs[sl] * 190 + o), np.sin(xs[sl] * 190 + o)], pal[cs[j]] * (.92 + .1 * (o > 2)), .0105, e)) for o in (0, 2.1, 4.2)]
        hang = [pal[n] for n in ("cream", "orange", "cream", "brown", "mustard", "teal")]
        for j, x in enumerate(np.arange(-.3, 12.4, .115)):
            if not A.x0 < x < A.x1: continue
            top = np.array((x, -.02, float(w.edge(2, x)) + .02)); sw = rng.normal(0, .05); l0 = rng.uniform(.24, .33)
            for _ in range(26): o = rng.normal(0, .016, 3) * (1, .8, .3); t2 = np.linspace(0, 1, 14); f2 = np.where(t2 < .28, 1 - 1.3 * np.sin(math.pi * t2 / .28) * .35, 1 + 2.0 * (t2 - .28)); A.ex.append((top + np.c_[o[0] * f2 * 1.3 + sw * t2 ** 2, o[1] * f2 - .04 * np.sin(t2 * 3), -l0 * t2 * rng.uniform(.9, 1.05)], hang[j % 6] * rng.uniform(.8, 1.1), A.gap * .24, 3))
        A.loose = []  # tufts he knocks out: where from, when, how fast, colour
        for f0, x, z, n, r in ((49, 4.3, 14.3, 34, .16), (84, 6.6, 12.35, 26, .14), *((102 + 6 * i, 4.6 + .5 * (i % 2), 14.25, 30, .35) for i in range(4)), *((206 + 6 * i, 6.4, 12.3, 30, .4) for i in range(3))):
            for _ in range(n): A.loose.append((f0 + rng.integers(0, 5), x + rng.normal(0, r), z, rng.normal(0, .035), rng.uniform(-.01, .075) if z < 13 else rng.uniform(-.05, .03), rng.uniform(0, 6.28), rng.normal(0, .3), pal[rng.choice(["w0", "w1", "w3", "cream", "orange", "teal"])], rng.uniform(.10, .24)))
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); X, Z, pal, q, gap, h, x0, z1 = A.X, A.Z, A.pal, A.q, A.gap, A.h, A.x0, A.z1; Lp, EYES = cast(f); what, near, face, names = Lp.look(A.x0, A.x1, A.z0, A.z1, h, -3, 1.2); r = np.clip(((z1 - Z) / h).astype(int), 0, what.shape[0] - 1); c = np.clip(((X - x0) / h).astype(int), 0, what.shape[1] - 1); k = what[r, c]; y = np.minimum(near[r, c], .42); fc = face[r, c]; col = np.zeros((len(X), 3)); lean = np.zeros((len(X), 3)); L = np.full(len(X), .070); idx = np.repeat(np.arange(len(X)), A.K); N = A.N; n = A.n
        beat = (f % 12) / 12.; kick = math.exp(-4 * beat) * (1. if f < 50 else .15)
        # the wall: rings that go outwards with the music, and stop when the ball comes in
        spread = min(f, 50) / 48.; G = 1.18; row = np.floor((Z - 12.5) / G); u = (X + .5 * G * (row % 2)) % G - G / 2; v = (Z - 12.5) % G - G / 2; d = np.hypot(u, v) / (G / 2); sel = np.floor((X + .5 * G * (row % 2)) / G) + row; w_ = np.minimum(d, .93); ring = np.floor((w_ * 4.3 - spread * 4) % 4).astype(int); ring = np.where(d < .93, ring, 4); AA = np.array([pal[n_] for n_ in ("w3", "w1", "w2", "mustard", "w0")]); BB = np.array([pal[n_] for n_ in ("w1", "w3", "rust", "w2", "w0")]); wall = np.where((sel % 2 == 0)[:, None], AA[ring], BB[ring]); fl = w.edge(2, X) + .52 + .03 * np.sin(5 * X); floor = Z < fl; bg = k < 0; col[bg] = wall[bg]
        sq = (np.floor(X * 1.9 + .3 * np.sin(Z * 9)) + (np.floor(f / 12) if f < 50 else 4)).astype(int) % 3; col[bg & floor] = np.array([pal["avocado"], pal["olive"], pal["teal"]])[sq][bg & floor]; L[bg & floor] = .17; y[bg & floor] = .30 - .9 * (w.edge(2, X) + .52 - Z)[bg & floor] * .5
        wave = np.sin(d * 9 - 2 * math.pi * f / 12) * (.25 + .75 * (f < 50)); a = np.arctan2(v, u) + 1.2; lean[bg] = np.c_[np.cos(a), np.zeros(len(X)), np.sin(a)][bg] * (.45 + .55 * wave[bg])[:, None]; L[bg & ~floor] *= (1 + .30 * wave)[bg & ~floor]; lean[:, 2] -= .30
        for f0, bx, bz in ((60, 5.35, 12.6), (72, 6.15, 12.6), (84, 6.6, 12.6), (49, 4.3, 14.3)):  # a ring runs out through the pile from wherever the ball has hit
            if f0 <= f < f0 + 26: dd = np.hypot(X - bx, Z - bz); g_ = np.exp(-((dd - .10 * (f - f0)) / .16) ** 2) * math.exp(-(f - f0) / 9.); lean += np.c_[(X - bx) / (dd + .05), 0 * X, (Z - bz) / (dd + .05)] * (2.2 * g_)[:, None]
        kind = np.zeros(len(X), int); kind[bg & np.isin(ring, (1, 3)) & ~floor] = 1; L[bg & np.isin(ring, (0, 2)) & ~floor] *= 1.4
        short = ("white", "black", "mouth", "skin", "skin2", "gold", "ballgrid", "cream", "purple2", "dress2", "nose", "pink"); hairy = ("coat",)
        for i, n_ in enumerate(names):
            on = k == i
            if n_ == "ballgrid": rx = np.clip((X - 6.35) / .34, -1, 1); rz = np.clip((Z - 13.96) / .34, -1, 1); lon = np.arcsin(np.clip(rx / np.sqrt(np.maximum(1 - rz ** 2, .02)), -1, 1)) + f * .10; gx = np.floor(lon / .30); gz = np.floor(np.arcsin(rz) / .26); t = ((gx * 7 + gz * 13) % 5).astype(int); col[on] = np.array([pal[q_] for q_ in ("silver", "silver2", "silver3", "glass", "silver2")])[t][on]
            else: col[on] = pal[n_]
            lean[on] = fc[on] * (.8, .3, .8) + (0, 0, -.22); L[on] = .036 if n_ in short else .13 if n_ == "coat" else .17 if n_ == "coat2" else .034 if n_ == "tan" else .12 if n_ == "hair" else .060
        pd = dog(f)
        if pd: hd = L_ = np.array(pd["head"]) + p_.frame(pd) @ np.array((.45, 0, .1)) * pd["s"]; L = np.where((k == names.index("coat")) & (np.hypot(X - hd[0], Z - hd[2]) < .62), .055, L)  # short on his face
        def dye(n_, g, *cs):
            on = k == names.index(n_) if n_ in names else np.zeros(len(X), bool)
            if on.any(): col[on] = np.array([pal[q_] for q_ in cs])[g[on].astype(int) % len(cs)]
        dye("dress3", np.floor(3.2 * np.sin(X * 6 + 2.2 * np.sin(Z * 5)) + Z * 7), "pink", "magenta", "pink", "orange", "pink", "cream"); dye("scarf", np.floor((Z * 1. + X * .35) / .10), "pink", "cream", "teal", "dress2"); dye("suit", ((X * 5.2) % 1 < .16) | ((Z * 5.2) % 1 < .16), "cream", "w1"); dye("shirt", np.floor(Z * 13), "orange", "mustard", "brown")
        z_ = np.abs((X * 3.4) % 1 - .5) * .20
        for e, sg in ((w.edge(2, X), 1), (w.edge(1, X), -1)): dd = (Z - e) * sg; b = (dd < .22) & bg; qq = np.floor((dd + z_) / .062).astype(int) % 5; col[b] = np.array([pal[n_] for n_ in ("cream", "brown", "orange", "teal", "mustard")])[qq][b]; L[b] = .07
        ID = lambda *ns: np.isin(k, [names.index(n_) for n_ in ns if n_ in names]); dogs = ID("coat", "coat2", "tan"); co = ID("coat"); slide = 0. if f < 100 else float(key(f, (100, 0.), (120, 1.3), (198, 1.4), (206, 1.6), (228, 4.0))); st = noise(np.c_[X * 1.1, (Z + slide) * .5, X * 0], 2.2, 5); col[co] = col[co] * (1 + .34 * st[co])[:, None] + np.outer(np.clip(st[co] - .35, 0, 1), pal["dress2"]) * .35; col = col * (1 + .16 * A.mottle)[:, None]
        if 198 <= f or f < 120: lean[co] += (0, 0, .9 if f % 4 < 2 else .5)  # the wind of going down
        for n_ in ("dress3", "scarf", "lava", "lavaglow", "ballgrid", "tache", "collar", "mouth", "white"): kind[ID(n_)] = 1
        cu_ = ID("hair") & (X < 4.2); kind[cu_] = 2; L[cu_] = .17
        gx_, gz_ = np.meshgrid(x0 + (np.arange(what.shape[1]) + .5) * h, z1 - (np.arange(what.shape[0]) + .5) * h); rw = np.floor((gz_ - 12.5) / G); u_ = (gx_ + .5 * G * (rw % 2)) % G - G / 2; v_ = (gz_ - 12.5) % G - G / 2; d_ = np.hypot(u_, v_) / (G / 2); rg = np.where(d_ < .93, np.floor((np.minimum(d_, .93) * 4.3 - spread * 4) % 4), 4); lb = np.where(what < 0, 100 + rg + 10 * (gz_ < w.edge(2, gx_) + .52), what); eg = np.zeros(lb.shape, bool); eg[:-1] |= lb[:-1] != lb[1:]; eg[:, :-1] |= lb[:, :-1] != lb[:, 1:]; near_ = nd.distance_transform_edt(~eg)[r, c] * h; L = np.where(dogs, L * (.6 + .4 * np.clip(near_ / .04, 0, 1)), L * (.42 + .58 * np.clip(near_ / .055, 0, 1))) * (1 + .10 * kick)
        # the holes
        cut = np.zeros(len(X), bool); R1 = 0. if f < 49 else .24 if f < 102 else float(key(f, (102, .24), (116, .80))); R2 = 0. if f < 85 else .22 if f < 204 else float(key(f, (204, .22), (214, .78))); X1, X2 = (4.3, 6.6) if f < 102 else (float(w.dog(14.35)), 6.6); edgy = .05 * noise(np.c_[X, Z, X * 0], 9., 3)
        if R1: cut |= np.hypot(X - X1, (Z - w.edge(1, X)) * 1.5) + edgy < R1
        if R2: cut |= np.hypot(X - X2, (Z - w.edge(2, X)) * 1.8) + edgy < R2
        cut &= bg; L = np.where(cut, 0, L); live = ~cut[idx]
        t = np.linspace(0, 1, N); s = L[idx] * q["len"]; ld = lean[idx] + q["ld"]; P = np.zeros((n, N, 3)); pull = np.where(dogs, np.clip(L / .12 - .25, .05, .85), np.where(kind == 0, .22, 0.)); pull = (np.c_[A.me[:, 0] - X, 0 * X, A.me[:, 1] - Z] * pull[:, None])[idx]; root = np.c_[X, y + .05, Z][idx] + q["root"]; swirl = q["swirl"]
        for j, u in enumerate(t): P[:, j] = root + s[:, None] * (np.array([0, -1, 0]) * (u - .28 * u * u) + ld * u ** 1.6 * .75 + swirl * u ** 2 * .30 + np.array([0, 0, -.16]) * u ** 2) + pull * u ** 1.5
        kd = kind[idx]; lp = kd == 1; a_ = q["a"][lp]; u = np.linspace(0, 1, N)[None, :, None]; ht = (s[lp] * .80)[:, None, None]; way = np.stack([np.cos(a_), 0 * a_, np.sin(a_)], -1)[:, None] * .021; P[lp] = root[lp][:, None] + np.array([0, -1., 0]) * ht * np.sin(u * math.pi) ** .62 + way * (u - .5) * 2 * (1 + .5 * np.sin(u * math.pi)) + ld[lp][:, None] * ht * .5 * np.sin(u * math.pi)
        cu = kd == 2; u = np.linspace(0, 1, N)[None]; tw = q["a"][cu][:, None] + u * 9.5 * q["sg"][cu][:, None]; P[cu] += np.stack([np.cos(tw), .4 * np.sin(tw * .7), np.sin(tw)], -1) * (.024 * u ** .5)[..., None]
        C = np.clip(col[idx] * q["shade"][:, None], 0, 1); od = q["odd"] & (kd != 1) & ~ID("skin", "skin2", "white", "tan")[idx]; C[od] = C[od] * .6 + col[q["who"][od]] * .4; rad = np.where((kd == 1)[:, None], 1.25, np.interp(np.linspace(0, 1, N), [0, .3, .8, 1], [.95, 1.08, .95, .5])[None]) * gap * .20; P, C, rad = P[live], C[live], rad[live]; n = len(P)
        ex = [e for e in A.ex if not ((e[3] == 1 and R1 and abs(e[0][7, 0] - X1) < R1 + .02) or (e[3] in (2, 3) and R2 and abs(e[0][7, 0] - X2) < R2 + .02))]
        for f0, x, z, vx, vz, a0, spin, cc, l in A.loose:
            t_ = f - f0
            if 0 <= t_ < 40: cx, cz = x + vx * t_, z + vz * t_ - .0032 * t_ * t_; a_ = a0 + spin * t_; u = np.linspace(-.5, .5, 14); ex += [(np.c_[cx + l * (u * math.cos(a_) - .5 * u * u * math.sin(a_)) + .012 * o, -.75 + .012 * (o % 2) + 0 * u, cz + l * (u * math.sin(a_) + .5 * u * u * math.cos(a_))], cc * (1 - .06 * o), .008, 9) for o in range(5)] if cz > 11.8 else []
        hc = bpy.data.hair_curves.new("shag"); hc.add_curves([N] * n + [14] * len(ex)); hc.attributes["position"].data.foreach_set("vector", np.r_[P.reshape(-1, 3), np.concatenate([e[0] for e in ex])].astype(np.float32).ravel()); hc.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.r_[rad.ravel(), np.repeat([e[2] for e in ex], 14)].astype(np.float32)); hc.attributes.new("yarn", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[np.r_[C, np.clip([e[1] for e in ex], 0, 1)], np.ones(n + len(ex))].astype(np.float32).ravel()); hc.materials.append(A.yarn); w.link(bpy.data.objects.new("shag", hc))
        from china import ball as egg
        for c_, r_ in EYES: iy = int(np.clip((z1 - c_[2]) / h, 0, what.shape[0] - 1)); ix = int(np.clip((c_[0] - x0) / h, 0, what.shape[1] - 1)); w.mesh("eye", *egg(np.array((c_[0], min(near[iy, ix], .42) - .045, c_[2])), r_), A.jet) if what[iy, ix] >= 0 and names[what[iy, ix]] in ("white", "black") and c_[2] > w.edge(2, c_[0]) + .09 else None
        bx, bz, sq = ball(f)
        if 44 <= f < 94: tball(A.felt, (bx, -.62, bz), f, sq)
        A.old = [o for o in bpy.data.objects if o not in before]


# ---- his ball: felt, with a seam, the only thing of its yellow
def tennis():
    m = w.Mat("felt"); a = m.attr("seam").outputs["Fac"]; m.bsdf(Base_Color=m.mix(a, w.rgb("#e4f01e"), w.rgb("#fbfbee")), Roughness=1., Sheen_Weight=.9, Sheen_Roughness=.5, Specular_IOR_Level=.1, Normal=m.bump(m.noise(120, 3, m.attr("uv2").outputs["Vector"], .7), .9, .012)); return m
def tball(m, at, f=0, squash=0., r=.20, spin=.32, name="tball"):
    n = 48; a, b = np.meshgrid(np.linspace(0, math.pi, n + 1), np.linspace(0, 2 * math.pi, 2 * n + 1), indexing="ij"); U = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3); t = np.linspace(0, 2 * math.pi, 400); C = np.stack([.78 * np.cos(t) + .22 * np.cos(3 * t), .78 * np.sin(t) - .22 * np.sin(3 * t), 2 * math.sqrt(.78 * .22) * np.sin(2 * t)], -1); d = cKDTree(C).query(U)[0]; s = np.clip((.105 - d) / .03, 0, 1); V = U * (1 - .035 * s)[:, None] @ (turn(roll=math.degrees(spin * f)) @ turn(yaw=30, pitch=25)).T * (1 + .5 * squash, 1 + .5 * squash, 1 - squash) * r + np.asarray(at) - (0, 0, r * squash); i = np.arange((n + 1) * (2 * n + 1)).reshape(n + 1, 2 * n + 1); return w.mesh(name, V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m, seam=s, uv2=U)
