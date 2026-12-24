"""Dinosaurs, in plasticine: rolled, pinched, pressed on with a thumb and never quite clean."""
import os, numpy as np, math, world as w
from sculpt import Lump, turn, noise, curve
INK = dict(coat="#b4501a", tan="#e39a52", nose="#17130f", white="#f4efe2", black="#15120f", pink="#ee6f86", mouth="#7c1430", collar="#1f49b8", rex="#b8257c", rexbelly="#f08cae", tooth="#fbf6e6", tri="#3f8fd6", tribelly="#a9d8f0", horn="#f3e6c8", frill="#ef5a34", steg="#6fb52f", plate="#e8632a", baby="#7f5bc4", babybelly="#cdb6f0", sky="#4fd0d6", cloud="#eef3ea", sun="#f2663b", grass="#2f8f3f", grass2="#64b545", dirt="#7a2f55", dirt2="#a8446a", dirt3="#4d1f4f", rock="#5b3146", lava="#ff5a1c", fern="#1f7a46", fern2="#3fae4e", egg="#f3dcc0", spot="#d98a5a", ball="#ffea00", seam="#fffbe0")
FLIP = np.diag([-1., 1., 1.])


ODD = dict(rex="#ff7ab8", grass="#b7d84a", dirt="#e07a9c", dirt2="#ffb0c0", dirt3="#8a3a78", rock="#9a5a7c", steg="#d6e85a", tri="#a6dcf4", plate="#ffb04a", coat="#f0a24a", coat2="#c8641e", tan="#fbd79a", sky="#a8ecec", fern="#7cc46a", fern2="#b8e070", rexbelly="#ffd0dc", egg="#e8b98c", pink="#ffb0b8", frill="#ffc06a", cloud="#c8dcdc", lava="#ffb03a", baby="#b89ae8", horn="#d8b98a")
def stuff(name, colour, shine=.42, prints=1., rest=False):
    """plasticine that has been in and out of its box: two colours never quite mixed, thumbs all over it"""
    import maps, zlib
    m = w.Mat("clay_" + name); P = m.attr("rest").outputs["Vector"] if rest else m.new("TexCoord").outputs["Object"]; c = np.array(w.rgb(colour)); lo = tuple(c * (.52, .50, .60)); hi = tuple(np.clip(c * 1.22 + .015, 0, 1)); odd = w.rgb(ODD.get(name, colour)); hsh = zlib.crc32(name.encode())
    # pulled and folded, so the streaks run and double back
    sw = m.new("TexNoise"); sw.inputs["Scale"].default_value = .9; sw.inputs["Detail"].default_value = 2; m.put(sw.inputs["Vector"], P); far = m.new("VectorMath", operation="SCALE"); m.put(far.inputs[0], sw.outputs["Color"]); far.inputs["Scale"].default_value = 2.6; add = m.new("VectorMath", operation="ADD"); m.put(add.inputs[0], P); m.put(add.inputs[1], far.outputs[0]); pull = m.new("Mapping"); m.put(pull.inputs["Vector"], add.outputs[0]); pull.inputs["Scale"].default_value = (1.1, 1.1, 5.2); pull.inputs["Rotation"].default_value = (.5, .7, hsh % 7); st = m.new("TexNoise"); st.inputs["Scale"].default_value = 1.5; st.inputs["Detail"].default_value = 5; st.inputs["Roughness"].default_value = .55; m.put(st.inputs["Vector"], pull); band = st.outputs[0]
    col = m.mix(m.ramp(band, (.36, 0.), (.60, 1.)), lo, tuple(c)); col = m.mix(m.ramp(band, (.52, 0.), (.70, .85)), col, hi)
    v = {"sky": .26, "coat": .34, "coat2": .3, "tan": .34, "grass": .4}.get(name, .5)
    if prints: col = m.mix(m.ramp(band, (.555, 0.), (.575, v), (.590, v), (.615, 0.)), col, odd); col = m.mix(m.ramp(band, (.395, 0.), (.41, v * .6), (.425, 0.)), col, odd)
    at = m.new("Mapping"); m.put(at.inputs["Vector"], P); at.inputs["Scale"].default_value = (1 / 2.5,) * 3; at.inputs["Location"].default_value = (hsh % 101 / 101, hsh % 57 / 57, hsh % 83 / 83); t = m.new("TexImage"); t.image = maps.image("thumbs"); t.projection = "BOX"; t.projection_blend = .28; m.put(t.inputs[0], at); q = m.new("SeparateColor"); m.put(q.inputs[0], t.outputs[0]); ridge, push, nick, lint = q.outputs[0], q.outputs[1], q.outputs[2], t.outputs[1]
    col = m.mix(m.math("MULTIPLY", m.ramp(push, (.18, 1.), (.50, 0.)), .16 * prints), col, hi); col = m.mix(m.math("MULTIPLY", m.ramp(ridge, (.20, 1.), (.48, 0.)), .34 * prints), col, lo); col = m.mix(m.math("MULTIPLY", nick, .45), col, lo)
    dirt = m.ramp(m.noise(30, 4, P, .7), (.64, 0.), (.74, .30)); col = m.mix(dirt, col, w.rgb("#4a3c44")); col = m.mix(m.math("MULTIPLY", lint, .75), col, (.86, .84, .80))
    if rest: col = m.mix(m.attr("hand").outputs["Fac"], col, w.rgb("#f6e6c4"))  # where somebody patted him, once
    b = m.bump(m.noise(4.2, 3, P, .55), .50, .05); b = m.bump(push, .75 * max(.3, prints), .055, b); b = m.bump(ridge, .62 * prints, .0075, b) if prints else b; b = m.bump(m.math("SUBTRACT", 1., nick), .65, .014, b); b = m.bump(m.noise(70, 3, P, .6), .16, .006, b)
    rough = m.math("ADD", shine - .06, m.math("ADD", m.math("MULTIPLY", push, .16), m.math("MULTIPLY", m.math("ABSOLUTE", m.math("SUBTRACT", ridge, .5)), .22)))
    m.bsdf(Base_Color=col, Roughness=rough, Normal=b, Subsurface_Weight=.12, Subsurface_Radius=(.08, .04, .03), Subsurface_Scale=.6, Specular_IOR_Level=.46); return m


