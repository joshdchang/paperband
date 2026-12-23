"""The building at night: brick, windows, a room behind every one with a lamp in it, and somebody between the lamp and the blind. Every shadow is a real one.

    ./blend.sh building.py SHOT [width] [samples] [seconds in]      -> out/SHOT.png

Metres. x along the front, z up, y into the building; the front of the wall is y = 0 and we are across the street."""
import sys, os, math, json, numpy as np, bpy, bodies
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; EMPTY = bool(os.environ.get("EMPTY")); LIT = []; FINE = .009  # EMPTY: the same rooms with nobody and nothing in them
PITCH, FLOOR, WW, WH, SILL, DEEP = 2.24, 3.05, 1.68, 2.40, .03, .20; HUNG = DEEP + .07  # HUNG: where the blinds are
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)) + (1.,)


# ---- things
def node(n, t, **k): q = n.nodes.new("ShaderNode" + t); [setattr(q, a, v) for a, v in k.items()]; return q
def mat(name, col="#808080", rough=.8, kind="solid"):
    if name in D.materials: return D.materials[name]
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); L = n.links.new; o = node(n, "OutputMaterial"); b = node(n, "BsdfPrincipled"); b.inputs["Base Color"].default_value = lin(col); b.inputs["Roughness"].default_value = rough
    if kind == "solid": L(b.outputs[0], o.inputs[0])
    if kind == "brick":
        g = node(n, "NewGeometry"); sp = node(n, "SeparateXYZ"); c = node(n, "CombineXYZ"); L(g.outputs["Position"], sp.inputs[0]); L(sp.outputs[0], c.inputs[0]); L(sp.outputs[2], c.inputs[1]); t = node(n, "TexBrick", offset=.5); L(c.outputs[0], t.inputs["Vector"]); t.inputs["Scale"].default_value = 1.; t.inputs["Brick Width"].default_value = .225; t.inputs["Row Height"].default_value = .075; t.inputs["Mortar Size"].default_value = .007; t.inputs["Mortar Smooth"].default_value = .3; t.inputs["Bias"].default_value = -.1
        t.inputs["Color1"].default_value = lin("#6a3a30"); t.inputs["Color2"].default_value = lin("#3b2320"); t.inputs["Mortar"].default_value = lin("#4a423e"); z = node(n, "TexNoise"); L(c.outputs[0], z.inputs["Vector"]); z.inputs["Scale"].default_value = 1.3; z.inputs["Detail"].default_value = 8; mx = node(n, "Mix", data_type="RGBA", blend_type="MULTIPLY"); mx.inputs[0].default_value = .8; L(t.outputs["Color"], mx.inputs[6]); L(z.outputs["Color"], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"])
        z2 = node(n, "TexNoise"); L(c.outputs[0], z2.inputs["Vector"]); z2.inputs["Scale"].default_value = 60; ad = node(n, "Math", operation="MULTIPLY_ADD"); L(z2.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .35; inv = node(n, "Math", operation="SUBTRACT"); inv.inputs[0].default_value = 1; L(t.outputs["Fac"], inv.inputs[1]); L(inv.outputs[0], ad.inputs[2]); bp = node(n, "Bump"); bp.inputs["Distance"].default_value = .012; L(ad.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); L(b.outputs[0], o.inputs[0])
    if kind == "blind":  # cloth or paper the light comes through
        t = node(n, "BsdfTranslucent"); t.inputs[0].default_value = lin(col); d = node(n, "BsdfDiffuse"); d.inputs[0].default_value = tuple(q * .5 for q in lin(col)[:3]) + (1,); g = node(n, "NewGeometry"); sp = node(n, "SeparateXYZ"); L(g.outputs["Position"], sp.inputs[0]); mp = node(n, "CombineXYZ"); L(sp.outputs[0], mp.inputs[0]); L(sp.outputs[2], mp.inputs[1]); z = node(n, "TexNoise"); L(mp.outputs[0], z.inputs["Vector"]); z.inputs["Scale"].default_value = 3.; z.inputs["Detail"].default_value = 10; r = node(n, "MapRange"); L(z.outputs[0], r.inputs[0]); r.inputs[3].default_value = .90; r.inputs[4].default_value = 1.06; mu = node(n, "Mix", data_type="RGBA", blend_type="MULTIPLY"); mu.inputs[0].default_value = 1.; mu.inputs[6].default_value = lin(col); L(r.outputs[0], mu.inputs[7]); L(mu.outputs[2], t.inputs[0])
        x = node(n, "MixShader"); x.inputs[0].default_value = .8 if col == "#9a9489" else .06; L(t.outputs[0], x.inputs[1]); L(d.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    if kind == "glass":  # only what it gives back of the street
        g = node(n, "BsdfGlossy"); g.inputs["Roughness"].default_value = .05; tr = node(n, "BsdfTransparent"); f = node(n, "Fresnel"); f.inputs[0].default_value = 1.35; x = node(n, "MixShader"); L(f.outputs[0], x.inputs[0]); L(tr.outputs[0], x.inputs[1]); L(g.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    return m


def mesh(name, V, F, m, smooth=False):
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(q) for q in f) for f in F]); me.materials.append(m); me.update(); me.shade_smooth() if smooth else None; o = D.objects.new(name, me); S.collection.objects.link(o); return o
def box(x0, x1, y0, y1, z0, z1, m): V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; return mesh("box", V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def tube(a, b, ra, rb, m, n=16):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); V = [p + (u * math.cos(q) + w * math.sin(q)) * r for p, r in ((a, ra), (b, rb)) for q in (2 * math.pi * i / n for i in range(n))]; return mesh("tube", V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], m)


