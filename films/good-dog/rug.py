"""A party in 1974, in shag. Everything is yarn: the wall, the floor, the people, and as much of the dog as has got this far."""
import bpy, os, numpy as np, math, world as w
from sculpt import Lump, turn, noise
from people import *
YARN = dict(w0="#c9720f", w1="#a3480d", w2="#7e2f0b", w3="#dd8d1c", brown="#5a2410", rust="#b83c10", orange="#f0761a", mustard="#e8a317", cream="#f6e3b8", pink="#ec2f7b", magenta="#a5165c", avocado="#7f8b1d", olive="#4e5614", purple="#5b2a7e", skin="#a35d33", skin2="#e8a878", skin3="#8a4c2a", hair="#1d0f0c", tache="#4a1f0c", white="#fff7e4", black="#120a0a", mouth="#8a1022", shirt="#f0761a", pants="#128a86", suit="#f6e3b8", collar="#d8431a", dress="#8a45c0", dress2="#ffc62e", dress3="#ec2f7b", purple2="#3a1466", shoe="#f6e3b8", boot="#8c1a55", coat="#c65a1c", coat2="#e58432", teal="#128a86", lava="#ff5230", lavaglow="#ffb53a", wood="#7a3a14", wood2="#a55a22", disc="#171013", silver="#d9dde6", silver2="#8f9bb5", silver3="#fbfbff", leaf="#4f8f2a", gold="#ffcf3f", glass="#f6c1d0", drink="#ff8a1e")


def scene():
    L = Lump(); z = 12.36
    for n in ("coat", "coat2"): L.m(n)
    P, _ = w.spine(14.75, 11.8, 24); L.limb("coat", np.c_[P[:, 0], np.full(24, .1), P[:, 1]], w.thick(P[:, 1]) + .02, k=.05); L.limb("coat2", np.c_[P[:, 0] + .22, np.full(24, -.36), P[:, 1]], .20, k=.12)
    # half length and close, or yarn cannot hold a face
    b, h = person(L, (1.95, 0, 10.72), 1.70, 1, hips=(0, 0, .8), hands=((.66, -.50, 1.56), (-.66, -.50, 1.50)), elbows=((.56, -.36, 1.02), (-.56, -.3, 1.0)), chest=(0, 0, 1.18), head=(.0, -.05, 1.70), skin="skin", top="dress3", legs="pants", mouth="shout", look=(.5, .8, .7), big=1.22, lids="hair", cross=-1., yaw=-66); curls(h, "hair", .43, .10, 90, front=.10); h.limb("dress2", [(.13, -.25, .22), (.23, 0, .265), (.13, .25, .22)], .032, k=0); h.ring("gold", (.0, -.30, -.21), (.2, 1, 0), .085, .026)
    for i, (x, z_) in enumerate(((.05, 1.24), (-.12, 1.10), (.12, 1.02), (-.02, .92), (-.16, .86), (.17, .84))): b.egg("cream", (x, -.21, z_), (.075, .03, .075), k=0); b.egg("orange", (x, -.24, z_), (.03, .03, .03), k=0)
    b, h = person(L, (8.72, 0, 10.72), 1.70, -1, hands=((.72, -.40, 1.34), (-.34, -.40, .84)), elbows=((.42, -.36, 1.10), (-.56, -.26, 1.02)), head=(.03, -.05, 1.70), chest=(0, 0, 1.18), skin="skin2", top="suit", legs="suit", mouth="shout", look=(.6, .9, .6), point=True, lids="tache", girth=1.12, big=1.24, yaw=-58); tache(h, "tache", .055, .09); h.egg("tache", (-.07, 0, .14), (.24, .245, .24), k=.03); h.egg("tache", (.08, -.03, .28), (.20, .22, .085), k=.05); h.egg("tache", (-.16, 0, -.08), (.13, .22, .22), k=.05); [h.cone("tache", (.03, y, .05), (.06, y, -.15), .05, .035, k=.02) for y in (-.225, .225)]
    b.limb("shirt", [(.10, -.16, .80), (.12, -.15, 1.30)], [.07, .13], k=.0); [b.egg("collar", (.09 + dx, -.20, 1.33), (.15, .05, .085), turn(roll=rl), k=0) for dx, rl in ((-.15, 38), (.15, -38))]; b.ring("gold", (.10, -.20, 1.22), (0, 1, .3), .13, .018); b.egg("gold", (.11, -.27, 1.05), .062, k=0)
    b, h = person(L, (11.05, 0, 10.60), 1.62, -1, hands=((.52, -.36, 1.40), (-.40, -.30, 1.02)), elbows=((.42, -.30, 1.0), (-.44, -.2, .98)), head=(.0, -.06, 1.64), chest=(-.02, 0, 1.12), skin="skin3", top="dress", legs="dress", mouth="oh", lids=None, big=1.24, yaw=-60); h.limb("teal", [(-.02, -.27, .19), (.12, -.15, .27), (.12, .15, .27), (-.02, .27, .19)], .05, k=.0); h.egg("hair", (-.09, 0, .10), (.25, .27, .27), k=.03); [h.limb("hair", [(-.05, y, .1), (-.06, y * 1.15, -.2), (-.02, y * 1.3, -.55)], [.10, .12, .10], k=.04) for y in (-.25, .25)]
    for y in (-.125, .125): h.egg("dress2", (.215, y, .085), (.035, .125, .125), turn(yaw=math.degrees(y * 2)), k=0); h.egg("purple2", (.235, y, .085), (.04, .085, .085), turn(yaw=math.degrees(y * 2)), k=0)
    c = b.w((.56, -.44, 1.44)); L.cone("glass", c, c + (.02, 0, .26), .09, .15, k=0); [L.egg("drink", c + (dx, -.05, dz), r, k=0) for dx, dz, r in ((-.06, .42, .10), (-.22, .55, .075), (-.36, .42, .055), (.10, .54, .06))]
    q = Lump.sub(L, (.33, -.05, 12.30), None, 1.75); q.cone("gold", (0, 0, 0), (0, 0, .12), .19, .11, k=0); q.cone("lavaglow", (0, 0, .15), (0, 0, .74), .155, .09, k=0); q.cone("gold", (0, 0, .78), (0, 0, .90), .085, .05, k=0); [q.egg("lava", (dx, -.11, dz), r, k=.02) for dx, dz, r in ((.0, .20, .11), (-.02, .42, .07), (.03, .58, .08))]
    m = np.array((6.95, -.05, 13.98)); L.limb("silver2", [m, m + (0, 0, .6)], .02, k=0); L.egg("ballgrid", m, .36, k=0)
    return L