def handled(V, F, rng, each=.055, deep=.020):
    """pushed about: a dent wherever a finger has been, and what it pushed aside standing up round it"""
    from scipy.spatial import cKDTree
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a); area = np.linalg.norm(fn, axis=1).sum() / 2; N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; n = int(min(900, area / each))
    if n < 1: return V
    T = cKDTree(V); D = np.zeros(len(V)); f = rng.choice(len(F), n, p=np.linalg.norm(fn, axis=1) / (2 * area))
    for p, r in zip(V[F[f, 0]], rng.uniform(.05, .135, n)):
        i = np.array(T.query_ball_point(p, 2.1 * r)); d = np.linalg.norm((V[i] - p) * (1, 1, 1), axis=1) / r; k = deep * rng.uniform(.3, 1.) * r / .09; D[i] += k * (.42 * np.exp(-((d - 1.35) / .30) ** 2) - np.exp(-(d / .92) ** 4))
    return V + N * np.clip(D, -.045, .03)[:, None] * (1 if np.einsum("ij,ij->i", fn, (a + b + c) / 3 - V.mean(0)).sum() > 0 else -1)


def eye(L, c, r, look, lid=None, lidtilt=0., white="white"):
    """a white ball with a black one pressed flat into it"""
    c = np.asarray(c, float); d = np.asarray(look, float); d = d / np.linalg.norm(d); L.egg(white, c, r, k=0); L.egg("black", c + d * r * .72, r * .46, k=0); L.egg("white", c + d * r * 1.12 + np.array([-.22, 0, .26]) * r, r * .12, k=0)
    if lid: L.limb(lid, [c + np.array([-1.0, -.55, .85 - lidtilt]) * r, c + np.array([0, -.75, 1.08]) * r, c + np.array([1.0, -.55, .85 + lidtilt]) * r], [r * .26, r * .36, r * .26], k=.02)


