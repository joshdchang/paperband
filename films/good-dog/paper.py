"""The garden, today: cut paper, card and split pins. Every sheet stands a little in front of the next and throws its shadow on it."""
import bpy, numpy as np, math, world as w
from sculpt import curve
Q = np.random.default_rng(21); _m = {}


def tint(c, v, warm=0.):  # darker or lighter the way paint goes, not by adding black
    c = np.asarray(c); k = c * v if v < 1 else c + (np.array((1., .93, .78)) * max(.35, c.max()) ** .5 - c).clip(0) * (v - 1); return tuple(np.clip(k * (1 + warm * np.array((.22, .02, -.30))), 0, 1))
def _coat(m, name, uv, size, turned):
    """the picture of a material, laid on: one bit of it for each piece"""
    import maps
    v = m.new("Mapping"); v.inputs["Scale"].default_value = (1 / size,) * 3; v.inputs["Rotation"].default_value = (0, 0, math.radians(turned))
    if uv: m.put(v.inputs["Vector"], m.attr("uv2").outputs["Vector"]); r = m.attr("chance").outputs["Fac"]
    else:
        r = m.new("ObjectInfo").outputs["Random"]; m.put(v.inputs["Vector"], m.new("TexCoord").outputs["Object"]); o = m.new("CombineXYZ"); m.put(o.inputs[0], m.math("MULTIPLY", r, 7.31)); m.put(o.inputs[1], m.math("FRACT", m.math("MULTIPLY", r, 91.7))); m.put(v.inputs["Location"], o)
    t = m.new("TexImage"); t.image = maps.image(name); t.extension = "MIRROR"; m.put(t.inputs[0], v); q = m.new("SeparateColor"); m.put(q.inputs[0], t.outputs[0]); return q.outputs[0], q.outputs[1], q.outputs[2], t.outputs[1], r


def sheet(colour, print_=None, ink=None, crumple=.35, size=3., turned=0., uv=False):
    """painted, printed or plain paper. crumple: how badly it has been treated"""
    key = (colour, print_, ink, crumple, size, turned, uv)
    if key in _m: return _m[key]
    m = w.Mat("paper"); P = m.where(); c = w.rgb(colour); s = m.new("SeparateXYZ"); m.put(s.inputs[0], P); X, Z = s.outputs[0], s.outputs[2]; f = lambda v: m.math("FRACT", v); mul = lambda a, b: m.math("MULTIPLY", a, b); on = None; tone, fold, pulp, worn, luck = _coat(m, "paper", uv, size, turned)
    if size > 3.5: _, _, pulp, _, _ = _coat(m, "paper", uv, 2.4, turned)  # a big brush, but the same paper
    if print_ == "check": on = mul(m.math("ADD", m.math("GREATER_THAN", f(mul(X, 6)), .5), m.math("GREATER_THAN", f(mul(Z, 6)), .5)), .5)
    if print_ == "dots": a, b = m.math("SUBTRACT", f(mul(X, 7)), .5), m.math("SUBTRACT", f(mul(Z, 7)), .5); on = m.math("LESS_THAN", m.math("ADD", mul(a, a), mul(b, b)), .055)
    if print_ == "crayon": d = w.rgb(ink); col = m.ramp(tone, (.10, tint(d, .62, -.10)), (.34, d), (.56, c), (.76, tint(c, 1.16, .10)), (.95, tint(c, 1.42, .16)))  # two colours on the one brush
    else: col = m.ramp(tone, (.12, tint(c, .74, -.06)), (.48, c), (.90, tint(c, 1.16, .08)))
    if on is not None: col = m.mix(mul(on, m.ramp(pulp, (.40, .55), (.52, 1.))), col, w.rgb(ink))
    hs = m.new("HueSaturation"); m.put(hs.inputs["Color"], col); m.put(hs.inputs["Hue"], m.math("ADD", .488, mul(luck, .024))); m.put(hs.inputs["Value"], m.math("ADD", .90, mul(f(mul(luck, 37.7)), .20))); col = hs.outputs[0]
    col = m.mix(m.ramp(pulp, (.60, 0.), (.74, .30)), col, tint(c, 1.55)); col = m.mix(m.ramp(pulp, (.24, .35), (.38, 0.)), col, tint(c, .55)); col = m.mix(mul(worn, .10 + .42 * crumple), col, tint(c, 1.62))  # the colour cracks off along a crease
    if uv: side = m.attr("core").outputs["Fac"]
    else: n = m.new("NewGeometry"); nn = m.new("SeparateXYZ"); m.put(nn.inputs[0], n.outputs["True Normal"]); side = m.math("LESS_THAN", m.math("ABSOLUTE", nn.outputs[1]), .6)
    col = m.mix(mul(side, .72), col, (.95, .92, .86)); b = m.bump(fold, min(1., .25 + crumple), .16 * size / 3); b = m.bump(tone, .30, .012, b); b = m.bump(pulp, .55, .012, b)
    m.bsdf(Base_Color=col, Roughness=m.math("ADD", .72, mul(tone, .2)), Specular_IOR_Level=.28, Normal=b, Sheen_Weight=.10); _m[key] = m; return m


def kraft(colour, size=2.2, ribs=0., stripe=None, uv=False, turned=0.):
    """packing card. ribs: how much the wave inside shows through the face"""
    key = ("kraft", colour, size, ribs, stripe, uv, turned)
    if key in _m: return _m[key]
    m = w.Mat("kraft"); c = w.rgb(colour); tone, dish, pulp, rag, luck = _coat(m, "card", uv, size, turned); col = m.ramp(tone, (.14, tint(c, .42)), (.42, tint(c, .82)), (.60, c), (.86, tint(c, 1.28, .10))); col = m.mix(m.ramp(pulp, (.62, 0.), (.76, .35)), col, tint(c, 1.6)); s = m.new("SeparateXYZ"); m.put(s.inputs[0], m.where()); b = m.bump(dish, .35, .10); b = m.bump(pulp, .7, .012, b)
    if stripe: col = m.mix(m.math("MULTIPLY", m.math("GREATER_THAN", m.math("FRACT", m.math("MULTIPLY", s.outputs[2], 7.)), .55), m.ramp(pulp, (.38, .25), (.54, .9))), col, w.rgb(stripe))
    if ribs: wave = m.math("SINE", m.math("MULTIPLY", s.outputs[0], 2 * math.pi / .058)); b = m.bump(wave, ribs, .010, b); col = m.mix(m.math("MULTIPLY", m.ramp(wave, (.0, 1.), (.5, 0.)), .30 * ribs), col, tint(c, .5))
    m.bsdf(Base_Color=col, Roughness=.94, Specular_IOR_Level=.15, Normal=b, Sheen_Weight=.15); _m[key] = m; return m


