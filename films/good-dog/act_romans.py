"""The Roman house, moving. Every stone stays where it was set. When something new comes past, the stone turns over and shows its other side, a few at a time."""
import bpy, os, numpy as np, math, world as w, puppet as p_, wear
from scipy import ndimage as nd
from sculpt import Lump, turn, noise, curve
from people import *
from tiles import STONE
from puppet import key, snap, bounce, pose, dig
from act_party import tennis, tball
WIDE = (1.0, 9.2, 5.92, 10.5325); STEP = 2; END = 180
SHOTS = [(0, 104, 2, WIDE, 2100), (104, 146, 2, (1.55, 6.75, 6.70, 9.625), 2100), (146, 180, 2, WIDE, 2100)]
STONE = {**STONE, "tan": ("#b8763a", "#dc9c54", "#f0bc78", "#fcd9a4"), "coat2": ("#3a1206", "#5a200c", "#7c3012", "#96421c"), "coat": ("#8a3410", "#b84c16", "#dc6c24", "#f29448"), "nose": ("#0c0b0b",) * 3 + ("#3a3634",), "pink": ("#c84a66", "#e8708a", "#f594a8", "#ffb8c6"), "wreath": ("#1e5a34", "#2f7a48", "#56a05c", "#8cc47c")}
BALL = [(18, 6.3, 10.9), (24, 6.1, 9.25), (36, 2.72, 9.27), (52, 7.98, 9.22), (68, 5.0, 7.52), (76, 4.75, 5.8)]
HITS = [(24, 6.1, 9.35, .6), (36, 2.72, 9.1, .7), (52, 7.98, 9.0, .7), (68, 4.95, 7.35, 1.1)]
def ball(f): return bounce(f, *BALL, g=.008 if f < 52 else .013)
def dog(f):
    if f < 82: return None
    d = float(key(f, (82, 0.), (102, 1.))); X = 5.95; b = 0.; yaw = float(snap(f, (0, -26.), (108, -153.), (142, -87.), n=5)); hx = float(snap(f, (0, X), (102, X + .45), (108, X - .62), (116, X - .98), (134, X - .62), (142, X - .25), n=5)); lick = 116 <= f < 130; hz = 9.75 - 1.52 * d + b + (.10 * math.sin((f - 116) * math.pi / 6) if lick else 0); roll = float(snap(f, (0, 88.), (100, -4.), (116, -16.), (134, -4.), (142, 2.), n=5)); neck = 9.85 - 1.36 * d + b
    if f >= 158: roll = float(key(f, (158, 2.), (164, 92.))); yaw = float(key(f, (158, -87.), (164, -40.))); hx = float(key(f, (158, X - .25), (168, 4.85))); hz = float(key(f, (158, 8.23), (164, 8.35), (171, 7.3), (182, 5.2))); neck = max(6.2, hz + .55)
    paws = dig(f, (X - .1, 9.05 - .4 * d), y=-.70) if f < 102 else ((5.15, -.78, 7.42), (6.5, -.75, 7.45)) if f < 158 else dig(f, (4.9, 7.2), y=-.72)
    return pose(top=10.6, neck=neck, head=(hx, -.45 if f >= 100 else -.2, hz), yaw=yaw, roll=roll, s=.86, jaw=4 if f < 102 or f >= 158 else 20 if lick else 15, tongue=0. if f < 104 or f >= 158 else 1.15 if lick else .8, swing=.8 * (1 if f // 6 % 2 else -1) * (2 if lick else 1), ears=(180, 200) if f < 100 or f >= 164 else (0, 6), paws=paws, look=(.95, -.25, .12) if f < 142 else (.95, -.08, .12), lid=1. if f in (150, 152) else 0.)
def eye(f, at, face): t = np.array(ball(f)[:2]) if 22 <= f < 78 else np.array((5.6, 9.2)) if f < 90 else np.array(dog(f)["head"])[[0, 2]]; d = t - np.array(at); d = d / (np.linalg.norm(d) + 1e-6); return (max(.15, d[0] * face), .6, d[1])


def cast(f):
    L = Lump(); [L.m(n) for n in ("ground", "key", "brick")]; sp = math.sin(f * 2 * math.pi / 24); talk = f < 34; shock = float(snap(f, (0, 0.), (36, .4), (92, .7), (112, 1.), n=5)); duck = .20 * math.exp(-(f - 36) / 6.) if f >= 36 else 0.; squish = float(snap(f, (0, 0.), (116, 1.), (134, .35), n=4))
    # a senator with a great deal to say
    lk = eye(f, (2.6, 8.7), 1) if not talk else (.7, .3, .4); b, h = person(L, (2.62 - .10 * squish, 0, 6.10 - duck), 1.52, 1, hands=((.62 + .05 * sp, -.42, 1.72 + .24 * sp), (.30, -.32, 1.12)) if talk else ((.50, -.42, 1.24 + .30 * shock), (-.52, -.34, 1.20 + .42 * shock)), elbows=((.50, -.40, 1.22 + .10 * sp), (.36, -.12, 1.02)) if talk else ((.52, -.40, 1.10), (-.50, -.2, 1.04)), head=(-.02 - .06 * squish, -.05, 1.66), skin="skin", top="toga", legs="toga", mouth=("oh" if (f // 4) % 3 == 0 else "smile" if (f // 4) % 3 == 1 else "shout") if talk else "shout" if f < 114 else "grim", look=lk, big=1.2, yaw=-50, tilt=-6 - 12 * squish + (4 * sp if talk else 0), girth=1.1, lids="hair", cross=.4 if talk else -1. if f < 116 else 1.4)
    h.limb("hair", [(-.02, -.235, .03), (-.14, -.17, .05), (-.22, 0, .05), (-.14, .19, .05)], .065, k=.03); b.limb("stripe", [(-.22, -.13, 1.40), (.02, -.27, 1.18), (.22, -.20, .92), (.24, -.12, .70)], .055, k=0); [b.limb("toga", [(-.20 + .04 * i, -.16, 1.30 - .14 * i), (.02 + .03 * i, -.27, 1.06 - .13 * i), (.24, -.17, .90 - .12 * i)], .05, k=.02) for i in range(3)]
    if f < 130:
        for i in range(9): a = -1.2 + 2.4 * i / 8; h.egg("wreath", (.20 * math.cos(a) - .02, .25 * math.sin(a), .20 + .03 * math.cos(2 * a)), (.085, .06, .05), turn(roll=-25 + 12 * (i % 2)), k=0)
    # a soldier, asleep on his feet, and then not
    wake = float(snap(f, (0, 0.), (50, 1.), n=4)); nod = (1 - wake) * (8 + 7 * math.sin(f * math.pi / 24)); d2 = .16 * math.exp(-(f - 52) / 6.) if f >= 52 else 0.; jab = float(snap(f, (0, 0.), (92, 1.), n=6)) + .06 * math.sin(f * math.pi / 3) * (f > 96); lk = eye(f, (8.0, 8.7), -1); b, h = person(L, (8.0, 0, 6.08 - d2), 1.52, -1, hands=((.52 + .10 * jab, -.42, 1.16 + .20 * jab), (-.28, -.40, 1.02)), elbows=((.34, -.40, 1.02), (-.52, -.30, 1.14)), skin="skin2", top="iron", legs="red", sleeve="red", mouth="oh" if f < 50 else "shout", look=lk, fist=True, big=1.18, yaw=-50, tilt=nod, girth=1.2, lids="hair2", cross=1. if wake > .5 else .2)
    if wake < .4: [h.egg("skin2", (.205, y, .10), (.07, .098, .105), k=0) or h.limb("hair2", [(.262, y - .07, .06), (.275, y, .035), (.262, y + .07, .06)], .014, k=0) for y in (-.095, .095)]
    [b.limb("gold", [(-.20, -.15, z), (0, -.27, z - .02), (.20, -.15, z)], .022, k=0) for z in (1.32, 1.16, 1.0)]; [b.egg("wood", (x, -.21, .72), (.045, .04, .14), k=0) for x in (-.18, -.06, .06, .18)]
    h.egg("iron", (-.05, 0, .14), (.255, .25, .235), k=.02); h.limb("iron", [(.17, -.20, .22), (.225, 0, .245), (.17, .20, .22)], .042, k=.01); [h.egg("iron", (.05, y, -.08), (.09, .035, .15), k=.02) for y in (-.215, .215)]; [h.cone("crest", (-.07, .24 * math.cos(a), .14 + .22 * math.sin(a)), (-.09, .47 * math.cos(a), .14 + .40 * math.sin(a)), .05, .085, k=.03) for a in np.linspace(.05, 3.09, 13)]
    q = b.w((.52 + .10 * jab, -.46, 1.16 + .20 * jab)); d = np.array((-.10 - .83 * jab, 0, 1. - .64 * jab)); d /= np.linalg.norm(d); L.cone("wood", q - d * (1.0 + .4 * jab), q + d * .55, .034, .034, k=0); L.egg("iron", q + d * .68, (.17, .03, .062), turn(roll=math.degrees(math.atan2(d[2], -d[0]))), k=0)
    b.egg("red", (-.36, -.42, .98), (.30, .07, .40), k=0); b.ring("gold", (-.36, -.46, .98), (0, 1, 0), .26, .022); b.egg("gold", (-.36, -.50, .98), (.08, .05, .08), k=0)
    def vine(P, n, fruit="red"):
        Q = curve([(x + .03 * math.sin(f * .13 + z * 3), .1, z) for x, z in P], 40); L.limb("leaf", Q, .019, k=0); T = np.gradient(Q, axis=0)
        for i in np.linspace(3, 38, n).astype(int):
            a = math.atan2(T[i, 2], T[i, 0]); [L.egg("leaf", Q[i] + .10 * np.array((math.cos(a + s * .85), 0, math.sin(a + s * .85))), (.095, .02, .042), turn(roll=-math.degrees(a + s * .85)), k=0) for s in (-1, 1)]
            if i % 2: L.egg(fruit, Q[i] + .085 * np.array((math.cos(a - 1.7), 0, math.sin(a - 1.7))), .042, k=0)
    vine([(9.05, 7.5), (9.12, 8.1), (8.95, 8.75)], 6); vine([(1.15, 7.5), (1.08, 8.1), (1.3, 8.8)], 6)
    p = dog(f)
    if p: p_.hound(L, p)
    return L


class Act:
    def __init__(A, S):
        A.x0, A.x1, A.z0, A.z1 = .85, 9.35, 6.75, 9.75; h = A.h = .01; s = A.s = .0265; rng = np.random.default_rng(5); nx, nz = int((A.x1 - A.x0) / s), int((A.z1 - A.z0) / s); I, J = np.meshgrid(np.arange(nx), np.arange(nz)); X = A.x0 + (I + .5 * (J % 2) + .25) * s; Z = A.z0 + (J + .5) * s + .022 * np.sin(X * 1.9 + 1) + .010 * np.sin(X * 5.1); X, Z = (X + rng.normal(0, .0015, X.shape)).ravel(), (Z + rng.normal(0, .0012, X.shape)).ravel(); ok = (Z > w.edge(4, X) + .02) & (Z < w.edge(3, X) + .16); A.X, A.Z = X[ok], Z[ok]; n = A.n = len(A.X); print(n, "stones", flush=True)
        A.size = np.c_[rng.uniform(.86, .97, n), rng.uniform(.86, .97, n)] * s; A.ang = .06 * np.cos(X[ok] * 1.9 + 1) + rng.normal(0, .05, n); A.tint = rng.normal(1, .07, (n, 1)) * rng.normal(1, .02, (n, 3)); A.any = rng.integers(0, 4, n); A.nz = rng.normal(0, .30, n); A.late = rng.integers(0, 2, n); A.tilt = rng.normal(0, .075, (n, 2)); A.jit = rng.normal(0, .035, (n, 4, 2)); A.spin = rng.choice((-1, 1), n); A.dy = rng.normal(0, .003, n)
        A.run(int(os.environ.get("TO", END))); m = w.Mat("stone"); C = m.attr("col"); g = m.attr("gilt"); P = m.where(); vein = m.ramp(m.noise(30, 4, P, .7), (.35, .82), (.65, 1.08)); m.bsdf(Base_Color=m.mix(1., C.outputs["Color"], vein, "MULTIPLY"), Metallic=g.outputs["Fac"], Roughness=m.math("ADD", .24, m.math("MULTIPLY", m.noise(14, 2, P), .24)), Coat_Weight=.35, Coat_Roughness=.12, Normal=m.bump(m.noise(40, 3, P), .15, .01)); A.m = m
        g = w.Mat("mortar"); g.bsdf(Base_Color=g.mix(g.noise(9, 5), w.rgb("#6d604e"), w.rgb("#94866f")), Roughness=1., Normal=g.bump(g.noise(38, 5, None, .75), .8, .02)); A.mortar = g; A.felt = tennis(); A.crown = wear.wreath(); A.shoe = wear.cup(); A.old = []
        w.sun((.42, .72, -.62), 2.3, 9, (1, .95, .87)); w.lamp((3.2, -3.6, 9.7), (5., 0, 8.1), 110, .9, (1, .93, .80)); w.lamp((9.6, -3.4, 9.5), (9, 0, 8.1), 60, .8, (1, .93, .82)); w.lamp((1., -3.4, 9.0), (2.5, 0, 8.1), 40, .8, (1, .93, .82))
        A.fly = []; q = np.random.default_rng(7)
        for f0, x, z, k in ((24, 6.1, 9.3, 26), (36, 2.7, 9.1, 14), (52, 7.98, 9.0, 14), (68, 4.95, 7.4, 26), (84, 5.95, 9.3, 40), (92, 5.95, 9.2, 40), (166, 4.9, 7.2, 40), (172, 4.8, 7.1, 40)): [A.fly.append((f0 + int(q.integers(0, 4)), x + q.normal(0, .25), z, q.normal(0, .032), q.uniform(-.02, .06), q.uniform(0, 360, 3), q.normal(0, 14, 3), int(q.integers(6)))) for _ in range(k)]
    def names(A, L): return L.root.names
    def run(A, end):
        """what each stone shows, drawing by drawing, and how far over it has turned"""
        X, Z, h, x0, z1 = A.X, A.Z, A.h, A.x0, A.z1; lo, hi = w.edge(4, X) + .02, w.edge(3, X) - .02; A.film = {}; N0 = list(STONE); cur = None; prog = np.zeros(A.n); old = None
        for f in range(0, end, STEP):
            L = cast(f); what, near, face, names = L.look(x0, A.x1, A.z0, z1, h, -3, 1.2); H, W = what.shape; r = np.clip(((z1 - Z) / h).astype(int), 0, H - 1); c = np.clip(((X - x0) / h).astype(int), 0, W - 1); wh = what[r, c]; G, K_, BR = (names.index(n) for n in ("ground", "key", "brick")); lab = np.where(wh < 0, G, wh); drift = f * .006
            for e, s in ((lo, 1), (hi, -1)): d = (Z - e) * s; b = (d < .30) & (wh < 0); u = ((X + s * drift) / .42) % 1; wave = d - .055 < .19 * np.clip(np.where(u < .62, (u / .62) ** 1.6, 1 - ((u - .62) / .38) ** .7), 0, 1); lab = np.where(b & (d < .055), BR, np.where(b & (d < .25) & wave, K_, np.where(b & (d >= .25), BR, lab)))
            for f0, hx, hz, big in HITS:  # it runs out from wherever the ball lands
                t = f - f0
                if 0 <= t < 22: dd = np.hypot(X - hx, Z - hz); lab = np.where((wh < 0) & (np.abs(dd - .075 * t) < .045) & (dd < 1.5 * big), names.index("brick") if t < 12 else K_, lab)
            light = np.clip(face[r, c] @ np.array((-.45, -.55, .70)), -.2, 1.2); coat = np.isin(wh, [names.index(q) for q in ("coat", "coat2") if q in names]); slide = float(key(f, (82, 0.), (102, 1.3), (158, 1.4), (182, 4.2))); st = noise(np.c_[X * 1.6, (Z + slide) * .7, X * 0], 2.6, 5) * coat; tone = np.where(wh < 0, A.any, np.clip(light * 3.4 + A.nz + .8 * st, 0, 3.49).astype(int)); k = np.array([N0.index(n) if n in N0 else N0.index("iron") for n in names])[lab]; now = np.where(np.isin(k, [N0.index("ground"), N0.index("key"), N0.index("brick")]), A.any, tone); out = np.where(wh < 0, 0, np.clip(.42 - near[r, c], 0, .9)) * .24
            if cur is None: cur = k.copy(); tn = now.copy(); back = k.copy(); bt = now.copy(); prog[:] = 0; wait = np.zeros(A.n, int)
            new = (k != back); wait[new & (prog == 0)] = A.late[new & (prog == 0)]; go = (k != cur) | (prog > 0); back = k.copy(); bt = now.copy(); tn = np.where((k == cur) & (prog == 0), now, tn); m = go & (wait <= 0); prog[m] += .45; wait[go] -= 1; done = prog >= 1; cur[done] = back[done]; tn[done] = bt[done]; prog[done] = 0; A.film[f] = (cur.astype(np.uint8), tn.astype(np.uint8), back.astype(np.uint8), bt.astype(np.uint8), prog.astype(np.float32).copy(), out.astype(np.float32), ((wh >= 0) | (Z < hi)))
        A.pal = np.array([[w.rgb(v) for v in STONE[m]] for m in N0]); A.gold = np.isin(np.arange(len(N0)), [N0.index(q) for q in ("gold", "chain")])
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); cur, tn, back, bt, prog, out, on = A.film[f]; i = np.flatnonzero(on); n = len(i); X, Z = A.X[i], A.Z[i]; over = prog[i] > .5; k = np.where(over, back[i], cur[i]); t = np.where(over, bt[i], tn[i]); col = A.pal[k, t] * A.tint[i]; th = (prog[i] * math.pi - over * math.pi) * A.spin[i]; ct, st = np.cos(th), np.sin(th); sz = A.size[i]; ca, sa = np.cos(A.ang[i]), np.sin(A.ang[i]); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * .5; V = np.zeros((n, 12, 3)); lift = np.sin(prog[i] * math.pi) * .035; o = out[i]
        for j, (sc, dep) in enumerate(((1.0, .022), (1.0, -.006), (.80, -.014))):
            uv = (q[None] + A.jit[i]) * sc; U = uv[..., 0] * sz[:, 0, None]; W_ = uv[..., 1] * sz[:, 1, None]; D_ = dep + (U * A.tilt[i, :1] + W_ * A.tilt[i, 1:]); W2 = W_ * ct[:, None] - D_ * st[:, None]; D2 = W_ * st[:, None] + D_ * ct[:, None]; V[:, j * 4:j * 4 + 4, 0] = X[:, None] + U * ca[:, None] - W2 * sa[:, None]; V[:, j * 4:j * 4 + 4, 2] = Z[:, None] + U * sa[:, None] + W2 * ca[:, None]; V[:, j * 4:j * 4 + 4, 1] = -(o + lift)[:, None] + D2 + A.dy[i, None]
        fc = np.array([(8, 9, 10, 11)] + [(a * 4 + e, a * 4 + (e + 1) % 4, a * 4 + 4 + (e + 1) % 4, a * 4 + 4 + e) for a in (0, 1) for e in range(4)]); w.mesh("tesserae", V.reshape(-1, 3), (fc[None] + 12 * np.arange(n)[:, None, None]).reshape(-1, 4), A.m, smooth=False, col=np.repeat(col, 12, 0), gilt=np.repeat(A.gold[k].astype(float), 12))
        # the bed under them, which comes forward with them
        gx, gz = np.meshgrid(np.linspace(A.x0 - .1, A.x1 + .1, 420), np.linspace(0, 1, 130)); lo = w.edge(4, gx) - .03; zz = lo + gz * (w.edge(3, gx) - lo + .03); from scipy.interpolate import griddata
        H = np.zeros((130, 420)); C = np.zeros((130, 420)); r = np.clip(((Z - w.edge(4, X) + .03) / (w.edge(3, X) - w.edge(4, X) + .06) * 129).round().astype(int), 0, 129); c = np.clip(((X - A.x0 + .1) / (A.x1 - A.x0 + .2) * 419).round().astype(int), 0, 419); np.add.at(H, (r, c), o); np.add.at(C, (r, c), 1); H = nd.gaussian_filter(H, 1.2) / (nd.gaussian_filter(C, 1.2) + 1e-3); e = np.arange(gx.size).reshape(gx.shape); w.mesh("mortar", np.stack([gx, .024 - H, zz], -1).reshape(-1, 3), np.stack([e[:-1, :-1], e[:-1, 1:], e[1:, 1:], e[1:, :-1]], -1).reshape(-1, 4), A.mortar)
        cube = np.array([(a, b, c_) for a in (-1, 1) for b in (-1, 1) for c_ in (-1, 1)]) * .015; Vs, Cs = [], []; cols = [A.pal[list(STONE).index(q), 2] for q in ("ground", "brick", "key", "gold", "ground", "toga")]
        for f0, x, z, vx, vz, a, sp, c_ in A.fly:
            t_ = f - f0
            if 0 <= t_ < 34: Vs.append(cube @ turn(*(a + sp * t_)).T + (x + vx * t_, -.5, z + vz * t_ - .0042 * t_ * t_)); Cs.append(np.repeat(cols[c_][None], 8, 0))
        if Vs: n = len(Vs); g = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); w.mesh("loose", np.concatenate(Vs), (g[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), A.m, smooth=False, col=np.concatenate(Cs), gilt=np.zeros(8 * n))
        p = dog(f); flat = np.diag((1., .42, 1., 1.)); flat[1, 3] = -.14; [setattr(o_, "hide_render", p is None) for o_ in A.shoe.children]; A.crown.hide_render = f < 130 or p is None
        from mathutils import Matrix
        press = lambda o_: setattr(o_, "matrix_world", Matrix((flat @ np.array(o_.matrix_world)).tolist()))
        if p:
            o_ = wear.scarf(p, f, (0, 0, .9) if f < 100 or f >= 162 else (0, 0, 0), .8); press(o_); wear.shod(A.shoe, p, 0); press(A.shoe)
            if f >= 130: wear.crown(A.crown, p); press(A.crown)
        if 20 <= f < 76: x, z, sq = ball(f); tball(A.felt, (x, -.62, z), f, sq)
        A.old = [o_ for o_ in bpy.data.objects if o_ not in before]
