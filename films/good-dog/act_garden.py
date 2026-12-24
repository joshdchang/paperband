"""The garden, moving: cut paper. He is cut out again for every drawing, a sheet for each part of him, and the fur laid on in strips."""
import bpy, os, math, numpy as np, world as w, paper, puppet as p_
from scipy import ndimage as nd
from skimage.measure import find_contours
from sculpt import Lump, turn, curve
from puppet import key, snap, pop, bounce, pose
from act_party import tennis, tball
WIDE = (.95, 9.15, 13.74, 18.3525); NEAR = (.95, 7.35, 14.02, 17.62); END = 228; GX = float(w.dog(15.1))
SHOTS = [(0, 132, 2, WIDE, 2100), (132, 228, 2, NEAR, 2100)]
BALL = [(0, 10.6, 17.3), (14, 7.02, 16.62), (26, 5.72, 15.42), (38, 4.78, 15.40), (47, GX, 15.42), (54, GX, 14.80), (59, GX, 14.78)]
def ball(f): return bounce(f, *BALL, g=.021)
INK = dict(coat=("#cf6320", "#b44f14"), coat2=("#8f3c10", "#7a300c"), tan=("#f0b06a", "#e39c52"), nose=("#241510", "#120a08"), white=("#fffdf6", "#efe6d4"), black=("#17110f", "#0c0908"), pink=("#f2839a", "#dd5f7c"), mouth=("#7c1430", "#5a0c22"), skin=("#c98a5c", "#a96a3e"), nail=("#eebf9c", "#d9a27c"), cuff=("#4b86d4", "#2c5cab"), sleeve=("#f3c23c", "#d99a1c"))
def stuff(n): c, d = INK[n]; return paper.sheet(c, "crayon", d) if n != "cuff" else paper.sheet(c, "dots", "#dfeaf8")
FURS = None
def furs():
    global FURS
    if FURS is None: FURS = dict(coat=[paper.sheet(a, "crayon", b, .3, 2.2, uv=True) for a, b in (("#d9691f", "#b1480f"), ("#c9591a", "#8f3a0e"), ("#ea8a30", "#cc5f1a"), ("#a8470f", "#74300c"), ("#f2a24a", "#e07f28"))], coat2=[paper.sheet(a, "crayon", b, .3, 2.2, uv=True) for a, b in (("#8f3c10", "#5f2408"), ("#a34a18", "#74300c"), ("#74300c", "#4c1d06"))])
    return FURS
HH = .012
def cut(L, y, box, order=("coat", "coat2", "sleeve", "cuff", "skin", "tan", "nail", "mouth", "pink", "nose", "white", "black"), step=.013, rough=.0035):
    """whatever is in the Lump, as cut sheets, one colour on another, the first of them at depth y. Gives back what is where"""
    what, near, face, names = L.look(*box, HH, -6, 6); k = 0
    for n in order:
        if n not in names: continue
        m = what >= 0 if k == 0 else what == names.index(n)
        if not m.any(): continue
        for c in find_contours(nd.gaussian_filter(np.pad(m, 1).astype(np.float32), 1.), .5):
            if len(c) < 9 or np.ptp(c, axis=0).max() < 4: continue
            q = c[:-1][::2 if len(c) < 90 else 4]; paper.card(paper.snip(np.c_[box[0] + (q[:, 1] - .5) * HH, box[3] - (q[:, 0] - .5) * HH], rough if len(c) > 60 else .001), y - step * k, stuff(n), .014)
        k += 1
    return what, names, y - step * k
def strips(N, P, D, m, y, l=(.12, .22), wd=(.032, .050), seed=0):
    """fur: P where, D which way, y how near"""
    r = np.random.default_rng(seed)
    for i, (p, d) in enumerate(zip(P, D)): N.strip(m[int(r.integers(len(m)))], (p[0], y - .02 * r.uniform(), p[1]), math.atan2(d[1], d[0]) + r.normal(0, .16), r.uniform(*l), r.uniform(*wd), curl=r.uniform(.10, .5), n=7, sway=r.normal(0, .15))
