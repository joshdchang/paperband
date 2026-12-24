"""The cave, moving. One wall, painted over and over: each drawing is rubbed away before the next goes on top, and never quite goes.   ./blend.sh cave.py plates | ./blend.sh cave.py FROM TO  -> out/draw/cave"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np, math, time, world as w, puppet as p_
from scipy import ndimage as nd
from sculpt import Lump, turn
from people import FLIP
import rock; rock.BARE = True
from puppet import key, snap, bounce, pose, dig
HERE = os.path.dirname(os.path.abspath(__file__)); END = 156; EVERY = 4; WIDE = (1.0, 9.2, 3.77, 8.3825); PX = 3400
SHOTS = [(0, 60, 2, WIDE, 2100), (60, 88, 2, (1.4, 6.6, 4.62, 7.545), 2100), (88, 132, 2, (3.3, 8.5, 4.62, 7.545), 2100), (132, 156, 2, WIDE, 2100)]
BALL = [(16, 4.75, 7.6), (30, 4.95, 5.56), (42, 4.80, 5.56), (52, 4.70, 3.9)]
def ball(f): return bounce(f, *BALL)
def when(f): return f // EVERY * EVERY
def dog(f):
    if f < 44: return None
    d = float(key(f, (44, 0.), (56, 1.))); X = 4.64; yaw = float(snap(f, (0, -26.), (56, -154.), (84, -27.), (116, -86.), n=2, over=0)); hx = float(snap(f, (0, X), (56, X - .55), (60, X - .82), (84, X + .60), (116, X + .12), n=2, over=0)); pat = 1. if 96 <= f < 116 and (f // 8) % 2 == 0 else 0.; hz = 7.25 - 1.20 * d - .07 * pat; roll = float(snap(f, (0, 88.), (56, -2.), (84, -6.), (96, -12.), (116, 2.), n=2, over=0)); neck = 7.35 - 1.02 * d
    if f >= 132: roll = float(key(f, (132, 2.), (137, 92.))); yaw = float(key(f, (132, -86.), (137, -40.))); hx = float(key(f, (132, X + .12), (140, 4.70))); hz = float(key(f, (132, 6.05), (136, 6.05), (142, 5.2), (152, 3.2))); neck = max(4.2, hz + .5)
    paws = dig(f, (X, 6.75 - .4 * d), y=-.6, per=16) if f < 56 else ((3.98, -.7, 5.48), (5.25, -.7, 5.48)) if f < 132 else dig(f, (4.7, 5.1), y=-.6, per=16)
    return pose(top=8.0, neck=neck, head=(hx, -.40 if f >= 54 else -.2, hz), yaw=yaw, roll=roll, s=.74, jaw=4 if f < 84 or f >= 132 else 16, tongue=0. if f < 92 or f >= 132 else .9, swing=.6 * (1 if f // 4 % 2 else -1), ears=(180, 200) if f < 54 or f >= 138 else (0, 6), paws=paws, look=(.95, -.2, .1), lid=1. if 100 <= f < 112 or f in (124,) else 0.)


def bison(L, at, s, face, ph, skid=0.):
    b = Lump.sub(L, at, (FLIP if face < 0 else np.eye(3)) @ turn(roll=-7 * skid + 4 * math.sin(ph)), s); q = "beast"; b.limb(q, [(-.75, 0, .95), (-.3, 0, .98), (.25, 0, 1.10), (.62, 0, 1.08)], [.30, .36, .44, .30], k=.2); hd = .10 * math.sin(ph + 1) - .10 * skid; b.limb(q, [(.6, 0, 1.08), (.95, 0, .94 + hd), (1.20, 0, .70 + hd)], [.29, .19, .095], k=.1); b.limb("dark", [(.95, 0, .74 + hd), (.98, 0, .55 + hd), (1.05, 0, .42 + hd)], [.10, .06, .015], k=.03)
    [b.limb("dark", [(.88, 0, 1.12 + hd), (1.06 + .06 * i, 0, 1.26 + hd), (1.26 + .05 * i, 0, 1.26 + hd), (1.34 + .02 * i, 0, 1.46 + hd)], [.05, .045, .032, .012], k=.02, n=9) for i in (0, 2)]; b.limb(q, [(-1.02, 0, 1.05), (-1.28, 0, 1.12 + .1 * math.sin(ph)), (-1.50, 0, .95 + .2 * math.sin(ph))], [.05, .025, .045], k=.03, n=8)
    for i, (x, r) in enumerate(((-.78, .22), (-.55, .20), (.38, .20), (.62, .18))): a = ph + (0, .7, 2.6, 3.3)[i]; dx = .52 * math.sin(a) * (1 - skid) + (.42 if i > 1 else .30) * skid; lift = max(0, math.cos(a)) * .30 * (1 - skid); b.limb(q, [(x, 0, .80), (x + dx * .45 + (.05 if i > 1 else -.05), 0, .44 + lift * .5), (x + dx, 0, .06 + lift)], [r, r * .42, r * .20], k=.08)
    return b.w((1.02, 0, 1.0 + hd))
def hunter(L, at, s, face, hands, elb, feet, spear=None, lean=0., head=(.10, 0, 1.68)):
    b = L.sub(at, (FLIP if face < 0 else np.eye(3)) @ turn(roll=lean), s); g = "beast"; b.limb(g, [(-.02, 0, .78), (.0, 0, 1.05), (.03, 0, 1.38)], [.13, .10, .18], k=.08); b.egg(g, head, (.155, .1, .175), k=.03); b.limb(g, [(.03, 0, 1.4), np.array(head) * (.7, 1, 1) - (0, 0, .08)], .06, k=.03); [b.limb(g, [np.array(head) + (-.12, 0, .15), np.array(head) + (-.22 - .09 * i, 0, .27 + .02 * i)], [.04, .015], k=.02) for i in range(3)]
    for i in (0, 1): b.limb(g, [(.03, 0, 1.40), elb[i], hands[i]], [.09, .058, .038], k=.04); m_ = (np.array((-.02, 0, .80)) + feet[i]) / 2 + (.10, 0, .04); b.limb(g, [(-.02, 0, .80), m_, feet[i]], [.125, .088, .042], k=.05); b.cone(g, feet[i], np.array(feet[i]) + (.14, 0, .0), .037, .022, k=.02)
    return b


class Wall:
    D = 300; x0, x1, z0, z1 = .6, 9.6, 4.8, 7.4
    def __init__(A):
        A.W, A.H = int((A.x1 - A.x0) * A.D), int(round((A.z1 - A.z0) * A.D)); q = A.q = np.random.default_rng(4); h = A.h = 1 / A.D; A.X = A.x0 + (np.arange(A.W) + .5) * h; A.Z = A.z1 - (np.arange(A.H) + .5) * h; A.XX, A.ZZ = np.meshgrid(A.X, A.Z); import rock
        lump = nd.map_coordinates(rock.relief()[9], [(7.4 - A.ZZ) / 2.6 * (rock.relief()[4] - 1), (A.XX + .4) / 12.8 * (rock.relief()[5] - 1)], order=1, mode="nearest"); g = nd.gaussian_filter(q.normal(size=(A.H, A.W)), 1.3); A.grain = (g / g.std() * .13 + np.clip(lump * 3, -1, 1) * .21).astype(np.float32); f = lambda s: (lambda a: cv2.resize((a / a.std()).astype(np.float32), (A.W, A.H), interpolation=cv2.INTER_CUBIC))(nd.gaussian_filter(q.normal(size=(A.H // 5, A.W // 5)), s))
        base, stain = f((14, 40)), f((22, 5)); lime, och, dk = (np.array(w.rgb(v)) for v in ("#d9b98a", "#b98448", "#6b4527")); t = np.clip(.5 + .28 * base + .12 * stain, 0, 1)[..., None]; C = lime * t + och * (1 - t); k = np.clip(-lump * 2.4 + .15 * (stain < -.9), 0, .75)[..., None]; A.bare = (C * (1 - k) + dk * k).astype(np.float32); A.col = np.zeros((A.H, A.W, 3), np.float32); A.amt = np.zeros((A.H, A.W), np.float32); A.ink = {k: np.array(w.rgb(c), np.float32) for k, c in dict(red="#b03a10", yel="#dc9420", blk="#120c09", umb="#5a2410", pale="#f3e6cb", hand="#c8280e", dkred="#6e1f0a").items()}; A.wobble = [np.clip(nd.gaussian_filter(q.normal(size=(A.H // 4, A.W // 4)), 9) * 9 * 1.6 + .5, 0, 1) for _ in range(3)]; A.wobble = [cv2.resize(v.astype(np.float32), (A.W, A.H)) for v in A.wobble]; A.n = 0
    def put(A, a, c, box=None):
        s = box or np.s_[:, :]; a = np.clip(a + A.grain[s] * 1.3 * (a > .02), 0, 1).astype(np.float32); a = cv2.GaussianBlur(np.clip((a - .30) * 2.4, 0, 1), (0, 0), .7) * .94; A.col[s] = A.col[s] * (1 - a[..., None]) + np.asarray(c, np.float32) * a[..., None]; A.amt[s] = A.amt[s] * (1 - a) + a
    def rub(A, keep=.42):
        """a wet hand across the last one"""
        A.amt = cv2.GaussianBlur(A.amt, (0, 0), 1.5) * keep; A.amt[A.amt < .035] = 0; A.col = cv2.GaussianBlur(A.col, (0, 0), 1.2)
    def body(A, L, inks, belly=.35, fill=1., line=1., wide=.030, soft=None):
        """whatever is in the Lump, blown on in colour and drawn round in charcoal"""
        x0, x1, z0, z1, h = A.x0, A.x1, A.z0, A.z1, A.h; what, near, face, names = L.look(x0, x1, z0, z1, h, -3, 3); m = what >= 0
        if not m.any(): return m
        rr, cc = np.nonzero(m); p = 40; s = np.s_[max(0, rr.min() - p):rr.max() + p, max(0, cc.min() - p):cc.max() + p]; what, m, face, near = what[s], m[s], face[s], near[s]; d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3) * h; o = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 3) * h; up = cv2.GaussianBlur((np.clip(face[..., 2] * .5 + .5, 0, 1) * m).astype(np.float32), (0, 0), 3)
        for i, n in enumerate(names):
            c, solid = inks.get(n, (None, 0)) if isinstance(inks, dict) else (inks, 0)
            if c is not None and (what == i).any(): g = cv2.GaussianBlur((what == i).astype(np.float32), (0, 0), 1.0); A.put(g * (.97 if solid else fill * np.clip(belly + (1 - belly) * up * 1.35 + .30 * np.exp(-d / .035), 0, 1.) * .95), A.ink[c], s)
        width = wide * (.55 + .75 * A.wobble[A.n % 3][s]); A.put(np.clip(1.25 - np.where(m, d, o) / width, 0, 1) * line, A.ink["blk"], s)
        if len(names) > 1:  # where one part of him is in front of another
            e = np.zeros(what.shape, bool); e[:-1] |= (what[:-1] != what[1:]); e[:, :-1] |= (what[:, :-1] != what[:, 1:]); e[:-1] |= np.abs(near[:-1] - near[1:]) > .07; e[:, :-1] |= np.abs(near[:, :-1] - near[:, 1:]) > .07; o = cv2.distanceTransform((~(e & m)).astype(np.uint8), cv2.DIST_L2, 3) * h; A.put(np.clip(1.25 - o / (width * .55), 0, 1) * line * .9 * m, A.ink["blk"], s)
        return s, m
    def hairs(A, p, slide):
        """strokes down him, which run the way he is going"""
        r = np.random.default_rng(9); P, rad = p_.spine(p); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; M = np.zeros((A.H, A.W), np.float32)
        for i in range(300):
            s = (r.uniform(0, 5) + slide) % 5.; u = r.uniform(-.85, .85)
            if s > g[-1] - .25: continue
            x, z, k = np.interp(s, g, P[:, 0]), np.interp(s, g, P[:, 2]), np.interp(s, g, rad); j = min(len(P) - 2, int(np.searchsorted(g, s)))
            if math.hypot(x - p['head'][0], z - p['head'][2]) < .75 * p['s'] + .08: continue
            j = j; t = P[j + 1] - P[j]; t = np.array((t[0], t[2])) / (np.hypot(t[0], t[2]) + 1e-6); n = np.array((-t[1], t[0])); q = np.array((x, z)) + n * u * k * .92; l = r.uniform(.08, .17); e = q + t * l + n * u * .05; pt = lambda v: (int((v[0] - A.x0) * A.D * 16), int((A.z1 - v[1]) * A.D * 16)); cv2.line(M, pt(q), pt(e), float(r.uniform(.6, .95)), int(r.integers(2, 5)), cv2.LINE_AA, 4)
        A.put(M, A.ink["blk"])
    def handprint(A, x, z, s, roll, c="pale", under=None):
        L = Lump((x, 0, z), turn(roll=roll), s); g = "beast"; L.egg(g, (0, 0, -.1), (.34, .1, .36), k=.05); [L.cone(g, (.20 * math.sin(a), 0, .1), (.20 * math.sin(a) + l * math.sin(a * 1.05), 0, .12 + l * math.cos(a)), .085, .06, k=.03) for a, l in ((-.42, .56), (-.12, .68), (.16, .64), (.45, .50))]; L.cone(g, (.22, 0, -.2), (.60, 0, .16), .09, .065, k=.05); what = L.look(A.x0, A.x1, A.z0, A.z1, A.h, -3, 3)[0]; under is None or p_.head(under, A.p); A.put((what >= 0) * (1. if under is None else under.look(A.x0, A.x1, A.z0, A.z1, A.h, -3, 3)[0] < 0) * .92, A.ink[c])
    def draw(A, f):
        """one more drawing on top of the last"""
        A.rub(.54 if A.n else 0.); A.n += 1
        if A.n == 1:  # the old ones that were here before
            for x, s, fc, c in ((8.4, .9, -1, "yel"), (2.2, .8, 1, "umb")): L = Lump(); bison(L, (x, 0, 5.3), s, fc, x); A.body(L, c, .1, .5, .5, .018)
        ph = f / 24 * 2 * math.pi * 1.6
        if f < 104:  # he comes on like a train, and thinks again
            if f < 56: x = float(np.interp(f, [0, 52], [-.4, 2.05])); L = Lump(); e = bison(L, (x, 0, 5.24), 1.02, 1, ph)
            elif f < 68: L = Lump(); e = bison(L, (2.15, 0, 5.24), 1.02, 1, 0, 1.)
            else: L = Lump(); e = bison(L, (2.05 - .125 * (f - 68), 0, 5.24 + .05 * math.sin(ph * 2)), 1.02, -1, ph)
            A.body(L, dict(beast=("red", 0), dark=("blk", 1))); r = .075 if 56 <= f < 80 else .045; d = np.hypot(A.XX - e[0], A.ZZ - e[2]); A.put(np.clip((r - d) / .012, 0, 1), A.ink["pale"]); A.put(np.clip((r * .5 - np.hypot(A.XX - e[0] - .02, A.ZZ - e[2])) / .01, 0, 1), A.ink["blk"])
        # the one with the spear, and the one behind him
        sh = .03 * (-1) ** (f // 4); st = float(snap(f, (0, 0.), (88, 1.), n=2, over=0)); pat = 96 <= f < 116; dn = pat and (f // 8) % 2 == 0; far = float(key(f, (84, 0.), (96, 1.), (116, 1.), (124, .55))); x = 7.15 - 1.36 * far + (0 if f > 60 else sh); L = Lump()
        if f < 72: hs, el = ((.60, 0, 1.36 + sh), (.02, 0, 1.40 + sh)), ((.35, 0, 1.30), (-.28, 0, 1.38))
        else: hs, el = ((.80, 0, (1.24 if dn else 1.52) if pat else 1.05 if f < 96 else 1.45), (-.12, 0, 1.30)), ((.46, 0, 1.32), (-.24, 0, 1.12))
        b = hunter(L, (x, 0, 5.24), .92, -1, hs, el, ((-.34 - .1 * (f < 60), 0, .05), (.26, 0, .05)), lean=-8 if f < 60 else 4 * far, head=(.10 if f > 60 else .02, 0, 1.68)); A.body(L, "umb", .8, 1., 1., .016)
        if f < 88: a = b.w(hs[1]); d = np.array((-1., 0, .06 + sh)); s = Lump(); s.cone("beast", a - d * .5, a + d * 1.02, .020, .015, k=0); s.cone("beast", a + d * 1.0, a + d * 1.25, .055, .003, k=0); A.body(s, "blk", 1., 1., 1., .008)
        else: s = Lump(); s.cone("beast", (x + .75, 0, 5.30), (x + 1.95, 0, 5.34), .020, .015, k=0); A.body(s, "blk", 1., 1., 1., .008)
        L = Lump(); hunter(L, (8.25 - .35 * far + sh * (f < 88), 0, 5.26), .74, -1, ((.30, 0, 1.52 + sh), (-.02, 0, 1.62 - sh)) if f < 72 else ((.42, 0, 1.75 + .1 * (-1) ** (f // 4)), (-.36, 0, 1.75 - .1 * (-1) ** (f // 4))), ((.34, 0, 1.20), (-.20, 0, 1.30)), ((-.30, 0, .05), (.26, 0, .05))); A.body(L, "umb", .8, 1., 1., .014)
        p = dog(f)
        if p:
            L = Lump(); p_.hound(L, p); A.body(L, dict(coat=("red", 0), coat2=("dkred", 0), tan=("yel", 0), nose=("blk", 1), white=("pale", 1), black=("blk", 1), pink=("hand", 1), mouth=("blk", 1)), .5, 1., 1., .034); A.hairs(p, float(key(f, (44, 0.), (56, .8), (132, .9), (156, 3.8))))
            if f >= 100: P, r = p_.spine(p); g = float(key(f, (132, 0.), (152, 2.6))); A.p = p; A.handprint(4.86 + .02 * g, 6.44 + .18 * (f >= 116) - g, .46, -72, under=Lump())
        if 88 <= f < 116: L = Lump(); b = L.sub((x, 0, 5.24), FLIP @ turn(roll=4 * far), .92); b.limb('beast', [(.03, 0, 1.40), el[0], hs[0]], [.09, .062, .048], k=.04); [b.limb('beast', [hs[0], np.array(hs[0]) + (.17 * math.cos(q), 0, .17 * math.sin(q))], [.034, .024], k=.02) for q in (-.7, -.25, .2, .65)]; A.body(L, 'umb', .8, 1., 1., .016)  # his arm, over the dog
        for i in range(6): A.put(np.clip(1.5 - np.hypot(A.XX - 8.9 - .02 * i, A.ZZ - 6.6 + .13 * i) / .034, 0, 1), A.ink["red"])
        return np.clip(A.bare * (1 - A.amt[..., None]) + A.col * (A.amt[..., None] > 0) * A.amt[..., None], 0, 1)


def neutral(c):
    """light into picture, the way Blender's Khronos view does it"""
    c = np.maximum(c, 0); x = c.min(-1, keepdims=True); off = np.where(x < .08, x - 6.25 * x * x, .04); c = c - off; pk = c.max(-1, keepdims=True); s = .8 - .04; d = 1 - s; new = 1 - d * d / (np.maximum(pk, s) + d - s); q = np.where(pk < s, c, c * new / np.maximum(pk, 1e-6)); g = 1 - 1 / (.15 * (pk - new) + 1); q = np.where(pk < s, q, q * (1 - g) + new * g); q = np.clip(q, 0, 1); return np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055)
