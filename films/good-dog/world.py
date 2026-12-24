"""The slice of the Earth: where the layers lie, where the dog goes through them, and what every layer needs to put things in Blender.

One picture is 12 wide and 19.2 high, from -1.2 up to 18. The cut face is at y = 0 and the rooms go back from it."""
import bpy, os, numpy as np, math
W, H, BOTTOM = 12., 19.2, -1.2
LAYERS = ["garden", "party", "tea", "romans", "cave", "dinosaurs", "middle"]
EDGE = [18., 14.5, 12.05, 9.35, 7.0, 5.15, 1.95, -1.4]  # where one stops and the next begins
_w = [(.0, .0, .0), (.10, .55, .3), (.05, .7, 2.), (.06, .5, 4.), (.07, .8, 1.), (.16, .6, 5.), (.10, .9, 3.), (0, 0, 0)]
def edge(i, x): a, f, p = _w[i]; x = np.asarray(x, float); return EDGE[i] + a * np.sin(f * x + p) + a * .45 * np.sin(f * 2.7 * x + 2 * p)
_D = np.array([(4.05, 15.1), (4.35, 14.3), (5.35, 13.1), (6.55, 11.6), (6.65, 10.4), (5.85, 9.0), (5.0, 7.8), (4.55, 6.6), (4.6, 5.6), (4.75, 4.7)])
def dog(z):
    """the middle of him, left to right, at a height"""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    return CubicSpline(_D[::-1, 1], _D[::-1, 0])(z)
def thick(z): return .60 + .035 * np.sin(np.asarray(z, float) * 2.1 + 1)
def ease(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def wide(z): z = np.asarray(z, float); s = (dog(z + .02) - dog(z - .02)) / .04; return thick(z) * np.sqrt(1 + s * s)  # half of him, straight across, though he leans
def skin(x, z):
    """how far forward he stands where he is only relief, as in the mosaic"""
    r = thick(z); d = np.abs(np.asarray(x) - dog(z)) / wide(z) * r; return -np.clip(.32 + np.sqrt(np.clip(r * r - d * d, 0, 1)), 0, .7) * .20
def jag(x): """where the china has snapped"""; u = np.asarray(x, float) * 4.3; return edge(3, x) - .07 + .13 * (np.abs((u + .23 * np.sin(u * 2.3)) % 2 - 1) - .5) + .05 * (np.abs(u * 2.7 % 2 - 1) - .5)
def spine(z0, z1, n=80):
    """down his back from z0 to z1: points (x, z), and which way he is going"""
    z = np.linspace(z0, z1, n); x = dog(z); d = np.gradient(np.c_[x, z], axis=0); return np.c_[x, z], d / np.linalg.norm(d, axis=1, keepdims=True)

D = bpy.data
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); w = D.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; return bpy.context.scene
GROUP = [None]; GROUPS = {}  # what is being made now, so that it can be moved as one thing later
def link(o):
    bpy.context.scene.collection.objects.link(o)
    if GROUP[0]: GROUPS.setdefault(GROUP[0], []).append(o)
    return o
def drop(objs):
    """take things out of the world, and what they were made of"""
    for o in objs:
        d = o.data; bpy.data.objects.remove(o)
        if d is not None and d.users == 0: getattr(bpy.data, {"MESH": "meshes", "CURVE": "curves", "CURVES": "hair_curves", "AREA": "lights", "LIGHT": "lights"}.get(getattr(d, "id_type", "MESH"), "meshes")).remove(d)
def handle(name, at=(0, 0, 0)):
    """everything in a group on one handle: move, turn or squash the handle"""
    e = bpy.data.objects.new("handle_" + name, None); bpy.context.scene.collection.objects.link(e); e.location = at; bpy.context.view_layer.update(); inv = e.matrix_world.inverted()
    for o in GROUPS.get(name, []):
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = inv
    return e


