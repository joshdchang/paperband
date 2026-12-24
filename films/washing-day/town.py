"""The place: a white town on the sea at the end of an afternoon, and him in it.   ./blend.sh town.py TAKE FRAME OUT.png WIDTH SAMPLES [shot]      GPU=1 on the Mac"""
import sys, os, math, time, numpy as np, bpy, bmesh
from mathutils import Vector, noise as mn
HERE = os.path.dirname(os.path.abspath(__file__)); q = np.random.default_rng(12)
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)); D = bpy.data
WHITE, SHUT, DOOR, TILE, STONE, SEA = "#f6efe2", ["#1f5fae", "#f3ede0", "#f3ede0"], ["#1b4f9c", "#2b7fc4", "#f3ede0"], "#f0e6d6", "#efe6d6", "#1668b0"


def mat(name, col, rough=.8, bump=0., scale=3., vary=0., spec=.2):
    if name in D.materials: return D.materials[name]
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(col), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    if bump or vary:
        g = N.new("ShaderNodeNewGeometry"); t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6; L.new(g.outputs["Position"], t.inputs["Vector"])
        if bump: u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .05; L.new(t.outputs["Fac"], u.inputs["Height"]); L.new(u.outputs["Normal"], b.inputs["Normal"])
        if vary: t2 = N.new("ShaderNodeTexNoise"); t2.inputs["Scale"].default_value = scale * .22; t2.inputs["Detail"].default_value = 5; L.new(g.outputs["Position"], t2.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - vary; r.inputs[4].default_value = 1.; L.new(t2.outputs["Fac"], r.inputs[0]); h = N.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = (*lin(col), 1); L.new(r.outputs[0], h.inputs["Value"]); L.new(h.outputs[0], b.inputs["Base Color"])
    return m


class Heap:
    """boxes, tubes and domes gathered up, one object for each material"""
    def __init__(s): s.b = {}
    def of(s, m): return s.b.setdefault(m.name, bmesh.new())
    def box(s, m, lo, hi, soft=.0, turn=0., at=None):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1.); lo, hi = np.array(lo, float), np.array(hi, float)
        for v in b.verts: v.co = Vector((lo + hi) / 2 + np.array(v.co) * (hi - lo))
        if soft >= .03: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(soft, .45 * float((hi - lo).min())), segments=3 if soft > .05 else 1, affect="EDGES", profile=.5)
        s.put(m, b, turn, at if at is not None else (lo + hi) / 2)
    def put(s, m, b, turn=0., at=(0, 0, 0)):
        if m.name.startswith("plaster"):
            for _ in range(5):
                e = [e for e in b.edges if e.calc_length() > .9]
                if not e: break
                bmesh.ops.subdivide_edges(b, edges=e, cuts=1, use_grid_fill=True)
            for v in b.verts: x, y, z = v.co; v.co = Vector((x + .03 * math.sin(1.1 * z + .7 * y) + .015 * math.sin(2.3 * y + 1.9 * z + 1), y + .03 * math.sin(1.2 * z + .8 * x + 2) + .015 * math.sin(2.1 * x - 1.7 * z), z + .025 * math.sin(.9 * x + 1.1 * y) + .012 * math.sin(2.7 * x + 1.3 * y + 1)))
        if turn: c, n = math.cos(turn), math.sin(turn); [setattr(v, "co", Vector((at[0] + (v.co.x - at[0]) * c - (v.co.y - at[1]) * n, at[1] + (v.co.x - at[0]) * n + (v.co.y - at[1]) * c, v.co.z))) for v in b.verts]
        me = D.meshes.new("t"); b.to_mesh(me); b.free(); s.of(m).from_mesh(me); D.meshes.remove(me)
    def tube(s, m, a, b_, r, r2=None, n=10):
        b = bmesh.new(); a, b_ = Vector(a), Vector(b_); d = b_ - a; bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length); R = d.to_track_quat("Z", "Y").to_matrix(); [setattr(v, "co", R @ v.co + (a + b_) / 2) for v in b.verts]; s.put(m, b)
    def dome(s, m, c, r, tall=1., half=True, n=28):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=n, v_segments=n // 2, radius=r)
        if half: bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -.02 * r], context="VERTS")
        for v in b.verts: v.co = Vector((c[0] + v.co.x, c[1] + v.co.y, c[2] + v.co.z * tall))
        s.put(m, b)
    def done(s):
        for n, b in s.b.items(): me = D.meshes.new(n); b.to_mesh(me); b.free(); me.materials.append(D.materials[n]); o = D.objects.new(n, me); bpy.context.collection.objects.link(o); [setattr(p, "use_smooth", False) for p in me.polygons]; me.shade_auto_smooth(angle=math.radians(40)) if hasattr(me, "shade_auto_smooth") else None


