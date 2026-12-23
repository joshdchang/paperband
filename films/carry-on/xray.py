"""The machine. Blender adds up how much of everything each ray goes through; nothing is lit and nothing has a surface.

A solid is worth minus the distance where a ray goes in and plus the distance where it comes out, so a closed shape adds up to its own thickness. A sheet is worth its thickness over the angle it is met at, which is
why folds and edges glow. Red channel: what grew (cloth, leather, paper, wood). Green: glass and plastic. Blue: metal. Whose it is (his, hers, theirs, the machine's) is a view layer, so they can meet later (develop.py)."""
import bpy, math

S = D = None; WHO = ("his", "hers", "ours", "belt"); COL = {}


def start(w=1920, h=1080, samples=16, who=WHO):
    global S, D
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; S.render.engine = "CYCLES"; c = S.cycles; c.samples = samples; c.use_denoising = False; c.use_adaptive_sampling = False; c.transparent_max_bounces = 1024; c.max_bounces = 0; c.sample_clamp_direct = c.sample_clamp_indirect = 0; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.3
    r = S.render; r.resolution_x, r.resolution_y, r.film_transparent = w, h, True; r.image_settings.media_type = "MULTI_LAYER_IMAGE"; r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "32"; r.image_settings.exr_codec = "ZIP"; r.fps = 24; S.view_settings.view_transform = "Raw"; r.threads_mode = "FIXED"; r.threads = 6; r.use_persistent_data = True
    W = D.worlds.new("none"); W.use_nodes = True; W.node_tree.nodes["Background"].inputs[1].default_value = 0 if "Background" in W.node_tree.nodes else 0; S.world = W
    first = S.view_layers[0]; first.name = who[0]
    for n in who: COL[n] = D.collections.new(n); S.collection.children.link(COL[n])
    for n in who[1:]: S.view_layers.new(n)
    for L in S.view_layers:
        L.use_pass_combined = True; L.use_pass_z = False
        for c in L.layer_collection.children: c.exclude = c.name != L.name
    return S


def camera(at=(0, 0, 3.2), look=(0, 0, 0), wide=1.45):
    """Straight down, a long lens: wide is how many metres of belt it sees across"""
    from mathutils import Vector
    c = D.cameras.new("eye"); o = D.objects.new("eye", c); S.collection.objects.link(o); o.location = at; d = Vector(look) - Vector(at); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); c.sensor_width = 36; c.lens = 36 * d.length / wide; c.clip_end = 50; S.camera = o; return o


CH = dict(org=0, gls=1, met=2)
# what a surface is like: scale of the grain per metre, stretched how, how many millimetres of it, and how sharp
GRAIN = dict(leather=("vor", (420, 420, 420), .9), wood=("wave", (1, 1, 1), 1.1), cast=("noise", (700, 700, 700), .16), brushed=("noise", (90, 2600, 90), .14), glass=("noise", (160, 160, 160), .30), cloth=("noise", (900, 900, 900), .3), card=("noise", (1500, 160, 160), .8))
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
    how, sc, mm = GRAIN[grain]; tc = N("TexCoord").outputs["Object"]; mp = N("Mapping", None, (tc,)); mp.inputs["Scale"].default_value = sc
    if how == "vor":  # pores and creases: thin along the edges of every cell
        v = N("TexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 1.; L(mp.outputs[0], v.inputs["Vector"]); z = N("TexNoise"); z.inputs["Scale"].default_value = 60.; z.inputs["Detail"].default_value = 6; L(tc, z.inputs["Vector"]); tex = ma("ADD", ma("MULTIPLY", ma("MINIMUM", v.outputs[0], .22), 3.2), ma("MULTIPLY", ma("SUBTRACT", z.outputs[0], .5), 2.4))
    elif how == "wave":  # the rings of a plank, and its fibres
        w = N("TexWave"); w.wave_type = "RINGS"; w.inputs["Scale"].default_value = 34.; w.inputs["Distortion"].default_value = 7.; w.inputs["Detail"].default_value = 4.; w.inputs["Detail Scale"].default_value = 2.2; L(mp.outputs[0], w.inputs["Vector"]); q = N("Mapping", None, (tc,)); q.inputs["Scale"].default_value = (160, 1500, 900); z = N("TexNoise"); z.inputs["Scale"].default_value = 1.; z.inputs["Detail"].default_value = 3; L(q.outputs[0], z.inputs["Vector"]); tex = ma("ADD", ma("MULTIPLY", w.outputs["Fac"] if "Fac" in w.outputs else w.outputs[1], .75), ma("MULTIPLY", z.outputs[0], .75))
    else: z = N("TexNoise"); z.inputs["Scale"].default_value = 1.; z.inputs["Detail"].default_value = 5; z.inputs["Roughness"].default_value = .65; L(mp.outputs[0], z.inputs["Vector"]); tex = ma("MULTIPLY", ma("MAXIMUM", ma("SUBTRACT", z.outputs[0], .30), 0.), 2.6)
    if sheet is None: d = N("CameraData").outputs["View Distance"]; s = ma("MULTIPLY_ADD", g.outputs["Backfacing"], 2., -1.); v = ma("ADD", ma("MULTIPLY", ma("MULTIPLY", d, s), 100. * mu), ma("DIVIDE", ma("MULTIPLY", tex, .1 * mm * mu * much), ma("MAXIMUM", c, .3)))
    else: k = min(1., mm * 1.0 * much) * .75; v = ma("DIVIDE", ma("MULTIPLY", ma("ADD", 1 - k * .55, ma("MULTIPLY", tex, k)), .1 * sheet * mu), c)
    e = N("Emission"); col = [0., 0., 0., 1.]; col[CH[kind]] = 1.; e.inputs[0].default_value = col; L(v, e.inputs[1]); a = N("AddShader"); L(e.outputs[0], a.inputs[0]); L(N("BsdfTransparent").outputs[0], a.inputs[1]); L(a.outputs[0], N("OutputMaterial").inputs[0]); return m


def shoot(path): S.render.filepath = path; bpy.ops.render.render(write_still=True)