def hound(L, far=5.4):
    """his front end. He comes down through the ceiling, sees the ball, and nothing else"""
    P = [(w.dog(5.9), .28, far), (w.dog(5.3), .28, 5.25), (4.72, .26, 4.62), (4.86, .2, 4.05), (5.25, .1, 3.72)]
    R = [.60, .60, .60, .62, .50]
    if far < 6:  # he swells up out of the painting, and somebody has thumbed the edge of him down on to the rock
        import rock; P = [(w.dog(5.95), 1.02, 5.95), (w.dog(5.62), .62, 5.62), (w.dog(5.3), .30, 5.25)] + P[2:]; R = [.55, .585, .60, .60, .62, .50]
        for i, u in enumerate(np.linspace(-.46, .46, 8)):
            t = 5.80 + .34 * math.sqrt(1 - (u / .6) ** 2) + .17 * (1 + math.sin(2.1 * i + 1)) / 2 + .06; Z = np.linspace(5.30, t, 7); X = w.dog(Z) + u * (1 + .04 * (Z - 5.3)); L.limb("coat", np.c_[X, rock.depth(X, Z) + .015, Z], np.linspace(.100, .072, 7), k=.045)
    L.limb("coat", P, R, k=.12, n=16); L.limb("tan", [(4.62, -.22, 4.05), (4.92, -.32, 3.66), (5.3, -.2, 3.42)], [.16, .27, .2], k=.1)
    h = L.sub((5.78, -.12, 3.93), turn(yaw=-24, roll=-9), 1.0)
    L.limb("coat", [(5.1, .12, 3.8), (5.5, .0, 3.88), (5.75, -.05, 3.95)], [.46, .42, .42], k=.15)
    h.egg("coat", (0, 0, .05), (.56, .47, .47), k=.1).cone("coat", (.3, 0, .02), (1.18, 0, -.10), .33, .20, k=.14).egg("coat", (.22, -.17, .36), (.24, .2, .2), k=.12).egg("coat", (.22, .17, .36), (.24, .2, .2), k=.12)
    h.cone("tan", (.62, -.05, -.16), (1.24, -.02, -.17), .19, .185, k=.05).cone("tan", (.62, .05, -.16), (1.24, .02, -.17), .19, .185, k=.05).egg("nose", (1.40, 0, -.01), (.15, .165, .125), k=.03)
    j = h.sub((.38, 0, -.24), turn(roll=17)); j.cone("tan", (0, 0, -.06), (.72, 0, -.05), .20, .135, k=.05).egg("mouth", (.42, 0, .055), (.42, .15, .05), k=0)
    j.limb("pink", [(.35, -.02, .08), (.72, -.05, .12), (.92, -.12, .02), (.98, -.17, -.24), (.96, -.18, -.44)], [.10, .12, .125, .13, .12], k=.03, n=12)
    for y, l in ((-.40, -1), (.40, 1)):  # ears, thrown up behind him by the fall
        e = h.sub((-.10, y, .30)); e.limb("coat2", [(0, 0, .02), (-.20, l * .10, .10), (-.42, l * .17, -.16), (-.50, l * .20, -.55), (-.44, l * .22, -.86)] if l < 0 else [(0, 0, .04), (-.24, .1, .36), (-.52, .14, .50), (-.86, .12, .44)], [.12, .17, .22, .25, .16] if l < 0 else [.13, .2, .24, .17], k=.1, n=11)
    for y, r, x in ((-.27, .215, .36), (.20, .20, .47)):  # wide open, and the brows up off them
        eye(h, (x, y, .33), r, (.93, -.52, .10)); h.limb("tan", [(x - .20, y - .06, .60), (x - .02, y - .11, .69), (x + .15, y - .09, .62)], [.045, .07, .045], k=.03, n=6)
    for s, (a, b, c) in enumerate((((4.72, -.32, 3.95), (4.42, -.62, 3.35), (4.28, -.74, 2.86)), ((5.12, -.30, 3.62), (5.36, -.62, 3.18), (5.62, -.80, 2.98)))):  # short legs, big digging feet
        L.limb("coat", [a, b, c], [.30, .23, .17], k=.12, n=7); d = np.array([.10, -.16, -.22]) if s == 0 else np.array([.24, -.12, -.12]); q = np.asarray(c) + d * .4; L.egg("tan", q, (.27, .25, .20), turn(roll=30 if s == 0 else 12), k=.08)
        for t in (-1, 0, 1) if s or far > 6 else (): e = q + d * .62 + np.array([.05, -.05, 0]) + np.array([.15 * t, -.10 + .03 * abs(t), -.02 * abs(t)]); L.egg("tan", e, .098, k=.05); L.cone("nose", e + d * .22, e + d * .72, .042, .012, k=.0)