W_ = lambda: mat("plaster" + str(i := int(q.integers(4))), ["#fbf7ee", "#f8f1e4", "#fdfaf4", "#f9f0e6"][i], .9, .5, 2.2, .07)
ROOFS = []
def roof_at(x, y): r = [z for a, b, c, d, z in ROOFS if a + .8 < x < b - .8 and c + .8 < y < d - .8]; return max(r) if r else None
def house(H, x0, x1, y0, y1, z0, z1, face, far=False):
    """face: which side looks at the street (+1: the wall at x1, -1: the wall at x0). Openings are holes in dark, with frames, shutters and sills in front"""
    ROOFS.append((x0, x1, y0, y1, z1)); w = W_(); H.box(w, (x0, y0, z0 - 3), (x1, y1, z1), .16); H.box(w, (x0 - .02, y0 - .02, z1 - .05), (x1 + .02, y0 + .26, z1 + .62), .1); H.box(w, (x0 - .02, y1 - .26, z1 - .05), (x1 + .02, y1 + .02, z1 + .62), .1); H.box(w, (x0 - .02, y0, z1 - .05), (x0 + .26, y1, z1 + .62), .1); H.box(w, (x1 - .26, y0, z1 - .05), (x1 + .02, y1, z1 + .62), .1)
    dark = mat("dark", "#14202e", .3); sc = SHUT[int(q.integers(len(SHUT)))] if q.random() < .8 else SHUT[0]; sh = mat("shut" + sc, sc, .55, .2, 9); fr = mat("frame", "#fffaf0", .6)
    fl_ = mat("floor%d" % int(q.integers(3)), ["#e3b98c", "#dcae86", "#e8c39b"][int(q.integers(3))], .9, .3, 5, .12); H.box(fl_, (x0 + .2, y0 + .2, z1 - .3), (x1 - .2, y1 - .2, z1 + .045))
    if not far and q.random() < .45 and x1 > -17:  # the stairs come up here
        a = x0 + .3 if q.random() < .5 else x1 - 2.1; e = y0 + .3 if q.random() < .5 else y1 - 2.3; H.box(w, (a, e, z1 - .1), (a + 1.8, e + 2., z1 + 2.2), .1); H.box(mat("hut", "#1f5fae", .55), (a - .02 if face < 0 else a + .5, e + .55, z1 + .05), (a + 1.82 if face < 0 else a + 1.3, e + 1.4, z1 + 1.85)); H.box(mat("hut", "#1f5fae", .55), (a + .5, e - .02, z1 + .05), (a + 1.3, e + 2.02, z1 + 1.85))
    walls = [("x", x1 if face > 0 else x0, face, y0, y1), ("y", y0, -1, x0, x1)]
    for ax, c, sg, a, b in walls:
        n = max(1, int((b - a) / 2.3)); fl = max(1, int((z1 - z0) / 2.9))
        for f in range(fl):
            for i in range(n):
                m = a + (b - a) * (i + .5) / n + q.normal(0, .12); door = f == 0 and ax == "x" and i == n // 2; ww, hh = (1.15, 2.25) if door else (.95, 1.35) if q.random() < .75 else (.6, .7); zz = z0 + f * 2.9 + (0 if door else 1.0 + q.normal(0, .06))
                if not door and q.random() < .14: continue
                def B(m_, u0, u1, v0, v1, d0, d1, soft=.015):
                    d0, d1 = sorted((c + sg * d0, c + sg * d1)); lo, hi = ((d0, u0, v0), (d1, u1, v1)) if ax == "x" else ((u0, d0, v0), (u1, d1, v1)); H.box(m_, lo, hi, soft)
                B(dark, m - ww / 2, m + ww / 2, zz, zz + hh, -.3, .012, 0); t = .09
                for u0, u1, v0, v1 in ((m - ww / 2 - t, m - ww / 2, zz, zz + hh), (m + ww / 2, m + ww / 2 + t, zz, zz + hh), (m - ww / 2 - t, m + ww / 2 + t, zz + hh, zz + hh + t)): B(fr, u0, u1, v0, v1, -.02, .07)
                if door: dc = DOOR[int(q.integers(len(DOOR)))]; dm = mat("door" + dc, dc, .5, .2, 9); B(dm, m - ww / 2, m + ww / 2, zz, zz + hh, 0, .035, .01); [B(dm, m + s * ww / 4 - ww * .19, m + s * ww / 4 + ww * .19, zz + v, zz + v + .85, .03, .06, .02) for s in (-1, 1) for v in (.2, 1.2)]; B(mat("step", STONE, .9, .4, 4), m - .9, m + .9, z0 - .2, z0 + .16, 0, .5, .03); continue
                B(mat("step", STONE, .9, .4, 4), m - ww / 2 - .15, m + ww / 2 + .15, zz - .1, zz, 0, .2, .02); B(fr, m - .025, m + .025, zz, zz + hh, 0, .03, .005); B(fr, m - ww / 2, m + ww / 2, zz + hh * .55, zz + hh * .55 + .04, 0, .03, .005)
                if ww > .7:
                    for s in (-1, 1):
                        u = m + s * (ww / 2 + t + ww * .26); B(sh, u - ww * .25, u + ww * .25, zz - .03, zz + hh + .03, .02, .06, .008)
                        for k in range(0 if far else 11): v = zz + .06 + k * (hh - .1) / 11; B(sh, u - ww * .19, u + ww * .19, v, v + .055, .055, .085, .004)
                if f > 0 and q.random() < .0: pot = mat("pot", TILE, .8, .3, 6); [B(pot, m + o - .13, m + o + .13, zz, zz + .22, .03, .2, .03) for o in (-.28, .05, .33)]; [bush(H, (c + sg * .12, m + o, zz + .36) if ax == "x" else (m + o, c + sg * .12, zz + .36), .2, q.random() < .7) for o in (-.28, .05, .33)]
    if q.random() < .55: x, y = q.uniform(x0 + 1, x1 - 1), q.uniform(y0 + 1, y1 - 1); H.box(w, (x - .35, y - .35, z1 - .1), (x + .35, y + .35, z1 + 1.3), .06); H.box(mat("tile", TILE, .8, .3, 5), (x - .45, y - .45, z1 + 1.3), (x + .45, y + .45, z1 + 1.42), .03)
    if q.random() < .0: x, y = q.uniform(x0 + 1.2, x1 - 1.2), q.uniform(y0 + 1.2, y1 - 1.2); H.tube(mat("tank", "#dfe6ea", .4), (x, y, z1 + .5), (x, y, z1 + 1.7), .55, n=24); [H.tube(mat("iron", "#2a2f38", .5), (x + a, y + b, z1), (x + a, y + b, z1 + .55), .03) for a in (-.35, .35) for b in (-.35, .35)]


