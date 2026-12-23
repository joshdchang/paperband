"""A Roman house, in mosaic. The picture is modelled first, then laid a stone at a time in rows that follow the edges of things, as they did it."""
import bpy, os, numpy as np, math, world as w
from scipy import ndimage as nd
from skimage.measure import find_contours, label
from sculpt import Lump, turn, noise
from people import *
STONE = dict(coat=("#6b2a10", "#a04516", "#c96a2a", "#e29a5a"), coat2=("#a04516", "#c96a2a", "#e29a5a", "#f0b87e"), skin=("#8a4a30", "#c07850", "#dda07a", "#f0c8a4"), skin2=("#7a4028", "#b87450", "#e0a884", "#f6d8bc"), toga=("#8d8878", "#c6c0ae", "#e8e3d4", "#fbf8ef"), stripe=("#4a1030", "#7a1c48", "#98305c", "#b04a74"), hair=("#2a2320", "#4c4640", "#8a857c", "#b4afa4"), hair2=("#1c1210", "#33201a", "#4c3024", "#6b4632"), white=("#cfc9ba", "#ffffff", "#ffffff", "#ffffff"), black=("#0c0b0b",) * 4, mouth=("#5a0f16", "#7a1820", "#8a1c24", "#a02a30"), iron=("#3c4a58", "#6b7f90", "#9fb2c0", "#d5e0e6"), crest=("#7c0f14", "#b81c1c", "#dc3426", "#f0563c"), red=("#6a1014", "#a01c1e", "#c83226", "#de5a40"), gold=("#a87818", "#d8a52a", "#f0c24a", "#ffe08a"), wood=("#4a2c14", "#74481f", "#98652f", "#b88850"), leaf=("#1e4a30", "#2f7046", "#549658", "#86bc74"), grape=("#2c1440", "#4e2468", "#74409a", "#a478c4"), stola=("#0f4a5c", "#1c7488", "#3a9cae", "#7cc8d0"), couch=("#6a1a3a", "#96294e", "#b8446a", "#d47a94"), pot=("#5c2410", "#94401c", "#bc602c", "#d88a50"), guard=("#0d0d10", "#18181d", "#2a2a33", "#454552"), chain=("#a87818", "#d8a52a", "#f0c24a", "#ffe08a"), ground=("#e6dcc2", "#f0e8d2", "#f4eedc", "#eadfc4"), key=("#1a1816", "#24201c", "#2c2824", "#1a1816"), brick=("#8c2f1c", "#a63c24", "#b84a2c", "#9c3620"))


def guard(L):
    """the dog that was meant to stop this kind of thing"""
    b = L.sub((1.22, 0, 7.20), None, 1.12); b.limb("guard", [(-.42, 0, .62), (-.05, 0, .70), (.30, 0, .78)], [.20, .20, .25], k=.12); [b.limb("guard", [(x, y, .55), (x + dx, y, .30), (x + dx * 1.2 + .02, y, .06)], [.13, .075, .06], k=.06).egg("guard", (x + dx * 1.2 + .09, y, .05), (.10, .06, .05), k=.03) for x, y, dx in ((-.46, -.1, -.10), (-.36, .1, .02), (.28, -.1, .16), (.36, .1, .34))]; b.limb("guard", [(-.55, 0, .70), (-.82, 0, .92), (-.80, 0, 1.18)], [.06, .05, .03], k=.05)
    h = b.sub((.56, -.05, 1.14), turn(yaw=-22, roll=-34)); b.limb("guard", [(.3, 0, .8), (.52, 0, 1.08)], [.22, .17], k=.1); h.egg("guard", (0, 0, 0), (.21, .18, .17), k=.05).cone("guard", (.10, 0, .02), (.44, 0, .0), .12, .07, k=.05).egg("red", (.48, 0, .03), .045, k=0); j = h.sub((.08, 0, -.08), turn(roll=26)); j.cone("guard", (0, 0, -.02), (.34, 0, -.02), .08, .05, k=.04); h.egg("red", (.26, -.02, -.10), (.17, .10, .055), turn(roll=14), k=0); [h.cone("white", (.16 + .09 * i, -.075, -.045), (.165 + .09 * i, -.075, -.12), .024, .008, k=0) for i in range(4)]; [h.cone("guard", (-.10, y, .12), (-.20, y * 1.5, .34), .075, .02, k=.03) for y in (-.09, .09)]; h.egg("white", (.10, -.13, .085), .048, k=0); h.egg("black", (.125, -.165, .09), .026, k=0); b.ring("gold", (.40, -.02, .94), (.55, 0, .8), .205, .04)
    P = curve_([(.22, -.2, .86), (-.0, -.24, .40), (-.40, -.24, .16), (-.75, -.2, .14), (-1.0, -.1, .30)], 26); [b.egg("chain", P[i], (.042, .03, .028), k=0) for i in range(0, 26)]