def coat_of(N, p, y, box, back=9., rows=.105, keep=None, seed=1):
    """the fur down the length of him, which goes with him"""
    P, r = p_.spine(p, 160); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; r0 = np.random.default_rng(seed); s = .40
    while s < min(back, g[-1]):
        a = g[-1] - s; c = np.array([np.interp(a, g, P[:, i]) for i in (0, 2)]); e = np.array([np.interp(a - .05, g, P[:, i]) for i in (0, 2)]); t = (e - c) / (np.linalg.norm(e - c) + 1e-9); n = np.array((-t[1], t[0])); R = np.interp(a, g, r); j = int(round(s / rows)); q = max(5, int(2 * R / .062)); u = np.linspace(-1, 1, q) + (.5 / q) * (j % 2) * 2; X = c + n * (u * R * .97)[:, None] + r0.normal(0, .012, (q, 2)); ok = (np.abs(u) < 1.02) & (X[:, 0] > box[0] - .2) & (X[:, 0] < box[1] + .2) & (X[:, 1] > box[2] - .2)
        if keep is not None: ok &= np.array([keep(x) for x in X])
        f = furs()["coat"]; ok.any() and strips(N, X[ok], (t + n * (u * .22)[:, None])[ok], [f[(j * 2) % 3], f[(j * 2) % 3], f[int(r0.integers(5))]], y - .0022 * (j % 40), (.17, .30), seed=j * 7 + seed); s += rows
def face_fur(N, p, y, seen, box, seed=2):
    """short hair on his head and his ears, always in the same places"""
    what, names = seen; R = p_.frame(p); H = np.asarray(p["head"], float); s = p["s"]; r = np.random.default_rng(seed); left = -1 if abs(((p["yaw"] + 180) % 360) - 180) > 90 else 1; ok = lambda q, n: (lambda i, j: 0 <= i < what.shape[0] and 0 <= j < what.shape[1] and what[i, j] == names.index(n))(int((box[3] - q[1]) / HH), int((q[0] - box[0]) / HH)); X, D = [], []
    for _ in range(210):
        a = np.array((r.uniform(-.55, 1.05), 0, r.uniform(-.42, .50))); a[1] = -.42 * left * max(.35, 1 - .5 * max(0, a[0])); q = (H + R @ a * s)[[0, 2]]
        if all(ok(q + d, "coat") for d in ((0, 0), (.05, .05), (-.05, .05), (.05, -.04), (-.05, -.04))): X.append(q); D.append((R @ np.array((-1., 0, -.45 + a[2] * .5)))[[0, 2]])
    if X: strips(N, X, D, furs()["coat"][:3], y, (.09, .15), (.026, .040), 3)
    for i, sd in enumerate((-.40, .40)):
        E = turn(yaw=p["yaw"]) @ turn(roll=p["ears"][i]); o = H + R @ np.array((-.10, sd * left, .30)) * s; X, D = [], []
        for t in np.linspace(.08, .95, 13):
            c = np.array((np.interp(t, [0, .2, .4, .7, 1], [0, -.16, -.30, -.34, -.26]), 0, np.interp(t, [0, .2, .4, .7, 1], [.02, .06, -.20, -.58, -.88])))
            for u in (-.75, -.25, .25, .75): q = (o + E @ (c + (u * .19, .10 * np.sign(sd * left), 0)) * s)[[0, 2]]; ok(q, "coat2") and (X.append(q), D.append((E @ np.array((.05 + .2 * u, 0, -1.)))[[0, 2]]))
        if X: strips(N, X, D, furs()["coat2"], y, (.12, .20), (.028, .044), 5 + i)