def bush(H, c, r, flower=True):
    g = mat("leaf", "#3f7a3a", .8); f = mat("petal", "#e0245e", .7)
    for i in range(14): d = q.normal(0, .5, 3) * r; H.dome(g if i < 9 or not flower else f, np.array(c) + d, r * q.uniform(.28, .5), half=False, n=8)


def line_between(H, a, b, sag=.5, pegs=9):
    m = mat("rope", "#f3ead6", .8); P = [np.array(a) + (np.array(b) - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, 17)]; [H.tube(m, p, r, .014, n=6) for p, r in zip(P, P[1:])]
    for t in np.linspace(.12, .88, pegs): i = t * 16; p = P[int(i)] + (P[int(i) + 1] - P[int(i)]) * (i % 1); H.box(mat("peg", "#d9a45b", .7), p - (.012, .02, .07), p + (.012, .02, .05), .004)


SQUARE = (-19.5, -3.)  # where the houses stand back and you can see all of him
def town():
    H = Heap(); st = mat("street", "#e9dcc4", .95, .6, 1.6, .18)
    for sg in (-1, 1):  # the street he comes down
        y = -44.
        while y < 34:
            d = q.uniform(5, 8.5); w = q.uniform(6, 9); e = 3.7 + q.uniform(-.25, .7); z = q.choice([3.4, 6.2, 6.4, 3.6, 6.3]); z = min(z, q.choice([3.3, 3.5, 3.4, 3.2, 4.1])) if -32 < y < 12 else z
            a, b = sorted((sg * e, sg * (e + w)))
            if sg < 0 and y < SQUARE[1] and y + d > SQUARE[0]: y = SQUARE[1]; continue
            house(H, a, b, y, y + d - .15, 0., z + q.uniform(-.2, .3), -sg)
            if z > 5 and q.random() < .5 and not -34 < y < 14: c = sorted((sg * (e + 2.2), sg * (e + w))); house(H, c[0], c[1], y + .8, y + d - 1., z, z + 2.9, -sg)
            y += d + (q.uniform(.0, 1.8) if q.random() < .35 else 0)
    for row in range(1, 6):  # and the town going up the hill behind, away from the sea
        for sg in (-1, 1):
            y = -50.
            while y < 90:
                d, w = q.uniform(5, 9), q.uniform(6, 9); x = sg * (4 + row * 9.5 + q.uniform(-1, 1)); g = ground(x, y)
                if sg < 0 and row == 1 and y < SQUARE[1] and y + d > SQUARE[0]: y = SQUARE[1]; continue
                if g > -1.2: house(H, x - w / 2, x + w / 2, y, y + d - .2, g, g + (q.choice([3.2, 3.4, 6.1]) if sg > 0 or not -48 < y < 24 else q.choice([2.9, 3.2, 3.5])), -sg, not (sg < 0 and row < 4 and -40 < y < 16))
                y += d + q.uniform(0, 2.5)
    pv = mat("paving", "#f3e7d2", .9, .4, 3, .08); jt = mat("joint", "#d3bf9f", .95)
    for i, x in enumerate(np.arange(-18.4, 3.0, .78)):  # the square is paved, in rows, no two stones alike
        y = SQUARE[0] - 5. + (i % 2) * .4
        while y < SQUARE[1] + 4.: w_ = q.uniform(.65, 1.25); H.box(pv if q.random() < .8 else mat("paving2", "#e9d8bb", .9, .4, 3, .08), (x, y, ground(x, y) - .1), (x + .74, y + w_ - .04, max(ground(x + .8, y), ground(x, y)) + .05 + q.uniform(0, .015)), .03); y += w_
    ir = mat("iron", "#39424f", .5); bl_ = mat("hut", "#1f5fae", .55)
    for x, y in ((-8.2, -4.6), (-9.6, -6.6), (-7.6, -7.2), (-8.4, -17.4), (-9.8, -19.2)):  # tables for people who have gone in
        g = ground(x, y) + .05; H.tube(ir, (x, y, g), (x, y, g + .72), .035); H.tube(bl_, (x, y, g + .72), (x, y, g + .76), .42, n=24)
        for a in q.uniform(0, 6.28) + np.array([0, 2.1, 4.0]): c, n_ = math.cos(a), math.sin(a); X, Y = x + .8 * c, y + .8 * n_; H.box(bl_, (X - .2, Y - .2, g + .42), (X + .2, Y + .2, g + .46), 0, a); [H.tube(bl_, (X + i * .17, Y + j * .17, g), (X + i * .17, Y + j * .17, g + .43), .016, n=5) for i in (-1, 1) for j in (-1, 1)]; H.box(bl_, (X + .19 * c - .2 * abs(n_) - .015, Y + .19 * n_ - .2 * abs(c) - .015, g + .46), (X + .19 * c + .2 * abs(n_) + .015, Y + .19 * n_ + .2 * abs(c) + .015, g + .92))
    for y in np.arange(38, 100, 8.5):
        for x in (-6, 2, 10): g = ground(x, y); house(H, x - 3.6, x + 3.6, y, y + 7, g, g + q.choice([3.2, 5.8]), 1, True)
    # a church, up the hill
    cx, cy = -27, 52; g = ground(cx, cy); w = mat("plaster2", "#fdf9f1", .9, .35, 2.6, .1); bl = mat("blue", "#1d63b8", .45, .15, 3); H.box(w, (cx - 5, cy - 7, g - 3), (cx + 5, cy + 7, g + 7), .25); H.tube(w, (cx, cy, g + 6.8), (cx, cy, g + 9), 4.2, n=40); H.dome(bl, (cx, cy, g + 8.9), 4.3, 1.0, n=48); H.tube(w, (cx, cy, g + 13), (cx, cy, g + 14.4), .5, n=14); H.box(w, (cx + 5.5, cy - 7, g - 3), (cx + 8.5, cy - 4, g + 12), .15); H.dome(bl, (cx + 7, cy - 5.5, g + 12), 1.5, 1.1)
    for y, z in ((-30, 5.2), (-14, 5.7), (6, 5.6)): line_between(H, (-3.9, y, z), (3.9, y + 1.5, z + .2), .45)
    for _ in range(46):  # lines and poles on the roofs, all empty: the pegs are still there
        x, y = q.uniform(-34, -5), q.uniform(-38, 14); z = roof_at(x, y)
        if z is None: continue
        a = q.uniform(0, 3.1); d = np.array([math.cos(a), math.sin(a), 0]) * q.uniform(1.6, 2.6); c = np.array([x, y, z]); [H.tube(mat("pole", "#e9e2d2", .6), c + s * d, c + s * d + (0, 0, 2.0), .035) for s in (-1, 1)]; [line_between(H, c - d + (0, 0, 1.9 - k * .35), c + d + (0, 0, 1.9 - k * .35), .12, 6) for k in (0, 1)]
    for _ in range(26):
        x, y = q.uniform(-34, 12), q.uniform(-38, 24); z = roof_at(x, y)
        if z is None: continue
        ir = mat("iron", "#39424f", .5); H.tube(ir, (x, y, z), (x, y, z + 2.6), .018, n=5); [H.tube(ir, (x - w, y, z + h), (x + w, y, z + h), .01, n=4) for w, h in ((.5, 2.5), (.42, 2.3), (.34, 2.1), (.26, 1.9))]
    H.done()
    n = 160; X, Y = np.meshgrid(np.linspace(-90, 130, n), np.linspace(-60, 170, n)); Z = np.array([[ground(x, y) for x, y in zip(a, b)] for a, b in zip(X, Y)]) - .02; me = D.meshes.new("land"); me.from_pydata(np.c_[X.ravel(), Y.ravel(), Z.ravel()].tolist(), [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); me.materials.append(st); o = D.objects.new("land", me); bpy.context.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -9)); s = bpy.context.object; m = mat("sea", "#1586b8", .30, .6, .8, 0., .22); s.data.materials.append(m)
