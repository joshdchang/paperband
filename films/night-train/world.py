"""What goes by outside the window. Blender builds a place beside the line, lights it, and hands over what a woodcutter needs: how much light falls, where every point is, and which way the grain of each thing runs.

    ./blend.sh world.py PLACE OUT FIRST LAST [STEP]        -> OUT/PLACE/00012.exr, numbered in 24ths of a second from when the place is cut to

Metres. The line runs along x and we move along +x; y is away from us, z up; our eye is at (speed * t, 0, 0) and the rails are 2.2 m under it.
Every mesh carries `cut` (lines are cut along its whole numbers) and `run` (how far along the line we are); the ground's are worked out from where it is, in press.py."""
import sys, os, math, time, numpy as np, bpy
from mathutils import Vector, Matrix

bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; COL = S.collection; W, H = 1920, 1080
GROUND, LEAF, WOOD, STONE, WATER, WIRE, LAMP, ROOM, IRON, PAPER, MIST, EARTH, FIG = range(1, 14)  # what a thing is; press.py cuts each its own way
_L = np.random.default_rng(1).random((256, 256))
def vn(x, y): x = np.asarray(x, float); y = np.asarray(y, float); i = np.floor(x).astype(int); j = np.floor(y).astype(int); u = x - i; v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); g = lambda a, b: _L[a & 255, b & 255]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v - .5
fbm = lambda x, y, n=4: sum(vn(x * 2 ** k + 9 * k, y * 2 ** k) / 2 ** k for k in range(n))
step = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


# ---- things
def mat(what, tone=.7, glow=0., name=None):
    name = name or f"{what}_{tone}_{glow}"
    if name in D.materials: return D.materials[name]
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); L = n.links.new; new = lambda t: n.nodes.new("ShaderNode" + t)
    o = new("OutputMaterial"); d = new("BsdfDiffuse"); d.inputs[0].default_value = (tone,) * 3 + (1,); last = d.outputs[0]
    if glow: e = new("Emission"); e.inputs[1].default_value = glow; a = new("AddShader"); L(last, a.inputs[0]); L(e.outputs[0], a.inputs[1]); last = a.outputs[0]
    L(last, o.inputs[0]); a = new("Attribute"); a.attribute_name = "cut"; s = new("SeparateXYZ"); L(a.outputs["Vector"], s.inputs[0]); c = new("CombineXYZ"); L(s.outputs[0], c.inputs[0]); L(s.outputs[1], c.inputs[1]); c.inputs[2].default_value = what; v = new("OutputAOV"); v.aov_name = "cut"; L(c.outputs[0], v.inputs[0]); return m


def mesh(name, V, F, m, cut=None, run=None, smooth=True, link=True):
    V = np.asarray(V, float); me = D.meshes.new(name); me.from_pydata(V.tolist(), [], [tuple(int(i) for i in f) for f in F]); me.materials.append(m); a = me.attributes.new("cut", "FLOAT_VECTOR", "POINT"); q = np.zeros((len(V), 3), np.float32)
    if cut is not None: q[:, 0] = cut
    if run is not None: q[:, 1] = run
    a.data.foreach_set("vector", q.ravel()); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if not link: return me
    o = D.objects.new(name, me); COL.objects.link(o); return o
def put(me, at, s=1., turn=0., lean=(0, 0)): o = D.objects.new("o", me); o.location = at; o.scale = (s,) * 3 if np.isscalar(s) else s; o.rotation_euler = (*lean, turn); COL.objects.link(o); return o
def box(x0, x1, y0, y1, z0, z1, m, along="x", fine=.05):
    """grain runs along `along`; lines `fine` metres apart"""
    V = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; v = V[np.array(F).ravel()]; k = "xyz".index(along); a, b = [i for i in range(3) if i != k]
    return mesh("box", v, np.arange(24).reshape(6, 4), m, (v[:, a] + v[:, b]) / fine, v[:, k], smooth=False)
def tube(P, r, m, n=10, fine=6, ring=False):
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); V = []; C = []; R = []; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d = d / np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u)
        for k in range(n + 1): a = 2 * math.pi * k / n; V.append(p + (u * math.cos(a) + w * math.sin(a)) * r[i]); C.append(s[i] * fine if ring else k / n * fine * 2); R.append(k / n if ring else s[i])
    return V, [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(len(P) - 1) for k in range(n)], C, R