class Snips:
    """hundreds of small pieces with a fold or a curl in them, each colour of them made into one thing"""
    def __init__(S): S.of = {}
    def piece(S, m, at, a, l, half, fold=0., curl=0., sway=0., n=8, thick=.007, lift=0.):
        """from `at`, off at angle a across the picture. half(t): half its width along the way. curl: how far the end comes towards you"""
        t = np.linspace(0, 1, n); d = np.array((math.cos(a), math.sin(a))); o = np.array((-d[1], d[0])); h = half(t); c = np.linspace(-1, 1, 5); T, C = np.meshgrid(t, c, indexing="ij"); along = T * l; side = C * h[:, None] + sway * l * T ** 2; y = -curl * l * T ** 2.2 + fold * np.abs(C) * h[:, None] - lift * T; top = np.stack([at[0] + along * d[0] + side * o[0], at[1] + y, at[2] + along * d[1] + side * o[1]], -1); back = top + (0, thick, 0); i = np.arange(n * 5).reshape(n, 5); q = lambda g: np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); rim = np.r_[i[:, 0], i[-1, 1:], i[::-1, 4][1:]]; k = len(rim); V = np.concatenate([top.reshape(-1, 3), back.reshape(-1, 3), top.reshape(-1, 3)[rim], back.reshape(-1, 3)[rim]]); e = 10 * n + np.arange(k); F = np.concatenate([q(i), q(i)[:, ::-1] + 5 * n, np.stack([e[:-1], e[:-1] + k, e[1:] + k, e[1:]], -1)]); r = Q.uniform(); uv = np.stack([side, along, 0 * along], -1).reshape(-1, 3) + (Q.uniform(0, 9), Q.uniform(0, 9), 0); b = S.of.setdefault(id(m), (m, [], [], [], [], [], [0])); b[1].append(V); b[2].append(F + b[6][0]); b[3].append(np.concatenate([uv, uv, uv[rim], uv[rim]])); b[4].append(np.r_[np.zeros(10 * n), np.ones(2 * k)]); b[5].append(np.full(len(V), r)); b[6][0] += len(V)
    def leaf(S, m, at, a, l, wd=.35, **k): S.piece(m, at, a, l, lambda t: np.sin(math.pi * np.clip(t, .0, 1) ** .85) * wd * l * .5 + .0008, **k)
    def strip(S, m, at, a, l, wd, **k): S.piece(m, at, a, l, lambda t: wd * .5 * (1 - .45 * t ** 1.5) * np.where(t > .97, .55, 1.), **{"thick": .004, **k})
    def made(S):
        for m, V, F, U, C, R, _ in S.of.values(): w.mesh("snips", np.concatenate(V), np.concatenate(F), m, smooth=False, uv2=np.concatenate(U), core=np.concatenate(C), chance=np.concatenate(R))
        S.of = {}


_fz = {}
def fuzz(P, y, n, colour="#fbf6ea", l=.05, r=.0021):
    """the fibres that stand up along a tear"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = Q.uniform(0, d[-1], n); x, z = np.interp(g, d, P[:, 0]), np.interp(g, d, P[:, 1]); a = Q.uniform(0, 2 * math.pi, n); L = l * Q.uniform(.25, 1., n); b = Q.normal(0, 1.2, n); t = np.linspace(0, 1, 5); A = a[:, None] + b[:, None] * t; s = np.stack([np.cumsum(np.cos(A), 1), -.35 * np.cumsum(t * np.ones_like(A), 1), np.cumsum(np.sin(A), 1)], -1) * (L[:, None, None] / 5); s[..., 2] = np.abs(s[..., 2]) * .8 + .2 * s[..., 2]; _fz.setdefault((colour, r), []).append(s + np.stack([x, np.full(n, y), z], -1)[:, None])
def fuzzed():
    for (colour, r), S in _fz.items(): P = np.concatenate(S); c = bpy.data.hair_curves.new("fuzz"); c.add_curves([5] * len(P)); c.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); a = c.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", np.tile([r, r, r, r * .8, r * .4], len(P)).astype(np.float32)); m = w.Mat("fuzz").bsdf(Base_Color=w.rgb(colour), Roughness=1.); c.materials.append(m.m); w.link(bpy.data.objects.new("fuzz", c))
    _fz.clear()


def card(P, y, m, thick=.018, lean=0., about=None):
    """one cut piece. lean: how far its edge stands away from what is behind it"""
    P = np.asarray(P, float); c = bpy.data.curves.new("card", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = thick / 2; s = c.splines.new("POLY"); s.points.add(len(P) - 1); o = P.mean(0) if about is None else np.asarray(about); s.points.foreach_set("co", np.c_[P - o, np.zeros(len(P)), np.ones(len(P))].astype(np.float32).ravel()); s.use_cyclic_u = True; c.materials.append(m.m); ob = w.link(bpy.data.objects.new("card", c)); ob.location = (o[0], y, o[1]); ob.rotation_euler = (math.pi / 2 + Q.normal(0, .012) + lean, 0, Q.normal(0, .012)); return ob
def loop(P, n=60): return curve(P, n, closed=True)
def disc(c, r, n=40, sq=1., R=0): a = np.linspace(0, 2 * math.pi, n, endpoint=False); x, z = r * np.cos(a), r * sq * np.sin(a); R = math.radians(R); return np.c_[c[0] + x * math.cos(R) - z * math.sin(R), c[1] + x * math.sin(R) + z * math.cos(R)]
def snip(P, j=.006): return np.asarray(P) + Q.normal(0, j, (len(P), 2))  # scissors are never quite sure
def ragged(k, *layers): return sum(a * np.interp(np.arange(k), np.linspace(0, k, max(4, int(k / st))), Q.normal(0, 1, max(4, int(k / st)))) for st, a in layers)
def torn(P, y, m, white=.045, thick=.02, close=False, under="#f7f2e7"):
    """torn, not cut: the white inside of the sheet shows along the edge, and stands up in fibres"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.arange(0, d[-1], .022); P = np.c_[np.interp(g, d, P[:, 0]), np.interp(g, d, P[:, 1])]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]; k = len(P)
    if close and ((P[:, 0] * T[:, 1] - P[:, 1] * T[:, 0]).sum() > 0): N = -N
    e = ragged(k, (22, .012), (6, .007), (2, .004)); wide = white * (.55 + np.abs(ragged(k, (16, .7), (5, .35), (2, .2)))); A = P + N * e[:, None]; B = A + N * wide[:, None]; back = card(B, y + .012, sheet(under, crumple=.5), thick); back.rotation_euler = card(A, y, m, thick).rotation_euler; back.location = (back.location.x, back.location.y, back.location.z); fuzz(B, y + .006, int(d[-1] * 95), under, .055); fuzz(A, y - .010, int(d[-1] * 30), under, .03)
def land(f, y, m, x0=-1.2, x1=13.2, z=14.6, n=150, tear=False):
    x = np.linspace(x0, x1, n)
    if tear: _strip(x, f(x), y, m, z)
    else: card(np.r_[np.c_[x, f(x)], [(x1, z), (x0, z)]], y, m)
