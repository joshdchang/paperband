"""What he picks up on the way, none of it on purpose, and it keeps the finish of the place it came from: her scarf (yarn), a teacup (china), the senator's wreath (stones). All of it goes where the puppet goes."""
import bpy, numpy as np, math, world as w, puppet as p_
from sculpt import turn, curve, noise
SCARF = ("#ec2f7b", "#f6e3b8", "#128a86", "#ffc62e")
def yarn():
    y = bpy.data.materials.get("scarf")
    if y is None: z = w.Mat("scarf"); up = z.new("HairInfo").outputs["Intercept"]; ply = z.ramp(z.math("SINE", z.math("MULTIPLY", up, 420.)), (.2, .72), (.7, 1.05)); z.bsdf(Base_Color=z.mix(1., z.attr("yarn").outputs["Color"], ply, "MULTIPLY"), Roughness=.85, Sheen_Weight=.35); y = z.m
    return y
def strands(L, name="scarf"):
    """L: (points, colour of each point or one, radius)"""
    hc = bpy.data.hair_curves.new(name); hc.add_curves([len(q[0]) for q in L]); hc.attributes["position"].data.foreach_set("vector", np.concatenate([q[0] for q in L]).astype(np.float32).ravel()); hc.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.concatenate([np.full(len(q[0]), q[2]) for q in L]).astype(np.float32)); hc.attributes.new("yarn", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([np.c_[np.broadcast_to(q[1], (len(q[0]), 3)), np.ones(len(q[0]))] for q in L]).astype(np.float32).ravel()); hc.materials.append(yarn()); return w.link(bpy.data.objects.new(name, hc))