def rex(L, part=None, look=(.8, -.6, -.12)):
    """part: only his body, head, jaw, eyes or one of his arms, for moving"""
    on = lambda n: part in (None, n); b = L.sub((9.55, .75, 2.18), FLIP, .87)  # facing left
    if on("body"):
        b.egg("rex", (-.05, 0, 1.02), (.62, .50, .60), turn(roll=-25), k=.2).limb("rex", [(.1, 0, 1.3), (.35, 0, 1.62), (.62, 0, 1.86)], [.45, .37, .36], k=.2).limb("rex", [(-.4, 0, .9), (-1.0, .1, .62), (-1.6, .25, .55), (-2.2, .3, .78)], [.42, .30, .17, .05], k=.2, n=9)
        b.egg("rexbelly", (.27, -.12, .98), (.44, .44, .55), turn(roll=-22), k=.08)
        for y, x in ((-.36, .02), (.36, -.22)):
            b.egg("rex", (x, y, .66), (.36, .23, .42), turn(roll=14), k=.1).limb("rex", [(x + .08, y - .02, .45), (x - .06, y - .02, .22), (x + .06, y - .04, .10)], [.22, .15, .15], k=.08).egg("rex", (x + .17, y - .06, .08), (.29, .22, .11), k=.06)
            for t in (-1, 0, 1): b.cone("horn", (x + .40, y - .06 + .13 * t, .08), (x + .54, y - .07 + .14 * t, .03), .06, .02, k=.02)
        for i in range(7): t = i / 6; b.cone("frill", (-.42 - 1.35 * t, .04 + .1 * t, 1.42 - .72 * t ** .6), (-.50 - 1.4 * t, .04 + .1 * t, 1.62 - .76 * t ** .6), .10 * (1 - .5 * t), .02, k=.02)
        for x, z in ((-.25, 1.52), (.0, 1.76), (.24, 2.0)): b.cone("frill", (x - .06, 0, z), (x - .17, 0, z + .20), .11, .025, k=.02)
    h = b.sub((.86, -.04, 2.05), turn(yaw=-20, roll=-6), 1.0); j = h.sub((.0, 0, -.12), turn(roll=34))  # shouting
    if on("head"): h.egg("rex", (-.02, 0, .10), (.45, .40, .36), k=.12).egg("rex", (.52, 0, .16), (.55, .33, .24), turn(roll=-10), k=.14).egg("rex", (.94, -.14, .32), (.10, .09, .08), k=.05).egg("rex", (.94, .14, .32), (.10, .09, .08), k=.05).cut("egg", (1.02, -.19, .33), .035); h.egg("mouth", (.46, 0, .02), (.48, .25, .12), turn(roll=-10), k=0)
    if on("jaw"): j.egg("rex", (.50, 0, -.07), (.58, .30, .15), k=.1).egg("mouth", (.50, 0, .04), (.52, .235, .09), k=0).egg("pink", (.52, -.02, .10), (.36, .13, .07), turn(roll=-8), k=0)
    for i in range(6):
        for y in (-1, 1):
            x = .18 + i * .145
            if on("head"): h.cone("tooth", (x, y * (.285 - .02 * i), .015 + .026 * i), (x + .01, y * (.285 - .02 * i), -.15 + .026 * i), .055, .012, k=0)
            if on("jaw"): j.cone("tooth", (x + .02, y * (.255 - .02 * i), .03), (x + .04, y * (.25 - .02 * i), .17), .048, .012, k=0)
    if on("eyes"): lt = 0 if look[2] > -.4 else .3; eye(h, (.16, -.29, .38), .15, look, "rex", -.62 + 2 * lt); eye(h, (.22, .22, .40), .14, look, "rex", -.5 + 2 * lt)
    for i, y in enumerate((-.38, .30)):  # the arms he has
        if not on(f"arm{i}"): continue
        b.limb("rex", [(.42, y, 1.36), (.66, y - .10, 1.20), (.90, y * .62 - .10, 1.27)], [.13, .085, .075], k=.06)
        for t in (-1, 1): b.cone("horn", (.93, y * .62 - .10, 1.27 + .05 * t), (1.04, y * .5 - .12, 1.27 + .07 * t), .04, .014, k=.0)
    return b.w({None: (1.10, -.14, 1.27), "head": (.45, 0, 1.78), "eyes": (.45, 0, 1.78), "jaw": (.86, -.04, 1.93), "arm0": (.42, -.38, 1.36), "arm1": (.42, .30, 1.36)}.get(part, (0, 0, 0)))


def ball(L, c, r=.215): L.egg("ball", c, r, k=0); q = L.sub(c, None, r); [q.ring("seam", np.array(a) / np.linalg.norm(a) * .60, a, .815, .060) for a in ((.75, -.45, .75), (-.75, -.45, -.75))]


def steg(L, part=None):
    on = lambda n: part in (None, n); b = L.sub((2.05, .55, 2.22), turn(yaw=-12), 1.0)
    if on("body"):
        b.egg("steg", (0, 0, .78), (.92, .46, .52), k=.2).limb("steg", [(.7, 0, .72), (1.05, -.05, .70), (1.32, -.1, .86)], [.34, .24, .22], k=.18)
        for x, y in ((-.48, -.3), (.48, -.3), (-.38, .3), (.58, .3)): b.cone("steg", (x, y, .55), (x + .03, y - .04, .1), .23, .17, k=.12).egg("steg", (x + .06, y - .08, .07), (.21, .19, .1), k=.05)
    if on("tail"): b.limb("steg", [(-.7, 0, .72), (-1.25, .05, .62), (-1.75, .05, .92)], [.36, .2, .08], k=.18); [b.cone("horn", (-1.52 - .16 * t, 0, .82 + .08 * t), (-1.66 - .2 * t, -.2, 1.16 + .08 * t), .07, .015, k=.02) for t in (0, 1)]
    if on("head"): h = b.sub((1.45, -.12, .98), turn(yaw=-22, roll=-28)); h.egg("steg", (0, 0, 0), (.29, .23, .22), k=.1).egg("steg", (.27, 0, -.04), (.22, .17, .14), k=.1).egg("mouth", (.38, -.05, -.10), (.13, .13, .055), turn(roll=8), k=0); eye(h, (.06, -.18, .16), .105, (.6, -.55, .5), "steg", -.5); eye(h, (.16, .12, .17), .10, (.6, -.55, .5), "steg", -.4)
    at = (0, 0, 0)
    for i in range(8):
        t = i / 7; x = .92 - 2.15 * t; z = 1.06 + .32 * math.sin(math.pi * (t * .82 + .08)) - .34 * max(0, t - .7) / .3; s = .13 + .24 * math.sin(math.pi * (t * .85 + .08)); y = -.10 if i % 2 else .12
        if on(f"plate{i}"): b.egg("plate", (x, y, z + s * .55), (s * .72, .05, s), turn(roll=-14 + 26 * t), k=.02)
        if part == f"plate{i}": at = (x, y, z)
    return b.w({"head": (1.2, -.08, .85), "tail": (-.6, 0, .75)}.get(part, at))