def _strip(x, h, y, m, z, white=.05, under="#f7f2e7"):  # a whole width of paper, torn along the top
    X = np.arange(x[0], x[-1], .022); k = len(X); H = np.interp(X, x, h) + ragged(k, (30, .016), (7, .009), (2, .005)); wide = white * (.45 + np.abs(ragged(k, (24, .8), (6, .4), (2, .22)))); foot = [(X[-1], z), (X[0], z)]; back = card(np.r_[np.c_[X, H + wide], foot], y + .013, sheet(under, crumple=.5), .02); back.rotation_euler = card(np.r_[np.c_[X, H], foot], y, m, .02).rotation_euler; fuzz(np.c_[X, H + wide], y + .004, int(k * 2.2), under, .06); fuzz(np.c_[X, H], y - .012, int(k * .8), under, .035)
def leaf(c, a, l, wd=.35): t = np.linspace(0, 1, 9); u = np.sin(math.pi * t ** .85) * wd * l * .5; d = np.array((math.cos(a), math.sin(a))); n = np.array((-d[1], d[0])); return np.r_[np.asarray(c) + np.outer(t * l, d) + np.outer(u, n), (np.asarray(c) + np.outer(t * l, d) - np.outer(u, n))[-2:0:-1]]
def pin(c, y, r=.055):
    a, b = np.meshgrid(np.linspace(0, math.pi / 2, 7), np.linspace(0, 2 * math.pi, 25), indexing="ij"); V = np.stack([c[0] + r * np.sin(a) * np.cos(b), y - r * .5 * np.cos(a), c[1] + r * np.sin(a) * np.sin(b)], -1).reshape(-1, 3); i = np.arange(7 * 25).reshape(7, 25)
    if "brass" not in _m: _m["brass"] = w.Mat("brass").bsdf(Base_Color=w.rgb("#d9a441"), Metallic=1., Roughness=.24)
    w.mesh("pin", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), _m["brass"])
def thread(P, r=.006, colour="#fbfaf5"): import china; k = "thread" + colour; _m.setdefault(k, w.Mat("thread").bsdf(Base_Color=w.rgb(colour), Roughness=.9)); china.tube(P, r, _m[k], 6)


def flower(S, x, z, y, s, petals, middle, kind=0):
    h = Q.uniform(.38, .62) * s; b = Q.normal(0, .06); g = lambda c, d: sheet(c, "crayon", d, uv=True); S.piece(g("#3f8f42", "#1f6a34"), (x, y + .03, z), 1.57 - b, h, lambda t: .015 * s + 0 * t, fold=.8, sway=.06); S.leaf(g("#5cab50", "#2f7d3c"), (x, y + .02, z + h * .16), Q.uniform(.5, .9), .28 * s, .38, fold=.45, curl=.35); S.leaf(g("#4c9b46", "#276f35"), (x, y + .02, z + h * .28), Q.uniform(2.2, 2.6), .26 * s, .38, fold=.45, curl=.35); c = (x - math.sin(-b) * 0 + h * math.sin(b), y, z + h * math.cos(b))
    if kind == 0:
        for r, n, l, o in ((0, 10, .185, 0), (1, 9, .135, .35)): [S.leaf(g(*petals[r]), (c[0], y - .014 * r - .004 * (i % 2), c[2]), 2 * math.pi * i / n + o + Q.normal(0, .07), l * s, .52, fold=-.35, curl=Q.uniform(.15, .55)) for i in range(n)]
        for r, n in ((.055, 16), (.035, 11), (.015, 6)): [S.strip(g(middle, "#7a2a12"), (c[0], y - .045, c[2]), 2 * math.pi * i / n + r * 40, r * s * 1.25, .017 * s, curl=1.1) for i in range(n)]  # a fringe, rolled up
    else: [S.leaf(g(*petals[k % 2]), (c[0] + dx * s, y - .014 * k, c[2] - .04), 1.57 + a, .26 * s, .60, fold=-.55 if k < 2 else .5, curl=.18) for k, (dx, a) in enumerate(((-.06, .26), (.06, -.26), (0, 0)))]