def build(S):
    x0, x1, z0, z1 = -.4, 12.4, 11.75, 14.95; h = .012; what, near, face, names = scene().look(x0, x1, z0, z1, h, -3, 1.2)
    fine = float(os.environ.get("FINE", .02)) < .02; gap = .0250; rng = np.random.default_rng(3); nx, nz = int((x1 - x0) / gap), int((z1 - z0) / (gap * .87)); I, J = np.meshgrid(np.arange(nx), np.arange(nz)); X = x0 + (I + .5 * (J % 2) + .25) * gap + rng.normal(0, gap * .10, I.shape); Z = z0 + (J + .5) * gap * .87 + rng.normal(0, gap * .10, I.shape); X, Z = X.ravel(), Z.ravel(); keep = (Z > w.edge(2, X) - .04) & (Z < w.edge(1, X) + .06); X, Z = X[keep], Z[keep]
    r = np.clip(((z1 - Z) / h).astype(int), 0, what.shape[0] - 1); c = np.clip(((X - x0) / h).astype(int), 0, what.shape[1] - 1); k = what[r, c]; y = np.minimum(near[r, c], .42); f = face[r, c]
    pal = {n: np.array(w.rgb(v)) for n, v in YARN.items()}; col = np.zeros((len(X), 3)); lean = np.zeros((len(X), 3)); L = np.full(len(X), .070)
    # the wall: rings in rings, the way everybody had it
    G = 1.18; row = np.floor((Z - 12.5) / G); u = (X + .5 * G * (row % 2)) % G - G / 2; v = (Z - 12.5) % G - G / 2; d = np.hypot(u, v) / (G / 2); sel = np.floor((X + .5 * G * (row % 2)) / G) + row; ring = np.select([d < .24, d < .46, d < .70, d < .93], [0, 1, 2, 3], 4).astype(int); A = np.array([pal[n] for n in ("w3", "w1", "w2", "w1", "w0")]); B = np.array([pal[n] for n in ("w1", "w3", "w1", "w2", "w0")]); wall = np.where((sel % 2 == 0)[:, None], A[ring], B[ring]); floor = Z < w.edge(2, X) + .52 + .03 * np.sin(5 * X); bg = k < 0; col[bg] = wall[bg]; stripe = np.floor(X * 2.2 + .35 * np.sin(Z * 9)).astype(int) % 3; col[bg & floor] = np.array([pal["avocado"], pal["olive"], pal["teal"]])[stripe][bg & floor]; L[bg & floor] = .17; y[bg & floor] = .30 - .9 * (w.edge(2, X) + .52 - Z)[bg & floor] * .5
    a = np.arctan2(v, u) + 1.2; lean[bg] = np.c_[np.cos(a), np.zeros(len(X)), np.sin(a)][bg] * .45; lean[:, 2] -= .30
    for i, n in enumerate(names):
        on = k == i
        if n == "ballgrid": gx = np.floor((X - 6.95) / .075); gz = np.floor((Z - 14.0) / .075); t = ((gx * 7 + gz * 13) % 5).astype(int); col[on] = np.array([pal[q] for q in ("silver", "silver2", "silver3", "glass", "silver2")])[t][on]
        else: col[on] = pal[n]
        lean[on] = f[on] * (.8, .3, .8) + (0, 0, -.22); L[on] = .040 if n in ("white", "black", "mouth", "skin", "skin2", "skin3", "gold", "ballgrid", "cream", "purple2", "dress2") else .15 if n.startswith("coat") else .12 if n == "hair" else .060
    def dye(n, f, *c):
        on = k == names.index(n) if n in names else np.zeros(len(X), bool)
        if on.any(): col[on] = np.array([pal[q] for q in c])[f[on].astype(int) % len(c)]
    dye("dress3", np.floor(3.2 * np.sin(X * 6 + 2.2 * np.sin(Z * 5)) + Z * 7), "pink", "magenta", "pink", "orange", "pink", "cream"); dye("suit", ((X * 5.2) % 1 < .16) | ((Z * 5.2) % 1 < .16), "cream", "w1"); dye("dress", np.where(np.hypot((X * 4.2 + .5 * (np.floor(Z * 4.2) % 2)) % 1 - .5, (Z * 4.2) % 1 - .5) < .22, 1, 0) + 2 * (np.hypot((X * 4.2 + .5 * (np.floor(Z * 4.2) % 2)) % 1 - .5, (Z * 4.2) % 1 - .5) < .11), "dress", "glass", "purple2", "pink"); dye("shirt", np.floor(Z * 13), "orange", "mustard", "brown"); dye("teal", np.floor(X * 9 + Z * 4), "teal", "teal", "cream")
    z_ = np.abs((X * 3.4) % 1 - .5) * .20  # a chevron along both edges
    for e, sg in ((w.edge(2, X), 1), (w.edge(1, X), -1)): d = (Z - e) * sg; b = (d < .22) & bg; q = np.floor((d + z_) / .062).astype(int) % 5; col[b] = np.array([pal[n] for n in ("cream", "brown", "orange", "teal", "mustard")])[q][b]; L[b] = .07
    co = np.isin(k, [names.index("coat"), names.index("coat2")]); st = noise(np.c_[X * 1.1, Z * .5, X * 0], 2.2, 5); col[co] = col[co] * (1 + .30 * st[co])[:, None] + np.outer(np.clip(st[co] - .35, 0, 1), pal["dress2"]) * .35
    col = col * (1 + .16 * noise(np.c_[X, Z, X * 0], 3., 8))[:, None]
    # each knot is a few plies that open out at the end
    K = 7 if fine else 5; N = 5; n = len(X) * K; idx = np.repeat(np.arange(len(X)), K); t = np.linspace(0, 1, N); s = L[idx] * rng.uniform(.8, 1.2, n); swirl = rng.normal(0, .42, (n, 3)); ld = lean[idx] + np.repeat(rng.normal(0, .20, (len(X), 3)), K, 0); P = np.zeros((n, N, 3)); root = np.c_[X, y + .05, Z][idx] + rng.normal(0, gap * .22, (n, 3)) * (1, 0, 1)
    for j, q in enumerate(t): P[:, j] = root + s[:, None] * (np.array([0, -1, 0]) * (q - .28 * q * q) + ld * q ** 1.6 * .75 + swirl * q ** 2 * .30 + np.array([0, 0, -.16]) * q ** 2)
    shade = np.repeat(rng.normal(1, .10, len(X)), K) * rng.normal(1, .06, n); C = np.clip(col[idx] * shade[:, None], 0, 1); odd = rng.uniform(size=n) < .07; C[odd] = C[odd] * .45 + col[rng.integers(0, len(X), odd.sum())] * .55
    # long ones nobody trimmed, and the fringe
    ex = []; far = 170
    for _ in range(far): i = int(rng.integers(len(X))); a = rng.uniform(0, 6.28); l = rng.uniform(.25, .6); t2 = np.linspace(0, 1, 14); A = a + rng.uniform(-4, 4) * t2; p = np.array((X[i], y[i] - .10, Z[i])) + np.cumsum(np.c_[np.cos(A), -.10 * np.sin(t2 * 3.1), np.sin(A) - .5] * l / 14, 0); ex.append((p, col[i] * 1.15))
    fx = np.arange(-.3, 12.4, .115); hang = np.array([pal[n] for n in ("cream", "orange", "cream", "brown", "mustard", "teal")])
    for j, x in enumerate(fx):
        top = np.array((x, -.02, float(w.edge(2, x)) + .02)); sw = rng.normal(0, .05); l0 = rng.uniform(.24, .33)
        for _ in range(26 if fine else 16): o = rng.normal(0, .016, 3) * (1, .8, .3); t2 = np.linspace(0, 1, 14); f2 = np.where(t2 < .28, 1 - 1.3 * np.sin(math.pi * t2 / .28) * .35, 1 + 2.0 * (t2 - .28)); ex.append((top + np.c_[o[0] * f2 * 1.3 + sw * t2 ** 2, o[1] * f2 - .04 * np.sin(t2 * 3), -l0 * t2 * rng.uniform(.9, 1.05)], hang[j % 6] * rng.uniform(.8, 1.1)))
    hc = bpy.data.hair_curves.new("shag"); hc.add_curves([N] * n + [14] * len(ex)); hc.attributes["position"].data.foreach_set("vector", np.r_[P.reshape(-1, 3), np.concatenate([p for p, _ in ex])].astype(np.float32).ravel()); ra = hc.attributes.new("radius", "FLOAT", "POINT"); ra.data.foreach_set("value", (np.array([.95, 1.05, 1.0, .9, .55]) * gap * (.20 if fine else .245))[None].repeat(n, 0).ravel().tolist() + [gap * .22] * (14 * len(ex))); ca = hc.attributes.new("yarn", "FLOAT_COLOR", "CURVE"); ca.data.foreach_set("color", np.c_[np.r_[C, np.clip([c for _, c in ex], 0, 1)], np.ones(n + len(ex))].astype(np.float32).ravel())
    m = w.Mat("yarn"); at = m.attr("yarn"); m.bsdf(Base_Color=at.outputs["Color"], Roughness=.85, Sheen_Weight=.35, Sheen_Roughness=.4, Specular_IOR_Level=.2); hc.materials.append(m.m); w.link(bpy.data.objects.new("shag", hc)); bpy.context.scene.cycles_curves.shape = "THICK"
    bk = w.Mat("backing"); bk.bsdf(Base_Color=w.rgb("#3a1a0c"), Roughness=1.); V = [(-1, .5, 12.0), (13, .5, 12.0), (13, .5, 14.7), (-1, .5, 14.7)]; w.mesh("backing", V, [(0, 1, 2, 3)], bk, smooth=False)
    w.lamp((6.9, -3.6, 15.0), (6.5, .2, 13.2), 230, 1.5, (1, .92, .80)); w.lamp((1.6, -3.2, 13.8), (2.5, .2, 13.2), 110, 1.2, (1, .84, .84)); w.lamp((10.2, -3.4, 14.0), (10.9, .2, 13.1), 130, 1.2, (1, .90, .80))