def plates():
    """the wall under each of its lamps, in grey, and where on the wall every dot of the picture is"""
    import bpy, rock, stage
    S = w.fresh(); S.render.film_transparent = True; bg = S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.80, .88, 1, 1); rock.paint = lambda r: (np.zeros((*r.shape, 4), np.float32), None); rock.build(S); m = bpy.data.materials["rock"]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); [m.node_tree.links.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value = (.5, .5, .5, 1); stage.look(PX, WIDE); L = [o for o in bpy.data.objects if o.type == "LIGHT"]; out = os.path.join(HERE, "out", "cave"); os.makedirs(out, exist_ok=True); C = S.cycles; S.render.engine = "CYCLES"; C.samples = 48; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; S.render.threads_mode = "FIXED"; S.render.threads = 10; I = S.render.image_settings; I.file_format = "OPEN_EXR"; I.color_mode = "RGBA"; I.color_depth = "16"
    for k in range(4): bg.inputs[1].default_value = .34 if k == 3 else 0.; [setattr(o, "hide_render", i != k) for i, o in enumerate(L)]; S.render.filepath = f"{out}/lamp{k}.exr"; bpy.ops.render.render(write_still=True)
    C.samples = 4; C.use_denoising = False; I.color_depth = "32"; [setattr(o, "hide_render", True) for o in L]; bg.inputs[1].default_value = 0.
    for mt in bpy.data.materials:
        if mt.name not in ("rock", "drip"): continue
        t = mt.node_tree; e = t.nodes.new("ShaderNodeEmission"); o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); t.links.new(e.outputs[0], o.inputs[0])
        if mt.name == "rock": a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "uv2"; t.links.new(a.outputs["Vector"], e.inputs[0])
        else: e.inputs[0].default_value = (0, 0, 1, 1)
    S.render.filepath = f"{out}/where.exr"; bpy.ops.render.render(write_still=True)