def rod(P, r, m, **k): V, F, C, R = tube(P, r, m, **k); return mesh("rod", V, F, m, C, R)
def join(parts):
    V, F, C, R = [], [], [], []
    for v, f, c, r in parts: n = len(V); V += list(v); F += [tuple(i + n for i in q) for q in f]; C += list(c); R += list(r)
    return V, F, C, R
def ball(c, r, k, rough=.35, n=22, squash=1.):
    """a clump of leaves: cut in curved strokes that run down and out from its top"""
    V, C, R = [], [], []; q = np.random.default_rng(k).uniform(0, 50, 2)
    for i in range(n + 1):
        for j in range(2 * n + 1): t, a = math.pi * i / n, math.pi * j / n; d = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t) * squash]); w = 1 + rough * 2 * fbm(q[0] + 1.6 * math.cos(a) * math.sin(t) + 2 * t, q[1] + 1.6 * math.sin(a) * math.sin(t), 3); V.append(np.asarray(c) + d * r * w); C.append(a * 9 + 2.2 * t); R.append(t * 1.6 * r + k)
    return V, [(i * (2 * n + 1) + j, (i + 1) * (2 * n + 1) + j, (i + 1) * (2 * n + 1) + j + 1, i * (2 * n + 1) + j + 1) for i in range(n) for j in range(2 * n)], C, R


# ---- what grows and stands beside a railway
_made = {}
def kind(name, k, make):
    if (name, k) not in _made: _made[name, k] = make(k)
    return _made[name, k]
def oak(k):  # one mesh of leaves on a short trunk, about 9 m
    q = np.random.default_rng(k + 5); crown = mesh("oak", *join([ball((q.normal(0, 1.6), q.normal(0, 1.2), 5.4 + q.normal(0, 1.1)), q.uniform(1.6, 2.7), k * 10 + i) for i in range(6)])[:2], mat(LEAF, .62), *join([ball((0, 0, 0), 1, k * 10 + i) for i in range(6)])[2:], link=False); return crown
def poplar(k): V, F, C, R = ball((0, 0, 7.2), 1.25, k + 70, .3, 26, 5.2); return mesh("poplar", V, F, mat(LEAF, .6), C, R, link=False)
def pine(k):
    q = np.random.default_rng(k + 50); V, F, C, R = [], [], [], []; tiers, tall = 15, 11.
    for t in range(tiers):
        u = t / (tiers - 1); z = 1.6 + (tall - 2.2) * u; rad = 2.3 * (1 - u) ** .85 + .14; n = 2 * int(q.integers(11, 15)); c = len(V); V.append((0, 0, z + 1.2 - .4 * u)); C.append(0); R.append(t * 3)
        for i in range(n + 1): a = 2 * math.pi * i / n + t; j = i % n; w = np.random.default_rng([k, t, j]).uniform(); r = rad * (.86 + .34 * w if j % 2 else .5 + .14 * w); V.append((r * math.cos(a), r * math.sin(a), z - (.5 * rad * .5 if j % 2 else -.06))); C.append(i * 1.5); R.append(t * 3 + 1.4)
        F += [(c, c + 1 + i, c + 2 + i) for i in range(n)]
        for i in range(n + 1): V.append((0, 0, z + 1.2 - .4 * u)); C.append(i * 1.5); R.append(t * 3)
        F = F[:-n] + [(c + n + 2 + i, c + 1 + i, c + 2 + i) for i in range(n)]
    return mesh("pine", V, F, mat(LEAF, .55), C, R, link=False)
def trunk(k):  # a tall bare pine, only the stem and some broken branches: 16 m
    q = np.random.default_rng(k + 90); z = np.linspace(-2, 16, 14); P = np.c_[np.cumsum(q.normal(0, .05, 14)), np.cumsum(q.normal(0, .05, 14)), z]; parts = [tube(P, np.linspace(.30, .13, 14) * q.uniform(.8, 1.25), None, 12, 5)]
    for _ in range(9): i = int(q.integers(5, 13)); a = q.uniform(0, 6.28); L = q.uniform(.4, 2.2); d = np.array([math.cos(a), math.sin(a), q.uniform(-.25, .3)]); parts.append(tube([P[i], P[i] + d * L * .5, P[i] + d * L + (0, 0, -.12 * L)], [.05, .035, .012], None, 6, 2))
    V, F, C, R = join(parts); return mesh("trunk", V, F, mat(WOOD, .5), C, R, link=False)