def ground(x, y):
    """flat where he walks, rising to the left and behind, falling to the sea on the right"""
    f = lambda a, b, v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (v - a) / (b - a)))); return 13 * f(12, 70, -x) + 11 * f(34, 120, y) * f(60, -10, x) - 12 * f(14, 60, x)


# ---- cloth
RAMP = ["#8f1030", "#c4162f", "#e8382f", "#fb6440", "#ff8f45", "#ffb94f", "#ffdb7d", "#fff0c9"]
def tile(kind, a, b, c):
    n = 256; y, x = np.mgrid[0:n, 0:n] / n; A, B, C = (np.array(lin(h)) for h in (a, b, c)); im = np.broadcast_to(A, (n, n, 3)).copy(); p = lambda m, col, k=1.: im.__setitem__(slice(None), im + (col - im) * (m * k)[..., None])
    if kind == "stripe": p(((x * 6) % 1 < .5).astype(float), B)
    if kind == "wide": p(((x * 2) % 1 < .5).astype(float), B)
    if kind == "pin": p(((x * 12) % 1 < .22).astype(float), B)
    if kind == "check": p(((x * 5) % 1 < .5) * .5 + ((y * 5) % 1 < .5) * .5, B)
    if kind == "dot": [p((((x * 5 + o) % 1 - .5) ** 2 + ((y * 5 + o) % 1 - .5) ** 2 < .05).astype(float), B) for o in (0, .5)]
    if kind == "flower":
        r = np.random.default_rng(5)
        for i in range(16):
            u, v = ((x - r.random() + .5) % 1 - .5), ((y - r.random() + .5) % 1 - .5); d, th = np.hypot(u, v), np.arctan2(v, u) + r.random() * 6; p((d < .055 * (1 + .35 * np.cos(5 * th))).astype(float), B); p((d < .018).astype(float), C)
    if kind == "band": p(((y * 2) % 1 < .12).astype(float), B); p((((y * 2) % 1 > .18) & ((y * 2) % 1 < .23)).astype(float), B)
    weave = .94 + .06 * np.sin(x * n * math.pi / 2) * np.sin(y * n * math.pi / 2); return np.dstack([im * weave[..., None], np.ones((n, n))]).astype(np.float32)
