"""The machine. Blender adds up how much of everything each ray goes through; nothing is lit and nothing has a surface.

A solid is worth minus the distance where a ray goes in and plus the distance where it comes out, so a closed shape adds up to its own thickness. A sheet is worth its thickness over the angle it is met at, which is
why folds and edges glow. Red channel: what grew (cloth, leather, paper, wood). Green: glass and plastic. Blue: metal. Whose it is (his, hers, theirs, the machine's) is a view layer, so they can meet later (develop.py)."""
import bpy, math

S = D = None; WHO = ("his", "hers", "ours", "belt", "belt2"); COL = {}


def start(w=1920, h=1080, samples=16, who=WHO):
    global S, D
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; S.render.engine = "CYCLES"; c = S.cycles; c.samples = samples; c.use_denoising = False; c.use_adaptive_sampling = False; c.transparent_max_bounces = 1024; c.max_bounces = 0; c.sample_clamp_direct = c.sample_clamp_indirect = 0; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.3
    r = S.render; r.resolution_x, r.resolution_y, r.film_transparent = w, h, True; r.image_settings.media_type = "MULTI_LAYER_IMAGE"; r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "RLE"; r.fps = 24; S.view_settings.view_transform = "Raw"; r.threads_mode = "FIXED"; r.threads = 4; r.use_persistent_data = True
    W = D.worlds.new("none"); W.use_nodes = True; W.node_tree.nodes["Background"].inputs[1].default_value = 0 if "Background" in W.node_tree.nodes else 0; S.world = W
    first = S.view_layers[0]; first.name = who[0]
    for n in who: COL[n] = D.collections.new(n); S.collection.children.link(COL[n])
    for n in who[1:]: S.view_layers.new(n)
    for L in S.view_layers:
        L.use_pass_combined = True; L.use_pass_z = False
        for c in L.layer_collection.children: c.exclude = c.name != L.name
    return S


def aim(o, at, look, tilt=0.):
    """Point the camera, with up the picture always up; tilt in degrees"""
    from mathutils import Vector, Matrix
    import math
    z = (Vector(at) - Vector(look)).normalized(); up = Vector((0, 1, 0)) if abs(z.y) < .97 else Vector((0, 0, -1)); x = up.cross(z).normalized(); y = z.cross(x); R = Matrix((x, y, z)).transposed(); o.rotation_euler = (R @ Matrix.Rotation(math.radians(tilt), 3, "Z")).to_euler(); o.location = at
def camera(at=(0, 0, 3.2), look=(0, 0, 0), wide=1.45):
    """Straight down, a long lens: wide is how many metres of belt it sees across"""
    from mathutils import Vector
    c = D.cameras.new("eye"); o = D.objects.new("eye", c); S.collection.objects.link(o); o.location = at; d = Vector(look) - Vector(at); aim(o, at, look); c.sensor_width = 36; c.lens = 36 * d.length / wide; c.clip_end = 50; S.camera = o; return o


CH = dict(org=0, gls=1, met=2)
# what a surface is like: how many millimetres of grain, and how much of it one tile covers, in metres (the tiles are maps.py's)
GRAIN = dict(leather=(.9, .115), wood=(1.1, .120), cast=(.16, .050), brushed=(.14, .080), glass=(.30, .090), cloth=(.3, .060), card=(.8, .070))
def matter(kind, mu=1., sheet=None, grain=None, much=1.):
    """kind org/gls/met; mu per centimetre of it; sheet: millimetres thick, for things that are only a skin; grain: one of GRAIN. A solid gets its grain as a skin of its own, so its thickness stays true"""
    grain = grain or dict(org="leather" if sheet else "wood", gls="glass", met="brushed" if sheet else "cast")[kind]; name = f"{kind}_{mu}_{grain}{much}_{sheet}"
    if name in D.materials: return D.materials[name]
    m = D.materials.new(name); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; t = m.node_tree; t.nodes.clear(); L = t.links.new
    def N(k, op=None, v=()):
        n = t.nodes.new("ShaderNode" + k)
        if op: n.operation = op
        for i, x in enumerate(v):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif x is not None: L(x, n.inputs[i])
        return n
    ma = lambda op, *v: N("Math", op, v).outputs[0]; g = N("NewGeometry"); c = ma("MAXIMUM", ma("ABSOLUTE", N("VectorMath", "DOT_PRODUCT", (g.outputs["Normal"], g.outputs["Incoming"])).outputs["Value"]), .06)
    mm, tile = GRAIN[grain]; mp = N("Mapping", None, (N("TexCoord").outputs["Object"],)); mp.inputs["Scale"].default_value = (1 / tile,) * 3; im = N("TexImage"); im.image = D.images.load(f"{__file__.rsplit('/', 1)[0]}/out/cloth/grain_{grain}.png", check_existing=True); im.image.colorspace_settings.name = "Non-Color"; L(mp.outputs[0], im.inputs[0]); tex = ma("MULTIPLY", im.outputs[0], 2.)
    if sheet is None: d = N("CameraData").outputs["View Distance"]; s = ma("MULTIPLY_ADD", g.outputs["Backfacing"], 2., -1.); v = ma("ADD", ma("MULTIPLY", ma("MULTIPLY", d, s), 100. * mu), ma("DIVIDE", ma("MULTIPLY", tex, .1 * mm * mu * much), ma("MAXIMUM", c, .3)))
    else: k = min(1., mm * 1.0 * much) * .75; v = ma("DIVIDE", ma("MULTIPLY", ma("ADD", 1 - k * .55, ma("MULTIPLY", tex, k)), .1 * sheet * mu), c)
    v = ma("MULTIPLY", v, N("ObjectInfo").outputs["Alpha"])  # how much of it is there: o.color[3]
    e = N("Emission"); col = [0., 0., 0., 1.]; col[CH[kind]] = 1.; e.inputs[0].default_value = col; L(v, e.inputs[1]); a = N("AddShader"); L(e.outputs[0], a.inputs[0]); L(N("BsdfTransparent").outputs[0], a.inputs[1]); L(a.outputs[0], N("OutputMaterial").inputs[0]); return m


def shoot(path): S.render.filepath = path; bpy.ops.render.render(write_still=True)
