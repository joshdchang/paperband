"""What he has picked up on the way, none of it on purpose. It keeps the finish of the place it came from."""
import bpy, numpy as np, math, world as w
from sculpt import turn, curve
HEAD = np.array((5.78, -.12, 3.93)); R = turn(yaw=-24, roll=-9); on = lambda p: HEAD + np.asarray(p, float) @ R.T


def build(S):
    rng = np.random.default_rng(14)
    # the senator's wreath, in stones
    m = bpy.data.materials.get("stone")
    if m is None: x = w.Mat("stone"); x.bsdf(Base_Color=x.attr("col").outputs["Color"], Metallic=x.attr("gilt").outputs["Fac"], Roughness=.3, Coat_Weight=.35); m = x.m
    V, C, G = [], [], []; green = [np.array(w.rgb(c)) for c in ("#1e5a34", "#2f7a48", "#56a05c", "#8cc47c")]; gold = [np.array(w.rgb(c)) for c in ("#d8a52a", "#f0c24a", "#ffe08a")]; cube = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float)
    def stone(p, X, Y, Z, s, c, g=0.): V.append(p + (cube * s) @ np.stack([X, Y, Z])); C.append(np.repeat((c * rng.normal(1, .08))[None], 8, 0)); G.append(np.full(8, g))
    for a in np.linspace(-2.75, 2.75, 23):  # leaves in a ring that sits behind his eyes, open at the back
        c = np.array((-.02 + .10 * math.cos(a), .50 * math.sin(a), .10 + .50 * math.cos(a))); out = np.array((.0, math.sin(a), math.cos(a))); along = np.array((0., math.cos(a), -math.sin(a))) * -np.sign(a or 1)
        for sd in (-1, 1):
            d = along * .75 + np.array((.75 * sd, 0, 0)) + out * .45; d /= np.linalg.norm(d); n = np.cross(d, along); n = out - d * (out @ d); n /= np.linalg.norm(n); b = np.cross(d, n)
            for i in range(5):
                for j in (-1, 0, 1):
                    if abs(j) and i in (0, 4): continue
                    p = c + d * (.04 + .042 * i) + b * j * .040 + n * (.035 - .012 * abs(j)); stone(on(p), R @ d, R @ b, R @ n, (.0185, .0175, .012), green[int(np.clip(2 - j + rng.integers(-1, 2), 0, 3))])
        if int(round(a * 4)) % 3 == 0: [stone(on(c + out * .06 + rng.normal(0, .012, 3)), *turn(*rng.uniform(0, 90, 3)), (.017,) * 3, gold[int(rng.integers(3))], 1.) for _ in range(5)]
    n = len(V); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = w.mesh("wreath", np.concatenate(V), (f[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), m, smooth=False, col=np.concatenate(C), gilt=np.concatenate(G))
    # a teacup, with a paw in it
    import china
    g = bpy.data.materials.get("china_cup"); b = china.Brush(1400, 600, 33).garden(16, 40); b.band(300, 26, "solid"); b.band(334, 40, "wave", 22); b.band(548, 26, "solid"); cup = china.glaze("shoe", b.img("shoe")); gold = bpy.data.materials.get("china_gold") or china.glaze("gold", gold=True); at = np.array((4.27, -.80, 2.20)); T = turn(roll=5, pitch=4); s = 2.75
    china.pot([(.001, .0), (.085, .0), (.09, .02), (.14, .08), (.170, .17), (.182, .225), (.172, .215), (.13, .09), (.001, .04)], cup, at, 72, R=T, s=s); china.hoop(.180, .226, at, .008 * s, gold, R=T, s=s); a = np.linspace(-1.35, 1.35, 20); china.tube((np.c_[-.155 - .085 * np.cos(a), a * 0, .125 + .068 * np.sin(a)] * s) @ T.T + at, .013 * s, gold, 10)
    # yarn from the party, round his neck and down
    hc = bpy.data.hair_curves.new("strand"); Q = []; Cc = []; pal = [np.array(w.rgb(c)) for c in ("#ec2f7b", "#f6e3b8", "#128a86", "#f0761a")]
    def yarn(P, r, c, plies=26):
        P = curve(P, 90); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); u = np.cross(T_, (0, 1, .2)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T_, u); t = np.linspace(0, 1, 90)
        for k in range(plies): q = k % 3; a0 = 2 * math.pi * q / 3 + 30 * t; o = rng.normal(0, .34, 2); fr = np.clip((t - .86) / .14, 0, 1)[:, None]; c1 = r * .62 * (np.cos(a0)[:, None] * u + np.sin(a0)[:, None] * v) * (1 - fr); Q.append(P + c1 + r * (o[0] * u + o[1] * v) * (1 + 4 * fr)); Cc.append(c * rng.uniform(.8, 1.15))
    yarn([(5.36, .20, 4.62), (5.14, -.36, 4.56), (4.72, -.66, 4.42), (4.30, -.52, 4.40), (4.02, -.36, 4.62)], .034, pal[0]); yarn([(4.02, -.36, 4.60), (3.98, -.44, 4.2), (4.03, -.48, 3.8), (3.94, -.48, 3.45)], .034, pal[0]); yarn([(5.36, .20, 4.50), (5.12, -.38, 4.44), (4.66, -.68, 4.32), (4.26, -.54, 4.30), (4.08, -.44, 4.05), (4.12, -.5, 3.7)], .032, pal[1]); yarn([(5.36, .20, 4.74), (5.10, -.38, 4.68), (4.6, -.66, 4.54), (4.22, -.50, 4.52), (4.0, -.40, 4.3), (3.86, -.46, 3.9)], .032, pal[2])
    n = len(Q); hc.add_curves([90] * n); hc.attributes["position"].data.foreach_set("vector", np.concatenate(Q).astype(np.float32).ravel()); hc.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.full(90 * n, .0062, np.float32)); hc.attributes.new("yarn", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[Cc, np.ones(n)].astype(np.float32).ravel()); y = bpy.data.materials.get("yarn")
    if y is None: z = w.Mat("yarn"); z.bsdf(Base_Color=z.attr("yarn").outputs["Color"], Roughness=.85, Sheen_Weight=.35); y = z.m
    hc.materials.append(y); w.link(bpy.data.objects.new("strand", hc))