def bush(k): V, F, C, R = join([ball((x, 0, .5), .9 + .3 * math.sin(3 * x + k), 200 + k * 5 + i, .4, 12) for i, x in enumerate((-1.2, -.3, .7, 1.5))]); return mesh("bush", V, F, mat(LEAF, .5), C, R, link=False)
def cottage(x, y, z, turn=0., s=1., lit=True):
    E = D.objects.new("cottage", None); COL.objects.link(E); wall, roof = mat(STONE, .55), mat(WOOD, .42); A = [box(-4, 4, -2.5, 2.5, 0, 3, wall, "x", .3)]
    V = np.array([(-4.4, -3, 2.8), (4.4, -3, 2.8), (4.4, 0, 5.6), (-4.4, 0, 5.6), (-4.4, 3, 2.8), (4.4, 3, 2.8), (4.4, 0, 5.6), (-4.4, 0, 5.6)]); A.append(mesh("roof", V, [(0, 1, 2, 3), (5, 4, 7, 6)], roof, V[:, 0] * 3, V[:, 2], smooth=False)); A.append(mesh("gable", [(-4, -2.5, 3), (-4, 2.5, 3), (-4, 0, 5.4), (4, -2.5, 3), (4, 2.5, 3), (4, 0, 5.4)], [(0, 1, 2), (4, 3, 5)], wall, smooth=False)); A.append(box(2.2, 3, -.4, .4, 4.6, 6.8, wall, "z", .2))
    if lit: A += [box(a, a + .9, -2.56, -2.5, 1.1, 2.1, mat(LAMP, .1, 1.6)) for a in ((-2.6, 1.6) if lit is True else lit)]
    for o in A: o.parent = E
    E.location = (x, y, z); E.rotation_euler = (0, 0, turn); E.scale = (s,) * 3; return E