class Mat:
    """a material, by wiring:  m = Mat("clay"); m.bsdf(Roughness=.5); m(node, "Out", other, "In")"""
    def __init__(m, name): m.m = D.materials.new(name); m.m.use_nodes = True; m.n = m.m.node_tree.nodes; m.l = m.m.node_tree.links; m.n.clear(); m.out = m.n.new("ShaderNodeOutputMaterial"); m.b = m.n.new("ShaderNodeBsdfPrincipled"); m.l.new(m.b.outputs[0], m.out.inputs[0])
    def new(m, kind, **k):
        n = m.n.new("ShaderNode" + kind)
        for a, v in k.items():
            if a in n.inputs.keys(): m.put(n.inputs[a], v)
            elif a.replace("_", " ") in n.inputs.keys(): m.put(n.inputs[a.replace("_", " ")], v)
            else: setattr(n, a, v)
        return n
    def put(m, i, v):
        if isinstance(v, bpy.types.NodeSocket): m.l.new(v, i)
        elif isinstance(v, bpy.types.Node): m.l.new(v.outputs[0], i)
        else: i.default_value = (*v, 1) if hasattr(v, "__len__") and len(v) == 3 and i.type == "RGBA" else v
    def bsdf(m, **k):
        for a, v in k.items(): m.put(m.b.inputs[a.replace("_", " ")], v)
        return m
    def attr(m, name): n = m.new("Attribute"); n.attribute_name = name; return n
    def math(m, op, a, b=0., c=0.): n = m.new("Math", operation=op); m.put(n.inputs[0], a); m.put(n.inputs[1], b); m.put(n.inputs[2], c); return n.outputs[0]
    def mix(m, f, a, b, how="MIX"): n = m.new("Mix", data_type="RGBA", blend_type=how); m.put(n.inputs[0], f); m.put(n.inputs[6], a); m.put(n.inputs[7], b); return n.outputs[2]
    def ramp(m, f, *stops):
        n = m.new("ValToRGB"); m.put(n.inputs[0], f); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if hasattr(c, "__len__") else (c, c, c, 1)
        return n.outputs[0]
    def noise(m, scale, detail=3., at=None, rough=.5, warp=0.): n = m.new("TexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = warp; m.put(n.inputs["Vector"], at if at is not None else m.where()); return n.outputs[0]
    def where(m): return m.new("NewGeometry").outputs["Position"]
    def bump(m, h, strength=.5, far=.02, over=None):
        n = m.new("Bump"); n.inputs["Strength"].default_value = strength; n.inputs["Distance"].default_value = far; m.put(n.inputs["Height"], h)
        if over is not None: m.put(n.inputs["Normal"], over)
        return n.outputs[0]


def rgb(h):
    """'#rrggbb' as the light it stands for"""
    if not isinstance(h, str): return tuple(h)
    v = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.; return tuple(np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4))
def mesh(name, V, F, m, smooth=True, **at):
    """at: colours or numbers for every point, by name"""
    V = np.asarray(V, np.float32); me = D.meshes.new(name)
    if isinstance(F, np.ndarray):
        k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata(V.tolist(), [], [tuple(int(i) for i in f) for f in F])
    if m is not None: me.materials.append(m.m if isinstance(m, Mat) else m)
    for a, v in at.items():
        v = np.asarray(v, np.float32)
        if a == "uv2": q = me.attributes.new(a, "FLOAT_VECTOR", "POINT"); q.data.foreach_set("vector", v.ravel())
        elif v.ndim == 2: q = me.attributes.new(a, "FLOAT_COLOR", "POINT"); q.data.foreach_set("color", np.c_[v[:, :3], np.ones(len(v))].astype(np.float32).ravel())
        else: q = me.attributes.new(a, "FLOAT", "POINT"); q.data.foreach_set("value", v)
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update(); return link(D.objects.new(name, me))
def sun(at, power, size=8, colour=(1, 1, 1)):
    from mathutils import Vector
    l = D.lights.new("sun", "SUN"); l.energy = power; l.angle = math.radians(size); l.color = colour; o = link(D.objects.new("sun", l)); o.rotation_euler = Vector(at).to_track_quat("-Z", "Y").to_euler(); return o
def lamp(at, to, power, size=1., colour=(1, 1, 1), shape="AREA"):
    from mathutils import Vector
    l = D.lights.new("lamp", shape); l.energy = power; l.color = colour; o = link(D.objects.new("lamp", l)); o.location = at
    if shape == "AREA": l.shape = "DISK"; l.size = size; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    else: l.shadow_soft_size = size
    return o


def camera(px, crop=None):
    """straight on, from far enough back to see a little of every floor and ceiling"""
    S = bpy.context.scene; c = D.cameras.new("c"); o = link(D.objects.new("c", c)); o.location = (W / 2, -30, BOTTOM + H / 2); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = "VERTICAL"; c.sensor_height = 24; c.lens = 24 * 30 / H; S.camera = o; S.render.resolution_x = int(px); S.render.resolution_y = int(px * H / W); S.render.resolution_percentage = 100
    if crop: x0, x1, z0, z1 = crop; R = S.render; R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = x0 / W, x1 / W, (z0 - BOTTOM) / H, (z1 - BOTTOM) / H
def shoot(path, samples=48, threads=10, exposure=0., look="AgX - Medium High Contrast", view="Khronos PBR Neutral"):
    S = bpy.context.scene; S.render.engine = "CYCLES"; C = S.cycles; C.samples = samples; C.use_adaptive_sampling = True; C.adaptive_threshold = .03; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.max_bounces = 6; C.diffuse_bounces = 3; C.glossy_bounces = 4; C.transmission_bounces = 4; C.sample_clamp_indirect = 6; S.render.threads_mode = "FIXED"; S.render.threads = threads
    S.view_settings.view_transform = view
    if view == "AgX": S.view_settings.look = look
    S.view_settings.exposure = exposure; S.render.image_settings.file_format = "PNG"; S.render.filepath = str(path)
    if os.environ.get("MAC"): import mac; mac.render(path)
    else: bpy.ops.render.render(write_still=True)