IRON = mat("iron", "#15161a", .5); STONE = mat("stone", "#6d675f", .9); WOOD = mat("sash", "#26282c", .5); BRICK = mat("brick", kind="brick"); THING = mat("thing", "#120d0c"); GLASS = mat("glass", kind="glass"); SKIN = mat("somebody", "#120d0c")


def person(take, t, who, x, near, floor, about=None, turn=0., scale=1., back=None, lean=0.):
    """near: how far off the blind the nearest bit of them is. about, back: where in the recording the middle of the room is, and how deep they stand, so that somebody who walks, walks"""
    if EMPTY: return
    c, s = math.cos(turn), math.sin(turn); P, Q = bodies.pose(take, t); v, f = bodies.body(P, Q, dict(bodies.swung(take, t, who), eye=(s, 0, -c)), FINE); h = np.array(about) if about is not None else np.array([P["Hips"][0], P["Hips"][2]]); a, b = (v[:, 0] - h[0]) * scale, (v[:, 2] - h[1]) * scale; y = a * s - b * c; y = y + (HUNG + near - y.min()) if back is None else np.maximum(y + HUNG + back, HUNG + .03); return mesh("somebody", np.c_[x + a * c + b * s + lean * (v[:, 1] - .1), y, floor + v[:, 1] * scale], f, SKIN, True)


# ---- furniture, for its shadow
def plant(x, y, z, r=.42, n=13, seed=0):
    if EMPTY: return
    g = np.random.default_rng(seed); tube((x, y, z), (x, y, z + .32), .13, .17, THING)
    for i in range(n):
        a = g.uniform(0, 2 * np.pi); l = g.uniform(.6, 1.15) * r * 2; w = .055 * g.uniform(.8, 1.4); u = np.linspace(0, 1, 9); d = np.array([math.cos(a), math.sin(a)]); px = np.c_[x + d[0] * l * u ** 1.2 * .8, y + d[1] * l * u ** 1.2 * .5, z + .3 + l * 1.25 * (u - .55 * u ** 2.4)]; k = np.sin(np.pi * u ** .75) * w + .004; sd = np.array([-d[1], d[0], .4]) if abs(d[1]) > .5 else np.array([.25, 0, 1.]); V = np.vstack([px + sd * k[:, None], px - sd * k[:, None]]); mesh("leaf", V, [(j, j + 1, 10 + j, 9 + j) for j in range(8)], THING)