def ground(h, x0, x1, y0=3., y1=1100., nx=420, ny=170, what=GROUND, tone=.72):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.geomspace(y0, y1, ny), indexing="ij"); Y = Y; X = (X - (x0 + x1) / 2) * 1. + (x0 + x1) / 2; I = np.arange(nx * ny).reshape(nx, ny); return mesh("ground", np.c_[X.ravel(), Y.ravel(), h(X, Y).ravel()], np.c_[I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()], mat(what, tone))
def moon(d, power, soft=.6): l = D.lights.new("m", "SUN"); l.energy = power; l.angle = math.radians(soft); o = D.objects.new("m", l); COL.objects.link(o); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); return o
def lamp(at, power, size=.1): l = D.lights.new("l", "POINT"); l.energy = power; l.shadow_soft_size = size; o = D.objects.new("l", l); COL.objects.link(o); o.location = at; return o
def air(v): w = D.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (v, v, v, 1)
def wires(x0, x1, y=7.5, foot=-3.4, top=3.0, every=26., heads=(0, .42, .84)):
    m, i = mat(WOOD, .3), mat(WIRE, .5, .55)
    for k in range(int(x0 // every), int(x1 // every) + 2):
        x = k * every + 6; rod([(x, y, foot), (x, y, top)], .11, m, fine=3)
        for z in (heads[0], heads[2]): box(x - .05, x + .05, y - .9, y + .9, top - .25 - z, top - .13 - z, m)
        for j, z in enumerate(heads):
            for s in (-.8, .8): u = np.linspace(0, 1, 15); mesh("wire", *(lambda q: (q[0], q[1], i, q[2], q[3]))(tube(np.c_[x + u * every, np.full(15, y + s), top - .1 - z - 1.15 * 4 * u * (1 - u)], .012, None, 4)))
FOV = float(os.environ.get('FOV', 58))


# ---- places. Each returns how fast we go
def _land(x, y): far = step(60, 700, y); return -2.3 - 1.9 * step(4, 10, y) + 5. * step(20, 200, y) * fbm(x / 90., y / 70., 3) + far * (16 + 95 * (fbm(x / 420. + 3.1, y / 300. + .4, 4) + .16)) - 3 * step(12, 60, y)
def _farm(seed=3, dy=0.):
    q = np.random.default_rng(seed); ground(_land, -900, 1100)
    for k in range(9): x, y = q.uniform(-160, 420), q.uniform(45, 330); put(kind("oak", k % 4, oak), (x, y, float(_land(x, y)) - 1), q.uniform(.9, 1.5), q.uniform(0, 6))
    for k in range(90): t = q.uniform(-1, 1); x, y = [(60 + 260 * t, 95 + 40 * t), (150 + 30 * t, 160 + 110 * t), (-60 + 90 * t, 150 - 60 * t)][k % 3]; put(kind("bush", k % 4, bush), (x, y, float(_land(x, y)) - .2), q.uniform(.8, 1.7), q.uniform(-.4, .4))
    for k in range(9): x, y = 118 + 7 * k, 205 + 5 * k; put(kind("poplar", k % 3, poplar), (x, y, float(_land(x, y)) - 1), q.uniform(.9, 1.35), k)
    for x, y, a in ((58, 120, .3), (74, 131, -.5), (190, 250, .2)): cottage(x, y, float(_land(x, y)) - .2, a)
def fields(): _farm(); moon((-.42, -.80, -.42), 3.4); air(.03); wires(-60, 330); return lambda t: 13. * t
def dawn():
    """the same country in the morning, a long way further on: nothing between us and the place where the sun comes up"""
    global SHIFT
    SHIFT = .15; h = lambda x, y: -3.2 - 1.2 * step(4, 10, y) + 3. * step(30, 200, y) * fbm(x / 90. + 5, y / 70., 3) + step(200, 900, y) * (6 + 60 * (fbm(x / 420. + 7.7, y / 300. + 2.4, 4) + .10)); q = np.random.default_rng(12); ground(h, -900, 1100); moon((.03, -1., -.13), 3.6, 2.); air(.10)
    for k in range(7): x, y = q.uniform(-160, 330), q.uniform(60, 300); put(kind("oak", k % 4, oak), (x, y, float(h(x, y)) - 1), q.uniform(.8, 1.3), q.uniform(0, 6))
    for k in range(70): t = q.uniform(-1, 1); x, y = [(60 + 260 * t, 110 + 40 * t), (150 + 30 * t, 190 + 110 * t)][k % 2]; put(kind("bush", k % 4, bush), (x, y, float(h(x, y)) - .2), q.uniform(.8, 1.7), q.uniform(-.4, .4))
    cottage(152, 170, float(h(152, 170)) - .2, .3, lit=False); return lambda t: 9. * t
def woods():
    """bare stems with the moon in the mist behind them"""
    q = np.random.default_rng(5); h = lambda x, y: -1.5 + .9 * fbm(x / 7., y / 6., 3) - .012 * y; ground(h, -90, 180, 2.5, 110, 420, 150, EARTH, .6); moon((-.25, -.86, -.34), 3.2, 1.2); air(.02); at = []
    while len(at) < 330:
        x, y = q.uniform(-60, 150), 5.5 + 62 * q.uniform() ** 1.35
        if all((x - a) ** 2 + (y - b) ** 2 > 3.2 for a, b in at): at.append((x, y)); put(kind("trunk", len(at) % 9, trunk), (x, y, float(h(x, y))), (lambda s: (s, s, 1.))(q.uniform(.8, 1.5)), q.uniform(0, 6), (q.normal(0, .035), q.normal(0, .035)))
    for k in range(150): x, y = q.uniform(-30, 110), q.uniform(5, 40); put(kind("bush", k % 4, bush), (x, y, float(h(x, y)) - .35), q.uniform(.25, .6), q.uniform(0, 3))
    for k in range(26): x, y = q.uniform(-40, 130), q.uniform(24, 60); put(kind("pine", k % 6, pine), (x, y, float(h(x, y)) - .8), q.uniform(.35, .8), k)
    return lambda t: 6.2 * t
def river():
    """a girder bridge, the moon in the water, and one boat with a light in it"""
    h = lambda x, y: -11.5 + 22 * step(235, 330, y) * (.55 + fbm(x / 60., y / 50., 3)) + step(300, 900, y) * (20 + 90 * (fbm(x / 380. + 1.1, y / 300. + 5, 4) + .2)); ground(h, -900, 1000, 228, 1200, 420, 110); X, Y = np.meshgrid(np.linspace(-500, 600, 60), np.geomspace(3, 260, 60), indexing="ij"); I = np.arange(3600).reshape(60, 60); mesh("water", np.c_[X.ravel(), Y.ravel(), np.full(3600, -10.)], np.c_[I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()], mat(WATER, .5)); moon((-.30, -.84, -.36), 3.2); air(.03); q = np.random.default_rng(6)
    for k in range(120): x = q.uniform(-260, 330); y = q.uniform(262, 330); put(kind("oak", k % 4, oak) if k % 3 else kind("poplar", k % 3, poplar), (x, y, float(h(x, y)) - 1), q.uniform(.8, 1.7), k)
    m = mat(IRON, .35, name="iron")
    for k in range(-3, 10): x = k * 7.; rod([(x, 5.2, -3.), (x, 5.2, 3.6)], .13, m, fine=3); rod([(x, 5.25, -2.4), (x + 7, 5.25, 3.4)], .085, m, fine=3)
    rod([(-40, 5.2, -2.45), (90, 5.2, -2.45)], .16, m, fine=3); x, y, z = 17.5, 52., -10.; u = np.linspace(-1, 1, 15); V = [(x + 2.6 * a, y + b * .75 * (1 - a * a) ** .6, z + c + .45 * a * a) for a in u for b, c in ((-1, .75), (-.6, 0), (.6, 0), (1, .75))]
    mesh("boat", V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(14) for j in range(3)], mat(WOOD, .3), [i * 2. for i in range(60)], [a * 2 for a in u for _ in range(4)]); rod([(x - .9, y, z + .4), (x - .9, y, z + 2.2)], .05, mat(WOOD, .3)); box(x - 1.10, x - .70, y - .2, y + .2, z + 1.8, z + 2.35, mat(LAMP, .1, 1.6)); lamp((x - .9, y - .5, z + 2.1), 500, .1); return lambda t: 5. * t
def plate_(x, y, z, r, m, deep=.02, n=26): a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; V = [(x, y, z)] + [(x + r * f * math.cos(b), y + r * f * math.sin(b), z + d) for f, d in ((.6, 0.), (1., deep)) for b in a]; return mesh("dish", V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)], m, [0] + [b * 4 for _ in (0, 1) for b in a])
def turned(x, y, z, prof, m, n=22): a = np.linspace(0, 2 * math.pi, n + 1); return mesh("turned", [(x + r * math.cos(b), y + r * math.sin(b), z + h) for r, h in prof for b in a], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(len(prof) - 1) for j in range(n)], m, [h * 90 for r, h in prof for b in a], [b * .1 for _ in prof for b in a])
def house():
    """a kitchen so near the line that you could reach in: the lamp, the cloth, two places laid and one chair with nobody in it, in front of a door to a dark passage. Seen through its own window"""
    wall, inn, w, cl, dish, pan = mat(STONE, .34), mat(ROOM, .50, name="plaster"), mat(WOOD, .42), mat(PAPER, .95, name="cloth"), mat(PAPER, .85, name="dish"), mat(IRON, .25, name="pan"); y0, y1 = 2.15, 2.27; a, b, c, d = -1.02, 1.02, -.52, .56
    box(-3.4, a, y0, y1, -3, 2.2, wall, "x", .11); box(b, 3.0, y0, y1, -3, 2.2, wall, "x", .11); box(a, b, y0, y1, -3, c, wall, "x", .11); box(a, b, y0, y1, d, 2.2, wall, "x", .11)
    for q in ((a - .06, a + .02), (b - .02, b + .06)): box(*q, y0 - .03, y1, c, d, w, "z", .03)
    box(a - .1, b + .1, y0 - .10, y1, c - .06, c + .01, w, "x", .03); box(a - .06, b + .06, y0 - .03, y1, d - .02, d + .06, w, "x", .03); box(-2.62, -1.78, y0 - .02, y0, -1.4, .62, w, "z", .06); box(-2.68, -1.72, y0 - .03, y0 - .01, .62, .70, w, "x", .03); turned(-1.86, y0 - .06, -.42, [(.0, -.02), (.022, 0), (.0, .02)], dish)
    for s, x in ((1, a), (-1, b)): u = np.linspace(0, 1, 18); X = x + s * (.02 + .20 * u); Y = y1 + .03 + .018 * np.sin(u * 24); mesh("curtain", np.r_[np.c_[X, Y, np.full(18, d)], np.c_[x + s * (.02 + .15 * u), Y, np.full(18, c)]], [(i, i + 1, 19 + i, 18 + i) for i in range(17)], mat(PAPER, .55, name="curtain"), np.r_[u * 9, u * 9], np.r_[np.zeros(18), np.ones(18)])
    yb = 4.1; box(-1.9, -.98, yb, yb + .1, -1.3, 1.2, inn, "z", .10); box(-.18, 2.0, yb, yb + .1, -1.3, 1.2, inn, "z", .10); box(-.98, -.18, yb, yb + .1, .56, 1.2, inn, "z", .10); box(-1.05, -.98, yb - .03, yb, -1.3, .62, w, "z", .03); box(-.18, -.11, yb - .03, yb, -1.3, .62, w, "z", .03); box(-1.05, -.11, yb - .03, yb, .56, .63, w, "x", .03); box(-1.9, -1.88, y1, yb, -1.3, 1.2, inn, "y", .10); box(1.98, 2.0, y1, yb, -1.3, 1.2, inn, "y", .10); box(-1.9, 2, y1, yb, -1.32, -1.3, w, "y", .1); box(-1.9, 2, y1, yb, 1.0, 1.02, inn, "y", .1); box(-1.2, 0, 5.6, 5.7, -1.3, 1.2, mat(ROOM, .06, name="dark"), "z", .1)
    for z in (.18, .46): box(.55, 1.55, yb - .16, yb, z, z + .02, w, "x", .02)
    for k in range(5): x = .64 + .19 * k; o = plate_(0, 0, 0, .085, dish); o.location = (x, yb - .05, .29); o.rotation_euler = (math.radians(80), 0, 0); turned(x + .01, yb - .08, .48, [(.03, 0), (.045, .01), (.05, .07), (.046, .09)], dish) if k != 2 else turned(x, yb - .08, .48, [(.05, 0), (.07, .05), (.05, .11), (.02, .13), (.02, .16)], pan)
    ck = turned(0, 0, 0, [(.0, .03), (.10, .03), (.115, 0)], dish, 30); ck.rotation_euler = (math.radians(90), 0, 0); ck.location = (.26, yb - .03, .50); rod([(.26, yb - .07, .50), (.26, yb - .07, .57)], .005, pan); rod([(.26, yb - .07, .50), (.215, yb - .07, .47)], .006, pan)
    x0, x1, t0, t1, tz = -.92, .92, 2.58, 3.16, -.30; box(x0, x1, t0, t1, tz - .015, tz, cl, "x", .05); u = np.linspace(0, 1, 60); X = x0 + (x1 - x0) * u; mesh("hang", np.r_[np.c_[X, np.full(60, t0), np.full(60, tz)], np.c_[X, t0 - .025 - .02 * np.sin(u * 70), np.full(60, tz - .20)]], [(i, i + 1, 61 + i, 60 + i) for i in range(59)], cl, np.r_[u * 40, u * 40], np.r_[np.zeros(60), np.ones(60)])
    for x, y in ((-.47, 2.80), (.45, 2.86)): plate_(x, y, tz + .003, .13, dish); turned(x, y, tz + .006, [(.035, 0), (.075, .025), (.095, .06), (.088, .06), (.07, .03)], dish); rod([(x + .16, y - .07, tz + .005), (x + .17, y + .07, tz + .008)], .006, pan)
    turned(-.18, 2.84, tz, [(.03, 0), (.032, .10), (.028, .10)], dish); turned(.02, 2.98, tz, [(.06, 0), (.085, .05), (.08, .12), (.045, .17), (.05, .21)], pan); o = box(.10, .30, 2.68, 2.80, tz, tz + .075, mat(PAPER, .7, name="bread"), "y", .03); q = o.modifiers.new("b", "BEVEL"); q.width = .03; q.segments = 3
    for x in (-.47,):  # the empty chair
        for s in (-.17, .17): rod([(x + s, 3.34, -1.2), (x + s, 3.36, .06)], .016, w, n=8)
        for z in (.045, -.06, -.16): box(x - .18, x + .18, 3.34, 3.36, z - .028, z + .022, w, "x", .02)
    sh = turned(.12, 2.92, .30, [(.19, 0), (.17, .035), (.07, .115), (.02, .13)], mat(PAPER, .5, .25, name="shade")); rod([(.12, 2.92, .42), (.12, 2.92, 1.0)], .006, pan); turned(.12, 2.92, .27, [(.036 * math.sin(q), -.036 * math.cos(q)) for q in np.linspace(0, math.pi, 10)], mat(LAMP, .1, 1.6)); lamp((.12, 2.90, .235), 46., .03); lamp((.12, 2.86, .62), 13., .25)
    g = lambda x, y: -1.9 + .06 * fbm(x, y); ground(g, -60, 60, 1.4, 60, 200, 80, EARTH, .5); moon((.45, .62, -.55), .62); air(.03); q = np.random.default_rng(4)
    for k in range(-60, 60): x = k * .17; (abs(x + .2) > 3.35) and box(x, x + .10, 2.3, 2.325, -2, -.42 + .05 * math.sin(k * 2.3), mat(PAPER, .5, name="pale"), "z", .03)
    for x, y, s in ((-7, 8, 1.), (6.4, 7, .9), (11, 12, 1.2), (-13, 14, 1.3)): put(kind("oak", int(abs(x)) % 4, oak), (x, y, -3.4), s * .8, x)
    e = lambda u: u * u * (3 - 2 * u)
    def go(t):  # a signal holds us there, just long enough
        if t < 3.2: u = t / 3.2; return -4.3 * (1 - u) ** 2.2 - .03
        if t < 7.0: return -.03 + .06 * (t - 3.2) / 3.8
        return .03 + .016 * (t - 7) + .62 * (t - 7) ** 2.3
    return go