def knit(P, wide, face, rng, rows=9, l=.045):
    """a long knitted strip: P its middle, face which way it is flat to; stripes along it"""
    P = np.asarray(P, float); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(24, int(g[-1] / .0085)); s = np.linspace(0, g[-1], n); P = np.stack([np.interp(s, g, P[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; Fc = np.stack([np.interp(s, g, np.broadcast_to(face, (len(g), 3))[:, i]) for i in range(3)], 1); Fc -= (Fc * T).sum(1, keepdims=True) * T; Fc /= np.linalg.norm(Fc, axis=1, keepdims=True) + 1e-9; B = np.cross(T, Fc); C = np.array([w.rgb(c) for c in SCARF])[(s / .26).astype(int) % 4]; out = []
    for r in range(rows):
        u = (r + .5) / rows * 2 - 1; ph = 2 * math.pi * s / l + (r % 2) * math.pi
        for sd in (0, 1): out.append((P + B * (u * wide + (.011 + .008 * np.sin(ph)) * (1 if sd else -1))[:, None] + Fc * (.014 * np.cos(ph) + .012 * (1 - u * u))[:, None], C * (.94 + .1 * sd), .0125))
    for e in (0, -1):  # a fringe at both ends
        for r in range(rows * 2): u = r / (rows * 2 - 1) * 2 - 1; t = np.linspace(0, 1, 10)[:, None]; d = T[e] * (1 if e else -1); out.append((P[e] + B[e] * u * wide * (1 + .5 * t) + d * .17 * t + rng.normal(0, .02, 3) * t ** 2 + np.array((0, 0, -.05)) * t ** 2, C[e], .010))
    return out
def collar(p, back=11):
    """where his neck is, which way it goes and how thick"""
    P, r = p_.spine(p); i = len(P) - back; T = P[i + 2] - P[i - 2]; return P[i], T / np.linalg.norm(T), r[i]
def scarf(p, f=0, blow=(0, 0, 0), long=1.):
    """twice round his neck, both ends loose; blow: which way the ends stream"""
    rng = np.random.default_rng(3); c, T, r = collar(p); u = np.cross(T, (0, 1, 0)); u /= np.linalg.norm(u) + 1e-9; u = u if u[0] > 0 else -u; v = np.cross(T, u); v = v if v[1] < 0 else -v; a = np.linspace(-.6, 4 * math.pi + .5, 150); k = (a + .6) / (4 * math.pi + 1.1); R = r + .055 + .035 * (k > .5); P = c + R[:, None] * 1.01 * (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) + T * ((k - .5) * .17)[:, None]; F = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]; S = knit(P, .085, F, rng)
    b = np.asarray(blow, float); st = c + v * (r + .13) + u * -.12
    for i, (l, dx) in enumerate(((.95 * long, -.10), (.70 * long, .10))):
        t = np.linspace(0, 1, 40)[:, None]; sw = .10 * math.sin(f * .26 + i); q = st + np.array((dx, -.02 * i, 0)) + (np.array((dx * 1.2 + sw, -.06, -1.)) * (1 - min(1, np.linalg.norm(b))) + b) * l * t + np.array((1., 0, .3)) * .07 * np.sin(5 * t - f * .4 + i) * t; S += knit(q, .085, np.array((.15, -1., .1)), rng)
    return strands(S)
def wreath():
    """leaves of green stone on a ring that sits behind his eyes: one thing, to be put on his head"""
    m = bpy.data.materials.get("wreath")
    if m is None: x = w.Mat("wreath"); x.bsdf(Base_Color=x.attr("col").outputs["Color"], Metallic=x.attr("gilt").outputs["Fac"], Roughness=.3, Coat_Weight=.35); m = x.m
    rng = np.random.default_rng(14); V, C, G = [], [], []; green = [np.array(w.rgb(c)) for c in ("#1e5a34", "#2f7a48", "#56a05c", "#8cc47c")]; gold = [np.array(w.rgb(c)) for c in ("#d8a52a", "#f0c24a", "#ffe08a")]; cube = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float)
    def stone(p, X, Y, Z, s, c, g=0.): V.append(p + (cube * s) @ np.stack([X, Y, Z])); C.append(np.repeat((c * rng.normal(1, .08))[None], 8, 0)); G.append(np.full(8, g))
    for a in np.linspace(-2.75, 2.75, 23):
        c = np.array((-.02 + .10 * math.cos(a), .50 * math.sin(a), .10 + .50 * math.cos(a))); out = np.array((.0, math.sin(a), math.cos(a))); along = np.array((0., math.cos(a), -math.sin(a))) * -np.sign(a or 1)
        for sd in (-1, 1):
            d = along * .75 + np.array((.75 * sd, 0, 0)) + out * .45; d /= np.linalg.norm(d); n = out - d * (out @ d); n /= np.linalg.norm(n); b = np.cross(d, n)
            for i in range(5):
                for j in (-1, 0, 1):
                    if not (abs(j) and i in (0, 4)): stone(c + d * (.04 + .042 * i) + b * j * .040 + n * (.035 - .012 * abs(j)), d, b, n, (.0185, .0175, .012), green[int(np.clip(2 - j + rng.integers(-1, 2), 0, 3))])
        if int(round(a * 4)) % 3 == 0: [stone(c + out * .06 + rng.normal(0, .012, 3), *turn(*rng.uniform(0, 90, 3)), (.017,) * 3, gold[int(rng.integers(3))], 1.) for _ in range(5)]
    n = len(V); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); return w.mesh("wreath", np.concatenate(V), (f[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), m, smooth=False, col=np.concatenate(C), gilt=np.concatenate(G))
def put(o, at, R=None, s=1.):
    from mathutils import Matrix
    M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else R) * s; M[:3, 3] = at; o.matrix_world = Matrix(M.tolist()); return o
def crown(o, p): return put(o, p["head"], p_.frame(p), p["s"])
def cup():
    """a teacup that fits a paw: one handle for all its pieces, its foot at (0, 0, 0)"""
    import china
    w.GROUP[0] = "pawcup"; b = china.Brush(1400, 600, 33).garden(16, 40); b.band(300, 26, "solid"); b.band(334, 40, "wave", 22); b.band(548, 26, "solid"); m = china.glaze("shoe", b.img("shoe")); gold = bpy.data.materials.get("china_gold") or china.glaze("gold", gold=True); s = 2.35
    china.pot([(.001, .0), (.085, .0), (.09, .02), (.14, .08), (.170, .17), (.182, .225), (.172, .215), (.13, .09), (.001, .04)], m, (0, 0, 0), 72, s=s); china.hoop(.180, .226, (0, 0, 0), .008 * s, gold, s=s); a = np.linspace(-1.35, 1.35, 20); china.tube(np.c_[-.155 - .085 * np.cos(a), a * 0, .125 + .068 * np.sin(a)] * s, .013 * s, gold, 10); w.GROUP[0] = None; return w.handle("pawcup")
def shod(o, p, i=0, down=.60):
    """on the end of his leg"""
    a, e, c, d = p_.arm(p, i); up = -d; up = up / np.linalg.norm(up); x = np.cross((0, 1, 0), up); x /= np.linalg.norm(x) + 1e-9; return put(o, c + d * down, np.stack([x, np.cross(up, x), up], 1))
