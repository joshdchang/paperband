"""What people pack, with its insides. Metres, seen from above: x across, y up the picture, z towards us. Everything goes into the world through put(), which says whose it is."""
import numpy as np, math, bpy, xray
from mathutils import Matrix, Vector
M = xray.matter; TAU = 2 * math.pi; HAIR = np.random.default_rng(1); STACK = [Matrix.Identity(4)]; OWNER = ["his"]; UNDER = [None]; TICK = []
STEEL = lambda: M("met", 2.4); BRASS = lambda mm=.9: M("met", 2.2, mm); LEATHER = lambda mm=2.: M("org", .8, mm); WOOD = lambda: M("org", .26); GLASS = lambda mm=2.5: M("gls", .9, mm); PLASTIC = lambda: M("gls", .55); PAPER = lambda: M("org", .16); CLOTH = lambda mm=1.: M("org", 1., mm)


class at:
    """with at(x, y, z, turn=degrees, size=1, roll=degrees): things go here"""
    def __init__(s, x=0, y=0, z=0, turn=0, size=1, roll=0, tip=0, who=None): s.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Scale(size, 4); s.who = who
    def __enter__(s): STACK.append(STACK[-1] @ s.m); OWNER.append(s.who or OWNER[-1])
    def __exit__(s, *a): STACK.pop(); OWNER.pop()


def put(V, F, m, uv=None, name="thing", smooth=True):
    if m.name.endswith("_None"):  # a solid: if it is inside out it would take away instead of add
        A = np.asarray(V, float); A = A - A.mean(0); F = [tuple(f) for f in F]
        if sum(float(A[f[0]] @ np.cross(A[f[i]], A[f[i + 1]])) for f in F for i in range(1, len(f) - 1)) < 0: F = [f[::-1] for f in F]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.materials.append(m)
    if uv is not None: L = me.uv_layers.new(name="uv"); L.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); xray.COL[OWNER[-1]].objects.link(o); o.parent = UNDER[-1]; o.matrix_local = Matrix.Translation(HAIR.uniform(-7e-5, 7e-5, 3)) @ STACK[-1]; return o  # nothing lies exactly in the plane of anything else: where two faces are one, a ray only finds one of them


def rod(P, r, m, n=12, cap=True, close=False):
    """A round thing along a path; r one number or one for each point"""
    P = np.asarray(P, float); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; k = len(P); r = np.broadcast_to(np.asarray(r, float), (k,)); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.zeros_like(P); a = np.cross(T[0], [0, 0, 1.]); a = np.cross(T[0], [1., 0, 0]) if np.linalg.norm(a) < .1 else a; N[0] = a / np.linalg.norm(a)
    for i in range(1, k): b = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = b / np.linalg.norm(b)
    B = np.cross(T, N); q = np.arange(n) * TAU / n; V = (P[:, None] + r[:, None, None] * (np.cos(q)[None, :, None] * N[:, None] + np.sin(q)[None, :, None] * B[:, None])).reshape(-1, 3); F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j) for i in range(k if close else k - 1) for j in range(n)]
    if cap and not close: F += [tuple(range(n - 1, -1, -1)), tuple((k - 1) * n + j for j in range(n))]
    return put(V, F, m)


class held:
    """Everything put down in here hangs on one empty thing, and goes where that goes"""
    def __init__(s, name, x=0, y=0, z=0, turn=0, who=None): s.o = bpy.data.objects.new(name, None); xray.S.collection.objects.link(s.o); s.o.parent = UNDER[-1]; s.o.matrix_local = STACK[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"); s.who = who
    def __enter__(s): STACK.append(Matrix.Identity(4)); OWNER.append(s.who or OWNER[-1]); UNDER.append(s.o); return s.o
    def __exit__(s, *a): STACK.pop(); OWNER.pop(); UNDER.pop()


def curve(P, n=60, close=False):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); P = np.r_[P, P[:1]] if close else P; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(t, P, bc_type="periodic" if close else "natural")(np.linspace(0, t[-1], n, endpoint=not close))
def arc(cx, cy, r, a, b, n=40, z=0): q = np.radians(np.linspace(a, b, n)); return np.stack([cx + r * np.cos(q), cy + r * np.sin(q), q * 0 + z], 1)
def ring(cx, cy, r, w, m, z=0, n=64): return rod(arc(cx, cy, r, 0, 360 * (1 - 1 / n), n, z), w, m, 10, close=True)


def lathe(prof, m, n=48, along="y"):
    """prof: (radius, how far along)"""
    V, F = [], []; q = np.arange(n) * TAU / n; k = len(prof)
    for r, h in prof: r = max(r, 1e-5); V += [((r * math.cos(a), h, r * math.sin(a)) if along == "y" else (r * math.cos(a), r * math.sin(a), h)) for a in q]
    s = 1 if along == "z" else -1; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::s] for i in range(k - 1) for j in range(n)]; return put(V, F, m)


def plate(O, z0, z1, m, smooth=False):
    """A flat shape with a thickness; O goes round it once"""
    O = np.asarray(O, float); a = np.sum(O[:, 0] * np.roll(O[:, 1], -1) - O[:, 1] * np.roll(O[:, 0], -1)); O = O if a > 0 else O[::-1]; n = len(O); return put(np.r_[np.c_[O, np.full(n, z0)], np.c_[O, np.full(n, z1)]], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, smooth=smooth)
def band(O, w, z0, z1, m):
    """A wall w thick standing round a shape"""
    O = np.asarray(O, float); a = np.sum(O[:, 0] * np.roll(O[:, 1], -1) - O[:, 1] * np.roll(O[:, 0], -1)); O = O if a > 0 else O[::-1]; T = np.roll(O, -1, 0) - np.roll(O, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); I = O + w * np.stack([-T[:, 1], T[:, 0]], 1); n = len(O); V = np.r_[np.c_[O, np.full(n, z0)], np.c_[O, np.full(n, z1)], np.c_[I, np.full(n, z0)], np.c_[I, np.full(n, z1)]]; j = lambda i: (i + 1) % n
    return put(V, [f for i in range(n) for f in ((i, j(i), n + j(i), n + i), (2 * n + j(i), 2 * n + i, 3 * n + i, 3 * n + j(i)), (n + i, n + j(i), 3 * n + j(i), 3 * n + i), (2 * n + i, 2 * n + j(i), j(i), i))], m, smooth=False)