def tri(L):
    """a small one, with a paw on its head"""
    b = L.sub((6.05, -.42, 2.18), FLIP @ turn(yaw=-28), .78); b.egg("tri", (-.35, 0, .52), (.62, .42, .42), k=.15).limb("tri", [(-.8, 0, .5), (-1.2, 0, .32), (-1.45, 0, .22)], [.26, .14, .05], k=.12)
    for x, y in ((-.68, -.26), (-.02, -.26), (-.62, .26), (0, .26)): b.cone("tri", (x, y, .4), (x, y, .12), .18, .15, k=.1).egg("tri", (x + .04, y - .03, .07), (.18, .17, .09), k=.04)
    h = b.sub((.38, 0, .72), turn(roll=12)); h.egg("frill", (-.10, 0, .16), (.10, .52, .46), turn(roll=-26), k=.0).egg("tri", (.10, 0, 0), (.36, .32, .29), k=.1).egg("tri", (.42, 0, -.10), (.24, .2, .17), k=.1).cone("horn", (.52, 0, .02), (.62, 0, .22), .07, .015, k=.01)
    for y in (-.19, .19): h.cone("horn", (.20, y, .20), (.46, y * 1.3, .50), .075, .015, k=.02)
    for i in range(7): a = math.radians(-80 + 160 * i / 6); h.egg("horn", (-.10 - .2 * math.cos(a), .50 * math.sin(a), .20 + .43 * math.cos(a)), .06, k=0)
    eye(h, (.20, -.26, .05), .105, (.5, -.6, .6), "tri", -.45); eye(h, (.26, .22, .06), .10, (.5, -.6, .6), "tri", -.45); h.egg("mouth", (.55, -.07, -.19), (.10, .12, .035), turn(roll=-14), k=0)


def ferns(L, rng):
    # each leaf a pinch
    for x, y, s, st in ((.45, -.25, 1.0, 1), (11.55, -.35, 1.05, 2), (3.7, 1.0, .8, 2), (7.6, 1.6, 1.1, 1), (11.2, 1.8, 1.3, 1), (.3, 1.7, 1.35, 2), (7.35, -.45, .5, 2)):
        for i in range(7):
            a = -1.15 + 2.3 * i / 6 + rng.normal(0, .06); l = s * rng.uniform(.75, 1.05); Q = np.array([(x + math.sin(a) * l * t * (1 + .25 * t), y - .12 * math.sin(3 * i) * t, 2.18 + l * (math.cos(a) * t * 1.15 + .25 * t - .55 * t * t * abs(math.sin(a)))) for t in np.linspace(0, 1, 9)]); L.limb("fern" if st == 1 else "fern2", Q, np.linspace(.038, .020, 9) * s ** .5, k=.01)
            for q in range(2, 9):
                d = Q[q] - Q[q - 1]; d /= np.linalg.norm(d); nrm = np.array([-d[2], 0, d[0]])
                for sd in (-1, 1): e = nrm * sd * .8 + d * .6; e /= np.linalg.norm(e); ll = .15 * s * (1.15 - q / 10); L.cone("fern" if st == 1 else "fern2", Q[q], Q[q] + e * ll, .036 * s ** .5, .017, k=.01)


