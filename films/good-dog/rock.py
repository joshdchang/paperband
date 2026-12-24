"""A cave, painted on the rock by firelight: ochre blown through a reed, charcoal dragged round it. The rock has lumps, and the paint misses the hollows."""
import bpy, os, cv2, functools, numpy as np, math, world as w
from scipy import ndimage as nd
from sculpt import Lump, turn
from people import person, FLIP
D_ = 230  # dots to a unit
BARE = False  # the wall before he came through it, for the film


def beast(L, at, s, face, kind, pose=0):
    b = Lump.sub(L, at, FLIP if face < 0 else None, s); q = "beast"
    if kind == "bull": b.limb(q, [(-.75, 0, .95), (-.3, 0, .98), (.25, 0, 1.08), (.62, 0, 1.10)], [.30, .36, .42, .30], k=.2); b.limb(q, [(.6, 0, 1.1), (.95, 0, 1.02), (1.22, 0, .80)], [.27, .17, .085], k=.1); [b.limb(q, [(.86, 0, 1.18), (1.05 + .05 * i, 0, 1.36), (1.30 + .05 * i, 0, 1.34), (1.42 + .02 * i, 0, 1.55)], [.045, .04, .03, .012], k=.02, n=9) for i in (0, 2)]; b.limb(q, [(-1.02, 0, 1.05), (-1.2, 0, .85), (-1.25, 0, .45)], [.05, .025, .04], k=.03, n=8)
    if kind == "horse": b.limb(q, [(-.62, 0, .92), (-.2, 0, .86), (.3, 0, .92)], [.27, .29, .27], k=.2); b.limb(q, [(.35, 0, 1.0), (.62, 0, 1.28), (.72, 0, 1.40)], [.22, .15, .12], k=.1); b.limb(q, [(.70, 0, 1.40), (.98, 0, 1.18)], [.125, .06], k=.05); b.limb("dark", [(.30, 0, 1.24), (.50, 0, 1.44), (.70, 0, 1.56)], [.05, .07, .05], k=.03); b.limb("dark", [(-.85, 0, 1.0), (-1.08, 0, .92), (-1.20, 0, .6)], [.05, .07, .03], k=.03, n=8)
    if kind == "deer": b.limb(q, [(-.45, 0, .90), (0, 0, .88), (.32, 0, .95)], [.19, .19, .19], k=.15); b.limb(q, [(.35, 0, 1.0), (.55, 0, 1.32)], [.12, .08], k=.08); b.limb(q, [(.54, 0, 1.34), (.78, 0, 1.24)], [.085, .04], k=.04); [b.limb("dark", [(.5, 0, 1.38), (.40 - .1 * i, 0, 1.62), (.52 - .16 * i, 0, 1.92), (.70 - .16 * i, 0, 2.05)], [.022, .02, .017, .008], k=.0, n=9) or [b.cone("dark", (.42 - .11 * i + .02 * t, 0, 1.62 + .12 * t), (.62 - .11 * i + .02 * t, 0, 1.72 + .15 * t), .016, .006, k=0) for t in (0, 1, 2)] for i in (0, 1)]
    k = dict(bull=(-.78, -.55, .38, .62, .22), horse=(-.66, -.48, .30, .48, .15), deer=(-.48, -.36, .22, .36, .10))[kind]; go = ((-.42, -.20), (-.20, -.36), (.34, .10), (.52, .30))
    for i in range(4): x = k[i]; dx, lift = go[(i + pose) % 4] if pose else go[i]; b.limb(q, [(x, 0, .80), (x + dx * .45, 0, .46), (x + dx * (1.3 if i > 1 else 1.1), 0, .06 + max(0, lift) * .5)], [k[4], k[4] * .42, k[4] * .18], k=.08)