def table(x, y, z, w=.9, h=.74, things="bottle"):
    if EMPTY: return
    box(x - w / 2, x + w / 2, y - .3, y + .3, z + h - .03, z + h, THING); [tube((x + s * (w / 2 - .05), y + q, z), (x + s * (w / 2 - .05), y + q, z + h), .018, .022, THING) for s in (-1, 1) for q in (-.24, .24)]; t = z + h
    if "bottle" in things: tube((x - .2, y, t), (x - .2, y, t + .2), .038, .038, THING); tube((x - .2, y, t + .2), (x - .2, y, t + .30), .036, .013, THING); tube((x + .02, y, t), (x + .02, y, t + .12), .028, .034, THING)
    if "record" in things: box(x - .24, x + .24, y - .2, y + .2, t, t + .10, THING); tube((x, y, t + .115), (x, y, t + .12), .15, .15, THING, 32); mesh("lid", [(x - .24, y + .2, t + .1), (x + .24, y + .2, t + .1), (x + .24, y + .33, t + .5), (x - .24, y + .33, t + .5)], [(0, 1, 2, 3)], THING); tube((x + .19, y, t + .1), (x + .19, y, t + .17), .012, .012, THING); tube((x + .19, y, t + .165), (x + .05, y, t + .13), .006, .006, THING)
def chair(x, y, z, s=1):
    if EMPTY: return
    box(x - .21, x + .21, y - .2, y + .2, z + .43, z + .47, THING); [tube((x + a, y + b, z), (x + a, y + b, z + (.95 if a * s < 0 else .45)), .016, .016, THING) for a in (-.19, .19) for b in (-.18, .18)]; [box(x - s * .19 - .012, x - s * .19 + .012, y - .18, y + .18, z + q, z + q + .06, THING) for q in (.62, .76, .9)]
def horn(x, y, z, to=-1, h=.74, k=.84):
    """Her gramophone, on a stand"""
    if not EMPTY:
        box(x - .17, x + .17, y - .17, y + .17, z + h, z + h + .15, THING); [tube((x + a, y + b, z), (x + a * .8, y + b * .8, z + h), .016, .02, THING) for a in (-.14, .14) for b in (-.14, .14)]; u = np.linspace(0, 1, 26); q = np.pi * (-.35 + 1.02 * u); c = np.c_[x - to * (.05 + .17 * k * np.cos(q)) + to * .20 * k * u ** 3, np.full(26, y), z + h + .15 + k * (.18 + .20 * np.sin(q) + .10 * u)]; d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; r = k * (.022 + .03 * u + .215 * u ** 7); e = np.linspace(0, 2 * np.pi, 33)[:-1]; side = np.c_[-d[:, 2], 0 * u, d[:, 0]]; V = np.concatenate([c[i] + r[i] * (np.cos(e)[:, None] * side[i] + np.sin(e)[:, None] * np.array([0, 1., 0])) for i in range(26)]); mesh("horn", V, [(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(25) for j in range(32)], THING)
    LIT[-1]["horn"] = (x + to * .22 * k, DEEP, z + h + .15 + .35 * k)
def pendant(x, y, z):
    if EMPTY: return
    tube((x, y, z + 2.75), (x, y, z + 2.2), .006, .006, THING); tube((x, y, z + 2.22), (x, y, z + 2.02), .05, .20, THING)


def room(c, r, light="#ffb45a", blind="#f3d9a4", power=60., kind="roller", lamp=(0., 2.3, 1.45), drop=1., size=.028, walls="#5a4a3c", wide=1.):
    """One flat's front room: walls, the lamp, and what hangs in the window"""
    x, z = c * PITCH, r * FLOOR; w = PITCH / 2 - .06; LIT.append(dict(at=[(x + q * WW / 2, DEEP, z + SILL + v * WH) for q, v in ((-1, 0), (1, 0), (1, 1), (-1, 1))], lamp=(x + lamp[0], DEEP, z + lamp[2]), light=light, blind=blind, kind=kind, on=power > 0)); W = mat("walls" + walls, walls); y0, y1 = .30, 4.2
    for V, F in (([(x - w, y0, z), (x - w, y1, z), (x - w, y1, z + 2.8), (x - w, y0, z + 2.8)], 0), ([(x + w, y0, z), (x + w, y1, z), (x + w, y1, z + 2.8), (x + w, y0, z + 2.8)], 0), ([(x - w, y1, z), (x + w, y1, z), (x + w, y1, z + 2.8), (x - w, y1, z + 2.8)], 0), ([(x - w, y0, z), (x + w, y0, z), (x + w, y1, z), (x - w, y1, z)], 0), ([(x - w, y0, z + 2.8), (x + w, y0, z + 2.8), (x + w, y1, z + 2.8), (x - w, y1, z + 2.8)], 0)): mesh("wall", V, [(0, 1, 2, 3)], W)
    l = D.lights.new("lamp", "POINT"); l.energy = power; l.color = lin(light)[:3]; l.shadow_soft_size = size; o = D.objects.new("lamp", l); o.location = (x + lamp[0], lamp[1], z + lamp[2]); S.collection.objects.link(o)
    B = mat("blind" + blind, blind, kind="blind"); a, b, z0, z1, y = x - WW / 2 - .03, x + WW / 2 + .03, z + SILL - .02, z + SILL + WH + .03, DEEP + .07; z0 = z1 - (z1 - z0) * drop
    if kind == "roller": mesh("blind", [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], [(0, 1, 2, 3)], B); box(a, b, y - .008, y + .012, z0 - .012, z0 + .018, WOOD); tube((x, y - .01, z0 - .10), (x, y - .01, z0), .004, .004, WOOD) if drop < 1 else None
    if kind == "slats": k = int((z1 - z0) / .046); V = [q for i in range(k) for h in [z0 + i * .046] for q in ((a, y - .012, h), (b, y - .012, h), (b, y + .012, h + .043), (a, y + .012, h + .043))]; mesh("slats", V, [tuple(range(4 * i, 4 * i + 4)) for i in range(k)], B); [box(x + q - .006, x + q + .006, y - .016, y - .013, z0, z1, B) for q in (-.45, .45)]
    if kind == "curtain":
        for s in (-1, 1): u = np.linspace(0, 1, 90); q = np.linspace(0, 1, 14); X = np.array([[x + s * (.012 + (WW / 2 + .02) * p * (1 - .05 * (1 - v) * (1 - p))) for p in u] for v in q]); Y = np.array([[y + .035 * math.sin(p * 46 + 1.3 * math.sin(7 * p) + s) * (.5 + .5 * (1 - v)) + .012 * math.sin(19 * p + 3 * v) for p in u] for v in q]); Z = np.array([[z0 + (z1 - z0) * v for p in u] for v in q]); n = 90; mesh("curtain", np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(13) for i in range(n - 1)], B, True)
    return x, z