def cloth(kind, a, b, c, size):
    name = f"{kind}{a}{b}"
    if name in D.materials: return D.materials[name]
    I = D.images.new(name, 256, 256, float_buffer=True); I.colorspace_settings.name = "Linear Rec.709"; I.pixels.foreach_set(tile(kind, a, b, c).ravel()); I.pack(); m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b_ = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = I; uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size, 1 / size, 1); L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value = .85; b_.inputs["Specular IOR Level"].default_value = .1; b_.inputs["Sheen Weight"].default_value = .15
    tr = N.new("ShaderNodeBsdfTranslucent"); hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.25; hs.inputs["Value"].default_value = 1.; L.new(t.outputs[0], hs.inputs["Color"]); L.new(hs.outputs[0], tr.inputs[0]); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .62; L.new(b_.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"]); return m
class Him:
    def __init__(s, take):
        d = s.d = np.load(f"{HERE}/out/{take}.npz"); s.X = d["X"]; s.first = int(d["first"]) if "first" in d else 0; T, to = d["T"], d["to"]; r = np.random.default_rng(9); me = s.me = D.meshes.new("him"); n = len(d["uv"]); me.vertices.add(n); me.loops.add(3 * len(T)); me.polygons.add(len(T)); me.loops.foreach_set("vertex_index", T.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(T), 3)); mi = np.zeros(len(T), np.int32); slots = {}
        for g, (k, h) in enumerate(zip(d["kind"], d["rest"])):
            u = np.clip((h if h >= 0 else r.uniform(.25, .97)) + r.normal(0, .045), 0, .999) * (len(RAMP) - 1); i = int(u); col = RAMP[i + (r.random() < u - i)]; j = RAMP.index(col); other = r.choice(["#fff6e3", RAMP[max(0, j - 2)], RAMP[min(7, j + 2)], "#fff6e3"]); pat = r.choice(["plain", "plain", "plain", "stripe", "wide", "pin", "check", "dot", "flower", "band"]); x = r.random()
            if k in ("sheet",): pat, col = r.choice(["plain", "wide", "flower", "band"]), RAMP[min(7, j + int(r.integers(-1, 2)))]
            if x < .07: col, other = "#fff6e3", col
            elif x < .115: col, other = "#1d63b8", "#fff6e3"
            m = cloth(str(pat), col, str(other), "#ffdb7d", .75 if k != "sheet" else 1.3); slots.setdefault(m.name, len(slots)); mi[to[g]:to[g + 1]] = slots[m.name]
        [me.materials.append(D.materials[m]) for m in slots]; me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", np.ones(len(T), bool)); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", d["uv"][T.ravel()].ravel()); me.update(calc_edges=True); s.o = D.objects.new("him", me); bpy.context.collection.objects.link(s.o); s.balls = None; int(os.environ.get("SUB", 0)) and setattr(s.o.modifiers.new("s", "SUBSURF"), "render_levels", 1)
    def lines(s, f):
        if not hasattr(s, "cv"):
            s.cv = D.curves.new("ropes", "CURVE"); s.cv.dimensions = "3D"; s.cv.bevel_depth = .02; s.cv.materials.append(mat("rope", "#f3ead6", .8)); bpy.context.collection.objects.link(D.objects.new("ropes", s.cv)); [s.cv.splines.new("POLY").points.add(int(n) - 1) for _, n in s.d["ropes"]]
        for sp, (a, n) in zip(s.cv.splines, s.d["ropes"]): p = s.X[f][a:a + n].astype(np.float32) * 40 / 32767; sp.points.foreach_set("co", np.c_[p, np.ones(n, np.float32)].ravel())
        s.cv.update_tag()
    def at(s, f):
        f -= s.first
        s.me.vertices.foreach_set("co", (s.X[f].astype(np.float32) * 40 / 32767).ravel()); s.me.update(); s.lines(f); C = s.d["C"][f]; k = len(C) // 2; R = s.d["R"]; b = bmesh.new(); ms = [mat("under" + c, c, .95) for c in RAMP]
        top = max(float(c[2]) for c in C)
        for a, e, r0, r1 in zip(C[:k], C[k:], R[:k], R[k:]):
            n0 = len(b.faces); mi = int(np.clip((a[2] + e[2]) / 2 / top, 0, .99) * len(RAMP))
            a, e = Vector(a), Vector(e)
            for c, r in ((a, r0), (e, r1)): v = bmesh.ops.create_uvsphere(b, u_segments=18, v_segments=10, radius=float(r) * .93)["verts"]; [setattr(w, "co", w.co + c) for w in v]
            z = e - a
            if z.length > .05: v = bmesh.ops.create_cone(b, segments=18, radius1=float(r0) * .93, radius2=float(r1) * .93, depth=z.length)["verts"]; Q = z.to_track_quat("Z", "Y").to_matrix(); [setattr(w, "co", Q @ w.co + (a + e) / 2) for w in v]
            b.faces.ensure_lookup_table(); [setattr(b.faces[i], "material_index", mi) for i in range(n0, len(b.faces))]
        if s.balls: old = s.balls.data; b.to_mesh(old); old.update()
        else: me = D.meshes.new("under"); b.to_mesh(me); [me.materials.append(m) for m in ms]; s.balls = D.objects.new("under", me); bpy.context.collection.objects.link(s.balls)
        b.free()