def paperdog(p, y=0., box=WIDE, N=None, far=1.):
    """all of him: far leg, body, near leg, head"""
    N = N or paper.Snips(); P, r = p_.spine(p, 90)
    def leg(i, yy):
        if p["paws"][i] is None: return
        a, e, c, d = p_.arm(p, i, P); L = Lump(); L.limb("coat", [a, e, c], [.27, .21, .16], k=.12, n=9); p_.foot(L.sub(c + d * .10, p_.aim(d + np.array((0, -.35, -.15))), .95)); what, names, z = cut(L, yy, box); t = np.linspace(.05, .95, 12); Q_ = curve([a, e, c], 12)[:, [0, 2]]; T = np.gradient(Q_, axis=0); X = np.concatenate([Q_ + np.array((k, 0)) for k in (-.09, .0, .09)]); strips(N, X, np.tile(T, (3, 1)), furs()["coat"][:3], z, (.12, .20), seed=11 + i)
    order = p.get("front", 0); leg(1 - order, y + .10); L = Lump(); L.limb("coat", P, r, k=.12); cut(L, y, box); coat_of(N, p, y - .02, box); leg(order, y - .14)
    L = Lump(); p_.head(L, p); what, names, z = cut(L, y - .24, box); face_fur(N, p, y - .252, (what, names), box); N.made(); return p


def dog(f):
    """comes in from the right, and goes on coming in"""
    if f < 56 or f >= 132: return None
    run = float(key(f, (56, 9.75), (62, 8.9), (80, 5.35), (84, 5.10))); hop = .13 * abs(math.sin((f - 56) * math.pi / 8)) * (f < 84); skid = float(snap(f, (0, 0.), (84, .30), (90, 0.), n=4)); hx = float(snap(f, (0, 0.), (90, -.12), (98, .10), (110, -.16), n=4)); hz = 16.36 + hop + float(snap(f, (0, 0.), (88, -.44), (97, .06), (109, -.50), n=4)); roll = float(snap(f, (0, -6.), (84, 8.), (88, 44.), (97, 2.), (109, 52.), n=4)); yaw = float(snap(f, (0, -150.), (97, -90.), (108, -150.), n=4)); dg = float(key(f, (110, 0.), (132, 1.))); hz -= .70 * dg; roll += 30 * dg; hx -= .10 * dg
    sx = run + .95 + skid; x = run + hx - skid * .4; X = np.linspace(13.5, sx, 26); wv = .11 * np.sin((X - sx) * 1.6 + f * .8) * np.clip((X - sx) / 1.5, 0, 1) * float(key(f, (56, 1.), (84, 1.), (96, .15))); path = np.c_[X, np.full(26, .02), 15.98 + hop * .6 + wv - .10 * dg]
    if f < 84: ph = (f - 56) * math.pi / 4; paws = tuple((sx - .10 + .42 * math.cos(ph + o), -.10, 15.34 + max(0., .26 * math.sin(ph + o)) + hop * .5) for o in (0, 1.2))
    elif f < 110: paws = ((sx - .34, -.10, 15.36), (sx + .12, -.10, 15.36))
    else: a = (f - 110) * math.pi / 3; paws = tuple((sx - .95 + .26 * math.cos(a + o), -.12, 15.34 + .24 * math.sin(a + o)) for o in (0, math.pi))
    fly = 84 > f; return dict(pose(path=path, thick=.80, neck=15.9, shoulder=(sx - .05, .0, 15.88), head=(x, -.12, hz), yaw=yaw, roll=roll, s=.84, jaw=20 if f < 84 or 97 <= f < 108 else 5, tongue=1. if f < 84 or 97 <= f < 108 else 0., swing=math.sin(f * .7), ears=(70 + 26 * math.sin(f * .8), 80 + 26 * math.sin(f * .8 + 1)) if fly else (100, 110) if f < 88 else (-34, -30) if f < 97 else (0, 6) if f < 109 else (-40 + 20 * math.sin(f), -36), look=(.95, -.12, .16) if 97 <= f < 108 else (.93, -.40, -.05) if fly else (.85, -.40, -.42), lid=1. if f == 102 else 0., brow=.08 if 97 <= f < 108 else 0., paws=paws), front=1)