def hind(gx, film=False):
    """what the garden can see of him, which is his behind. film: his tail, his legs and the rest of him each a group of its own"""
    S = Snips(); part = lambda n: film and (S.made(), fuzzed(), w.GROUP.__setitem__(0, n)); part("h_legR")
    coat, dark, light = sheet("#cf6320", "crayon", "#b44f14"), sheet("#8f3c10", "crayon", "#7a300c"), sheet("#f0b06a", "crayon", "#e39c52"); pad = sheet("#4a2116", "crayon", "#35150d"); P, d = w.spine(16.05, float(w.edge(1, gx)) - .03, 30); r = .60; hw = w.wide(P[:, 1]) * w.ease((16. - P[:, 1]) / 1.) + r * (1 - w.ease((16. - P[:, 1]) / 1.)); at = lambda *p: [(gx + x, z) for x, z in p]
    fluff = lambda c, a0, a1, n, l, m, y: [card(leaf((c[0] + q * math.cos(a), c[1] + q * math.sin(a)), a + Q.normal(0, .2), l * Q.uniform(.7, 1.2), .30), y - .003 * (i % 3), m) for i, a in enumerate(np.linspace(a0, a1, n)) for q in (c[2],)]
    # one leg braced on the lawn, one going like a windmill
    card(loop(at((.30, 16.20), (.72, 16.26), (1.06, 15.98), (1.02, 15.66), (.70, 15.52), (.34, 15.60)), 44), .02, dark); card(loop(at((.78, 15.92), (1.10, 15.90), (1.16, 15.52), (1.08, 15.18), (.86, 15.18), (.86, 15.55)), 40), -.01, coat); card(loop(at((.80, 15.32), (1.06, 15.36), (1.40, 15.26), (1.50, 15.12), (1.36, 15.03), (.86, 15.03)), 40), -.035, light); [card(leaf((gx + 1.30 + .075 * i, 15.06), .9, .13, .2), -.05, dark) for i in range(3)]
    part("h_legL"); card(loop(at((-.30, 16.22), (-.66, 16.42), (-1.02, 16.36), (-1.10, 16.06), (-.78, 15.82), (-.34, 15.80)), 44), .02, dark); card(loop(at((-.86, 16.10), (-1.12, 16.06), (-1.34, 16.44), (-1.52, 16.80), (-1.34, 16.92), (-1.12, 16.66)), 40), -.01, coat); f = np.array((gx - 1.52, 17.02)); card(loop([f + p for p in ((-.24, -.10), (-.27, .12), (-.10, .27), (.12, .24), (.24, .05), (.17, -.17), (-.04, -.22))], 44), -.035, light)
    card(loop([f + p for p in ((-.10, -.10), (-.11, .03), (.0, .07), (.11, .0), (.07, -.12), (-.02, -.14))], 24), -.052, pad); [card(disc(f + p, .050, 14, 1.25, R), -.054, pad) for p, R in (((-.185, .055), 40), ((-.085, .165), 15), ((.045, .17), -10), ((.155, .085), -40))]
    # the rest of him, straight down
    part("h_body"); t = np.linspace(0, math.pi, 30); dome = np.c_[gx + np.cos(t) * r * 1.05, 16.02 + np.abs(np.sin(t)) ** .85 * .47 - .055 * np.exp(-((t - math.pi / 2) / .16) ** 2)]; body = np.r_[dome, [(gx - r * 1.06, 15.7)], P[8:] - np.c_[hw, 0 * hw][8:], (P + np.c_[hw, 0 * hw])[8:][::-1], [(gx + r * 1.06, 15.7)]]; card(snip(body, .004), -.10, coat, .024)
    tail = curve(at((.0, 16.36), (.10, 16.80), (.42, 17.18), (.86, 17.30)), 26); g = np.gradient(tail, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); nn = np.c_[-g[:, 1], g[:, 0]]; tw = np.linspace(.125, .03, 26)[:, None]
    for k, (rot, m, y) in enumerate(((.62, sheet("#f4d7b0", "crayon", "#e6b981"), -.03), (.32, sheet("#eab77c", "crayon", "#d08c48"), -.045))): R = np.array(((math.cos(rot), -math.sin(rot)), (math.sin(rot), math.cos(rot)))); q = (np.r_[tail + nn * tw, (tail - nn * tw)[::-1]] - tail[0]) @ R.T + tail[0]; film or card(q, y, m)  # where it was a moment ago
    # under the tail, the pale patch they have, and the seam between
    card(loop(at((0, 16.30), (-.17, 16.24), (-.33, 16.02), (-.30, 15.76), (-.13, 15.68), (0, 15.80), (.13, 15.68), (.30, 15.76), (.33, 16.02), (.17, 16.24)), 60), -.125, light); card(np.r_[np.c_[np.full(8, gx - .012), np.linspace(16.2, 15.5, 8)], [(gx, 15.30)], np.c_[np.full(8, gx + .012), np.linspace(15.5, 16.2, 8)]], -.142, dark)
    part("h_tail"); card(np.r_[tail + nn * tw, (tail - nn * tw)[::-1]], -.155, coat); card(np.r_[(tail + nn * tw * .9)[17:], (tail - nn * tw * .9)[17:][::-1]], -.172, light); pin(tail[0] + (.0, .05), -.17, .06); [(part(k), pin(p, y, .045)) for k, p, y in (("h_legR", (gx + .98, 15.76), -.03), ("h_legR", (gx + .95, 15.28), -.05), ("h_legL", (gx - 1.04, 16.20), -.03), ("h_legL", (gx - 1.42, 16.80), -.05))]; part("h_body")
    furs = [sheet(a, "crayon", b, .3, 2.2, uv=True) for a, b in (("#d9691f", "#b1480f"), ("#c9591a", "#8f3a0e"), ("#ea8a30", "#cc5f1a"), ("#a8470f", "#74300c"), ("#f2a24a", "#e07f28"))]
    def outline(z):  # half of him, at a height
        if z > 16.02: return 1.05 * r * math.sqrt(max(0, 1 - ((z - 16.02) / .47) ** 2)), gx
        k = float(w.ease((16. - z) / 1.)); return r * 1.06 * (1 - k) + float(w.wide(z)) * k, gx + (float(w.dog(z)) - float(w.dog(15.4)) + float(w.dog(15.4)) - gx if z < 15.4 else 0) * k
    rows = np.arange(14.52, 16.50, .092)
    for j, z in enumerate(rows):
        hw_, cx = outline(z); n = max(3, int(2 * hw_ / .041)); ln = .33 if z < 15.6 else .27
        for i in range(n + 1):
            u = -1 + 2 * (i + .5 * (j % 2)) / n
            if abs(u) > 1.02: continue
            x = cx + u * hw_ * .985; z_ = z + .03 * math.cos(u * 1.4) + Q.normal(0, .010)
            if ((x - gx) / .335) ** 2 + ((z_ - 15.99) / .345) ** 2 < 1 and z_ < 16.32 or (abs(x - gx) < .30 and 15.62 < z_ < 15.80): continue
            up = np.clip((z - 16.05) / .4, 0, 1); a = -1.5708 + u * (.30 + 1.1 * up) + Q.normal(0, .13); f = furs[(int(j * 2.6) % 3) if Q.uniform() < .66 else int(Q.choice(5, p=(.2, .25, .2, .22, .13)))]; S.strip(f, (x, -.128 - .0035 * j - .03 * math.sqrt(max(0, 1 - u * u)), z_), a, ln * Q.uniform(.65, 1.25), Q.uniform(.030, .050), curl=Q.uniform(.10, .60), n=12, fold=Q.choice((0, 0, .3, -.3)), sway=Q.normal(0, .20))
    pale = [sheet(a, "crayon", b, .3, 2.2, uv=True) for a, b in (("#f6c98c", "#e39c52"), ("#fbdcab", "#efb571"))]
    for a in np.linspace(0, 2 * math.pi, 58, endpoint=False):  # a frill round the pale of him
        q = np.array((gx + .315 * math.cos(a), 15.985 + .30 * math.sin(a)))
        if a < 4.4 or a > 5.0: S.strip(pale[int(Q.integers(2))], (q[0], -.150, q[1]), a + Q.normal(0, .2), Q.uniform(.08, .14), .045, curl=.5)
    for L, y0, m_ in ((((.30, 15.60), (.70, 15.50), (1.04, 15.68)), -.005, 3), (((.84, 15.20), (.86, 15.55), (.80, 15.88)), -.028, 1), (((1.10, 15.20), (1.17, 15.50), (1.10, 15.88)), -.028, 0), (((-.34, 15.80), (-.78, 15.80), (-1.08, 16.04)), -.005, 3), (((-.88, 16.10), (-1.10, 16.44), (-1.34, 16.86)), -.028, 1), (((-1.10, 16.06), (-1.34, 16.42), (-1.50, 16.78)), -.028, 0)):  # tufts down his legs
        part("h_legR" if L[0][0] > 0 else "h_legL"); p = curve(at(*L), 26)
        for q in p: S.strip(furs[(m_ + int(Q.integers(2))) % 5], (q[0], y0 - .012, q[1]), -1.57 + Q.normal(0, .35), Q.uniform(.10, .19), .046, curl=Q.uniform(.1, .4))
    part("h_tail")
    for q, g_, k in zip(tail[2:], g[2:], range(60)):  # and up his tail
        for sd in (-1, 1): S.strip(furs[(k + (sd > 0)) % 3] if k < 16 else pale[k % 2], (q[0], -.180 - .0008 * k, q[1]), math.atan2(g_[1], g_[0]) + sd * Q.uniform(.35, .75), Q.uniform(.13, .20) * (1 - .25 * k / 26), .044, curl=Q.uniform(.1, .4))
    S.made(); part(None)