SHOTS = dict(hill=dict(eye=(-24., -13., 3.4), to=(0., -10.3, 6.6), lens=22.5, roof=3.2), street=dict(eye=(1.9, -37., 2.0), to=(-.1, -9., 6.3), lens=30), roof=dict(eye=(11., -33., 8.2), to=(-1., -4., 6.6), lens=38), low=dict(eye=(2.4, -21., .8), to=(-.4, -6., 6.4), lens=22), side=dict(eye=(24., -16., 9.), to=(-1., -7., 6.), lens=40))
def stand(shot):
    """the camera is somebody on a roof: the nearest one to where it wants to be"""
    s = SHOTS[shot]
    if not s.get("roof"): return
    x, y, _ = s["eye"]; R = min((r for r in ROOFS if r[1] - r[0] > 4), key=lambda r: abs((r[0] + r[1]) / 2 - x) + abs((r[2] + r[3]) / 2 - y)); o = bpy.context.scene.camera; o.location = (R[1] - s["roof"], (R[2] + R[3]) / 2 + s.get("slide", 0), R[4] + s["eye"][2]); o.rotation_euler = (Vector(s["to"]) - o.location).to_track_quat("-Z", "Y").to_euler(); print("stands at", [round(v, 1) for v in o.location], flush=True)