def front(c0, c1, r0, r1):
    """The wall with its holes, sills, lintels and sashes"""
    X = [c0 * PITCH - PITCH / 2 - .0]; [X.extend([c * PITCH - WW / 2, c * PITCH + WW / 2]) for c in range(c0, c1)]; X.append((c1 - 1) * PITCH + PITCH / 2)
    for r in range(r0, r1):
        z = r * FLOOR; a, b = z + SILL, z + SILL + WH; box(X[0], X[-1], 0, .30, z - .25, a, BRICK); box(X[0], X[-1], 0, .30, b, z + FLOOR - .25, BRICK); [box(X[i], X[i + 1], 0, .30, a, b, BRICK) for i in range(0, len(X), 2)]; box(X[0], X[-1], -.045, 0, z - .30, z - .20, STONE)
        for c in range(c0, c1):
            x = c * PITCH; box(x - WW / 2 - .10, x + WW / 2 + .10, -.09, .06, a - .09, a, STONE); box(x - WW / 2 - .10, x + WW / 2 + .10, -.025, .06, b, b + .19, STONE); y = DEEP - .06
            for u, v, p, q in ((-WW / 2, -WW / 2 + .055, a, b), (WW / 2 - .055, WW / 2, a, b), (-WW / 2, WW / 2, a, a + .07), (-WW / 2, WW / 2, b - .055, b)): box(x + u, x + v, y, y + .045, p, q, WOOD)
            mesh("pane", [(x - WW / 2, y + .02, a), (x + WW / 2, y + .02, a), (x + WW / 2, y + .02, b), (x - WW / 2, y + .02, b)], [(0, 1, 2, 3)], GLASS)


def camera(x, z, wide, back=26., up=0., side=0., shift=0.):
    c = D.cameras.new("eye"); o = D.objects.new("eye", c); S.collection.objects.link(o); o.location = (x + side, -back, z + up); o.rotation_euler = (Vector((x, 0, z)) - o.location).to_track_quat("-Z", "Y").to_euler(); c.sensor_width = 36; c.lens = 36 * o.location.y * -1 / wide; S.camera = o


def night(moon=2.2, sky=.03):
    w = D.worlds.new("night"); S.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = lin("#33508c"); b.inputs[1].default_value = sky * 10; l = D.lights.new("moon", "SUN"); l.energy = moon; l.color = lin("#8fb0ff")[:3]; l.angle = .02; o = D.objects.new("moon", l); o.rotation_euler = (math.radians(58), 0, math.radians(-52)); S.collection.objects.link(o)