def place(L, rng, film=False):
    X = np.linspace(-.6, 12.6, 34); hole = lambda x, c, r: np.abs(x - c) > r
    for k, (dz, r, y, s) in enumerate(((.02, .13, -.98, "dirt3"), (.15, .11, -1.02, "dirt"), (.245, .085, -.96, "grass"))):  # rolled out, one on another
        L.limb(s, np.c_[X, np.full(34, y), w.edge(6, X) + dz + rng.normal(0, .012, 34)], r + rng.normal(0, .008, 34), k=.03)
    c = w.dog(5.12)
    for k, (dz, r, s) in enumerate(((-.13, .13, "dirt"), (.02, .13, "dirt2"), (-.26, .10, "rock"))):
        for a, b in ((-.6, c - .70 - .05 * k), (c + .70 + .06 * k, 12.6)): x = np.linspace(a, b, 24); L.limb(s, np.c_[x, np.full(24, -.26 + .05 * k), w.edge(5, x) + dz + rng.normal(0, .012, 24)], r + rng.normal(0, .008, 24), k=.03)
    for i in range(0 if film else 15):
        a = 2 * math.pi * i / 15 + .2
        if math.sin(a) < -.25 and abs(math.cos(a)) < .80: continue  # nothing across the front of him
        L.egg(("dirt", "dirt2", "rock")[i % 3], (c + .74 * math.cos(a), .28 + .74 * math.sin(a), 4.93 + rng.uniform(-.09, .06)), rng.uniform(.13, .22), k=.04)  # pushed out round him
    for i in range(0 if film else 16): t = rng.uniform(); L.egg(("dirt", "dirt2", "rock")[i % 3], (c + rng.choice((-1, 1)) * rng.uniform(.75, 1.7), rng.uniform(-.4, .7), 4.75 - 2.2 * t ** 1.4), rng.uniform(.035, .10), k=0)
    # a volcano that has been going for some time
    v = L.sub((3.15, 2.7, 2.1)); v.cone("rock", (0, 0, .1), (0, 0, 1.75), 1.35, .30, k=.1).cut("egg", (0, 0, 2.05), (.26, .26, .20)); v.egg("lava", (0, 0, 1.92), (.25, .25, .12), k=0)
    for a, l, r in ((-1.9, 1.35, .13), (-1.2, .9, .10), (-2.5, .75, .09)): q = [(math.cos(a) * (.24 + .72 * t * l), math.sin(a) * (.24 + .78 * t * l) - .02, 1.98 - 1.25 * t * l) for t in np.linspace(0, 1, 7)]; v.limb("lava", q, np.r_[np.linspace(r, r * .8, 6), r * 1.5], k=.05)
    for i in range(9): a = rng.uniform(-.8, .8); s = rng.uniform(.3, .75); v.egg("lava", (math.sin(a) * s, rng.uniform(-.2, .2), 2.05 + s * .95), rng.uniform(.04, .09), k=0)
    n = L.sub((10.75, -.42, 2.2)); n.ring("dirt2", (0, 0, .07), (0, 0, 1), .40, .09)
    for x, y, r in ((-.17, 0, -8), (.18, .02, 12), (.0, .2, 3)): n.egg("egg", (x, y, .24), (.155, .155, .215), turn(roll=r), k=0)
    for x, y, z in ((-.24, -.12, .28), (-.12, -.15, .17), (.13, -.13, .33), (.26, -.11, .2), (.02, .05, .4)): n.egg("spot", (x, y, z), .035, k=0)
    for x, z, s in ((1.0, 4.35, .8), (7.0, 4.62, .55), (11.4, 4.2, .75)):
        for i in range(6): L.egg("cloud", (x + (i - 2.5) * .24 * s, 4.32 - .12 * (i % 2), z + .10 * s * math.sin(i * 2.1)), np.array([.27, .13, .20]) * s * rng.uniform(.8, 1.15), k=.03)


def press(V, F, n, stuff_, size, rng, where=None, flat=.45, along=None, long=1., off=.25, flat_sheet=False):
    """little bits rolled in the fingers and pressed on to a surface. where(p, nrm)-> how likely; along(p)-> which way the long ones lie"""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; N = np.cross(b - a, c - a); N = N * (1. if flat_sheet or np.einsum('ij,ij->i', N, (a + b + c) / 3 - V.mean(0)).sum() > 0 else -1.); ar = np.linalg.norm(N, axis=1); i = rng.choice(len(F), n * 6, p=ar / ar.sum()); p = (a[i] + b[i] + c[i]) / 3; nr = N[i] / (ar[i, None] + 1e-12); nr *= np.where((nr[:, 1] > .75)[:, None], np.nan, 1.); ok = np.isfinite(nr[:, 0])
    if where is not None: ok &= rng.uniform(size=len(p)) < where(p, np.nan_to_num(nr))
    p, nr = p[ok][:n], nr[ok][:n]; n = len(p)
    if not n: return
    u = along(p) if along is not None else rng.normal(size=(n, 3)); u = u - (u * nr).sum(1, keepdims=True) * nr; u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; v = np.cross(nr, u); s = size * rng.uniform(.65, 1.35, n)[:, None, None]; th, ph = np.meshgrid(np.linspace(0, math.pi, 6), np.linspace(0, 2 * math.pi, 9), indexing="ij"); q = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); W = p[:, None] + nr[:, None] * size * off + s * (q[None, :, :1] * u[:, None] * long + q[None, :, 1:2] * v[:, None] + q[None, :, 2:] * nr[:, None] * flat); k = np.arange(54).reshape(6, 9); f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); w.mesh("press", W.reshape(-1, 3), (f[None] + 54 * np.arange(n)[:, None, None]).reshape(-1, 4), stuff_)


def slab(x0, x1, y0, y1, z0, z1, m): V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; return w.mesh("slab", V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, smooth=False)