def curve_(P, n): from sculpt import curve; return curve(P, n)


def scene():
    L = Lump(); P, _ = w.spine(9.9, 6.2, 28); L.limb("coat", np.c_[P[:, 0], np.full(28, .1), P[:, 1]], w.thick(P[:, 1]), k=.05); L.limb("coat2", np.c_[P[:, 0] + .20, np.full(28, -.36), P[:, 1]], .20, k=.12); guard(L)
    # a senator, whose wreath has just gone
    b, h = person(L, (3.18, 0, 6.10), 1.52, 1, hands=((.30, -.42, 2.02), (.60, -.30, 1.34)), elbows=((.46, -.40, 1.56), (.40, -.10, 1.02)), head=(-.02, -.05, 1.66), skin="skin", top="toga", legs="toga", mouth="shout", look=(.6, .9, .6), big=1.2, yaw=-52, girth=1.1, lids="hair"); h.limb("hair", [(-.02, -.235, .03), (-.14, -.17, .05), (-.22, 0, .05), (-.14, .19, .05)], .065, k=.03); b.limb("stripe", [(-.22, -.13, 1.40), (.02, -.27, 1.18), (.22, -.20, .92), (.24, -.12, .70)], .055, k=0); [b.limb("toga", [(-.20 + .04 * i, -.16, 1.30 - .14 * i), (.02 + .03 * i, -.27, 1.06 - .13 * i), (.24, -.17, .90 - .12 * i)], .05, k=.02) for i in range(3)]
    # a soldier, with a spear and no doubts
    b, h = person(L, (8.02, 0, 6.08), 1.52, -1, hands=((.60, -.42, 1.36), (-.28, -.40, 1.02)), elbows=((.34, -.40, 1.06), (-.52, -.30, 1.14)), skin="skin2", top="iron", legs="red", sleeve="red", mouth="shout", look=(.6, .9, .3), fist=True, big=1.18, yaw=-50, girth=1.2, lids="hair2"); [b.limb("gold", [(-.20, -.15, z), (0, -.27, z - .02), (.20, -.15, z)], .022, k=0) for z in (1.32, 1.16, 1.0)]; [b.egg("wood", (x, -.21, .72), (.045, .04, .14), k=0) for x in (-.18, -.06, .06, .18)]
    h.egg("iron", (-.05, 0, .14), (.255, .25, .235), k=.02); h.limb("iron", [(.17, -.20, .22), (.225, 0, .245), (.17, .20, .22)], .042, k=.01); [h.egg("iron", (.05, y, -.08), (.09, .035, .15), k=.02) for y in (-.215, .215)]; [h.cone("crest", (-.07, .24 * math.cos(a), .14 + .22 * math.sin(a)), (-.09, .47 * math.cos(a), .14 + .40 * math.sin(a)), .05, .085, k=.03) for a in np.linspace(.05, 3.09, 13)]
    q = b.w((.60, -.46, 1.36)); d = np.array((-.93, 0, .36)); d /= np.linalg.norm(d); L.cone("wood", q - d * 1.5, q + d * .62, .030, .030, k=0); L.egg("iron", q + d * .76, (.17, .03, .062), turn(roll=math.degrees(math.atan2(d[2], -d[0]))), k=0)
    b.egg("red", (-.36, -.42, .98), (.30, .07, .40), k=0); b.ring("gold", (-.36, -.46, .98), (0, 1, 0), .26, .022); b.egg("gold", (-.36, -.50, .98), (.08, .05, .08), k=0)
    # a lady at dinner, and what was for dinner
    b, h = person(L, (10.35, 0, 6.18), 1.42, -1, hands=((.52, -.40, 1.44), (-.50, -.30, .92)), elbows=((.46, -.36, 1.02), (-.42, -.2, 1.06)), head=(.02, -.05, 1.62), skin="skin2", top="stola", legs="stola", sleeve="skin2", mouth="oh", look=(.6, .9, .4), cross=-1., big=1.18, yaw=-54, lids="hair2"); h.egg("hair2", (-.08, 0, .10), (.24, .25, .25), k=.03); [h.egg("hair2", (.10 - .03 * abs(i), .075 * i, .29), .06, k=.02) for i in (-2, -1, 0, 1, 2)]; h.egg("hair2", (-.20, 0, .30), (.13, .13, .12), k=.03); h.limb("gold", [(.12, -.20, .21), (.19, 0, .25), (.12, .20, .21)], .022, k=0)
    g = b.w((.58, -.46, 1.30)); [L.egg("grape", g + (.10 * ((i * 7) % 5 - 2) * (1 - .16 * (i // 3)) * .62, -.04 * (i % 2), -.075 * (i // 3)), .062, k=0) for i in range(13)]; L.egg("leaf", g + (.02, -.02, .11), (.11, .03, .06), k=0)
    L.limb("couch", [(9.6, .12, 7.42), (10.6, .12, 7.40), (11.35, .12, 7.62), (11.62, .12, 8.0)], [.20, .22, .20, .13], k=.05); a = Lump.sub(L, (11.52, -.1, 7.20)); a.cone("pot", (0, 0, .12), (0, 0, .58), .07, .20, k=.08).cone("pot", (0, 0, .6), (0, 0, .92), .20, .07, k=.08).cone("pot", (0, 0, .9), (0, 0, 1.06), .075, .10, k=.02); [a.limb("pot", [(s * .08, 0, 1.0), (s * .24, 0, .92), (s * .19, 0, .68)], .028, k=.01) for s in (-1, 1)]; a.limb("key", [(-.20, -.12, .56), (0, -.22, .55), (.20, -.12, .56)], .025, k=0)
    from sculpt import curve
    def vine(P, n, fruit="red"):  # a stem, leaves in pairs, something to eat
        Q = curve([(x, .1, z) for x, z in P], 40); L.limb("leaf", Q, .017, k=0); T = np.gradient(Q, axis=0)
        for i in np.linspace(3, 38, n).astype(int):
            a = math.atan2(T[i, 2], T[i, 0])
            for sd in (-1, 1): b_ = a + sd * .85; L.egg("leaf", Q[i] + .10 * np.array((math.cos(b_), 0, math.sin(b_))), (.095, .02, .038), turn(roll=-math.degrees(b_)), k=0)
            if i % 2: L.egg(fruit, Q[i] + .085 * np.array((math.cos(a - 1.7), 0, math.sin(a - 1.7))), .036, k=0)
    vine([(.15, 8.20), (.55, 8.62), (1.15, 8.55), (1.75, 8.72), (2.25, 8.55)], 9); vine([(6.75, 7.62), (6.62, 8.05), (6.85, 8.50), (6.75, 8.80)], 7, "gold"); vine([(8.95, 8.80), (9.25, 8.45), (9.15, 8.05), (9.35, 7.75)], 7); vine([(11.05, 8.72), (11.45, 8.50), (11.95, 8.70)], 6, "gold")
    for x, z, r in ((4.72, 7.62, .15), (9.42, 8.72, .12), (.30, 7.72, .11), (7.02, 7.56, .0)):
        if r: [L.egg("red", (x + r * .72 * math.cos(a), .1, z + r * .72 * math.sin(a)), (r * .42, .02, r * .30), turn(roll=-math.degrees(a)), k=0) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]; L.egg("gold", (x, .06, z), r * .34, k=0)
    b_ = L.sub((11.42, 0, 8.42), FLIP, .9); b_.egg("stola", (0, 0, .0), (.17, .05, .10), turn(roll=-14), k=.03).egg("stola", (.14, 0, .10), (.075, .05, .07), k=.03).cone("stola", (-.12, 0, -.02), (-.34, 0, -.12), .055, .02, k=.03).cone("gold", (.20, 0, .10), (.28, 0, .08), .024, .005, k=0).egg("black", (.155, -.05, .115), .018, k=0).egg("couch", (-.02, -.05, -.02), (.10, .02, .05), turn(roll=-20), k=0)
    return L


def build(S):
    x0, x1, z0, z1 = -.3, 12.3, 6.6, 9.7; h = .01; L = scene(); [L.m(n) for n in ("ground", "key", "brick")]; what, near, face, names = L.look(x0, x1, z0, z1, h, -3, 1.2); Hh, Ww = what.shape; Xg = x0 + (np.arange(Ww) + .5) * h; Zg = z1 - (np.arange(Hh) + .5) * h; X, Z = np.meshgrid(Xg, Zg); lo, hi = w.edge(4, X) + .02, w.edge(3, X) - .02; G, K_, BR = (names.index(n) for n in ("ground", "key", "brick")); lab = np.where(what < 0, G, what)
    # borders: a wave that runs, over and under a red line
    for e, s in ((lo, 1), (hi, -1)):
        d = (Z - e) * s; b = (d < .30) & (what < 0); u = (X / .42) % 1; wave = d - .055 < .19 * np.clip(np.where(u < .62, (u / .62) ** 1.6, 1 - ((u - .62) / .38) ** .7), 0, 1); lab = np.where(b & (d < .055), BR, np.where(b & (d < .25) & wave, K_, np.where(b & (d >= .25), BR, lab)))
    light = np.clip(face @ (np.array((-.45, -.55, .70)) / 1.0), -.2, 1.2); rng = np.random.default_rng(5); s0 = .035
    him = np.isin(what, [names.index("coat"), names.index("coat2")]); inside = np.where(him, (Z > lo - .42) & (Z < w.jag(X) - .004), (Z > lo) & (Z < hi)); taken = np.zeros_like(inside); T = []  # centre, way, size, stuff
    def lay(cx, cz, a, s, t, k, tight=.62):
        r, c = int((z1 - cz) / h), int((cx - x0) / h)
        if not (0 <= r < Hh and 0 <= c < Ww) or not inside[r, c]: return
        n = 3; g = np.linspace(-.42, .42, n); ca, sa = math.cos(a), math.sin(a); U, V = np.meshgrid(g * s, g * t); R = np.clip(((z1 - (cz + U * sa + V * ca)) / h).astype(int), 0, Hh - 1); C = np.clip(((cx + U * ca - V * sa - x0) / h).astype(int), 0, Ww - 1)
        if taken[R, C].mean() > 1 - tight: return
        m = max(3, int(s / h) + 1); g = np.linspace(-.52, .52, m); U, V = np.meshgrid(g * s, g * t); R = np.clip(((z1 - (cz + U * sa + V * ca)) / h).astype(int), 0, Hh - 1); C = np.clip(((cx + U * ca - V * sa - x0) / h).astype(int), 0, Ww - 1); taken[R, C] = True; T.append((cx, cz, a, s, t, k))
    # where it has gone: round him, where he came through, and along an old crack
    cr = 7.35 + .22 * np.sin(Z * 3.1) + .07 * np.sin(Z * 11.); gone = (np.abs(X - cr) < .017) & (what < 0); side = np.abs(X - w.dog(Z)); patch = nd.gaussian_filter(rng.normal(size=X.shape), 7); patch /= patch.std(); gone |= (what < 0) & (side < .95) & (patch > 1.05 + 2.2 * (side - .62)); gone |= (what < 0) & (patch > 2.75); inside &= ~gone
    small = {names.index(n) for n in ("skin", "skin2", "white", "black", "mouth", "gold", "chain", "hair2", "hair", "grape", "leaf") if n in names}
    order = sorted(range(len(names)), key=lambda k: (k not in small, k == G))
    for k in order:
        m = lab == k
        if not m.any(): continue
        s = s0 * (.72 if k in small else 1.); d = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * h; far = d.max() if k != G else s * 4.2
        for q in range(int(far / s) + 1):
            for c in find_contours(d, (q + .5) * s):
                p = np.c_[x0 + (c[:, 1] + .5) * h, z1 - (c[:, 0] + .5) * h]; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
                if g[-1] < s * .5: continue
                n = max(1, int(g[-1] / s)); t = (np.arange(n) + .5) * g[-1] / n; x, z = np.interp(t, g, p[:, 0]), np.interp(t, g, p[:, 1]); xa, za = np.interp(t + .01, g, p[:, 0]) - np.interp(t - .01, g, p[:, 0]), np.interp(t + .01, g, p[:, 1]) - np.interp(t - .01, g, p[:, 1])
                for i in range(n): lay(x[i], z[i], math.atan2(za[i], xa[i]), s * rng.uniform(.86, 1.0), s * rng.uniform(.84, .98), k)
        if k == G:
            for z in np.arange(z0, z1, s):
                for x in np.arange(x0, x1, s):
                    r, c = min(Hh - 1, int((z1 - z) / h)), min(Ww - 1, int((x - x0) / h))
                    if m[r, c]: lay(x + rng.normal(0, .003), z + .012 * math.sin(3 * x), .04 * math.cos(3 * x), s * rng.uniform(.86, .98), s * rng.uniform(.84, .96), k, .8)
        for _ in range(4):  # chips, in what is left
            free = nd.distance_transform_edt(m & ~taken & inside) * h; pk = (free > s * .27) & (free == nd.maximum_filter(free, 5)); rr, cc = np.nonzero(pk)
            for r, c in zip(rr, cc): f = free[r, c]; lay(x0 + (c + .5) * h, z1 - (r + .5) * h, rng.uniform(0, 1.57), min(s, f * 1.75), min(s, f * 1.75), k, .5)
    T = np.array(T); r = np.clip(((z1 - T[:, 1]) / h).astype(int), 0, Hh - 1); c = np.clip(((T[:, 0] - x0) / h).astype(int), 0, Ww - 1); under = w.edge(4, T[:, 0]) + .10 - T[:, 1]; clump = nd.gaussian_filter(rng.normal(size=X.shape), 5); clump /= clump.std(); T = T[~(him[r, c] & (rng.uniform(size=len(T)) < np.clip(under / .46, 0, 1) ** .8 + .22 * clump[r, c] * (under > .02)))]  # they thin out over the painting
    print(len(T), "stones", flush=True); n = len(T); r = np.clip(((z1 - T[:, 1]) / h).astype(int), 0, Hh - 1); c = np.clip(((T[:, 0] - x0) / h).astype(int), 0, Ww - 1); k = T[:, 5].astype(int); pal = np.array([[w.rgb(v) for v in STONE.get(m, STONE["iron"])] for m in names]); tone = np.where(what[r, c] < 0, rng.integers(0, 4, n), np.clip((light[r, c] * 3.4 + rng.normal(0, .30, n)), 0, 3.49).astype(int)); col = pal[k, tone] * rng.normal(1, .07, (n, 1)) * rng.normal(1, .02, (n, 3))
    me = him[r, c]; ch = np.array([w.rgb(v) for v in ("#f4f6fb", "#eef2fa", "#23409c", "#1b3186", "#8aa5de")]); d = w.jag(T[:, 0]) - T[:, 1]; blue = me & (rng.uniform(size=n) < .92 * np.clip(1 - d / .80, 0, 1) ** 1.25); col[blue] = ch[rng.choice(5, blue.sum(), p=(.36, .24, .16, .10, .14))] * rng.normal(1, .04, (blue.sum(), 1))  # the china he was, going in among the stones
    t = np.clip(1 - (T[:, 1] - w.edge(4, T[:, 0])) / .55, 0, 1)[:, None] * me[:, None]; col = col * (1 - .55 * t) + np.array(w.rgb("#b8400f")) * .55 * t; ink = me & (rng.uniform(size=n) < .22 * t[:, 0]); col[ink] = w.rgb("#1b110c")
    import rock; out = np.where(what[r, c] < 0, 0, np.clip(.42 - near[r, c], 0, .7)) * .20; s = w.ease((w.edge(4, T[:, 0]) - T[:, 1]) / .7); out = np.where(me & (s > 0), -rock.depth(T[:, 0], T[:, 1]) + .012, out); tilt = rng.normal(0, .075, (n, 2)); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * .5; jit = rng.normal(0, .035, (n, 4, 2)); ca, sa = np.cos(T[:, 2]), np.sin(T[:, 2]); V = np.zeros((n, 12, 3))
    for j, (sc, dep) in enumerate(((1.0, .05), (1.0, -.004), (.80, -.013))):
        uv = (q[None] + jit) * sc; U = uv[..., 0] * T[:, 3, None]; W_ = uv[..., 1] * T[:, 4, None]; V[:, j * 4:j * 4 + 4, 0] = T[:, 0, None] + U * ca[:, None] - W_ * sa[:, None]; V[:, j * 4:j * 4 + 4, 2] = T[:, 1, None] + U * sa[:, None] + W_ * ca[:, None]; V[:, j * 4:j * 4 + 4, 1] = -out[:, None] + dep + (U * tilt[:, :1] + W_ * tilt[:, 1:]) + rng.normal(0, .003, (n, 1))
    f = np.array([(8, 9, 10, 11)] + [(a * 4 + i, a * 4 + (i + 1) % 4, a * 4 + 4 + (i + 1) % 4, a * 4 + 4 + i) for a in (0, 1) for i in range(4)]); F = (f[None] + 12 * np.arange(n)[:, None, None]).reshape(-1, 4); gold = np.isin(k, [names.index(m) for m in ("gold", "chain") if m in names])
    m = w.Mat("stone"); C = m.attr("col"); g = m.attr("gilt"); P = m.where(); vein = m.ramp(m.noise(30, 4, P, .7), (.35, .82), (.65, 1.08)); m.bsdf(Base_Color=m.mix(1., C.outputs["Color"], vein, "MULTIPLY"), Metallic=g.outputs["Fac"], Roughness=m.math("ADD", .24, m.math("MULTIPLY", m.noise(14, 2, P), .24)), Coat_Weight=.35, Coat_Roughness=.12, Normal=m.bump(m.noise(40, 3, P), .15, .01)); w.mesh("tesserae", V.reshape(-1, 3), F, m, smooth=False, col=np.repeat(col, 12, 0), gilt=np.repeat(gold.astype(float), 12))
    # the bed they are pressed into, which shows wherever he has knocked them out
    g = w.Mat("mortar"); g.bsdf(Base_Color=g.mix(g.noise(9, 5), w.rgb("#8b7d68"), w.rgb("#b3a68e")), Roughness=1., Normal=g.bump(g.noise(38, 5, None, .75), .8, .02)); u, v = np.meshgrid(np.linspace(-.6, 12.6, 500), np.linspace(0, 1, 100)); z_ = w.edge(4, u) - .03 + .10 * np.clip((1.12 - np.abs(u - w.dog(7.)) / w.wide(7.)) / .15, 0, 1); zz = z_ + v * (w.edge(3, u) - z_ + .03); rr = np.clip(((z1 - zz) / h).astype(int), 0, Hh - 1); cc = np.clip(((u - x0) / h).astype(int), 0, Ww - 1); yy = .018 - nd.gaussian_filter(np.where(what < 0, 0, np.clip(.42 - near, 0, .7)) * .20, 1.5)[rr, cc]; i = np.arange(50000).reshape(100, 500); w.mesh("mortar", np.stack([u, yy, zz], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), g)
    # the ones he has knocked out
    hx = float(w.dog(9.2)); nk = 90; c0 = np.c_[hx + rng.choice((-1, 1), nk) * rng.uniform(.62, 1.2, nk) - .25 * rng.uniform(0, 1, nk), rng.uniform(-.55, -.10, nk), 9.3 - 2.1 * rng.uniform(0, 1, nk) ** 1.3]; cube = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]) * .021; V = np.concatenate([cube @ turn(*rng.uniform(0, 360, 3)).T + p for p in c0]); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); F = (f[None] + 8 * np.arange(nk)[:, None, None]).reshape(-1, 4); w.mesh("loose", V, F, m, smooth=False, col=np.repeat(pal[rng.choice([G, BR, K_, names.index("gold")], nk), 2], 8, 0), gilt=np.zeros(nk * 8))
    w.lamp((3.2, -3.6, 9.7), (5., 0, 8.1), 110, .9, (1, .93, .80)); w.lamp((9.6, -3.4, 9.5), (9, 0, 8.1), 60, .8, (1, .93, .82))