class Yard:
    """everything that is there whoever comes: with a way to dig it up"""
    def __init__(A, S):
        paper.build(S, film=True); A.far = w.handle("far", (6, 0, 15.1)); A.far.location.y = .55; w.sun((.42, .72, -.62), 2.3, 9, (1, .95, .87)); A.heap = w.GROUPS["heap"]; r = np.random.default_rng(4); A.when = r.permutation(len(A.heap)) / len(A.heap)
        w.GROUP[0] = "hind0"; paper.hind(GX, film=True); A.h = {k: w.handle(k, at) for k, at in (("h_body", (GX, 0, 15.6)), ("h_tail", (GX, -.16, 16.36)), ("h_legL", (GX - .34, 0, 16.02)), ("h_legR", (GX + .5, 0, 15.8)))}; bpy.context.view_layer.update(); inv = A.h["h_body"].matrix_world.inverted()
        for k in ("h_tail", "h_legL", "h_legR"): A.h[k].parent = A.h["h_body"]; A.h[k].matrix_parent_inverse = inv
        A.old = []; A.felt = tennis(); A.bits = [paper.kraft(c, 1.2) for c in ("#94683f", "#ad7f50", "#6f4a2a", "#c39a68", "#dcc094")]
    def vis(A, names, on):
        for n in names: [setattr(o, "hide_render", not on) for o in w.GROUPS[n]]
    def dug(A, k, heap): A.vis(("sod", "shut"), not k); A.vis(("open",), k); [setattr(o, "hide_render", bool(q > heap)) for o, q in zip(A.heap, A.when)]
    def fly(A, f, t0, t1, c, side=1, n=90, seed=5):
        """what he throws out behind him"""
        r = np.random.default_rng(seed)
        for i in range(n):
            t = f - r.uniform(t0, t1); vx, vz = side * r.uniform(.03, .14), r.uniform(.10, .21); a = r.uniform(0, 360); s = r.uniform(.03, .095); k = int(r.integers(4, 7)); q = r.uniform(.5, 1); y = r.uniform(-.40, .15); sp = r.uniform(-14, 14); b = int(r.integers(5)); ln = r.uniform(-.5, .5)
            if t < 0: continue
            x = c[0] + r.normal(0, .25) + vx * t; z = c[1] + vz * t - .0062 * t * t
            if z > 15.12: paper.card(paper.disc((x, z), s, k, q, a + sp * t), y, A.bits[b], .024, lean=ln)
class Act(Yard):
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); paper.Q = np.random.default_rng(900 + f % 6); back = f >= 132; A.dug(back or f >= 118, 0. if f < 112 else float(key(f, (112, 0.), (132, .4), (200, 1.)))); A.vis(("h_body", "h_tail", "h_legL", "h_legR"), back and f < 222)
        if back:
            d = f - 132; ph = d * 2 * math.pi / 12; H = A.h; yank = f - 204; z = .05 * math.sin(ph * 2) - .30 * float(key(f, (132, 0.), (200, 1.))); tail = 26 * math.sin(d * 2 * math.pi / 8)
            if 192 <= f < 204: z += .10 * float(snap(f, (0, 0.), (193, 1.), n=4)); tail = -30 + 4 * math.sin(f * 2.); ph = 0
            if yank >= 0: z -= .012 * yank ** 2 + .05 * yank; tail = 62
            H["h_body"].location.z = 15.6 + z; H["h_body"].rotation_euler.y = math.radians(3.5 * math.sin(ph) * (f < 192)); H["h_tail"].rotation_euler.y = math.radians(tail); H["h_legL"].rotation_euler.y = math.radians(24 * math.sin(ph) - 4 if yank < 0 else 50); H["h_legR"].rotation_euler.y = math.radians(7 * math.sin(ph + 2) if yank < 0 else -30); A.fly(f, 128, 190, (GX - .55, 15.2), -1, 130)
        elif f >= 112: A.fly(f, 112, 134, (4.4, 15.3), 1, 70, 8)
        p = dog(f)
        if p: paperdog(p, -.02)
        if f < 122: x, z, sq = ball(f); tball(A.felt, (x, -.12 if f < 44 else .02, z), f if f < 56 else 56, sq)
        A.old = [o for o in bpy.data.objects if o not in before]