def draw(name, width=960, samples=32):
    r = S.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = width, width * 9 // 16, 100; c = S.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("THREADS", 10)); S.view_settings.view_transform = "Standard"; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"; r.filepath = f"{bodies.HERE}/out/{name}{'_empty' if EMPTY else ''}.png"; bpy.ops.render.render(write_still=True)
    from bpy_extras.object_utils import world_to_camera_view as see
    px = lambda p: (lambda q: (q[0], 1 - q[1]))(see(S, S.camera, Vector(p))); json.dump([dict(w, at=[px(p) for p in w["at"]], lamp=px(w["lamp"]), **({"horn": px(w["horn"])} if "horn" in w else {})) for w in LIT], open(f"{bodies.HERE}/out/{name}.json", "w"))


# ---- pictures
HIM = dict(hair="mop", top="shirt", legs="trousers", girth=.92, hands=1.35); HER = dict(hair="bun", top="tight", legs="dress", hem=.35, bust=1, girth=.86, flare=.34, hands=1.3)
def track(take, t0=0., t1=None, fps=120.):
    """How the two of them stand to each other through the whole dance, with the shakes taken out: (which way he faces her, how far apart they are) at any second"""
    t1 = t1 or min(len(bodies.load(n + take)[4]) for n in ("60_", "61_")) / fps - .1; T = np.arange(t0, t1, .05); d = np.array([bodies.pose("61_" + take, t)[0]["Hips"] - bodies.pose("60_" + take, t)[0]["Hips"] for t in T]); th = np.unwrap(np.arctan2(d[:, 2], d[:, 0])); k = np.exp(-np.linspace(-2, 2, 17) ** 2); k /= k.sum(); soft = lambda a: np.convolve(np.pad(a, 8, "edge"), k, "valid"); th, far = soft(th), soft(np.hypot(d[:, 0], d[:, 2])); return lambda t: (np.interp(t, T, th), np.interp(t, T, far))


def couple(take, t, c, r, at=None, meet=16.6):
    """The two of them as they really danced, each in their own room with the wall between. Where they came together, both come to the wall; at `meet` they lean on it"""
    at = at or track(take, max(0, t - 1.5), t + 1.5) if t > 1.5 else at or track(take); th, far = at(t); u = min(1, max(0, 1 - abs(t - meet) / 1.1)); u = u * u * (3 - 2 * u); lean = .05 + .12 * u; off = .36 * u + (1 - u) * (.06 + .36 * min(1, max(0, (far - .55) / .9)))
    person("60_" + take, t, HIM, c * PITCH - .03 - off, .07, r * FLOOR, turn=th, lean=lean, back=.36); person("61_" + take, t, HER, (c + 1) * PITCH - .04 + .30 * u + (1 - u) * (-.14 + .26 * min(1, max(0, (far - .55) / .9))), .07, r * FLOOR, turn=th, lean=-lean, back=.36)


RED, TAN, MUS, PINK, CREAM, BLUE, TEAL = ("#ff3a20", "#ff4a30"), ("#ff9238", "#ffa050"), ("#ffb83a", "#ffd060"), ("#ff6a6a", "#ff8f86"), ("#ffdc9a", "#fff0c8"), ("#3a62ff", "#7d9bff"), ("#4fd0b0", "#8fe0c4")
side_ = math.pi / 2; dark = lambda c, r, kind="roller": room(c, r, "#ffffff", "#9a9489", 0., kind)


def their_rooms(t, take="01"):
    room(2, 1, *TAN, 150, lamp=(-.12, 2.5, 1.35)); room(3, 1, *RED, 230, lamp=(.12, 2.5, 1.35)); horn(3 * PITCH + .51, .5, FLOOR, h=1.10); couple(take, t, 2, 1)


def pair(t=16.6): front(1, 5, 0, 3); dark(1, 1); dark(4, 1); [dark(c, r) for c in range(1, 5) for r in (0, 2)]; their_rooms(t); camera(2.5 * PITCH, FLOOR + SILL + WH / 2 + .02, 5.7, up=-1.); night()


