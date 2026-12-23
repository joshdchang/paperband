"""The very middle, which nobody has finished: rough pencil on animation paper. The dog who is digging the other way is our own, turned upside down, because for him that way is down."""
import bpy, cv2, numpy as np, math, world as w
from scipy import ndimage as nd
from skimage.measure import find_contours
from sculpt import Lump, turn, noise
D_ = 290


class Sheet:
    def __init__(s, x0, x1, z0, z1): s.x0, s.x1, s.z0, s.z1 = x0, x1, z0, z1; s.W, s.H = int((x1 - x0) * D_), int((z1 - z0) * D_); s.lead = np.zeros((s.H, s.W), np.float32); s.blue = np.zeros((s.H, s.W), np.float32); s.q = np.random.default_rng(8)
    def line(s, P, r=.008, dark=.6, blue=False, wob=.006):
        """one pass of the pencil: pressed in the middle, lifting at both ends"""
        P = np.asarray(P, float); n = len(P)
        if n < 2: return
        g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(6, int(g[-1] / .02)); t = np.linspace(0, g[-1], m); P = np.stack([np.interp(t, g, P[:, i]) for i in (0, 1)], 1); j = nd.gaussian_filter1d(s.q.normal(size=(m, 2)), 7, axis=0) * 5 * wob; P = P + j + s.q.normal(0, wob * .6, 2); pr = np.clip(np.sin(np.linspace(.12, math.pi - .12, m)) * 1.5, 0, 1) * np.clip(1 + nd.gaussian_filter1d(s.q.normal(size=m), 5) * 1.2, .5, 1.3); Q = np.c_[(P[:, 0] - s.x0), (s.z1 - P[:, 1])] * D_; pad = 8; a = np.maximum(np.floor(Q.min(0)) - pad, 0).astype(int); b = np.minimum(np.ceil(Q.max(0)) + pad, (s.W, s.H)).astype(int)
        if (b <= a).any(): return
        k = np.zeros((b[1] - a[1], b[0] - a[0]), np.float32); Q = ((Q - a) * 16).astype(int)
        for i in range(m - 1): cv2.line(k, tuple(Q[i].tolist()), tuple(Q[i + 1].tolist()), float(pr[i] * dark), max(1, int(round(2 * r * D_ * (.6 + .5 * pr[i])))), cv2.LINE_AA, 4)
        L = s.blue if blue else s.lead; v = L[a[1]:b[1], a[0]:b[0]]; v[:] = 1 - (1 - v) * (1 - cv2.GaussianBlur(k, (0, 0), .7))
    def rough(s, P, passes=3, **k):
        """feeling for the line: several goes, each a piece of it, each a bit long"""
        n = len(P)
        for _ in range(passes):
            i = 0
            while i < n - 3: l = int(s.q.integers(max(6, n // 7), max(8, n // 3))); a, b = max(0, i - 5), min(n, i + l + 5); s.line(P[a:b], **k); i += l
    def circle(s, c, rad, R=0, sq=1., turns=2.3, **k): t = np.linspace(0, turns * 2 * math.pi, int(60 * turns)) + s.q.uniform(0, 6); d = 1 + .03 * np.sin(t * .43 + s.q.uniform(0, 6)); x, z = rad * d * np.cos(t), rad * sq * d * np.sin(t); a = math.radians(R); s.line(np.c_[c[0] + x * math.cos(a) - z * math.sin(a), c[1] + x * math.sin(a) + z * math.cos(a)], **k)


def roo(L):
    """she is standing on her own ground, which is our ceiling"""
    b = L; b.limb("fur", [(-.10, 0, .62), (.02, 0, 1.05), (.14, 0, 1.45)], [.34, .27, .16], k=.12); b.limb("fur", [(-.25, 0, .50), (-.75, 0, .22), (-1.30, 0, .12), (-1.75, 0, .22)], [.20, .15, .10, .03], k=.12, n=10); b.egg("fur", (.02, -.26, .56), (.34, .16, .36), k=.05); b.limb("fur", [(.10, -.30, .32), (-.12, -.32, .16), (.0, -.32, .06), (.62, -.32, .05)], [.10, .07, .07, .06], k=.03); b.limb("fur", [(.18, -.18, 1.32), (.44, -.24, 1.08), (.60, -.24, 1.26)], [.07, .055, .045], k=.03); b.limb("fur", [(.14, .12, 1.30), (.40, .14, 1.02), (.62, .12, 1.12)], [.07, .055, .045], k=.03)
    h = b.sub((.26, -.04, 1.72), turn(yaw=-26, roll=8), 1.55); h.egg("fur", (0, 0, 0), (.19, .15, .16), k=.05).cone("fur", (.1, 0, -.03), (.34, 0, -.08), .12, .085, k=.05).egg("nose", (.42, 0, -.05), (.045, .06, .04), k=.02); [h.egg("fur", (-.10, y, .30), (.055, .05, .20), turn(roll=-16), k=.02).egg("inner", (-.075, y - .035, .30), (.03, .03, .14), turn(roll=-16), k=0) for y in (-.09, .10)]; h.egg("white", (.13, -.12, .06), .062, k=0); h.egg("black", (.165, -.165, .055), .030, k=0); h.cone("fur", (.06, -.17, .155), (.20, -.17, .10), .018, .022, k=0); h.egg("nose", (.26, -.07, -.135), (.07, .05, .022), turn(roll=12), k=0)
    b.limb("inner", [(.13, -.27, .72), (.22, -.24, .62), (.30, -.16, .70)], .022, k=0)


def crease(m):  # it has been carried about
    import maps; v = m.new("Mapping"); m.put(v.inputs["Vector"], m.attr("uv2").outputs["Vector"]); v.inputs["Scale"].default_value = (3.1, .95, 1); t = m.new("TexImage"); t.image = maps.image("paper"); t.extension = "MIRROR"; m.put(t.inputs[0], v); q = m.new("SeparateColor"); m.put(q.inputs[0], t.outputs[0]); return m.bump(q.outputs[2], .45, .012, m.bump(q.outputs[1], .55, .16))


def build(S):
    import clay
    x0, x1, z0, z1 = -.4, 12.4, -1.6, 2.35; s = Sheet(x0, x1, z0, z1); q = s.q; piv = np.array((5.75, 0, 3.95)); k = .93; at = np.array((6.45, 0, .42)); put = lambda dx=0., dz=0., r=0.: Lump().sub(at + np.array((dx, 0, dz)) - (turn(roll=180 + r) @ piv) * k, turn(roll=180 + r), k)
    R = turn(roll=180); here = lambda p: at + R @ (np.asarray(p, float) - piv) * k
    def dog(L, passes, dark, r, inner=True, who=None):
        (who or (lambda L: clay.hound(L, 6.8)))(L); what, near, face, names = L.root.look(x0, x1, z0, z1, .0085, -5, 5); m = what >= 0; near = np.where(m, near, 6)
        for i, n in enumerate(names + ["all"]):
            g = m if n == "all" else what == i
            if not g.any() or (n != "all" and not inner): continue
            for c in find_contours(nd.gaussian_filter(np.pad(g, 1).astype(float), 1.3), .5):
                if len(c) > 14: s.rough(np.c_[x0 + (c[:, 1] - .5) * .0085, z1 - (c[:, 0] - .5) * .0085][::3], passes if n != "all" else passes + 1, r=r * (1.35 if n == "all" else .9), dark=dark)
        if inner:  # where one part of him is in front of another
            e = np.maximum(np.abs(np.diff(near, axis=0, append=9)), np.abs(np.diff(near, axis=1, append=9))) > .06; e &= nd.binary_erosion(m, iterations=5); lab, n = nd.label(e, np.ones((3, 3)))
            for i in range(1, n + 1):
                p = np.argwhere(lab == i)
                if len(p) > 24: o = [0]; left = set(range(1, len(p))); P = p.astype(float)
                else: continue
                while left: c = np.array(list(left)); d = np.linalg.norm(P[c] - P[o[-1]], axis=1); j = d.argmin(); (o.append(int(c[j])) or left.discard(int(c[j]))) if d[j] < 6 else left.clear()
                if len(o) > 14: s.rough(np.c_[x0 + P[o, 1] * .0085, z1 - P[o, 0] * .0085][::2], passes, r=r * .9, dark=dark)
            for n in (n for n in ("black", "nose") if n in names): g = nd.gaussian_filter((what == names.index(n)).astype(np.float32), 1.); g = cv2.resize(g, (s.W, s.H)); s.lead = np.maximum(s.lead, g * .80 * (.75 + .25 * np.sin((np.arange(s.W)[None] + np.arange(s.H)[:, None]) * .55)))
    dog(put(-.16, -.05, 3), 1, .13, .006, False); dog(put(.13, -.06, -3), 1, .13, .006, False)  # the drawings before and after, through the paper
    # how he was built
    for c, r, sq in (((5.78, -.1, 3.98), .50, .92), ((6.95, -.1, 3.72), .24, .9), ((4.75, 0, 4.35), .66, .95), ((4.65, 0, 5.3), .62, .95), ((4.65, 0, 6.2), .62, .95), ((4.35, 0, 2.95), .27, .9), ((5.75, 0, 3.0), .27, .9)): p = here(c); s.circle((p[0], p[2]), r * k, 20, sq, r=.009, dark=.55, blue=True, wob=.009)
    for a, b in (((4.65, 0, 6.6), (4.75, 0, 3.6)), ((4.8, 0, 4.2), (7.3, 0, 3.6)), ((5.5, 0, 4.42), (6.2, 0, 3.55)), ((5.5, -.3, 4.25), (6.35, -.5, 4.12))): p, e = here(a), here(b); d = e - p; s.line([(p - d * .08)[[0, 2]], (e + d * .1)[[0, 2]]], r=.006, dark=.34, blue=True)
    dog(put(), 3, .84, .0125); L = put(); clay.hound(L, 6.8); what, near, face, names = L.root.look(x0, x1, z0, z1, .0085, -5, 5); lit = np.clip(face @ np.array((-.5, -.62, .60)), 0, 1); skip = {names.index(n) for n in ("white", "black", "nose", "pink")}
    for _ in range(15000):
        r, c = int(q.integers(0, what.shape[0])), int(q.integers(0, what.shape[1])); o = what[r, c]
        if o < 0 or o in skip: continue
        d = 1 - lit[r, c] + (.30 if names[o] == "coat2" else -.22 if names[o] == "tan" else .06)
        if q.uniform() > d * (1.15 if x0 + c * .0085 > 7.0 else .42): continue
        f = face[r, c]; t = np.array((f[2], -f[0])) + (.35, .55); t /= np.linalg.norm(t) + 1e-9; l = q.uniform(.07, .17); p = np.array((x0 + c * .0085, z1 - r * .0085)); s.line([p - t * l * .5, p + t * l * .5 + (0, .012)], r=.0065, dark=.30 + .50 * d, wob=.002)
    # his hole; ours, coming; where everything will go when somebody gets round to it
    X = np.linspace(-.3, 12.3, 90); s.rough(np.c_[X, -.62 + .05 * np.sin(1.7 * X)][X < 6.9], 2, r=.007, dark=.50); s.rough(np.c_[X, -.62 + .05 * np.sin(1.7 * X)][X > 8.25], 2, r=.007, dark=.50)
    for i in range(30): x = q.uniform(-.2, 12.2); l = q.uniform(.15, .45); (s.line([(x, -.68), (x + l * .5, -.68 - l)], r=.006, dark=.40) if not 6.8 < x < 8.3 else None)
    up = lambda x, z, k: Lump().sub((x, 0, z), turn(roll=180), k); hat = lambda f: f
    def hatch(L, who, n, d0=0.):
        who(L); what, near, face, names = L.root.look(x0, x1, z0, z1, .0085, -5, 5); lit = np.clip(face @ np.array((-.5, -.62, .60)), 0, 1); inn = np.argwhere(what == names.index("fur"))
        for r, c in inn[q.integers(0, len(inn), n)]:
            d = 1 - lit[r, c] + d0
            if q.uniform() > d * (.25 if z1 - r * .0085 < .42 else 1.): continue  # leave the face clear
            f = face[r, c]; t = np.array((f[2], -f[0])) + (.35, .55); t /= np.linalg.norm(t) + 1e-9; l = q.uniform(.05, .12); p = np.array((x0 + c * .0085, z1 - r * .0085)); s.line([p - t * l * .5, p + t * l * .5], r=.005, dark=.18 + .34 * d, wob=.002)
    for dx in (-.09, .08): dog(up(2.55 + dx, 1.72, .92), 1, .12, .006, False, roo)
    for c, r, sq in (((2.64, 1.15), .36, 1.), ((2.50, .62), .24, 1.), ((2.31, .14), .30, .9)): s.circle(c, r, 10, sq, r=.007, dark=.50, blue=True, wob=.009)
    dog(up(2.55, 1.72, .92), 2, .74, .0085, True, roo); hatch(up(2.55, 1.72, .92), roo, 2600)
    cx, cz, r = 10.55, .72, .62  # something round, not decided
    s.circle((cx, cz), r, 0, 1., 3.2, r=.007, dark=.32, blue=True, wob=.012); s.circle((cx, cz), r * .97, 0, 1., 2.4, r=.012, dark=.66); s.line([(cx - r * 1.25, cz), (cx + r * 1.25, cz)], r=.006, dark=.30, blue=True); s.line([(cx, cz - r * 1.25), (cx, cz + r * 1.25)], r=.006, dark=.30, blue=True); [s.circle((cx + .22 * o, cz + .05), .12, 0, 1.2, 2., r=.007, dark=.50) for o in (-1, 1)]; s.circle((cx, cz - .12), .13, 0, .8, 2., r=.007, dark=.50); [s.circle((cx + .58 * o, cz + .42), .27, 0, 1., 2., r=.007, dark=.50) for o in (-1, 1)]
    for px_, pz_, k_ in ((8.95, -.02, 1.), (9.25, -.32, .8)):  # paws, tried a few ways
        s.circle((px_, pz_), .15 * k_, 0, .85, 2., r=.007, dark=.62); [s.circle((px_ + .17 * k_ * math.sin(a), pz_ + .21 * k_ * math.cos(a)), .055 * k_, 0, 1.2, 1.8, r=.006, dark=.62) for a in (-.95, -.32, .32, .95)]
    for y_, m_ in ((-.95, 1), (-.80, -1)): s.rough(np.c_[np.linspace(9.6, 11.4, 40), y_ + .10 * np.sin(np.linspace(0, 9, 40)) * m_], 2, r=.006, dark=.40)
    b = [(3.95 + .34 * t, -.38 + 1.05 * abs(math.cos(t * 2.4)) * .78 ** t) for t in np.linspace(0, 3.6, 80)]; s.rough(np.array(b), 1, r=.006, dark=.34, blue=True); [s.circle(b[i], .12, 0, 1., 1.7, r=.006, dark=.22 + .05 * j) for j, i in enumerate((0, 14, 26, 36, 46, 58))]  # his ball, worked out as a bounce
    x = 11.72; s.line([(x, -.35), (x, .85)], r=.007, dark=.5); [s.line([(x - .10, z), (x + .10, z)], r=.007, dark=.5) for z in (-.35, -.18, .05, .35, .62, .85)]
    g = nd.gaussian_filter(q.normal(size=(s.H, s.W)), 1.0); g = g / g.std(); g2 = nd.gaussian_filter(q.normal(size=(s.H, s.W)), 3.); g2 /= g2.std(); tooth = np.clip(1 + .20 * g + .12 * g2, 0, 1.5); lead = np.clip(s.lead * tooth, 0, .93)[..., None]; blue = np.clip(s.blue * tooth, 0, .9)[..., None]; smear = np.clip(nd.gaussian_filter(s.lead, (5, 22)) * .16, 0, .14)[..., None]; fib = (1 + .012 * g2 + .008 * nd.gaussian_filter1d(q.normal(size=(s.H, s.W)), 9, axis=1) * 4)[..., None]
    # a mug stood here; something was rubbed out there
    XX, ZZ = np.meshgrid(np.linspace(x0, x1, s.W), np.linspace(z1, z0, s.H)); d = np.hypot(XX - 9.75, ZZ - 1.30); an = np.arctan2(ZZ - 1.3, XX - 9.75); cup = np.exp(-((d - .50 - .006 * np.sin(3 * an)) / .016) ** 2) * (.45 + .35 * np.sin(an * 1. + 1) + .2 * np.sin(an * 5)) + .10 * (d < .5) * np.exp(-((d - .5) / .10) ** 2); cup = np.clip(cup * (1 + .3 * g2), 0, 1)[..., None] * .55
    rub = np.exp(-(((XX - 7.9) / .55) ** 2 + ((ZZ - .55) / .16) ** 2) ** 2)[..., None]; lead = lead * (1 - .0 * rub)
    pap, gr, bl = (np.array(w.rgb(v)) for v in ("#f7f2e6", "#2b2a2e", "#3d86dc")); C = pap * fib; C = C * (1 - cup) + np.array(w.rgb('#8a5526')) * cup; C = C * (1 - smear) + gr * smear; C = C * (1 - blue) + bl * blue; C = C * (1 - lead) + gr * lead; H, W = s.H, s.W; im = bpy.data.images.new("sheet", W, H, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([np.clip(C, 0, 1), np.ones((H, W, 1))], -1)[::-1].astype(np.float32).ravel()); im.pack()
    m = w.Mat("sheet"); t = m.new("TexImage"); t.image = im; m.put(t.inputs[0], m.attr("uv2").outputs["Vector"]); m.bsdf(Base_Color=t.outputs[0], Roughness=.9, Specular_IOR_Level=.15, Normal=crease(m), Emission_Color=t.outputs[0], Emission_Strength=.16)
    gx, gz = np.meshgrid(np.linspace(x0, x1, 260), np.linspace(z0, 2.0, 60)); gy = .42 - .03 * np.sin(gx * .7 + 1) - .10 * np.clip(1 - (gz + .2) / .5, 0, 1) ** 2; i = np.arange(gx.size).reshape(gx.shape); w.mesh("sheet", np.stack([gx, gy, gz], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m, uv2=np.stack([(gx - x0) / (x1 - x0), (gz - z0) / (z1 - z0), 0 * gx], -1).reshape(-1, 3))
    import paper  # it is taped up, and the tape is old
    tp = w.Mat("tape"); tp.bsdf(Base_Color=w.rgb("#e6cf94"), Roughness=.35, Alpha=.72, Normal=tp.bump(tp.noise(22, 3), .3, .01))
    for x, z, a in ((.55, 1.45, .7), (11.5, 1.42, -.7)): u = np.array((math.cos(a), math.sin(a))); v = np.array((-u[1], u[0])); e = [(np.array((x, z)) + u * p + v * o) for p, o in [(-.42 + .02 * (i % 2), -.13 + .26 * i / 8) for i in range(9)] + [(.42 + .02 * (i % 2), .13 - .26 * i / 8) for i in range(9)]]; paper.card(e, .33, tp, .004)
    # what has fallen in from upstairs, which is still plasticine
    L = Lump(); r = np.random.default_rng(2)
    for i in range(24): x = r.choice((4.3, 4.8, 8.7)) + r.normal(0, .26); z = 1.88 - 1.5 * r.uniform() ** 1.7; q = r.uniform(.03, .085, 3); 5.0 < x < 7.0 and z < 1.2 or L.egg(("grass", "dirt", "dirt3")[i % 3], (x, .18, z), q, k=0)
    for n, (V, F) in L.solid(.016).items(): w.mesh("crumb_" + n, V + noise(V, 6, 2)[:, None] * .008, F, clay.stuff("c_" + n, clay.INK[n]))
    w.lamp((3.4, -3.8, 2.3), (4.6, .4, .3), 95, 1.6, (1, .98, .95)); w.lamp((9.0, -3.8, 2.0), (8, .4, .1), 90, 1.6, (1, .98, .95))