def rrect(w, h, r, n=14): return np.concatenate([np.stack([sx * (w / 2 - r) + r * np.cos(q), sy * (h / 2 - r) + r * np.sin(q)], 1) for sx, sy, q in ((1, 1, np.linspace(0, .5, n)), (-1, 1, np.linspace(.5, 1, n)), (-1, -1, np.linspace(1, 1.5, n)), (1, -1, np.linspace(1.5, 2, n))) for q in [q * math.pi]])
def even(O, gap):
    """Places every gap metres round a shape, and which way it runs there"""
    O = np.r_[O, O[:1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; n = int(round(s[-1] / gap)); x = np.arange(n) * s[-1] / n; P = np.stack([np.interp(x, s, O[:, i]) for i in (0, 1)], 1); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); return P, T / np.linalg.norm(T, axis=1, keepdims=True)
def blocks(P, T, l, w, z0, z1, m, off=0):
    """Many little blocks at once"""
    V, F = [], []
    for (x, y), (a, b) in zip(P, T): k = len(V); V += [(x + a * i * l / 2 - b * (off + j * w / 2), y + b * i * l / 2 + a * (off + j * w / 2), z) for z in (z0, z1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(k + 3, k + 2, k + 1, k), (k + 4, k + 5, k + 6, k + 7)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)]
    return put(V, F, m, smooth=False)


# ---- clothes
def cloth(X, tex, mm=1., name="cloth"):
    """A simulated piece (2, nv, nu, 3) with its thickness map"""
    k = f"cloth_{tex}_{mm}"; m = bpy.data.materials.get(k)
    if m is None:
        m = M("org", 1., mm).copy(); m.name = k; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{xray.__file__.rsplit('/', 1)[0]}/out/cloth/{tex}.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; i.interpolation = "Cubic"; i.extension = "EXTEND"; e = next(n for n in t.nodes if n.type == "EMISSION"); was = e.inputs[1].links[0].from_socket; q = t.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; t.links.new(was, q.inputs[0]); z = t.nodes.new("ShaderNodeMath"); z.operation = "MULTIPLY"; z.inputs[1].default_value = 4.; t.links.new(i.outputs[0], z.inputs[0]); t.links.new(z.outputs[0], q.inputs[1]); t.links.new(q.outputs[0], e.inputs[1])
    _, nv, nu, _ = X.shape; idx = np.arange(2 * nv * nu).reshape(2, nv, nu); F, U = [], []; un = np.sin(np.linspace(-1, 1, nu) * np.pi / 2) * .35 + np.linspace(-1, 1, nu) * .65
    for k in (0, 1):
        a = np.stack([idx[k, :-1, :-1], idx[k, :-1, 1:], idx[k, 1:, 1:], idx[k, 1:, :-1]], -1).reshape(-1, 4); u, v = np.meshgrid((un + 1) / 4 + .5 * k, np.linspace(0, 1, nv)); g = np.stack([u, v], -1).reshape(-1, 2); a = a if k == 0 else a[:, ::-1]; F.append(a); U.append(g[a - k * nv * nu].reshape(-1, 2))
    return put(X.reshape(-1, 3), np.concatenate(F), m, np.concatenate(U), name)
def lining(tex, mm, z=.004):
    """The bottom of a case, .50 by .70, with its picture of how thick the cloth is"""
    m = M("org" if tex == "lining_his" else "gls", 1., mm).copy(); m.name = tex; n = m.node_tree; i = n.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{xray.__file__.rsplit('/', 1)[0]}/out/cloth/{tex}.png"); i.image.colorspace_settings.name = "Non-Color"; i.extension = "EXTEND"; e = next(q for q in n.nodes if q.type == "EMISSION"); was = e.inputs[1].links[0].from_socket; q = n.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 6.; r = n.nodes.new("ShaderNodeMath"); r.operation = "MULTIPLY"; n.links.new(i.outputs[0], q.inputs[0]); n.links.new(q.outputs[0], r.inputs[0]); n.links.new(was, r.inputs[1]); n.links.new(r.outputs[0], e.inputs[1])
    O = rrect(.496, .696, .024 if tex == "lining_his" else .060, 20); return put(np.c_[O, np.full(len(O), z)], [tuple(range(len(O)))], m, np.stack([O[:, 0] / .5 + .5, O[:, 1] / .7 + .5], 1), tex)
def skin(rad, mm=.42, wide=1.):
    """The lid of his case: hide, with everything that has happened to it"""
    m = M("org", 1., mm, "leather", 1.6); O = rrect(.496 * wide, .696 if wide == 1 else .724, rad, 20); put(np.c_[O, np.full(len(O), .1505)], [tuple(range(len(O)))], m); g = np.random.default_rng(12)
    for i in range(int(46 * wide)):
        x, y, a, l = g.uniform(-.23, .23) * wide, g.uniform(-.33, .33), g.normal(.9, .5), g.exponential(.022) + .006; n = 14; u = np.linspace(-.5, .5, n); b = g.normal(0, .12); P = np.stack([x + l * (u * math.cos(a) - b * u * u * math.sin(a)), y + l * (u * math.sin(a) + b * u * u * math.cos(a)), 0 * u + .151], 1); P = P[(np.abs(P[:, 0]) < .243 * wide) & (np.abs(P[:, 1]) < .343)]
        if len(P) > 3: rod(P, .00028 * g.uniform(.6, 1.7), M("org", 3.), 5)
def on(X, k, u, v):
    """Where on a piece: k 0 front 1 back, u -1 to 1 across, v 0 to 1 along"""
    _, nv, nu, _ = X.shape; un = np.sin(np.linspace(-1, 1, nu) * np.pi / 2) * .35 + np.linspace(-1, 1, nu) * .65; j = np.interp(u, un, np.arange(nu)); i = v * (nv - 1); a, b = min(int(i), nv - 2), min(int(j), nu - 2); p, q = i - a, j - b; A = X[k]; return A[a, b] * (1 - p) * (1 - q) + A[a + 1, b] * p * (1 - q) + A[a, b + 1] * (1 - p) * q + A[a + 1, b + 1] * p * q
def button(p, r=.0052):
    x, y, z = p; lathe_at = at(x, y, z + .001)
    with lathe_at: ring(0, 0, r * .86, r * .17, M("gls", 5.)); plate(arc(0, 0, r * .78, 0, 351, 40)[:, :2], -.0008, .0008, M("gls", 2.4)); [rod([(sx * r * .27, sy * r * .27, -.001), (sx * r * .27, sy * r * .27, .001)], r * .13, M("met", 1.6), 8) for sx in (-1, 1) for sy in (-1, 1)]


def shirt(arm=None, z=.03, keep=None):
    d = np.load(xray.__file__.rsplit("/", 1)[0] + "/out/cloth/shirt.npz"); B = d["body"]
    with at(0, 0, z): O = [cloth(B, "shirt_body", 1.), cloth(d["arm"] if arm is None else arm, "shirt_arm", 1.), cloth(d["arm2"], "shirt_arm", 1.)]
    A = d["arm"] if arm is None else arm
    with at(0, 0, z):
        for v in np.linspace(.07, .93, 7): button(on(B, 0, 0, v))
        for i, a in enumerate((A, d["arm2"])):
            p = on(a, 0, .45, .955)
            with held("cuff", *(np.array([0, 0, z]) + p)) as e: button((0, 0, 0), .0045)
            if keep is not None and i == 0: keep.update(arm=O[1], body=O[0], arm2=O[2], cuff=e)
        # the collar: a band, and two points folded over it
        for s in (-1, 1):
            leaf = np.array([(.004, .206), (.030, .150), (.062, .178), (.072, .214), (.058, .236), (.030, .226)]) * [s, 1]; plate(np.concatenate([np.linspace(leaf[i], leaf[(i + 1) % 6], 12, endpoint=False) for i in range(6)]), .040, .0412, M("org", 2.6)); P, T = even(leaf * [.93, 1] + [0, .0006], .0032); blocks(P[(P[:, 1] < .222)], T[(P[:, 1] < .222)], .002, .0008, .0416, .0428, M("org", 7.)); rod([(s * .018, .196, .042), (s * .034, .160, .042)], .0016, M("gls", 2.6), 8)  # a stay in each point
        rod(curve([(-.056, .234, .03), (-.03, .215, .045), (0, .206, .05), (.03, .215, .045), (.056, .234, .03)], 40), .0024, M("org", 1.6), 8); rod(curve([(-.056, .234, .03), (0, .250, .012), (.056, .234, .03)], 40), .0024, M("org", 1.6), 8)
        P = on(B, 0, .60, .70); fountain_pen(P[0] - .006, P[1] + .022, .05, -4)


def dress(z=.03, keep=None):
    B, K = (next(iter(np.load(xray.__file__.rsplit("/", 1)[0] + f"/out/cloth/dress_{n}.npz").values())) for n in ("body", "skirt"))
    with at(0, 0, z):
        cloth(B, "dress_body", 1.05); k_ = cloth(K, "dress_skirt", .85); keep is not None and keep.update(skirt=k_, K=K)
        P = np.array([on(B, 1, 0, v) for v in np.linspace(.985, .02, 60)] + [on(K, 1, 0, v) for v in np.linspace(.01, .34, 34)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; n = int(s[-1] / .0025); x = np.arange(n) * s[-1] / n; Q = np.stack([np.interp(x, s, P[:, i]) for i in (0, 1)], 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for side in (0, 1): blocks(Q[side::2], T[side::2], .0017, .0034, .004, .006, M("met", 3.4), .0012 * (1 if side else -1))
        rod([(Q[0, 0], Q[0, 1] - .004, .006), (Q[0, 0], Q[0, 1] - .019, .006)], .0021, STEEL(), 10); ring(Q[0, 0], Q[0, 1] - .0245, .0040, .0011, STEEL(), .006)
        for s in (-1, 1):  # straps up to the hanger, each with its slider
            a, b = on(B, 0, s * .62, .99), (s * .052, .196, .02); C = curve([a, (s * .055, .174, .035), b, (s * .051, .172, .006), on(B, 1, s * .62, .99)], 40); [rod(C + [o, 0, 0], .0011, M("org", 5.), 6) for o in (-.0032, -.0011, .0011, .0032)]; plate(rrect(.0125, .0085, .002) + [s * .0535, .166], .034, .0355, STEEL())


def hanger(kind, y=.205, w=.13, z=.05):
    """The hook is the only head either of them has"""
    hook = np.concatenate([[(0, y + .008, z), (0, y + .030, z)], arc(.0, y + .056, .0165, -90, 180, 34, z) * [1, 1, 1], [(-.0165, y + .052, z)]]); rod(curve(hook, 80), .0017, STEEL(), 10)
    if kind == "wood": up = np.array([(-w, y - .040), (-w * .93, y - .026), (-w * .5, y - .004), (0, y + .012), (w * .5, y - .004), (w * .93, y - .026), (w, y - .040)]); dn = np.array([(w * .96, y - .052), (w * .5, y - .024), (0, y - .010), (-w * .5, y - .024), (-w * .96, y - .052)]); plate(np.r_[curve(up, 50), curve(dn, 50)], z - .007, z + .007, M("org", .34)); [rod([(s * w * .5, y - .02, z), (s * w * .5, y - .006, z)], .0011, STEEL(), 8) for s in (-1, 1)]
    else: rod(curve([(0, y + .010, z), (.018, y + .002, z), (w * .55, y - .026, z), (w * .97, y - .052, z), (w, y - .060, z), (w * .94, y - .066, z), (0, y - .067, z), (-w * .94, y - .066, z), (-w, y - .060, z), (-w * .97, y - .052, z), (-w * .55, y - .026, z), (-.018, y + .002, z)], 160, True), .0014, STEEL(), 10, close=True); rod([(math.cos(t) * .003, y + .010 + t * .0009, z + math.sin(t) * .003) for t in np.linspace(0, 22, 120)], .0012, STEEL(), 8)


# ---- shoes, lying on their sides: the sole edge on, so it burns
def shoe(L, sole, top, wide, m, heel=None, nails=0, eyelets=0, shank=True, thick=.004, open_=(.05, .42)):
    """x heel to toe. sole(s), top(s), wide(s), s 0 to 1"""
    n, k = 70, 28; s = np.linspace(0, 1, n); q = np.linspace(-.5, .5, k) * math.pi * 1.0; V = np.zeros((n, k, 3)); lo, hi, w = sole(s), top(s), wide(s); hi = np.maximum(hi, lo + .0015)
    a = np.linspace(-1, 1, k)
    for i in range(n): V[i, :, 0] = s[i] * L; V[i, :, 2] = w[i] * np.sign(a) * (1 - np.abs(1 - 2 * np.abs(np.abs(a) - .5)) ** 2.6 * 0 - (1 - np.minimum(1, (1 - np.abs(a)) / .55) ** .5) * 0) * np.minimum(1, np.abs(a) / .55) ** .55; V[i, :, 1] = lo[i] + (hi[i] - lo[i]) * (1 - np.abs(np.clip((np.abs(a) - .0) / 1., 0, 1)) ** 2.4 * 1.0)
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1) if not (open_[0] < s[i] < open_[1] and .30 * k < j < .66 * k)]; put(V.reshape(-1, 3), F, m)
    W = w; V = []; [V.extend([(x * L, y - thick, -b), (x * L, y - thick, b), (x * L, y, b), (x * L, y, -b)]) for x, y, b in zip(s, lo, W * 1.06)]; F = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(4 * (n - 1) + j for j in range(4))]; put(V, [f[::-1] for f in F], M("org", .17), smooth=False)
    if shank: j = np.linspace(.10, .60, 24); [rod(np.stack([j * L, np.interp(j, s, lo) + .001, j * 0 + o], 1), .0011, STEEL(), 8) for o in (-.003, 0, .003)]
    if heel: heel()
    if nails: [rod([(L * (.03 + .19 * i / (nails - 1)), sole(0.) - .0165, o), (L * (.03 + .19 * i / (nails - 1)), sole(0.) + .001, o)], .0007, STEEL(), 6) for i in range(nails) for o in (-.012, .012)]
    for i in range(eyelets):
        x = .40 + .034 * i; y = np.interp(x, s, hi) - .0035 - .001 * i
        with at(x * L, y, .012 + .001 * i, tip=35): ring(0, 0, .0021, .0007, STEEL(), n=20)
        with at(x * L, y, -.012 - .001 * i, tip=-35): ring(0, 0, .0021, .0007, STEEL(), n=20)
        rod(curve([(x * L, y, .013), (x * L + .003, y + .006, 0), (x * L + .006, y - .001, -.013)], 14), .0011, M("org", 2.6), 6)
C = lambda *p: (lambda s: __import__("scipy.interpolate", fromlist=["x"]).PchipInterpolator(*np.array(p).T)(np.clip(s, 0, 1)))


def brogue():
    L = .182; so = C((0, .020), (.25, .020), (.42, .0215), (.70, .0065), (.85, .0055), (1, .011)); shoe(L, so, C((0, .070), (.06, .078), (.25, .074), (.40, .083), (.52, .071), (.68, .050), (.86, .038), (.96, .028), (1, .014)), C((0, .010), (.05, .021), (.2, .024), (.45, .025), (.7, .034), (.86, .030), (.96, .017), (1, .003)), LEATHER(1.9), nails=6, eyelets=5)
    [plate([(0.002, .016 - .0045 * i - .0042), (L * .27 - .001 * i, .016 - .0045 * i - .0042), (L * .275 - .001 * i, .016 - .0045 * i), (0, .016 - .0045 * i)], -.022, .022, M("org", .16 + .05 * (i == 3))) for i in range(4)]  # the heel, in lifts
    # the toe cap: a line of punched holes, and two rows of stitching
    for r in (0, 1): rod(curve([(L * (.735 + .02 * r), .044 - .002 * r, .0), (L * (.715 + .02 * r), .032, .026), (L * (.70 + .02 * r), .010, .034)], 30), .0008, M("org", 6.), 6)
    for i in range(17):
        for r, f in ((.0021, .0), (.0010, .5)): s = (i + f) / 17; x = L * (.700 - .030 * math.sin(s * math.pi * 3) ** 2); ring(x - .004, .012 + .033 * s, r * .62, .00035, M("org", 9.), .026 - .012 * s, 12)
    for x0, y0, x1, y1 in ((.05, .024, .30, .026), (.30, .026, .43, .066), (.012, .040, .13, .070)): P = np.stack([np.linspace(x0, x1, 26) * L, np.linspace(y0, y1, 26)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); [blocks(P[::1], T[::1], .0010, .0005, .024, .026, M("org", 9.), o) for o in (0, .0016)]
    s = np.linspace(.0, .98, 56); P = np.stack([s * L, so(s) - .0020], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); blocks(P, T, .0016, .0009, .030, .036, M("org", 6.))  # the welt
def stiletto():
    L = .150; so = C((0, .076), (.14, .076), (.30, .064), (.55, .022), (.72, .0045), (.90, .0035), (1, .006))
    def heel(): rod(curve([(.016, .076, 0), (.013, .058, 0), (.008, .030, 0), (.0055, .003, 0)], 30), np.interp(np.linspace(0, 1, 30), [0, .22, .6, 1], [.0155, .0085, .0048, .0040]), M("org", .55), 14); rod([(.014, .073, 0), (.0062, .0045, 0)], .0016, STEEL(), 8); rod([(.0056, .004, 0), (.0054, 0, 0)], .0043, STEEL(), 12)
    shoe(L, so, C((0, .108), (.05, .114), (.16, .106), (.34, .078), (.56, .031), (.72, .019), (.86, .021), (.95, .016), (1, .007)), C((0, .006), (.05, .015), (.2, .017), (.45, .016), (.72, .026), (.88, .021), (.97, .009), (1, .001)), LEATHER(1.7), heel, thick=.0028, open_=(.07, .70))
    rod(curve([(.004, .104, .013), (.022, .118, .022), (.046, .116, .014), (.052, .112, 0), (.046, .116, -.014), (.022, .118, -.022), (.004, .104, -.013)], 60), .0014, M("org", 2.4), 8); ring(.030, .1185, .0036, .0009, STEEL(), .020, 24)


# ---- small things
def fountain_pen(x, y, z=0, turn=0):
    with at(x, y, z, turn): lathe([(0, .066), (.0030, .065), (.0046, .058), (.0050, .02), (.0050, 0), (.0046, -.03), (.0030, -.046), (0, -.047)], M("gls", 1.1), 20); rod([(.0056, .054, .002), (.0066, .050, .002), (.0066, .016, .002)], .0011, STEEL(), 8); plate([(-.0026, -.026), (.0026, -.026), (.0024, -.036), (0, -.046), (-.0024, -.036)], -.0006, .0006, M("met", 9.)); lathe([(.0051, .001), (.0056, .001), (.0056, .004), (.0051, .004)], M("met", 2.2, 1.), 20)
def gear(r, teeth, m, z0, z1, spokes=5, hub=.18):
    e = .00022; q = np.linspace(0, TAU, teeth * 8, endpoint=False); R = r * (1 + .10 * np.clip(2.2 * np.sin(q * teeth), -1, 1)); O = np.stack([R * np.cos(q), R * np.sin(q)], 1); I = .74 * r * np.stack([np.cos(q), np.sin(q)], 1); n = len(q); V = np.concatenate([np.c_[A, np.full(n, z)] for A in (O, I) for z in (z0, z1)]); j = lambda i: (i + 1) % n; put(V, [f for i in range(n) for f in ((i, j(i), n + j(i), n + i), (2 * n + j(i), 2 * n + i, 3 * n + i, 3 * n + j(i)), (n + i, n + j(i), 3 * n + j(i), 3 * n + i), (2 * n + i, 2 * n + j(i), j(i), i))], m, smooth=False); plate(arc(0, 0, r * hub, 0, 350, 24)[:, :2], z0 - e, z1 + e, m); [rod([(r * hub * .8 * math.cos(a), r * hub * .8 * math.sin(a), (z0 + z1) / 2), (r * .8 * math.cos(a), r * .8 * math.sin(a), (z0 + z1) / 2)], r * .05, m, 8) for a in np.arange(spokes) * TAU / spokes]
def alarm_clock(hour=10.16):
    """Two bells, and all of the works"""
    r = .043; lathe([(r, -.016), (r, .016)], M("met", 2.2, 1.1), 72, "z"); ring(0, 0, r, .0022, STEEL(), .016); ring(0, 0, r, .0018, STEEL(), -.016); g = M("met", 2.6)
    for x, y, q, n, z, sp in ((-.006, .004, .0195, 40, 0, 5), (.0165, -.010, .0105, 24, .004, 4), (-.017, -.019, .0088, 20, .003, 4), (.018, .015, .0078, 18, -.004, 4), (-.024, .012, .0055, 12, .005, 3)):
        with held("gear", x, y, z, x * 9000) as e: gear(q, n, g, -.0009, .0009, sp); TICK.append((e, (1 if x == -.006 else -1) * 40 / n))
    t = np.linspace(0, TAU * 5.5, 300); rod(np.stack([.013 + (.0016 + .0016 * t / TAU) * np.cos(t), .001 + (.0016 + .0016 * t / TAU) * np.sin(t), 0 * t - .009], 1), .0004, STEEL(), 5)
    for h, l, w, v in ((hour / 12, .022, .0016, 0), (hour % 1, .032, .0011, 0), (.55, .035, .0005, -1.)):
        with held("hand") as e: a = math.pi / 2 - h * TAU; rod([(-.006 * math.cos(a), -.006 * math.sin(a), .013), (l * math.cos(a), l * math.sin(a), .013)], w, STEEL(), 8); v and TICK.append((e, v))
    [rod([(.0375 * math.cos(a), .0375 * math.sin(a), .012), (.0405 * math.cos(a), .0405 * math.sin(a), .012)], .0009, STEEL(), 6) for a in np.arange(12) * TAU / 12]
    for s in (-1, 1):
        with at(s * .026, .046, 0, turn=-s * 30): lathe([(0, .0205), (.008, .0195), (.0145, .015), (.0180, .007), (.0188, 0)], M("met", 2.2, 1.3), 40); rod([(0, -.006, 0), (0, .023, 0)], .0013, STEEL(), 8); rod([(0, .022, 0), (0, .025, 0)], .003, STEEL(), 10)
        rod([(s * .022, -.037, 0), (s * .031, -.054, 0)], [.0034, .0024], STEEL(), 10)
    rod([(0, .040, 0), (0, .062, 0)], .0012, STEEL(), 8); rod([(-.006, .064, 0), (.006, .064, 0)], .0034, STEEL(), 12); rod(arc(0, .058, .021, 25, 155, 30), .0014, STEEL(), 8)
def spectacles():
    for s in (-1, 1): ring(s * .027, 0, .0205, .0011, STEEL()); lathe_ = plate(arc(s * .027, 0, .0198, 0, 354, 60)[:, :2], -.0011, .0011, M("gls", 1.5)); rod(curve([(s * .048, .004, 0), (s * .053, .003, -.002), (s * .050, -.004, -.005), (s * .015, -.013, -.006), (-s * .032, -.018, -.006), (-s * .045, -.024, -.006)], 50), .0010, STEEL(), 8); ring(s * .0495, .004, .0016, .0008, STEEL(), 0, 16)
    rod(arc(0, -.001, .0078, 20, 160, 20), .0012, STEEL(), 8)
def umbrella(L=.60):
    """Rolled up: the ribs, the stretchers and the catch"""
    rod([(0, 0, 0), (0, L, 0)], .0026, M("met", 2.4), 12); rod([(0, -.030, 0), (0, .004, 0)], .0022, STEEL(), 10); J = np.concatenate([[(0, L - .012, 0), (0, L + .020, 0)], arc(.024, L + .042, .024, 180, -8, 30)]); rod(curve(J, 60), .0062, M("org", .75), 14); lathe([(.0070, L - .014), (.0074, L - .012), (.0074, L + .002), (.0070, L + .004)], M("met", 2.2, 1.2), 24)
    top = .02; far = .72 * L + top
    for i in range(8):
        a = i * TAU / 8 + .2; c, s = math.cos(a), math.sin(a); P = curve([(.003 * c, top, .003 * s), (.0085 * c, top + .16, .0085 * s), (.0120 * c, .5 * L, .0120 * s), (.0075 * c, far, .0075 * s)], 40); rod(P, .0009, STEEL(), 6); rod([(.003 * c, .43 * L, .003 * s), (.0105 * c, .27 * L, .0105 * s)], .0008, STEEL(), 6); rod([(P[-1][0], far - .002, P[-1][2]), (P[-1][0], far + .006, P[-1][2])], .0016, STEEL(), 8)
    n, k = 60, 120; y = np.linspace(top - .004, far, n); q = np.linspace(0, TAU, k, endpoint=False); R = np.interp(y, [top - .004, .2, .5 * L, far - .03, far], [.004, .0125, .0175, .0155, .0125]); V = np.array([[(R[i] * (1 + .34 * math.cos(4 * a + 9 * y[i])) * math.cos(a), y[i] + .006 * math.cos(8 * a) * (i == n - 1), R[i] * (1 + .34 * math.cos(4 * a + 9 * y[i])) * math.sin(a)) for a in q] for i in range(n)]).reshape(-1, 3); put(V, [(i * k + (j + 1) % k, i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k) for i in range(n - 1) for j in range(k)], CLOTH(1.1)); lathe([(.0145, .47 * L), (.0205, .475 * L), (.0205, .50 * L), (.0145, .505 * L)], M("org", 1., 2.), 30)
def razor(): rod([(0, 0, 0), (0, .075, 0)], .0048, M("met", 2.2, 1.3), 16); [lathe([(.0047, h), (.0056, h + .0012), (.0047, h + .0024)], M("met", 2.2, 1.), 16) for h in np.arange(.006, .068, .0052)]; plate(rrect(.041, .011, .0045) + [0, .081], -.003, .003, M("met", 1.5)); [rod([(-.017 + .034 * i / 9, .0752, .003), (-.017 + .034 * i / 9, .0868, .003)], .0004, STEEL(), 6) for i in range(10)]
def belt_coil(r=.031):
    t = np.linspace(TAU * 1.1, TAU * 5.4, 500); R = r * t / t[-1]; P = np.stack([R * np.cos(t), R * np.sin(t)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * .0013; plate(np.r_[P + N, (P - N)[::-1]], 0, .032, M("org", .34)); x, y = P[-1]
    with at(x + .002, y + .012): band(rrect(.030, .034, .006), .0032, .004, .010, STEEL()); rod([(-.013, 0, .010), (.013, -.002, .010)], .0016, STEEL(), 8)
def keys():
    ring(0, 0, .0125, .0011, STEEL())
    for a, l, h in ((-64, .036, .0085), (-100, .042, .0098), (-138, .031, .0075)):
        with at(.0125 * math.cos(math.radians(a)), .0125 * math.sin(math.radians(a)), -a * .00006, turn=a): band(arc(h, 0, h, 0, 351, 40)[:, :2], h * .55, -.0013, .0013, M("met", 4.)); n = 9; g = np.random.default_rng(int(-a)); b = [(2 * h - .0005, .0034), (2 * h + l, .0034), (2 * h + l + .003, 0)] + [(2 * h + l - (l - .006) * i / n, -.0034 + .0026 * g.random() * (i % 2)) for i in range(n + 1)] + [(2 * h - .001, -.0034)]; plate(b, -.001, .001, M("met", 5.))
def trumpet():
    """Standing on its bell. Real tubing: a leadpipe, a tuning slide, three valves and where each one sends the air"""
    b = BRASS(.55); f = lambda P, r, n=22: rod(P, r, b, n, cap=False); X = .034
    t = np.linspace(0, 1, 90); y = -.012 - .150 * t; r = .0058 + .0040 * t + .049 / (1 + 26 * (1 - t) ** 1.12) ** 1.05; r = np.minimum(r, .056); f(np.stack([t * 0 + X, y, t * 0], 1), r, 44); rod(np.stack([X + r[-1] * np.cos(np.linspace(0, TAU, 60, endpoint=False)), y[-1] + 0 * np.arange(60.), r[-1] * np.sin(np.linspace(0, TAU, 60, endpoint=False))], 1), .0012, STEEL(), 8, close=True)
    f(np.concatenate([[(X, -.012, 0), (X, .080, 0)], arc(X - .017 * 0 - .034, .110, .034, 0, 180, 40), [(-X, .080, 0), (-X, .02, 0), (-X, -.030, 0)]]) if False else curve([(X, -.012, 0), (X, .05, 0), (X, .118, 0), (X - .010, .140, 0), (0, .150, 0), (-X + .010, .140, 0), (-X, .118, 0), (-X, .04, 0), (-X, -.026, 0)], 120), .0058)
    f(curve([(-X, -.026, 0), (-X, -.066, 0), (-X - .006, -.082, 0), (-X - .017, -.088, 0), (-X - .028, -.082, 0), (-X - .034, -.066, 0), (-X - .034, 0, 0), (-X - .034, .12, 0), (-X - .034, .196, 0)], 120), np.linspace(.0060, .0046, 120)); lathe_m = at(-X - .034, .196, 0)
    with lathe_m: lathe([(.0042, -.012), (.0048, .010), (.0060, .026), (.0098, .034), (.0136, .038), (.0136, .041), (.0108, .042), (.0070, .036), (.0022, .028), (.0024, .012), (.0032, -.012)], M("met", 3.2, 1.7), 36)
    for i in range(3):
        y = -.012 + .027 * i
        with at(0, y, 0, turn=0):
            rod([(-.037, 0, 0), (.036, 0, 0)], .0098, M("met", 2.2, 1.2), 28, cap=False); [rod([(x, 0, 0), (x + .004 * np.sign(x), 0, 0)], .0112, M("met", 2.), 28) for x in (-.040, .036)]; rod([(-.024, 0, 0), (.020, 0, 0)], .0078, M("met", .30), 24); [rod([(x, 0, -.0082), (x + .004, 0, .0082)], .0034, M("met", 2.2, .8), 14, cap=False) for x in (-.016, -.004, .008)]
            rod([(.036, 0, 0), (.054, 0, 0)], .0021, STEEL(), 10); rod([(.054, 0, 0), (.0565, 0, 0)], .0080, M("met", 2.), 22); q = np.linspace(0, TAU * 8, 220); rod(np.stack([.0205 + .0125 * q / q[-1], .0052 * np.cos(q), .0052 * np.sin(q)], 1), .0005, STEEL(), 6)
    f(curve([(.004, .046, .0), (.004, .078, .0), (.0005, .090, 0), (-.006, .094, 0), (-.0125, .090, 0), (-.016, .078, 0), (-.016, .046, 0)], 60), .0046); f(curve([(-.012, -.018, 0), (-.012, -.040, 0), (-.007, -.050, 0), (0, -.052, 0), (.007, -.050, 0), (.012, -.040, 0), (.012, -.018, 0)], 60), .0046); [rod([(-X, h, 0), (X, h, 0)], .0021, STEEL(), 8) for h in (.100,)]; ring(-.068 + .034 * 0, .070, .0098, .0013, STEEL(), .006, 30)
    for x, y, w in ((X, -.004, .0072), (X, .052, .0070), (X, .112, .0070), (-X, .112, .0070), (-X, .030, .0072), (-X, -.030, .0072), (-2 * X, -.060, .0070), (-2 * X, .060, .0062), (-2 * X, .150, .0060)): lathe_ = [(w - .0010, -.005), (w, -.004), (w - .0006, 0), (w, .004), (w - .0010, .005)]; at_ = at(x, y, 0); at_.__enter__(); lathe(lathe_, M("met", 2.2, .9), 26); at_.__exit__()
    for h in (-.055, .085, .135): rod([(-2 * X, h, 0), (-X if h < .1 else -X - .004, h, 0)], .0015, STEEL(), 8); [ball(x, h, 0, .0030, .0030, .0030, M("met", 2.2), 12, 8) for x in (-2 * X + .006, -1.5 * X, -X - .006)]
    rod(curve([(X + .006, .016, .004), (X + .020, .020, .006), (X + .026, .034, .004), (X + .018, .044, 0)], 30), .0017, STEEL(), 8); rod([(-X - .017, -.088, 0), (-X - .017, -.099, 0)], .0028, STEEL(), 12); rod(curve([(-X - .017, -.099, .003), (-X - .004, -.101, .005), (-X + .012, -.092, .004)], 20), .0012, STEEL(), 6)
    for k in range(5): h = -.128 - .006 * k; w = .012 + .0036 * k; x = np.linspace(-1, 1, 60); rod(np.stack([X + w * x * .8, h + .0016 * np.sin(x * 14 + k) * (1 - x * x), 0 * x + .03], 1), .00035, M("met", 2.6), 5)  # the maker's scroll, cut into the bell
def pearls(P, n=64, r=.0038):
    C_ = curve(np.c_[P, np.zeros(len(P))], n, True); q = np.linspace(-1, 1, 11)
    for i, p in enumerate(C_):
        with at(*p): lathe([(r * (.75 + .35 * (i % 9 == 0)) * math.sqrt(max(0, 1 - a * a)), r * (.75 + .35 * (i % 9 == 0)) * a) for a in q], M("gls", 1.9), 14)
    rod(C_, .0004, M("met", 2.4), 5, close=True)
def perfume():
    band(rrect(.050, .058, .008), .0042, -.010, .010, M("gls", .62)); plate(rrect(.0415, .036, .005) + [0, -.0065], -.007, .007, M("gls", .34)); rod(curve([(0, .034, 0), (.001, .01, 0), (.006, -.021, 0)], 20), .0013, M("gls", 3.), 8); lathe([(.0085, .029), (.0085, .035), (.0062, .036), (.0062, .041)], M("met", 2.2, 1.6), 24); q = np.linspace(0, TAU * 5, 100); rod(np.stack([.0034 * np.cos(q), .026 + .008 * q / q[-1], .0034 * np.sin(q)], 1), .0005, STEEL(), 5); lathe([(0, .060), (.012, .059), (.0135, .054), (.0135, .042), (.011, .040), (0, .040)], M("gls", .9), 28)
def lipstick(): lathe([(0, 0), (.0082, 0), (.0082, .030), (.0074, .031), (.0074, .037)], M("met", 2.2, 1.2), 28); rod([(0, .012, 0), (0, .050, 0), (.0008, .056, 0)], [.0056, .0056, .0030], M("org", 1.1), 18); lathe([(.0090, .072), (.0090, .098), (0, .099)], M("met", 2.2, 1.2), 28)
def hairbrush():
    plate(np.concatenate([curve([(-.0065, -.085), (-.0055, -.03), (-.012, -.012), (-.024, .012), (-.026, .045), (-.018, .072), (0, .082)], 50), curve([(0, .082), (.018, .072), (.026, .045), (.024, .012), (.012, -.012), (.0055, -.03), (.0065, -.085)], 50)[1:]]), -.005, .004, M("org", .34)); [rod([(x, y, .003), (x * 1.06, y, .020)], .0010, STEEL(), 6) or rod([(x * 1.06, y, .020), (x * 1.06, y, .0215)], .0016, STEEL(), 8) for y in np.arange(.006, .074, .0082) for x in np.arange(-.018, .0181, .006) + .003 * (int(y * 1000 / 8.2) % 2) if (x / .021) ** 2 + ((y - .040) / .037) ** 2 < 1]


def comb(): plate(rrect(.108, .0085, .003) + [0, .011], -.002, .002, M("gls", 1.5)); [rod([(x, .009, 0), (x, -.010, 0)], [.0010, .0004], M("gls", 3.), 6) for x in np.r_[np.arange(-.050, 0, .0021), np.arange(.002, .051, .0032)]]
def coins():
    g = np.random.default_rng(8)
    for x, y, r in ((0, 0, .0105), (.017, -.010, .0085), (.006, .021, .0092)):
        with at(x, y, .002 * r / .01 + x * .1): plate(arc(0, 0, r, 0, 355, 72)[:, :2], -.0007, .0007, M("met", 4.4)); ring(0, 0, r * .93, .0005, STEEL(), .0009); q = np.linspace(0, TAU, 60, endpoint=False); R = r * (.42 + .13 * np.cos(3 * q + x * 900) + .08 * np.sin(5 * q)); plate(np.stack([R * np.cos(q), R * np.sin(q)], 1), .0009, .0014, M("met", 6.)); P, T = even(arc(0, 0, r * .75, 0, 350, 40)[:, :2], .0016); blocks(P, T, .0008, .0011, .0009, .0013, M("met", 6.))
def matches():
    """A book of them, some gone"""
    plate(rrect(.036, .044, .0015), -.004, -.0032, M("org", 1.6)); plate(rrect(.036, .012, .001) + [0, -.017], .003, .0036, M("org", 2.4)); blocks(np.array([(0, -.0165)]), np.array([(1., 0)]), .011, .0011, .0040, .0050, M("met", 5.))
    for i in range(10):
        if i in (6, 7): continue
        x = -.0153 + .0034 * i; rod([(x, -.020, 0), (x + .0004 * (i % 3 - 1), .013, .0)], .0011, M("org", 2.2), 6); lathe_at = at(x + .0004 * (i % 3 - 1), .0145, 0)
        with lathe_at: lathe([(0, -.003), (.0017, -.0015), (.0019, .0004), (0, .003)], M("gls", 5.), 10)
def hairpins(some=5):
    g = np.random.default_rng(3)
    for i, (x, y, a) in enumerate(((0, 0, 20), (.022, -.012, 75), (-.014, .024, -38), (.020, .020, 140), (-.024, -.010, 98))[:some]):
        with at(x, y, .002 * i, turn=a): z = np.linspace(-.022, .018, 40); rod(np.stack([z, .0012 + .0011 * np.sin((z + .012) * 620) * (z < .008) * (z > -.016), 0 * z], 1), .0009, M("met", 5.), 6); rod(np.concatenate([[(-.024, -.0016, 0), (.018, -.0012, 0)], arc(.018, 0, .0013, -80, 80, 8)]), .0009, M("met", 5.), 6)
def shell(r=.027):
    """A nautilus, cut by nothing: the rooms it has lived in"""
    w = lambda q: r * np.exp(.175 * (q - TAU * 2.6)); q = np.linspace(TAU * .35, TAU * 2.6, 400); O = np.stack([w(q) * np.cos(q), w(q) * np.sin(q)], 1); q2 = q[q > TAU * 1.35]; rod(O, np.interp(q, [q[0], q[-1]], [.0005, .0013]), M("gls", 2.8), 8)
    for a in np.arange(TAU * .55, TAU * 2.15, .30): b = a - TAU; u = np.linspace(0, 1, 14); R = w(b) * (1 - u) + w(a) * u; z = a - .55 * np.sin(np.pi * u) * (1 - .3 * u); rod(np.stack([R * np.cos(z), R * np.sin(z)], 1), .0005 + .0006 * (a / TAU / 2.4), M("gls", 2.6), 6)
    n, k = 160, 16; qq = np.linspace(TAU * .7, TAU * 2.6, n); V = np.array([[((w(a - TAU) * (1 - s) + w(a) * s) * math.cos(a), (w(a - TAU) * (1 - s) + w(a) * s) * math.sin(a), sg * .42 * w(a) * (1 - w(-TAU) / w(0)) * math.sqrt(max(0, 1 - (2 * s - 1) ** 2))) for s in np.linspace(0, 1, k)] for sg in (-1, 1) for a in qq]).reshape(-1, 3); put(V, [(o + i * k + j, o + i * k + j + 1, o + (i + 1) * k + j + 1, o + (i + 1) * k + j) for o in (0, n * k) for i in range(n - 1) for j in range(k - 1)], M("gls", 1., 1.0))
def scissors():
    for s in (-1, 1):
        with at(0, 0, .0016 * s, turn=s * 13): plate([(-.0042 * s, -.006), (.0040 * s, -.004), (.0034 * s, .02), (.0002 * s, .066), (-.0040 * s, .030)], -.0012, .0012, M("met", 3.4)); rod(curve([(0, -.004, 0), (-s * .002, -.018, 0), (-s * .0045, -.030, 0)], 16), .0026, M("met", 2.), 10); band(np.stack([-s * .0135 + .0105 * np.cos(np.linspace(0, TAU, 50, endpoint=False)), -.044 + .0150 * np.sin(np.linspace(0, TAU, 50, endpoint=False))], 1), .0030, -.0022, .0022, M("met", 2.))
    rod([(0, 0, -.004), (0, 0, .004)], .0030, STEEL(), 14)
def letter():
    """Folded in three, and folded again: read by how thick it is"""
    plate(rrect(.082, .050, .0008), 0, .0004, M("org", 2.2, None, "card")); plate([(-.041, .025), (.041, .025), (.004, -.004), (-.004, -.004)], .0010, .0014, M("org", 2.2, None, "card")); plate(rrect(.074, .040, .0005), .0020, .0026, M("org", 1.9, None, "card")); plate(rrect(.0125, .0150, .0004) + [.031, .014], .0032, .0035, M("org", 3.2)); g = np.random.default_rng(2)
    for r in range(5): x = -.032; P = []; [P.append((x + .0012 * i, .003 - .0055 * r + .0011 * math.sin(i * 1.9 + r) * g.uniform(.4, 1.3), .0040)) for i in range(int(g.uniform(34, 50)))]; rod(P, .00026, M("met", 1.6), 5)  # iron in the ink


def tiny_shoe():
    """Hers and his: a strap with a buckle, and it is as wide as it is long"""
    L = .078; so = C((0, .0065), (.4, .0070), (.75, .0062), (1, .0105)); shoe(L, so, C((0, .033), (.08, .036), (.28, .033), (.50, .029), (.72, .031), (.90, .025), (1, .013)), C((0, .008), (.06, .0145), (.3, .0165), (.7, .0225), (.9, .017), (1, .003)), LEATHER(1.7), shank=False, thick=.0042, open_=(.05, .55)); s_ = np.linspace(.01, .98, 40); P = np.stack([s_ * L, so(s_) - .0018], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); blocks(P, T, .0011, .0008, .018, .023, M("org", 6.))
    rod(curve([(L * .36, .026, .017), (L * .37, .038, .012), (L * .38, .042, 0), (L * .37, .038, -.012), (L * .36, .026, -.017)], 40), .0017, M("org", 2.6), 8)
    with at(L * .37, .032, .0165, tip=20): band(rrect(.0085, .0095, .0015), .0011, -.0006, .0006, STEEL()); rod([(0, -.004, 0), (0, .004, 0)], .0005, STEEL(), 6)
    for i in range(9): a = i / 8; ring(L * (.62 + .24 * a), .017 + .009 * math.sin(a * math.pi), .0011, .0003, M("org", 9.), .021, 10)


def ball(x, y, z, a, b, c, m, n=28, k=18): q = np.linspace(-math.pi / 2, math.pi / 2, k); V = [(x + a * math.cos(p) * math.cos(t), y + b * math.sin(p), z + c * math.cos(p) * math.sin(t)) for p in q for t in np.arange(n) * TAU / n]; return put(V, [(i * n + (j + 1) % n, i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n) for i in range(k - 1) for j in range(n)], m)
def bear():
    """Jointed: a disc and a pin at every shoulder and hip, straw inside, glass eyes, and a growler"""
    f = M("org", 1., 2.1, "leather", 1.5); g = np.random.default_rng(6); parts = ((0, 0, 0, .0215, .0255, .017), (0, .0375, .002, .0190, .0172, .0155), (-.0255, .008, .004, .0085, .0165, .0085), (.0255, .008, .004, .0085, .0165, .0085), (-.0135, -.0275, .006, .0105, .0155, .0105), (.0135, -.0275, .006, .0105, .0155, .0105), (-.0155, .0515, 0, .0072, .0072, .004), (.0155, .0515, 0, .0072, .0072, .004), (0, .0330, .016, .0085, .0068, .007))
    for p in parts: ball(*p, f)
    for x, y, z, a, b, c in parts[:6]:
        for _ in range(int(9 + a * 1500)): q = g.normal(size=3); q *= g.uniform(.2, .85) / np.linalg.norm(q); p = np.array([x, y, z]) + q * (a, b, c); e = g.normal(size=3) * .0042; rod([p - e, p + e * .2 + g.normal(size=3) * .0008, p + e], .00026, M("org", 6.), 5)
    for x, y in ((-.0190, .0155), (.0190, .0155), (-.0135, -.0190), (.0135, -.0190)):
        with at(x, y, .003, roll=62 if x > 0 else -62): plate(arc(0, 0, .0062, 0, 351, 30)[:, :2], -.0005, .0005, M("met", 4.)); rod([(0, 0, -.006), (0, 0, .006)], .0009, STEEL(), 8)
    for x in (-.0068, .0068): ball(x, .0415, .0155, .0021, .0021, .0021, M("gls", 7.), 14, 10); ring(x, .0415, .0026, .0004, STEEL(), .0155, 16)
    lathe([(.0072, -.009), (.0078, -.0075), (.0066, -.006), (.0078, -.0045), (.0066, -.003), (.0078, -.0015), (.0066, 0), (.0078, .0015), (.0066, .003), (.0074, .0045)], M("met", 2.2, .8), 24); rod([(0, .0345, .0228), (0, .0305, .0232)], .0006, M("org", 9.), 6)


# ---- the cases, .50 by .70
def tin(sx, sy, L, r, z):
    """A corner stamped out of tin: thin in the flat, three ridges pressed into it, the edge rolled over wire, six rivets, and forty years of knocks"""
    q = np.radians(np.linspace(0, 90, 24)); S = np.array([sx, sy]); out = np.stack([-r + r * np.cos(q), -r + r * np.sin(q)], 1); inn = lambda k: np.stack([-L + L * (1 - np.cos(q)) * k - (1 - k) * 0, -L * np.sin(q) * k - 0 * q], 1)
    K = np.concatenate([[(0, -L)], out, [(-L, 0)], inn(.62)[1:-1], [(-L * .38, -L * .62)]]); plate(K * S, z, z + .0010, M("met", .62, None, "brushed", 2.6)); wire = lambda P, w, mu=2.6: rod(np.c_[P * S, np.full(len(P), z)], w, M("met", mu), 8)
    wire(np.concatenate([[(-.0010, -L)], out * .97 - .0010, [(-L, -.0010)]]), .0011); e = np.concatenate([[(-L, 0)], inn(.62)[1:-1], [(-L * .38, -L * .62), (0, -L)]]); wire(e, .0010)
    for k in (.80, .62, .46): c = L * k; g = np.radians(np.linspace(4, 86, 40)); wire(np.stack([-c + c * .92 * np.sin(g) ** 1.0 - .002, -c + c * .92 * np.cos(g) - .002], 1), .00075, 1.7)
    for x, y in ((-.10, -.86), (-.86, -.10), (-.13, -.52), (-.52, -.13), (-.42, -.42), (-.17, -.17)): p = np.array([x, y]) * L * S; rod([(*p, z - .004), (*p, z + .004)], .0019, STEEL(), 12); ring(*p, .0030, .0005, M("met", 2.4), z, 20)
    g = np.random.default_rng(int(9 + sx + 3 * sy))
    for _ in range(7): c = g.uniform(-.8, -.1, 2) * L; a = g.uniform(0, 3.1); n = g.uniform(.003, .009); wire(np.array([c, c + n * np.array([math.cos(a), math.sin(a)])]), .00035, 2.)


def old_case():
    """Leather over board, tin corners, two locks, and a sleeve caught in it"""
    O = rrect(.50, .70, .026, 18); band(O, .0036, -.02, .15, M("org", .055)); band(rrect(.489, .689, .021, 18), .0022, .062, .067, M("org", 1.1)); P, T = even(rrect(.478, .678, .018, 18), .0068); blocks(P, T, .0040, .0011, .15, .152, M("org", 4.)); P, T = even(rrect(.462, .662, .014, 18), .0068); blocks(P, T, .0040, .0011, .15, .152, M("org", 4.)); P, T = even(rrect(.470, .670, .016, 18), .047); blocks(P, T, .0040, .0040, .148, .152, M("met", 2.4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            with at(sx * .25, sy * .35): tin(sx, sy, .066, .026, .149)
    for s in (-1, 1):
        with at(s * .145, .345): band(rrect(.040, .026, .004), .0022, .06, .066, M("met", 2.4)); plate(rrect(.016, .030, .004) + [0, .004], .066, .069, M("met", 2.4)); rod([(-.018, -.008, .066), (.018, -.008, .066)], .0019, STEEL(), 8); q = np.linspace(0, TAU * 5, 80); rod(np.stack([-.009 + .018 * q / q[-1], .0026 * np.cos(q) - .002, .0026 * np.sin(q) + .064], 1), .0006, STEEL(), 5)
    lining("lining_his", .62); skin(.022)
    rod(curve([(-.062, .352, .065), (-.058, .374, .065), (-.036, .386, .065), (0, .389, .065), (.036, .386, .065), (.058, .374, .065), (.062, .352, .065)], 60), .0072, M("org", .62), 16); [ring(s * .062, .352, .0085, .0019, STEEL(), .065, 30) for s in (-1, 1)]; rod(curve([(-.058, .374, .065), (0, .389, .065), (.058, .374, .065)], 40), .0016, STEEL(), 8)
def new_case():
    """A hard shell on wheels, with a zip all the way round"""
    O = rrect(.50, .70, .062, 26); band(O, .0030, -.02, .17, M("gls", .055)); band(rrect(.492, .692, .058, 26), .0016, .02, .13, M("gls", .06)); P, T = even(rrect(.486, .686, .055, 26), .0062)
    for k in (0, 1): blocks(P[k::2], T[k::2], .0036, .0064, .072, .0755, M("met", 1.9), .0022 * (1 if k else -1))
    band(rrect(.503, .703, .063, 26), .0009, .068, .079, M("org", .5)); band(rrect(.469, .669, .047, 26), .0009, .068, .079, M("org", .5))
    for x in (-.184, -.112, .112, .184): plate(rrect(.0046, .56, .0022) + [x, 0], .1702, .172, M("gls", .34))  # the ridges in the shell
    for s in (-1, 1):
        with at(s * .186, -.366, .03): rod([(-.0105, 0, 0), (.0105, 0, 0)], .0225, M("gls", .16), 40); rod([(-.0110, 0, 0), (.0110, 0, 0)], .0060, M("met", .7), 24); rod([(-.018, 0, 0), (.018, 0, 0)], .0019, STEEL(), 10); band(rrect(.046, .034, .006) + [0, .016], .0024, -.012, .012, M("gls", .5)); [rod([(-.006, .0105 * math.sin(a), .0105 * math.cos(a)), (.006, .0105 * math.sin(a), .0105 * math.cos(a))], .0021, STEEL(), 8) for a in np.arange(8) * TAU / 8]
    lining("lining_hers", .30)
    rod(curve([(-.058, .345, .02), (-.058, .368, .02), (-.050, .378, .02), (0, .380, .02), (.050, .378, .02), (.058, .368, .02), (.058, .345, .02)], 60), .0078, M("gls", .55), 16); [rod([(s * .058, .275, .02), (s * .058, .366, .02)], .0042, M("met", 2.2, 1.), 14, cap=False) for s in (-1, 1)]
    with at(-.243, .055, .085): band(rrect(.022, .056, .005), .0024, -.006, .006, M("met", .9)); [rod([(-.006, h, 0), (.006, h, 0)], .0062, M("met", .9), 18) for h in (-.014, 0, .014)]
def trunk():
    """One for both of them, .93 by .73: his corners and rivets, her net; the straps cross where the middle is"""
    O = rrect(.93, .73, .034, 20); band(O, .0038, -.02, .17, M("org", .05)); band(rrect(.917, .717, .029, 20), .0022, .072, .077, M("org", 1.1))
    for w, h, a in ((.906, .706, .026), (.890, .690, .022)): P, T = even(rrect(w, h, a, 20), .0068); blocks(P, T, .0040, .0011, .17, .172, M("org", 4.))
    P, T = even(rrect(.898, .698, .024, 20), .0467); blocks(P, T, .0042, .0042, .168, .172, M("met", 2.4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            with at(sx * .465, sy * .365): tin(sx, sy, .082, .034, .169)
    for x in (-.30, .30):
        with at(x, .361): band(rrect(.046, .030, .004), .0024, .07, .076, M("met", 2.4)); plate(rrect(.018, .034, .004) + [0, .004], .076, .079, M("met", 2.4)); rod([(-.020, -.009, .076), (.020, -.009, .076)], .0020, STEEL(), 8); q = np.linspace(0, TAU * 5, 80); rod(np.stack([-.010 + .020 * q / q[-1], .0028 * np.cos(q) - .002, .0028 * np.sin(q) + .074], 1), .0006, STEEL(), 5)
    H = [(-.074, .368, .075), (-.069, .390, .075), (-.044, .402, .075), (0, .405, .075), (.044, .402, .075), (.069, .390, .075), (.074, .368, .075)]; rod(curve(H, 60), .0078, M("org", .62), 16); rod(curve(H[1:-1], 40), .0017, STEEL(), 8); [ring(s * .074, .368, .0092, .0020, STEEL(), .075, 30) for s in (-1, 1)]
    with at(-.2305, 0, 0): lining("lining_his", .62)
    with at(.2305, 0, 0): lining("lining_hers", .30)
    skin(.032, .42, 1.86)