def scene(shot, width, samples):
    S = bpy.context.scene; S.render.engine = "CYCLES"; S.render.resolution_x, S.render.resolution_y = width, width * 9 // 16; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.render.image_settings.file_format = "PNG"
    if os.environ.get("GPU"): p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type == "METAL") for d in p.devices]; S.cycles.device = "GPU"
    else: S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("TH", 8))
    c = D.cameras.new("c"); o = D.objects.new("c", c); bpy.context.collection.objects.link(o); s = SHOTS[shot]; o.location = s["eye"]; o.rotation_euler = (Vector(s["to"]) - Vector(s["eye"])).to_track_quat("-Z", "Y").to_euler(); c.lens = s["lens"]; c.clip_end = 4000; S.camera = o
    l = D.lights.new("sun", "SUN"); l.energy = 6.; l.color = (1., .78, .52); l.angle = math.radians(.7); o = D.objects.new("sun", l); bpy.context.collection.objects.link(o); d = Vector((-.80, -.36, -.55)); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    w = D.worlds.new("w"); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; b = N["Background"]; g = N.new("ShaderNodeTexGradient"); g.gradient_type = "EASING"; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(90), 0); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], g.inputs[0]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*lin("#ffe3bd"), 1); r.color_ramp.elements[1].color = (*lin("#0d55b8"), 1); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[1].position = .42; e = r.color_ramp.elements.new(.075); e.color = (*lin("#7cc3dd"), 1); e = r.color_ramp.elements.new(.17); e.color = (*lin("#2f8ad0"), 1); L.new(g.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.


if __name__ == "__main__":
    take, fs, out, width, samples = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); shot = sys.argv[6] if len(sys.argv) > 6 else "hill"; t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); scene(shot, width, samples); town(); stand(shot); h = Him(take); S = bpy.context.scene; print("built", round(time.time() - t, 1), flush=True)
    many = ":" in fs or "," in fs  # FRAME, or FROM:TO:EVERY or 3,4,5 into a folder. Nothing is kept on the chip between frames (use_persistent_data): his cloth is new every time, and it piled up until the Mac ran out at the twentieth
    for f in range(*map(int, fs.split(":"))) if ":" in fs else [int(k) for k in fs.split(",") if k]:
        o = os.path.abspath(f"{out}/{f:04d}.png" if many else out)
        if many and os.path.exists(o): continue
        t = time.time(); h.at(f); S.cycles.seed = f; S.render.filepath = o + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(o + ".part.png", o); print("DREW", f, round(time.time() - t, 1), flush=True)