def build(S, h=float(os.environ.get("FINE", .028)), film=False):
    """film: only what stays where it is"""
    rng = np.random.default_rng(6); parts = []
    for f in () if film else (hound, steg, tri):
        L = Lump(); f(L); parts.append((L, h))
    if not film: L = Lump(); at = rex(L); parts.append((L, h)); L = Lump(); ball(L, at); parts.append((L, .006))
    L = Lump(); ferns(L, rng); parts.append((L, min(h, .0125))); L = Lump(); place(L, rng, film); parts.append((L, h * 1.7)); INK.update(coat2="#8f3a12", rexdot="#7d1557", rexlight="#e85aa8", stegdot="#b8dc4a", tridot="#8cc6f2", fur1="#d9742a", fur2="#963e0f", fur3="#f0b266", pebble="#c9b79a", bloom="#ff6fa0", smoke="#8f8496"); made = {}; raw = {}
    for i, (L, h) in enumerate(parts):
        for name, (V, F) in L.solid(h).items():
            raw[i, name] = (V, F)
            if name not in made: made[name] = stuff(name, INK[name], shine={"nose": .2, "black": .15, "white": .3, "lava": .3}.get(name, .44), prints=0. if name in ("black", "nose", "seam") else 1.)
            big = .02 if name not in ("white", "black", "nose", "ball", "seam", "tooth") else .003; V = V + (noise(V, 2.3, 3) * big)[:, None] * np.array([1, 1, 1]) * .7 + np.c_[noise(V, 5, 4), noise(V, 5, 5), noise(V, 5, 6)] * big * .45; V = handled(V, F, rng, *((.05, .016) if i else (.075, .012))) if name in ("rex", "steg", "tri", "coat", "coat2", "tan", "plate", "grass", "dirt", "dirt2", "dirt3", "rock", "rexbelly", "egg", "lava", "cloud") else V; raw[i, name] = (V, F); o = w.mesh("clay_" + name, V, F, made[name])
            if name == "lava": made[name].bsdf(Emission_Color=w.rgb("#ff4a10"), Emission_Strength=.5)
    new = lambda n: made.setdefault(n, stuff(n, INK[n])); body = lambda p: np.where((p[:, 2] > 4.35)[:, None], np.array([[.05, 0, -1.]]), np.array([[.75, -.1, -.25]])) + rng.normal(0, .16, (len(p), 3))
    if film: return film_rest(raw, new, rng, h, made)
    V, F = raw[0, "coat"]; legs = lambda p: (p[:, 2] < 3.75) & (p[:, 0] < 5.75); face = lambda p: (p[:, 0] > 5.95) & (p[:, 2] > 3.5)
    for n, c, sz, ln in ((620, "fur1", .017, 4.2), (520, "fur2", .016, 4.4), (120, "fur3", .013, 4.)): press(V, F, n, new(c), sz, rng, lambda p, q: np.where(face(p), .16, 1.), .5, body, ln, .1)
    press(*raw[0, "coat2"], 130, new("fur2"), .016, rng, None, .5, lambda p: np.c_[p[:, 0] * 0 - .3, p[:, 0] * 0, p[:, 0] * 0 - 1], 4.2, .1); press(*raw[0, "tan"], 90, new("fur3"), .012, rng, lambda p, q: (p[:, 0] < 6.4) * 1., .5, body, 3.6, .1); press(*raw[0, "tan"], 26, new("nose"), .012, rng, lambda p, q: ((p[:, 0] > 6.65) & (p[:, 2] > 3.62) & (q[:, 1] < -.4)) * 1., .6)
    R = [k for k in raw if k[1] == "rex"][0]; hi = lambda p, q: np.clip(q[:, 2] * 1.1 + .15, 0, 1); press(*raw[R], 520, new("rexdot"), .024, rng, hi, .4); press(*raw[R], 420, new("rexlight"), .015, rng, lambda p, q: np.clip(.9 - np.abs(q[:, 2]), 0, 1), .5); [press(*raw[k], 60, new("stegdot"), .030, rng, None, .35) for k in raw if k[1] == "steg"]; [press(*raw[k], 340, new("fern"), .014, rng, lambda p, q: np.clip(q[:, 2] + .3, 0, 1), .5) for k in raw if k[1] == "steg"]; [press(*raw[k], 170, new("tridot"), .015, rng, None, .4) for k in raw if k[1] == "tri"]; [press(*raw[k], 110, new("spot"), .015, rng, None, .4) for k in raw if k[1] == "plate"]
    film_rest(raw, new, rng, h, made)