def paint(rock):
    """(colour, how much) over the wall"""
    x0, x1, z0, z1 = -.4, 12.4, 4.8, 7.4; h = 1 / D_; W, H = int((x1 - x0) * D_), int((z1 - z0) * D_); q = np.random.default_rng(4); col = np.zeros((H, W, 3), np.float32); amt = np.zeros((H, W), np.float32); X = x0 + (np.arange(W) + .5) * h; Z = z1 - (np.arange(H) + .5) * h; XX, ZZ = np.meshgrid(X, Z)
    grain = nd.gaussian_filter(q.normal(size=(H, W)), 1.1); grain = grain / grain.std() * .13 + rock * .35; red, yel, blk, umb = (np.array(w.rgb(c)) for c in ("#a8380f", "#d58a1c", "#120c09", "#5a2410"))
    def put(a, c): nonlocal col, amt; a = np.clip(a + grain * 1.3 * (a > .02), 0, 1); a = nd.gaussian_filter(np.clip((a - .30) * 2.4, 0, 1), .6)[..., None] * .94; col = col * (1 - a) + np.asarray(c) * a; amt = amt * (1 - a[..., 0]) + a[..., 0]
    def body(L, c, belly=.35, fill=1., line=1., wide=.030):
        what, near, face, names = L.look(x0, x1, z0, z1, h, -3, 3); m = what >= 0; d = nd.distance_transform_edt(m) * h; up = nd.gaussian_filter(np.clip(face[..., 2] * .5 + .5, 0, 1) * m, 3); put(m * fill * np.clip(belly + (1 - belly) * up * 1.35 + .30 * np.exp(-d / .035), 0, 1.) * .95, c)
        if "dark" in names: put((what == names.index("dark")) * .95, blk)
        o = nd.distance_transform_edt(~m) * h; width = wide * (.55 + .75 * np.clip(nd.gaussian_filter(q.normal(size=(H, W)), 34) * 34 * 1.6 + .5, 0, 1)); put(np.clip(1.25 - np.where(m, d, o) / width, 0, 1) * line, blk); return m
    # old ones underneath, nearly gone
    for k, (kind, x, s, f) in enumerate((("horse", 10.4, 1.15, -1), ("deer", 2.0, 1.0, 1), ("bull", 7.4, .9, 1))): L = Lump(); beast(L, (x, 0, 5.25), s, f, kind, k); body(L, yel if k != 1 else umb, .1, .52, .50, .018)
    dog = Lump(); P, _ = w.spine(7.35, 4.6, 26); dog.limb("beast", np.c_[P[:, 0], np.zeros(26), P[:, 1]], w.thick(P[:, 1]) - .02, k=.05)
    for kind, x, z, s, f, c, p in (("bull", 1.75, 5.22, 1.08, 1, red, 1), ("horse", 9.2, 5.28, .98, -1, yel, 0), ("horse", 11.35, 5.42, .82, -1, umb, 2)): L = Lump(); beast(L, (x, 0, z), s, f, kind, p); body(L, c)
    # hunters who have changed their minds about what to hunt
    for x, z, s, f, hands, elb, feet in ((6.72, 5.22, .86, -1, ((.62, 0, 1.36), (.02, 0, 1.40)), ((.35, 0, 1.36), (-.28, 0, 1.38)), ((-.44, 0, .05), (.34, 0, .05))), (7.62, 5.30, .80, -1, ((.44, 0, 1.62), (-.52, 0, 1.52)), ((.30, 0, 1.22), (-.42, 0, 1.22)), ((-.36, 0, .05), (.42, 0, .12))), (3.40, 5.28, .84, 1, ((.58, 0, 1.40), (-.44, 0, 1.64)), ((.32, 0, 1.18), (-.40, 0, 1.22)), ((-.40, 0, .05), (.36, 0, .05)))):
        L = Lump(); b = L.sub((x, 0, z), FLIP if f < 0 else None, s); g = "beast"; b.limb(g, [(-.02, 0, .78), (.0, 0, 1.05), (.03, 0, 1.38)], [.12, .10, .17], k=.08); b.egg(g, (.10, 0, 1.68), (.15, .1, .17), k=.03); b.limb(g, [(.03, 0, 1.4), (.07, 0, 1.6)], .06, k=.03); [b.limb(g, [(-.05, 0, 1.84), (-.10 - .09 * i, 0, 1.96 + .02 * i)], [.04, .015], k=.02) for i in range(3)]
        for i in (0, 1): b.limb(g, [(.03, 0, 1.40), elb[i], hands[i]], [.085, .055, .035], k=.04); m_ = (np.array((-.02, 0, .80)) + feet[i]) / 2 + (.10, 0, .04); b.limb(g, [(-.02, 0, .80), m_, feet[i]], [.12, .085, .04], k=.05); b.cone(g, feet[i], np.array(feet[i]) + (.14, 0, .0), .035, .02, k=.02)
        body(L, blk if x < 7 else umb, .8, 1., 1., .016); arms = Lump()
        if x > 7 or x < 4: a = b.w(hands[1 if x < 4 else 0]); d = np.array((float(w.dog(6.2)) - a[0], 0, .12)); d /= np.linalg.norm(d); arms.cone("beast", a - d * .62, a + d * .85, .017, .013, k=0); arms.cone("beast", a + d * .85, a + d * 1.05, .045, .003, k=0)
        else: c_ = b.w(hands[0]); t = np.linspace(-1.15, 1.15, 14); arms.limb("beast", [(c_[0] - .02 - .30 * math.cos(v) + .28, 0, c_[2] + .52 * math.sin(v)) for v in t], .018, k=0); e = b.w(hands[1]); [arms.cone("beast", (c_[0] + .26 - .30 * math.cos(1.15), 0, c_[2] + s_ * .52 * math.sin(1.15)), e, .008, .008, k=0) for s_ in (-1, 1)]; arms.cone("beast", e, (c_[0] - .30, 0, c_[2] - .02), .012, .010, k=0)
        body(arms, blk, 1., 1., 1., .008)
    [body(a, blk, 1., 1., 1., .007) for a in [Lump()] if [a.cone("beast", (5.35 + dx, 0, 6.2 + dz), (5.95 + dx, 0, 6.16 + dz), .011, .011, k=0) for dx, dz in ((.12, .22), (.02, -.16))]]  # two arrows, both of them stuck in him and neither noticed
    m = body(dog, red, .55, 1., 1., .040)
    for _ in range(260): z = q.uniform(5.0, 7.2); u = q.uniform(-.85, .85); x = float(w.dog(z)) + u * .56; l = q.uniform(.08, .17); a = np.zeros((H, W), np.float32); p = ((x - x0) * D_, (z1 - z) * D_); e = (p[0] + u * l * D_ * .5, p[1] + l * D_); cv2.line(a, tuple(int(v) for v in p), tuple(int(v) for v in e), .9, 3, cv2.LINE_AA); y0, y1, xa, xb = (int(v) for v in (max(0, p[1] - 6), min(H, e[1] + 6), max(0, min(p[0], e[0]) - 6), min(W, max(p[0], e[0]) + 6))); s = a[y0:y1, xa:xb]; s = np.clip(s + grain[y0:y1, xa:xb] * (s > .02), 0, 1)[..., None] * .8; col[y0:y1, xa:xb] = col[y0:y1, xa:xb] * (1 - s) + blk * s; amt[y0:y1, xa:xb] = amt[y0:y1, xa:xb] * (1 - s[..., 0]) + s[..., 0]
    # dots, in rows; nobody knows why
    for x, z, dx, dz, n, c in ((4.05, 6.62, .0, -.13, 6, red), (6.55, 5.42, .13, .012, 8, red), (8.35, 6.72, .14, -.01, 9, blk), (10.1, 5.40, .13, .01, 7, red), (.25, 5.75, .02, -.13, 4, blk)):
        for i in range(n): d = np.hypot(XX - x - dx * i - q.normal(0, .008), ZZ - z - dz * i - q.normal(0, .008)); put(np.clip(1.5 - d / .034, 0, 1), c)
    # hair, and lines cut with a flint, which show pale
    for _ in range(420):
        x, z = q.uniform(.6, 2.9), q.uniform(5.7, 6.75); r, c_ = int((z1 - z) * D_), int((x - x0) * D_)
        if amt[r, c_] < .5: continue
        l = q.uniform(.05, .13); a = -1.2 + q.normal(0, .3); cv2.line(col, (c_, r), (int(c_ + l * D_ * math.cos(a)), int(r - l * D_ * math.sin(a))), [float(v) for v in (blk if q.uniform() < .7 else yel)], int(q.integers(1, 4)), cv2.LINE_AA)
    pale = np.array(w.rgb("#efd9b2"))
    for x, z, a, l, n in ((8.6, 6.0, .5, .5, 9), (1.1, 5.9, .4, .45, 8), (10.9, 6.0, -.6, .4, 7), (7.0, 6.55, .2, .5, 6), (3.9, 5.7, 1.2, .4, 6)):
        for i in range(n): p = np.array((x + .06 * i * math.sin(a) + q.normal(0, .02), z - .06 * i * math.cos(a))); e = p + l * q.uniform(.6, 1.1) * np.array((math.cos(a + q.normal(0, .07)), math.sin(a))); P_ = [(int((v[0] - x0) * D_), int((z1 - v[1]) * D_)) for v in (p, e)]; m_ = np.zeros((H, W), np.float32); cv2.line(m_, *P_, 1., 2, cv2.LINE_AA); r0, r1 = sorted((P_[0][1], P_[1][1])); c0, c1 = sorted((P_[0][0], P_[1][0])); sl = np.s_[max(0, r0 - 4):r1 + 4, max(0, c0 - 4):c1 + 4]; k_ = m_[sl][..., None] * .7; col[sl] = col[sl] * (1 - k_) + pale * k_; amt[sl] = amt[sl] * (1 - k_[..., 0]) + k_[..., 0]
    # hands, blown round; and one or two that are not hands
    for x, z, s, c, paw, r in ((.42, 6.62, .30, red, 0, -8), (.98, 6.80, .27, red, 0, 12), (5.55, 6.72, .24, red, 1, 10), (6.05, 6.45, .22, red, 1, -14), (10.5, 6.72, .28, yel, 0, 6), (11.2, 6.78, .26, red, 0, -14), (11.9, 6.62, .22, red, 1, 12)):
        L = Lump((x, 0, z), turn(roll=r), s); g = "beast"
        if paw: L.egg(g, (0, 0, -.12), (.42, .2, .34), k=.1); [L.egg(g, (.36 * math.sin(a), 0, .42 * math.cos(a) - .02), (.15, .1, .19), turn(roll=math.degrees(a)), k=0) for a in (-1.05, -.36, .36, 1.05)]
        else: L.egg(g, (0, 0, -.1), (.34, .1, .36), k=.05); [L.cone(g, (.20 * math.sin(a), 0, .1), (.20 * math.sin(a) + l * math.sin(a * 1.05), 0, .12 + l * math.cos(a)), .085, .06, k=.03) for a, l in ((-.42, .56), (-.12, .68), (.16, .64), (.45, .50))]; L.cone(g, (.22, 0, -.2), (.60, 0, .16), .09, .065, k=.05); L.cone(g, (0, 0, -.3), (0, 0, -.75), .20, .17, k=.05)
        what = L.look(x0, x1, z0, z1, h, -3, 3)[0]; o = nd.distance_transform_edt(what < 0) * h; put(np.where(what < 0, np.clip(1.05 * np.exp(-(o / (.62 * s)) ** 1.5), 0, 1), 0), c)
    return np.concatenate([col, amt[..., None]], -1), (x0, x1, z0, z1)