def wide(t=16.6):
    front(-1, 7, -1, 4); F = FLOOR; X = lambda c, d=0.: c * PITCH + d; their_rooms(t)
    # above
    dark(0, 2, "slats"); room(1, 2, *MUS, 102); person("13_09", 2, dict(hair="mop", girth=1.25, top="shirt"), X(1, -.1), .07, 2 * F, turn=side_); table(X(1, .5), .8, 2 * F, .6, .74, "bottle")
    room(2, 2, *PINK, 128, "curtain"); person("55_02", 3, dict(hair="long", top="tight", legs="dress", hem=.05, bust=1), X(2), .07, 2 * F); room(3, 2, *CREAM, 88, "slats"); person("22_09", 1.5, dict(hair="bob", top="jumper", legs="skirt"), X(3, .28), .07, 2 * F); person("23_09", 1.5, dict(hair="short", girth=1.1), X(3, -.22), .07, 2 * F); chair(X(3, -.16), .62, 2 * F, -1)
    room(4, 2, *BLUE, 162, lamp=(-.65, 1.9, .7)); person("14_30", 5, dict(hair="bob", legs="wide"), X(4, .22), .07, 2 * F, turn=-side_); chair(X(4, .22), .7, 2 * F, -1); room(5, 2, *TAN, 105); person("15_04", 120, dict(hair="hat"), X(5, -.1), .07, 2 * F, turn=side_); pendant(X(5, .5), .7, 2 * F)
    # beside them
    room(0, 1, *CREAM, 88); person("13_23", 10, dict(hair="bun", top="jumper", legs="skirt", girth=1.15), X(0, .1), .07, F); EMPTY or tube((X(0, -.32), .6, F + 1.12), (X(0, -.62), .6, F + .04), .014, .014, THING); EMPTY or tube((X(0, -.62), .6, F + .10), (X(0, -.66), .6, F), .05, .12, THING); dark(1, 1, "slats")
    room(4, 1, *MUS, 105, "curtain"); person("22_01", 3, dict(hair="bun", top="tight", legs="dress", bust=1), X(4, -.32), .07, F); person("23_01", 3, dict(hair="short", top="jumper", girth=1.1), X(4, .36), .07, F); chair(X(4, .56), .7, F, -1); dark(5, 1)
    # below
    room(0, 0, *TAN, 105, "slats"); person("05_02", 5, dict(hair="bob", top="tight", legs="skirt", bust=1), X(0), .07, 0); room(1, 0, *BLUE, 136, lamp=(.6, 1.9, .8)); person("13_04", 16, dict(hair="short", legs="trousers"), X(1, -.1), .07, 0, turn=side_); chair(X(1, -.12), .62, 0, 1)
    dark(2, 0); room(3, 0, *CREAM, 94); person("15_04", 40, dict(hair="mop", top="shirt", legs="wide"), X(3), .07, 0); plant(X(3, .58), .9, 0, .42, 13, 2); room(4, 0, *PINK, 122); person("55_02", 6, dict(hair="long", top="tight", legs="trousers", bust=1), X(4, -.05), .07, 0, turn=-side_); room(5, 0, *MUS, 102, "slats"); person("13_14", 8, dict(hair="short", girth=1.2), X(5), .07, 0)
    for r in (-1, 3): [dark(c, r) for c in range(6)]
    camera(2.5 * PITCH, FLOOR * 1.5 - .06, 14.5, up=-2.2); night()


def move(name, times, width=1280, samples=12, take="01", part=(0, 1)):
    """The same picture, drawing after drawing: only the two of them change. times: seconds into the dance; part: this one's share of the work"""
    globals()[name](times[0]); at = track(take); S.render.use_persistent_data = True; global FINE; FINE = .013; r = S.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .14, .86, .10, .88  # the walls do not move: only the windows are taken again
    os.makedirs(f"{bodies.HERE}/out/move", exist_ok=True)
    for i in range(part[0], len(times), part[1]):
        [D.meshes.remove(o.data) for o in list(S.objects) if o.name.startswith("somebody")]; couple(take, times[i], 2, 1, at); draw(f"move/{i:04d}", width, samples)


if __name__ == "__main__" and sys.argv[1] == "move": move(sys.argv[2], json.load(open(sys.argv[3])), 1200, 6, part=(int(sys.argv[4]), int(sys.argv[5])))
elif __name__ == "__main__":
    a = sys.argv[1:]; globals()[a[0]](*([float(a[3])] if len(a) > 3 else [])); draw(a[0], int(a[1]) if len(a) > 1 else 960, int(a[2]) if len(a) > 2 else 32)