def film_rest(raw, new, rng, h, made):
    """the ground, the sky, the flowers and the lamps"""
    G = [k for k in raw if k[1] == "grass"][-1]; press(*raw[G], 420, new("grass2"), .017, rng, lambda p, q: (p[:, 2] > 2.1) * 1., .5, lambda p: rng.normal(size=(len(p), 3)), 2.4); [press(*raw[k], 260, new("pebble"), .020, rng, None, .5) for k in raw if k[1] in ("dirt", "dirt2")][:0]; [press(*raw[k], 330, new(c), .018, rng, lambda p, q: (q[:, 1] < -.2) * 1., .45) for k, c in [(k, "dirt3" if k[1] != "dirt3" else "dirt2") for k in raw if k[1] in ("dirt", "dirt2", "dirt3", "rock") and k[0] == max(j[0] for j in raw)]]
    X_ = np.linspace(-1.8, 13.8, 90); Y_ = np.linspace(-.95, 4.4, 48); gx, gy = np.meshgrid(X_, Y_); P_ = np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, 2.215)]; k_ = np.arange(gx.size).reshape(gx.shape); T_ = np.r_[np.stack([k_[:-1, :-1], k_[:-1, 1:], k_[1:, 1:]], -1).reshape(-1, 3), np.stack([k_[:-1, :-1], k_[1:, 1:], k_[1:, :-1]], -1).reshape(-1, 3)]
    press(P_, T_, 1500, new("grass2"), .024, rng, None, .7, lambda p: rng.normal(size=(len(p), 3)), 2.6, flat_sheet=True); press(P_, T_, 500, new("fern"), .026, rng, None, .7, lambda p: rng.normal(size=(len(p), 3)), 2.2, flat_sheet=True); press(P_, T_, 90, new("pebble"), .040, rng, None, .6, flat_sheet=True)
    L = Lump()
    for x, y, c in ((1.15, -.3, "bloom"), (3.35, -.75, "cloud"), (7.75, -.7, "bloom"), (8.35, .3, "cloud"), (10.1, -.5, "bloom"), (3.9, .9, "bloom"), (7.1, .9, "cloud")):
        L.cone("fern2", (x, y, 2.18), (x + .02, y, 2.42), .018, .014, k=0); [L.egg(c, (x + .02 + .062 * math.cos(a), y - .02, 2.45 + .062 * math.sin(a)), (.045, .022, .045), k=0) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]; L.egg("lava", (x + .02, y - .045, 2.45), .03, k=0)
    for i, (x, z, r) in enumerate(((3.05, 4.42, .15), (2.85, 4.62, .19), (2.98, 4.80, .16), (2.60, 4.80, .20), (2.40, 4.68, .13))): t = np.linspace(0, 5.2 * math.pi, 46); L.limb("smoke", np.c_[x + (r * .15 + r * t / 17) * np.cos(t + i), np.full(46, 2.45), z + (r * .15 + r * t / 17) * np.sin(t + i)], .034, k=.0)
    x, z = 10.2, 4.22; L.limb("tri", [(x - .16, .1, z - .03), (x + .17, .1, z + .03)], [.020, .035], k=0); L.egg("frill", (x + .20, .1, z + .035), .042, k=0); [L.egg("cloud", (x + .05 * o + .02, .1, z + .02 + .10 * p), (.035, .02, .11), turn(roll=o * 38 * p), k=0) for o in (-1, 1) for p in (-1, 1)]  # a dragonfly
    for name, (V, F) in L.solid(h * .8).items(): w.mesh("bits", V + noise(V, 6, 3)[:, None] * .006, F, new(name))
    slab(-2, 14, -.96, 5, 2.02, 2.2, made["grass"]); k = w.dog(5.12); [slab(a, b, y, 5, 4.98, float(w.edge(5, np.array([a, b])).min()) + .05, made["rock"]) for u, v, y in ((-1, k - .72, .25), (k + .72, 13, .25), (-1, 13, 1.1)) for g in [np.linspace(u, v, 28)] for a, b in zip(g[:-1], g[1:])]  # its top keeps under the cave floor
    # the sky, smeared on with the thumb, and a sun stuck to it
    nx, nz = 520, 170; X, Z = np.meshgrid(np.linspace(-1.5, 13.5, nx), np.linspace(1.7, 5.6, nz)); Q = np.c_[X.ravel(), np.zeros(X.size), Z.ravel()]; push = np.zeros(X.size)
    for i in range(420):
        cx, cz = rng.uniform(-1.5, 13.5), rng.uniform(1.7, 5.6); a = rng.normal(.12 * math.sin(cx), .22); l = rng.uniform(.4, 1.0); wd = rng.uniform(.09, .15); u = (Q[:, 0] - cx) * math.cos(a) + (Q[:, 2] - cz) * math.sin(a); v = -(Q[:, 0] - cx) * math.sin(a) + (Q[:, 2] - cz) * math.cos(a); inn = np.clip(1 - (np.abs(u) / l) ** 4, 0, 1) * np.exp(-(v / wd) ** 2 * 1.4); rim = np.clip(1 - (np.abs(u) / l) ** 4, 0, 1) * np.exp(-((np.abs(v) - wd * 1.25) / (wd * .3)) ** 2); on = inn > .35; push = np.where(on, .035 * inn, push) - rim * .016
    Q[:, 1] = 4.5 + push; i = np.arange(nx * nz).reshape(nz, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); w.mesh("sky", Q, F, stuff("sky", INK["sky"], .5))
    w.lamp((5.2, -3.4, 5.0), (6.5, .3, 3.2), 150, 1.6, (1, .95, .86)); [w.lamp((x, 2.2, 4.85), (x, 4.4, 3.4), 60, 1.6, (1, .97, .9)) for x in (1.2, 5.6, 8., 11.4)]; w.lamp((10.5, 3.2, 4.7), (9.5, .4, 3.4), 14, 1.6, (1, .82, .7)); w.lamp((3.1, 1.6, 4.5), (3.2, 2.6, 3.4), 16, .5, (1, .45, .2)); w.lamp((1., -2.5, 4.4), (2.2, .5, 3), 30, 1.2, (.85, .95, 1))
    return made