def pleats(c, y, r0, r1, n, m, deep=.05, wave=0.):
    """a strip folded back and forth and pulled round into a wheel"""
    a = np.linspace(0, 2 * math.pi, 2 * n + 1); z = np.where(np.arange(2 * n + 1) % 2, -deep, 0.); R = np.linspace(r0, r1, 7); A, T = np.meshgrid(a, R, indexing="ij"); Z = z[:, None] * (.35 + .65 * (T - r0) / (r1 - r0)); T = T * (1 + wave * np.where(np.arange(2 * n + 1) % 2, 1., -1.)[:, None] * (T - r0) / (r1 - r0)); V = np.stack([c[0] + T * np.cos(A), y + Z, c[1] + T * np.sin(A)], -1); P, Uv, C, L = [], [], [], []
    for j in range(2 * n): q = np.stack([V[j], V[j + 1]], 0).reshape(-1, 3); P.append(np.r_[q, q + (0, .008, 0)]); u = np.stack([np.r_[np.full(7, j * .09), np.full(7, j * .09 + .08)], np.tile(R, 2), np.zeros(14)], 1); Uv.append(np.r_[u, u]); C.append(np.zeros(28)); L.append(np.full(28, .4 + .1 * (j % 2)))
    f = np.array([(g, g + 1, g + 8, g + 7) for g in range(6)] + [(6, 20, 27, 13)]); w.mesh("pleats", np.concatenate(P), np.concatenate([f + 28 * j for j in range(2 * n)]), m, smooth=False, uv2=np.concatenate(Uv), core=np.concatenate(C), chance=np.concatenate(L))
def boards(ground, gx, gap=(.70, .68)):
    """under the lawn: packing card, seen from the side, with the ribs in it, and here and there a face of it torn open"""
    e = lambda x: np.asarray(w.edge(1, x)) + .02; kr = [kraft(c, 1.6) for c in ("#c39a68", "#ad7f50", "#94683f", "#b58c5c", "#cdb08a")]; n = 5; from sculpt import noise
    for a, b in ((-.6, gx - gap[0]), (gx + gap[1], 12.6)):
        X = np.arange(a, b, .009); lo, hi = e(X), ground(X) - .06; card(np.r_[np.c_[X[::6], hi[::6]], np.c_[X[::6], lo[::6]][::-1]], .40, kraft("#4a2c17", 1.2)); share = np.array([.9, 1.25, .8, 1.15, .9]) if a < 0 else np.array([1.2, .85, 1.1, .8, 1.05]); cut = np.r_[0, np.cumsum(share / share.sum())]
        for i in range(n):
            s0, s1 = (int(Q.integers(0, 26)) if a > 0 else 0), len(X) - (int(Q.integers(1, 26)) if a < 0 else 1); x = X[s0:s1]; k = len(x); H = (hi - lo)[s0:s1]; z0 = lo[s0:s1] + H * cut[i]; h = H * share[i] / share.sum(); squash = 1 - .55 * np.exp(-((x - Q.uniform(a, b)) / .16) ** 2) - .35 * np.exp(-((x - Q.uniform(a, b)) / .10) ** 2); mid = z0 + h * .5 + .012 * np.sin(x * 2.3 + i); y = -.05 - .055 * float(Q.uniform(-1, 1)) - .03 * (i % 2); jig = lambda am: ragged(k, (40, am), (9, am * .6), (2, am * .35)); pitch = (30, 44, 34, 58, 38)[(i + (a > 0) * 2) % 5]
            for o, th in ((-.42, .017), (.42, .015)): c = mid + o * h * squash + jig(.0035); t = th * (1 + .25 * jig(1.) * .4); card(np.r_[np.c_[x, c + t], np.c_[x, c - t][::-1]], y + .31, kr[(i * 2 + (o > 0)) % 5], .62); fuzz(np.c_[x, c], y - .002, int(k * .55), "#d9b98c", .035, .0017)
            f = mid + .37 * h * squash * np.sin(x * pitch + i + .5 * jig(.4)) ; card(np.r_[np.c_[x, f + .0085], np.c_[x, f - .0085][::-1]], y + .325, kr[(i * 2 + 3) % 5], .60)
    ribs = kraft("#a87a4a", 1.4, uv=False); skins = [kraft("#c9a272", 2., .28), kraft("#bb9160", 2., .22), kraft("#d3b283", 2., .30, "#c23a2c")]
    for i, (cx, cz, W_, H_, rot) in enumerate(((1.05, 14.72, .86, .40, -4), (2.30, 14.80, .50, .30, 7), (5.70, 14.66, .74, .36, 5), (8.75, 14.66, 1.10, .42, -3), (10.55, 14.68, .70, .34, 6), (12.0, 14.66, .60, .36, -6))):
        r = math.radians(rot); R = np.array(((math.cos(r), -math.sin(r)), (math.sin(r), math.cos(r)))); nx = int(W_ / .0055); u = np.linspace(-W_ / 2, W_ / 2, nx); T = H_ / 2 * (1 - .35 * np.abs(2 * u / W_) ** 5) + ragged(nx, (26, .022), (7, .012), (2, .005)); B = -H_ / 2 * (1 - .3 * np.abs(2 * u / W_) ** 5) + ragged(nx, (30, .022), (7, .012), (2, .005)); v = np.linspace(0, 1, 12); U, V_ = np.meshgrid(u, v, indexing="ij"); Zz = B[:, None] * (1 - V_) + T[:, None] * V_; w_ = np.cos(U * 2 * math.pi / .062); y = -.165 - .017 * w_ * (1 - .5 * np.exp(-((U - Q.uniform(-.3, .3) * W_) / .07) ** 2)); p = np.stack([U, Zz], -1) @ R.T + (cx, cz); g = np.arange(nx * 12).reshape(nx, 12); ob = w.mesh("ribs", np.stack([p[..., 0], y, p[..., 1]], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4), ribs)  # the wave, laid bare
        for far, m, out, dx in ((.62, skins[i % 3], -.196, 1),):  # and what is left of the face of it, lifting
            sd = 1 if i % 2 else -1; k = 60; v = np.linspace(-1, 1, k); edge = sd * (W_ * (far - .5) * .5 + ragged(k, (16, .06), (5, .03), (2, .012))); q0 = np.interp(np.clip(edge, u[0], u[-1]), u, T), np.interp(np.clip(edge, u[0], u[-1]), u, B); out_ = np.r_[np.c_[edge, np.where(v > 0, v * q0[0], -v * q0[1])], [(-sd * W_ / 2, T[0 if sd > 0 else -1] * .96), (-sd * W_ / 2, B[0 if sd > 0 else -1] * .96)]]; card(out_ @ R.T + (cx, cz), out, m, .012, lean=.03); pale = np.c_[edge + sd * (.030 + .03 * np.abs(ragged(k, (9, .8), (3, .5)))), out_[:k, 1]]; card(np.r_[pale, out_[k:]] @ R.T + (cx, cz), out + .010, kraft("#e3cda6", 1.5), .006, lean=.03); fuzz(pale @ R.T + (cx, cz), out + .004, 420, "#ecd9b6", .045, .0018)
    a = np.array((8.52, 14.67)); [card(np.array(((-.022, .10), (.022, .10), (.022, -.02), (.062, -.02), (0, -.105), (-.062, -.02), (-.022, -.02))) + a + (d, 0), -.222, kraft("#b5382a", 1.2), .002) for d in (-.10, .08)]  # this way up, it says, and points down