def other():
    """another train, going our way, a little faster and then not. Its windows are as wide as ours"""
    body, inn, w = mat(STONE, .30), mat(ROOM, .5, name="plaster"), mat(WOOD, .42); y0 = 1.75; P = 2.35; brass = mat(PAPER, .8, name="brass"); n0, n1 = -5, 5
    ar = lambda x, z0, z1, hw, r: [(x + u, z) for u, z in [(-hw, z0 + r), (-hw, z1 - r)] + [(-hw + r - r * math.cos(a), z1 - r + r * math.sin(a)) for a in np.linspace(.2, 1.4, 6)] + [(hw - r + r * math.sin(a), z1 - r + r * math.cos(a)) for a in np.linspace(.2, 1.4, 6)] + [(hw, z1 - r), (hw, z0 + r)] + [(hw - r + r * math.cos(a), z0 + r - r * math.sin(a)) for a in np.linspace(.2, 1.4, 6)] + [(-hw + r - r * math.sin(a), z0 + r - r * math.cos(a)) for a in np.linspace(.2, 1.4, 6)]]
    for k in range(n0, n1 + 1):  # the side, as a ring of wall round every window
        x = k * P; I_ = ar(x, -.52, .50, .94, .13); O_ = [(x + (P / 2 + .001) * np.sign(u - x) * min(1, abs(u - x) / .80), (-.72 if z < -.38 else .70 if z > .36 else z)) for u, z in I_]; n = len(I_); V = [(u, y0, z) for u, z in I_] + [(u, y0, z) for u, z in O_]; mesh("side", V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], body, [v[2] * 14 for v in V], [v[0] for v in V], smooth=False); rod([(u, y0 - .01, z) for u, z in I_ + I_[:1]], .016, brass, n=8); mesh("reveal", [(u, y, z) for y in (y0, y0 + .12) for u, z in I_], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], w, [i for i in range(2 * n)], smooth=False)
        box(x - P / 2 - .03, x - P / 2 + .03, y0 + .02, 3.3, -1.3, .28, mat(ROOM, .30, name="bench"), "z", .05); box(x + .02, x + .06, 3.24, 3.3, -1.3, .9, w, "z", .03)
        turned(x + .04, 3.16, .38, [(.10, 0), (.055, .15)], mat(PAPER, .5, .5, name="shade")); lamp((x + .04, 2.98, .42), 24., .05); lamp((x - .5, 2.3, .85), 5., .1)
    box(n0 * P - 2, n1 * P + 2, y0 - .02, y0 + .1, .70, 1.6, body, "x", .09); box(n0 * P - 2, n1 * P + 2, y0 - .02, y0 + .1, -2.4, -.72, body, "x", .09); box(n0 * P - 2, n1 * P + 2, y0 - .035, y0, -.80, -.76, brass, "x", .02); box(n0 * P - 2, n1 * P + 2, 3.3, 3.4, -1.3, 1.2, inn, "z", .07); box(n0 * P - 2, n1 * P + 2, y0, 3.4, 1.0, 1.05, inn, "x", .1); moon((.35, .75, -.35), .30); air(.02); ground(lambda x, y: -2.6 + 0 * x, -90, 90, 1.2, 1.7, 60, 8, EARTH, .4)
    def go(t):  # it slides up, keeps us company, and draws ahead
        if t < 3.: u = t / 3.; return 7.05 * (1 - u) ** 2. - .02
        if t < 6.6: return -.02 + .05 * (t - 3.) / 3.6
        return .03 + .014 * (t - 6.6) + .95 * (t - 6.6) ** 2.2
    return go