@functools.lru_cache(None)
def relief():
    """how the wall goes in and out"""
    x0, x1, z0, z1 = -.4, 12.4, 4.8, 7.4; H, W = int((z1 - z0) * D_), int((x1 - x0) * D_); q = np.random.default_rng(9); f = lambda s, a=1.: (lambda g: g / g.std() * a)(nd.gaussian_filter(q.normal(size=(H // 5, W // 5)), s))
    lump = cv2.resize((.18 * f((9, 22)) + .085 * f(6) + .042 * f(2.4)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); c = np.abs(cv2.resize(f((5, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)); lump -= .10 * np.exp(-(c / .035) ** 2)  # cracks where two lumps meet
    lump += .012 * nd.gaussian_filter(q.normal(size=(H, W)), 2.) * 6; Z = np.linspace(z1, z0, H)[:, None]; X = np.linspace(x0, x1, W)[None]; e0, e1 = w.edge(5, X), w.edge(4, X); lip = np.clip(1 - (e1 - Z) / .34, 0, 1.2) ** 1.6 * .85 + np.clip(1 - (Z - e0) / .30, 0, 1.2) ** 1.6 * .45; near = np.exp(-((X - w.dog(Z)) / .52) ** 4) * (not BARE); y = .62 - lump * (1 - .6 * near) - lip * (1 - .75 * near) - .26 * np.sqrt(np.clip(1 - ((X - w.dog(Z)) / .62) ** 2, 0, 1)) * (not BARE)
    m = (not BARE) * np.clip((1.22 - np.abs(X - w.dog(Z)) / w.wide(Z)) / .25, 0, 1) * (1 - w.ease((e1 - Z) / .7)); y = y * (1 - m) + (w.skin(X, Z) + .012) * m  # at the top he comes forward to meet the stones
    return x0, x1, z0, z1, H, W, q, f, lump, Z, X, y, m
def depth(x, z): x0, x1, z0, z1, H, W, *_, y, m = relief(); return nd.map_coordinates(y, [(z1 - np.asarray(z)) / (z1 - z0) * (H - 1), (np.asarray(x) - x0) / (x1 - x0) * (W - 1)], order=1, mode="nearest")


def build(S):
    x0, x1, z0, z1, H, W, q, f, lump, Z, X, y, him = relief()
    P, _ = paint(np.clip(lump * 3, -1, 1) * .6); st = 4; yy = y[::st, ::st]; gx, gz = np.meshgrid(X[0, ::st], Z[::st, 0]); on = (gz < w.edge(4, gx) + .02 + .13 * (him[::st, ::st] > .5)) & (gz > w.edge(5, gx) + .05); i = np.arange(gx.size).reshape(gx.shape); F = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4); o = on.ravel(); F = F[o[F].all(1)]
    r_ = np.random.default_rng(31); st_ = Lump()
    for _ in range(34):
        x = r_.uniform(-.3, 12.3); a_ = abs(x - float(w.dog(7.)))
        if a_ > .85: l = r_.uniform(.06, .34) * (1 if a_ > 1.4 else .6); wd = r_.uniform(.022, .05); t_ = float(w.edge(4, x)); st_.limb("rock", [(x, .02, t_ + .02), (x + r_.normal(0, .015), .0, t_ - l * .5), (x + r_.normal(0, .02), -.01, t_ - l)], [wd * 1.5, wd * .8, .010], k=.06)
        x = r_.uniform(-.3, 12.3)
        if abs(x - float(w.dog(5.2))) > .8: st_.egg("rock", (x, r_.uniform(-.1, .08), float(w.edge(5, x)) + r_.uniform(.0, .03)), np.array((1.3, 1, .8)) * r_.uniform(.03, .085), turn(roll=r_.uniform(-25, 25)), k=.02)
    base = cv2.resize(f((14, 40)).astype(np.float32), (W, H)); stain = cv2.resize(f((22, 5)).astype(np.float32), (W, H)); lime, och, dk = (np.array(w.rgb(v)) for v in ("#d9b98a", "#b98448", "#6b4527")); t = np.clip(.5 + .28 * base + .12 * stain, 0, 1)[..., None]; C = lime * t + och * (1 - t); k = np.clip(-lump * 2.4 + .15 * (stain < -.9), 0, .75)[..., None]; C = C * (1 - k) + dk * k; a = P[..., 3:]; C = C * (1 - a) + P[..., :3]
    im = bpy.data.images.new("cave", W, H, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([np.clip(C, 0, 1), np.ones((H, W, 1))], -1)[::-1].astype(np.float32).ravel()); im.pack(); m = w.Mat("rock"); tx = m.new("TexImage"); tx.image = im; m.put(tx.inputs[0], m.attr("uv2").outputs["Vector"]); Q = m.where(); m.bsdf(Base_Color=tx.outputs[0], Roughness=.82, Specular_IOR_Level=.25, Normal=m.bump(m.noise(34, 6, Q, .72), .55, .02, m.bump(m.noise(9, 4, Q, .6), .5, .04)))
    w.mesh("cave", np.stack([gx, yy, gz], -1).reshape(-1, 3), F, m, uv2=np.stack([(gx - x0) / (x1 - x0), (gz - z0) / (z1 - z0), 0 * gx], -1).reshape(-1, 3))
    plain = w.Mat("drip"); plain.bsdf(Base_Color=plain.mix(plain.noise(7, 5), w.rgb("#4a3019"), w.rgb("#a07a4c")), Roughness=.6, Normal=plain.bump(plain.noise(22, 5, None, .7), .6, .03))
    from sculpt import noise as nz
    V, F_ = st_.solid(.02)["rock"]; w.mesh("drips", V + nz(V, 7, 2)[:, None] * .014, F_, plain)
    w.lamp((3.4, -1.7, 5.45), (3.4, .4, 6.2), 95, .35, (1, .52, .20)); w.lamp((8.9, -1.7, 5.45), (8.9, .4, 6.2), 95, .35, (1, .52, .20)); w.lamp((6.2, -2.2, 5.6), (5.6, .4, 6.2), 40, .4, (1, .60, .30))