def build(S, film=False):
    """film: nobody in it yet, and what will move in groups: far, sod, shut, open, heap"""
    now = lambda n: film and (N.made(), fuzzed(), w.GROUP.__setitem__(0, n))
    top = 15.10; ground = lambda x: top + .05 * np.sin(1.1 * x + .4) + .03 * np.sin(2.9 * x); gx = float(w.dog(15.1)); N = Snips(); G = lambda c, d, k=.3: sheet(c, "crayon", d, k, 2.2, uv=True)
    w.lamp((4.5, -4.2, 18.6), (6, .4, 16.3), 190, 2.2, (1, .97, .92)); w.lamp((6, -5.0, 14.3), (6, 0, 14.8), 60, 1.5, (1, .95, .88)); w.lamp((-1.5, -2.0, 17.6), (6, .6, 16.2), 90, .5, (1, .93, .82))  # low from the left, or nobody would see a crease
    now("far")
    # sky, in sheets, painted across with a wide brush, each a little nearer
    for i, (c, d, z) in enumerate((("#2f8fd2", "#1b6db4", 19.0), ("#55abdf", "#2c86c8", 17.75), ("#7cc2ea", "#4aa3da", 17.15), ("#a0d5f1", "#6cbbe6", 16.62), ("#c6e8f6", "#93d0ee", 16.18))): land(lambda x, z=z, i=i: z + .20 * np.sin(.62 * x + 1.7 * i) + .10 * np.sin(1.7 * x + i), 1.9 - .16 * i, sheet(c, "crayon", d, .45, 5.2, 84 + 5 * i), tear=i > 0)
    # the sun: darts, and wheels of pleats
    c = np.array((1.75, 17.02)); hot = [G("#ff7c42", "#f0531f"), G("#ff9a58", "#ff6f35"), G("#ffb980", "#ff8f4e")]
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 26, endpoint=False)): l = .60 if i % 2 else .44; N.piece(hot[i % 2], (c[0] + .52 * math.cos(a), 1.03 - .012 * (i % 2), c[1] + .52 * math.sin(a)), a, l, lambda t: .078 * (1 - t) + .001, fold=.75, curl=.12)
    pleats(c, .97, .30, .62, 34, hot[0], .055, .02); pleats(c, .91, .16, .43, 26, hot[1], .05, .02); pleats(c, .86, .02, .25, 18, hot[2], .045, .03); card(snip(disc(c, .075, 26), .002), .79, sheet("#ffd3a2", "crayon", "#ff9a5e"), .02)
    for x, z, s, y in ((6.35, 17.32, 1.0, .85), (11.1, 17.45, .82, .95), (8.55, 16.72, .55, 1.1)):  # clouds on threads: rag paper, three deep
        for k, (g, col, un) in enumerate(((1.04, "#bfdcec", "#dbeaf2"), (.90, "#e6f1f6", "#ffffff"), (.72, "#fffdf6", "#ffffff"))): t = np.linspace(0, math.pi, 70); up = np.abs(np.sin(t * (2.5 + .5 * (k == 1)))) ** .7 * .17 + np.sin(t) ** .6 * .42; torn(np.r_[np.c_[x - np.cos(t) * .95 * s * g + .05 * (k == 2), z + up * s * g - .05 * k * s], [(x + .9 * s * g, z - .12 * s - .02 * k), (x - .9 * s * g, z - .12 * s - .02 * k), (x - .95 * s * g, z - .05 * k * s)]], y - .085 * k, sheet(col, "crayon", "#ffffff" if k else "#a9cfe4", 1.0, 2.4, 60), .05 * s, close=True, under=un)
        [thread(np.array([(x + dx * s, y - .02, z + .35 * s), (x + dx * s, y - .02, 18.6)])) for dx in (-.42, .42)]
    for i, (z, c, d, f) in enumerate(((16.0, "#93cda3", "#6db58a", .7), (15.82, "#69b377", "#46925a", 1.05), (15.62, "#4c9f5b", "#2f7d45", .85))): land(lambda x, z=z, i=i, f=f: z + .22 * np.sin(f * x + 2.2 * i) + .05 * np.sin(3 * x + i), 1.0 - .14 * i, sheet(c, "crayon", d, 1., 3.4, 70 - 30 * i), tear=True)
    for x in np.r_[np.arange(.15, 2.6, .27), np.arange(5.3, 12.4, .27)]:  # fence
        h = 15.98 + Q.normal(0, .025); d = Q.normal(0, .006); card(snip([(x - .10, 14.9), (x - .10 + d, h), (x + d, h + .13), (x + .10 + d, h), (x + .10, 14.9)], .003), .42 + Q.normal(0, .010), sheet("#fbf6ea", "crayon", "#e3dac6", .55, 2.4), .026, lean=Q.normal(0, .02)); [pin((x, z), .400, .013) for z in (15.45, 15.80)]
    for z in (15.45, 15.80): [card(snip([(a, z - .045), (a, z + .045), (b, z + .045), (b, z - .045)], .003), .46, sheet("#efe6d2", "crayon", "#d8cdb4", .5, 3., 90)) for a, b in ((-.5, 2.75), (5.15, 13))]
    # a tree of leaves, every one cut out and folded down the middle
    tx = 10.55; card(loop([(tx - .30, 14.9), (tx - .15, 15.5), (tx - .16, 16.2), (tx - .45, 16.75), (tx - .34, 16.80), (tx - .02, 16.42), (tx + .34, 16.95), (tx + .44, 16.86), (tx + .14, 16.1), (tx + .16, 15.4), (tx + .36, 14.9)], 90), .24, sheet("#84522e", "crayon", "#55311a", .8, 1.8)); [N.strip(G(*(("#9a6438", "#6b4022"), ("#6f4425", "#4a2a15"))[i % 2]), (tx + Q.uniform(-.15, .15), .22 - .001 * i, Q.uniform(15.15, 16.5)), 1.57 + Q.normal(0, .12), Q.uniform(.12, .3), .05, curl=Q.uniform(0, .25)) for i in range(60)]
    leaves = [G(*p) for p in (("#2f8a45", "#1b6231"), ("#46a552", "#2a7c3b"), ("#6cbf5a", "#3f9443"), ("#97d472", "#5cae4e"), ("#257a3e", "#14522a"), ("#b9dc6a", "#74b84c"))]
    for i in range(560): a, r = Q.uniform(0, 6.28), Q.uniform(0, 1) ** .55; x, z = tx + .02 + 1.16 * r * math.cos(a), 17.05 + .78 * r * math.sin(a) + .10 * math.sin(3 * a); N.leaf(leaves[int(Q.choice(6, p=(.2, .24, .22, .13, .15, .06)))], (x, .22 - .34 * Q.uniform() * (1 - .4 * r), z), Q.uniform(-2.5, -.6) if Q.uniform() < .72 else Q.uniform(0, 6.28), Q.uniform(.18, .30), .50, fold=Q.choice((-.55, .5, .7)), curl=Q.uniform(-.1, .45), sway=Q.normal(0, .08))
    for a, b in ((-.72, 16.85), (.35, 17.35), (.72, 16.72), (-.22, 17.22), (.12, 16.62)):  # apples, sliced and stood on edge
        [card(snip(disc((tx + a, b), .092 * q, 22), .0015), -.10 - .022 * j, sheet("#e5403a" if j % 2 else "#d22c30", "crayon", "#a81a22", .3, 1.4), .014) for j, q in enumerate((1., .84, .62, .36))]; N.leaf(leaves[2], (tx + a, -.16, b + .07), .8, .12, .55, fold=.5, curl=.4)
    # his house: boards, one over another, and a roof of scalloped scraps
    kx = 7.65; card([(kx - .70, 14.95), (kx - .70, 15.95), (kx, 16.55), (kx + .70, 15.95), (kx + .70, 14.95)], .16, sheet("#b5342c", "crayon", "#8e221f")); reds = [sheet(a, "crayon", b, .45, 2.6, 88) for a, b in (("#e8574a", "#c83a33"), ("#ef6a55", "#d4443a"), ("#dc4a42", "#b5302d"))]
    for i, z in enumerate(np.arange(14.98, 16.5, .118)): hw = .72 if z < 15.90 else max(.03, .72 * (16.57 - z) / .62); card(snip([(kx - hw, z), (kx + hw, z), (kx + max(.02, hw - (.09 if z > 15.86 else 0)), z + .150), (kx - max(.02, hw - (.09 if z > 15.86 else 0)), z + .150)], .004), .125, reds[i % 3], .012, lean=.10)
    t = np.linspace(0, math.pi, 24); arch = lambda q: np.r_[[(kx - q, 14.95)], np.c_[kx - q * np.cos(t), 15.52 + (q + .02) * np.sin(t)], [(kx + q, 14.95)]]; card(arch(.35), .085, sheet("#f8e9cf", "crayon", "#e6cda4", .4), .02); card(arch(.29), .070, sheet("#3a1a17", "crayon", "#210d0c", .25))
    roof = [sheet("#3d6fb6", "check", "#a9c4ea", .4, uv=True), G("#3f78c4", "#26559c"), G("#6f9bd6", "#3f74bd"), sheet("#dfe9f7", "check", "#6f9bd6", .4, uv=True)]
    for s in (-1, 1):
        A, B = np.array((kx + s * .98, 15.86)), np.array((kx, 16.64)); d = (B - A) / np.linalg.norm(B - A); out = -math.pi / 2 + s * .30; card(np.array([A + (0, -.03), B + (0, -.03), B + (0, .10), A + (0, .06)]), .05, sheet("#2c5596", "crayon", "#1f3f78"), .03)
        for row in range(3):
            for i in range(13): p = A + d * (i + .5 * (row % 2)) / 12.4 * np.linalg.norm(B - A) + (0, -.005 + .062 * row); N.piece(roof[int(Q.choice(4, p=(.36, .28, .20, .16)))], (p[0], .030 - .012 * row, p[1] + .05), out + Q.normal(0, .05), .165, lambda t: .058 * np.sqrt(np.clip(1 - np.clip((t - .55) / .46, 0, 1) ** 2, 0, 1)) + .001, curl=Q.uniform(.05, .28))
    t = np.linspace(0, 2 * math.pi, 40); card(np.c_[kx + .0085 * 16 * np.sin(t) ** 3, 16.13 + .0085 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], .055, sheet("#fff3df", "crayon", "#f3dfc0", .5, 1.5), .022)
    bx = 8.85; card(snip([(bx - .30, 15.02), (bx - .22, 15.24), (bx + .22, 15.24), (bx + .30, 15.02)], .003), -.02, sheet("#4b86d4", "dots", "#dfeaf8"), .03); [card(snip(disc((bx - .16 + .08 * i, 15.25 + .03 * (i % 2)), .055, 10)), .0, sheet("#9a5a30", "crayon", "#6d3b1c")) for i in range(5)]
    b = np.array((kx + .02, 16.80)); teal = [G("#35a7c0", "#1d7d97"), G("#6cc6d6", "#2f9fb8")]; card(loop([b + p for p in ((-.20, .05), (-.06, .02), (.10, .03), (.17, .13), (.13, .24), (.02, .24), (-.05, .14))], 40), .0, sheet("#2f9fb8", "crayon", "#1d7d97")); [N.leaf(teal[i % 2], (b[0] + .04 - .035 * i, -.012 - .004 * i, b[1] + .13), 3.35 + .16 * i, .15 + .012 * i, .32, fold=.5, curl=.35) for i in range(5)]; [N.leaf(teal[i % 2], (b[0] - .16, .005, b[1] + .05), 3.0 + .25 * i, .14, .25, fold=.5) for i in range(3)]; card([b + (.165, .18), b + (.26, .15), b + (.165, .13)], -.005, sheet("#ff8a4c")); card(disc(b + (.10, .185), .016, 10), -.02, sheet("#16202a")); [card([b + (x, .03), b + (x - .006, -.06), b + (x + .006, -.06)], .0, sheet("#e0703a")) for x in (.02, .07)]
    # what he has thrown out: a heap, and what is still in the air
    now("heap")
    bits = [kraft(c, 1.2) for c in ("#94683f", "#ad7f50", "#6f4a2a", "#c39a68", "#dcc094")]
    for i in range(150): r = Q.uniform(); x = gx + 1.42 + Q.normal(0, .42) * (1 - .55 * r); card(snip(disc((x, float(ground(x)) + r * max(0, .62 - .55 * abs(x - gx - 1.42)) + .02), Q.uniform(.04, .12), int(Q.integers(4, 7)), Q.uniform(.5, 1), Q.uniform(0, 180)), .012), .10 - .20 * Q.uniform(), bits[i % 5], .024, lean=Q.normal(0, .35))
    for i in range(0 if film else 70): t = Q.uniform(.08, 1); v = Q.uniform(.7, 1.25); x = gx - .55 - 2.7 * t * v; z = 15.4 + 4.6 * t * v - 4.2 * t * t * v; card(snip(disc((x, z), Q.uniform(.025, .085), int(Q.integers(4, 7)), Q.uniform(.5, 1), Q.uniform(0, 180)), .01), -.25 + .5 * Q.uniform(), bits[i % 5], .024, lean=Q.normal(0, .6)) if z > 15.2 else None
    film or hind(gx)
    now("open"); card([(gx - .84, float(w.edge(1, gx)) + .03), (gx - .84, float(ground(gx - .84)) - .05), (gx + .84, float(ground(gx + .84)) - .05), (gx + .84, float(w.edge(1, gx)) + .03)], .36, sheet("#3b2214", "crayon", "#2b170c"))  # down there it is dark
    now(None)
    # the paper of him is sewn to the wool of him
    import china; wool = w.Mat("wool"); wool.bsdf(Base_Color=w.rgb("#f6e3b8"), Roughness=.95, Sheen_Weight=.4); e = float(w.edge(1, gx)); hw = float(w.wide(e + .1)); c0 = float(w.dog(e + .13))
    for i, u in enumerate(np.linspace(-hw + .07, hw - .07, 0 if film else 8)):
        x = c0 + u; z = e + .20 + .012 * (-1) ** i; card(disc((x, z), .026, 14), -.150, sheet("#2b120a"), .006); bow = .10 * math.sqrt(max(0, 1 - (u / hw) ** 2)); Q_ = curve(np.array([(x, -.10, z), (x + .015, -.20, z + .005), (x + .05, -.40 - bow, z - .09), (x + .10, -.58 - bow, z - .22), (x + .13, -.56 - bow, z - .33), (x + .14, -.42 - bow, z - .38)]), 30); th = np.linspace(0, 16, 30)
        [china.tube(Q_ + .013 * np.c_[np.cos(th + o), 0 * th, np.sin(th + o) * .3] + np.c_[0 * th, .013 * np.sin(th + o), 0 * th], .017, wool, 8) for o in (0, math.pi)]
    # lawn: blades, folded and bent over, in rows
    hole = lambda x: abs(x - gx) < .60; blades = [[G(*p) for p in q] for q in ((("#2f8a45", "#1b6231"), ("#257a3e", "#14522a")), (("#46a552", "#2a7c3b"), ("#3a9a4c", "#1f6f36")), (("#6cbf5a", "#3f9443"), ("#8fd06a", "#4fa24a")), (("#3a9a4c", "#1f6f36"), ("#a7d86c", "#62b04c")))]
    for row, (y, l) in enumerate(((.30, .36), (.12, .32), (-.06, .28), (-.20, .24))):
        for x in np.arange(-.4, 12.5, .050):
            if hole(x) and row > 0: continue
            x = x + Q.normal(0, .02); h = l * Q.uniform(.6, 1.3); wd = Q.uniform(.020, .034); N.piece(blades[row][int(Q.uniform() < .35)], (x, y + Q.normal(0, .02), float(ground(x)) - .10), 1.5708 + Q.normal(0, .16), h + .06, lambda t: wd * (1 - t ** 1.6) + .0006, fold=.7, curl=Q.uniform(.1, .75), sway=Q.normal(0, .22), n=9)
    if film:
        now("sod")
        for row, (y, l) in enumerate(((.30, .36), (.12, .32), (-.06, .28), (-.20, .24))):
            for x in np.arange(gx - .62, gx + .62, .050): (.24 < abs(x - gx) and row > 0) and N.piece(blades[row][int(Q.uniform() < .35)], (x + Q.normal(0, .02), y + Q.normal(0, .02), float(ground(x)) - .10), 1.5708 + Q.normal(0, .16), l * Q.uniform(.6, 1.3) + .06, lambda t: .027 * (1 - t ** 1.6) + .0006, fold=.7, curl=Q.uniform(.1, .75), sway=Q.normal(0, .22), n=9)
        now("shut"); boards(ground, gx, (.27, .27)); card([(gx - .4, float(w.edge(1, gx)) + .03), (gx - .4, float(ground(gx)) - .05), (gx + .4, float(ground(gx)) - .05), (gx + .4, float(w.edge(1, gx)) + .03)], .37, sheet("#3b2214", "crayon", "#2b170c")); now("open"); boards(ground, gx); now(None)
    for x, s, k, pt, md in ((.35, 1., 0, (("#ffffff", "#e4dcf2"), ("#f6f1fd", "#cfc3e8")), "#f0803c"), (.95, .9, 1, (("#e8427c", "#b51f58"), ("#f26c9b", "#d13a72")), None), (1.5, .8, 0, (("#f7a6c6", "#e8709f"), ("#ffd0e0", "#f39abb")), "#d9442f"), (5.95, .9, 1, (("#8b54c8", "#5f2f9c"), ("#a878dd", "#7440b4")), None), (6.35, .75, 0, (("#ffffff", "#e4dcf2"), ("#f6f1fd", "#cfc3e8")), "#f0803c"), (9.45, .95, 0, (("#ff7f66", "#dd4c38"), ("#ffb09c", "#f07860")), "#8a2f1c"), (9.95, .8, 1, (("#e8427c", "#b51f58"), ("#f26c9b", "#d13a72")), None), (11.35, 1., 0, (("#ffffff", "#dbe4f4"), ("#eef3fc", "#bccbe6")), "#f0803c"), (11.8, .85, 1, (("#5a78e0", "#324fb4"), ("#88a0f0", "#5571d6")), None)): flower(N, x, 15.02, -.26, s, pt, md, k)
    N.made(); film or boards(ground, gx); import china
    for x, z, r, c in ((.75, 14.78, .13, "#9aa3ad"), (2.55, 14.92, .10, "#b8bfc6"), (6.05, 14.80, .15, "#8b949e"), (8.2, 14.72, .11, "#aab2ba"), (11.65, 14.86, .14, "#98a1ab")): card(snip(loop([(x + r * q * math.cos(a), z + r * .72 * q * math.sin(a)) for a, q in zip(np.linspace(0, 5.4, 7), Q.uniform(.85, 1.15, 7))], 24), .003), -.33, sheet(c, "crayon", "#6d7781", .9, 1.4), .03); card(loop([(x + r * .5 * math.cos(a) - .02, z + .03 + r * .3 * math.sin(a)) for a in np.linspace(0, 5.4, 6)], 18), -.355, sheet("#cfd5da", "crayon", "#a9b2ba", .6, 1.4))
    b = np.array((7.15, 14.84)); a = .25; R = np.array(((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))); card(loop([b + R @ np.array(p) for p in ((-.30, .035), (-.36, .10), (-.44, .06), (-.42, 0), (-.44, -.06), (-.36, -.10), (-.30, -.035), (.30, -.035), (.36, -.10), (.44, -.06), (.42, 0), (.44, .06), (.36, .10), (.30, .035))], 70), -.34, sheet("#fbf4e2", "crayon", "#efe5cc"), .03)  # one from before
    for x, z, s in ((1.7, 14.80, 1), (9.35, 14.86, -1), (5.35, 14.62, 1)): t = np.linspace(0, 1, 40); p = np.c_[x + s * .5 * t, np.full(40, -.36), z + .055 * np.sin(t * 13)]; [china.tube(p, np.interp(t, [0, .1, .9, 1], [.012, .034, .034, .010]) * (1 + .12 * np.sin(t * 150)), _m.setdefault("worm", w.Mat("worm").bsdf(Base_Color=w.rgb("#f08a94"), Roughness=.8)), 10)]
    fuzzed()