SHIFT = 0.
PLACES = dict(fields=fields, woods=woods, river=river, house=house, other=other, dawn=dawn)


def small(path):
    """what the press needs and no more: light, grain, run, distance, and what it is. For ground and water grain and run are where the place is, away from us and along the line"""
    import OpenEXR; c = {k.removeprefix("ViewLayer."): v.pixels for p in OpenEXR.File(path).parts for k, v in p.channels.items()}; q = c["cut"]; w = np.rint(q[..., 2]); g = (w == GROUND) | (w == EARTH) | (w == WATER); return np.stack([c["Combined"][..., 0], np.where(g, c["Position.Y"], q[..., 0]), np.where(g, c["Position.X"], q[..., 1]), np.minimum(c["Depth.Z"], 1e6), np.where(c["Depth.Z"] > 1e5, 0, np.rint(q[..., 2]))]).astype(np.float32)
if __name__ == "__main__":
    place, out, *n = sys.argv[1:]; a, b, st = (list(map(int, n)) + [1])[:3]; vl = S.view_layers[0]; v = vl.aovs.add(); v.name = "cut"; v.type = "COLOR"; vl.use_pass_position = True; vl.use_pass_z = True; vl.use_pass_normal = True
    go = PLACES[place](); T0 = float(os.environ.get('T0', 0)); c = D.cameras.new("c"); cam = D.objects.new("c", c); COL.objects.link(cam); S.camera = cam; c.angle = math.radians(FOV); c.clip_end = 5000; c.clip_start = .02; c.shift_y = SHIFT
    S.render.engine = "CYCLES"; y = S.cycles; y.samples = int(os.environ.get("SM", 10)); y.use_adaptive_sampling = False; y.use_denoising = bool(os.environ.get("DN")); y.denoiser = "OPENIMAGEDENOISE"; y.max_bounces = 1; y.diffuse_bounces = 0; y.glossy_bounces = 0; y.transparent_max_bounces = 4; y.pixel_filter_type = "BOX"; y.filter_width = 1.
    if os.environ.get("GPU"):
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = os.environ["GPU"]; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; y.device = "GPU"; print("on", [d.name for d in p.devices if d.use], flush=True)
    R = S.render; R.resolution_x, R.resolution_y = W, H; R.resolution_percentage = int(os.environ.get("PC", 100)); R.threads_mode = "FIXED"; R.threads = int(os.environ.get("TH", 6)); R.use_persistent_data = True; S.view_settings.view_transform = "Standard"; i = R.image_settings
    if hasattr(i, "media_type"): i.media_type = "MULTI_LAYER_IMAGE"
    i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "32"; i.exr_codec = "NONE"; os.makedirs(f"{out}/{place}", exist_ok=True)
    for k in range(a, b, st):
        f = f"{out}/{place}/{k:05d}.npy"
        if os.path.exists(f): continue
        t0 = time.time(); t = T0 + k / 24.; cam.location = (go(t), 0, 0); cam.rotation_euler = (math.pi / 2, 0, 0); R.filepath = f[:-4] + f".{os.getpid()}.exr"; bpy.ops.render.render(write_still=True); np.save(f[:-4] + ".tmp", small(R.filepath)); os.remove(R.filepath); os.replace(f[:-4] + ".tmp.npy", f); print("DREW", place, k, round(time.time() - t0, 1), flush=True)