def keep():  # as plain numbers, the right way up
    import bpy
    for n in ("lamp0", "lamp1", "lamp2", "lamp3", "where"): i = bpy.data.images.load(os.path.join(HERE, "out", "cave", n + ".exr")); i.colorspace_settings.name = "Non-Color"; x, y = i.size; a = np.zeros(x * y * 4, np.float32); i.pixels.foreach_get(a); np.save(os.path.join(HERE, "out", "cave", n), a.reshape(y, x, 4)[::-1].astype(np.float32 if n == "where" else np.float16))
def film(a, b):
    """the painting, on the wall, by the light of the fire at each moment"""
    os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; g = os.path.join(HERE, "out", "cave"); out = os.path.join(HERE, "out", "draw", "cave"); os.makedirs(out, exist_ok=True); rd = lambda n: np.load(f"{g}/{n}.npy").astype(np.float32); lamp = [rd(f"lamp{k}")[..., :3] for k in range(4)]; al = rd("lamp3")[..., 3]; wh = rd("where"); u, v = wh[..., 0], wh[..., 1]; drip = np.clip(wh[..., 2], 0, 1)[..., None]; A = Wall(); ux = u * 12.8 - .4; vz = 4.8 + v * 2.6; mx = ((ux - A.x0) * A.D - .5).astype(np.float32); my = ((A.z1 - vz) * A.D - .5).astype(np.float32); r = np.random.default_rng(1); fl = [nd.gaussian_filter1d(r.normal(size=END + 40), 1.6) for _ in range(3)]; fl = [1 + .16 * x / x.std() for x in fl]; paint = None
    for f in range(0, b, 2):
        if f % EVERY == 0: t = time.time(); paint = A.draw(f).astype(np.float32)
        if f < a: continue
        alb = cv2.remap(paint, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); lit = sum(lamp[k] * max(.35, fl[k][f + 20]) for k in range(3)) + lamp[3]; c = lit * (alb / .5 * (1 - drip) + drip); c = neutral(c); s = shot(f); W0 = WIDE; k = PX / (W0[1] - W0[0]); x0, x1, z0, z1 = s[3]; y = slice(int((W0[3] - z1) * k), int((W0[3] - z0) * k)); x = slice(int((x0 - W0[0]) * k), int((x1 - W0[0]) * k)); im = np.concatenate([c[..., ::-1], al[..., None]], -1)[y, x]; im = cv2.resize(im, (s[4], int(round(s[4] * (z1 - z0) / (x1 - x0)))), interpolation=cv2.INTER_AREA); cv2.imwrite(f"{out}/{f:04d}.png", (np.clip(im, 0, 1) * 255).round().astype(np.uint8)); f % 12 or print("frame", f, round(time.time() - t, 1), flush=True)
def shot(f): return next(s for s in SHOTS if s[0] <= f < s[1])
if __name__ == "__main__":
    if sys.argv[1] == "plates": plates(); keep()
    elif sys.argv[1] == "keep": keep()
    else: film(int(sys.argv[1]), int(sys.argv[2]))
