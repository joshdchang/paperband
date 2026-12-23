"""The garden, today: cut paper, card and split pins. Every sheet stands a little in front of the next and throws its shadow on it."""
import bpy, numpy as np, math, world as w
from sculpt import curve
Q = np.random.default_rng(21); _m = {}


def sheet(colour, print_=None, ink=None, rough=.0):
    key = (colour, print_, ink)
    if key in _m: return _m[key]
    m = w.Mat("paper"); P = m.where(); c = w.rgb(colour); s = m.new("SeparateXYZ"); m.put(s.inputs[0], P); X, Z = s.outputs[0], s.outputs[2]; f = lambda v: m.math("FRACT", v); mul = lambda a, b: m.math("MULTIPLY", a, b); on = None
    if print_ == "stripe": on = m.math("GREATER_THAN", f(mul(m.math("ADD", X, mul(Z, .6)), 9)), .55)
    if print_ == "bars": on = m.math("GREATER_THAN", f(mul(X, 7)), .5)
    if print_ == "lines": on = m.math("GREATER_THAN", f(mul(Z, 13)), .86)
    if print_ == "graph": on = m.math("MAXIMUM", m.math("GREATER_THAN", f(mul(Z, 9)), .90), m.math("GREATER_THAN", f(mul(X, 9)), .90))
    if print_ == "check": on = mul(m.math("ADD", m.math("GREATER_THAN", f(mul(X, 6)), .5), m.math("GREATER_THAN", f(mul(Z, 6)), .5)), .5)
    if print_ == "dots": a, b = m.math("SUBTRACT", f(mul(X, 7)), .5), m.math("SUBTRACT", f(mul(Z, 7)), .5); on = m.math("LESS_THAN", m.math("ADD", mul(a, a), mul(b, b)), .055)
    if print_ == "crayon": n = m.new("TexNoise"); g = m.new("Mapping"); m.put(g.inputs["Vector"], P); g.inputs["Rotation"].default_value = (0, .5, 0); g.inputs["Scale"].default_value = (30, 30, 2.2); m.put(n.inputs["Vector"], g); n.inputs["Detail"].default_value = 4; on = m.ramp(n.outputs[0], (.47, 0.), (.60, 1.))
    if print_ == "leaf": v = m.new("TexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 9; m.put(v.inputs["Vector"], P); on = m.math("LESS_THAN", v.outputs[0], .045)
    col = c if on is None else m.mix(on, c, w.rgb(ink)); col = m.mix(1., col, m.ramp(m.noise(7, 5, P, .65), (.3, .84), (.7, 1.10)), "MULTIPLY"); fib = m.new("TexNoise"); g = m.new("Mapping"); m.put(g.inputs["Vector"], P); g.inputs["Scale"].default_value = (22, 22, 120); g.inputs["Rotation"].default_value = (.0, .7, .0); m.put(fib.inputs["Vector"], g); fib.inputs["Detail"].default_value = 5; fib.inputs["Distortion"].default_value = 1.5; col = m.mix(m.ramp(fib.outputs[0], (.66, 0.), (.72, .38)), col, tuple(min(1, v * .55 + .42) for v in c))
    n = m.new("NewGeometry"); nn = m.new("SeparateXYZ"); m.put(nn.inputs[0], n.outputs["True Normal"]); side = m.math("LESS_THAN", m.math("ABSOLUTE", nn.outputs[1]), .6); col = m.mix(mul(side, .55), col, (.93, .90, .84))
    m.bsdf(Base_Color=col, Roughness=.92, Specular_IOR_Level=.2, Normal=m.bump(m.noise(46, 6, P, .7), .34, .010, m.bump(fib.outputs[0], .25, .008)), Sheen_Weight=.08); _m[key] = m; return m


def card(P, y, m, thick=.018, lean=0., about=None):
    """one cut piece. lean: how far its edge stands away from what is behind it"""
    P = np.asarray(P, float); c = bpy.data.curves.new("card", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = thick / 2; s = c.splines.new("POLY"); s.points.add(len(P) - 1); o = P.mean(0) if about is None else np.asarray(about); s.points.foreach_set("co", np.c_[P - o, np.zeros(len(P)), np.ones(len(P))].astype(np.float32).ravel()); s.use_cyclic_u = True; c.materials.append(m.m); ob = w.link(bpy.data.objects.new("card", c)); ob.location = (o[0], y, o[1]); ob.rotation_euler = (math.pi / 2 + Q.normal(0, .012) + lean, 0, Q.normal(0, .012)); return ob
def loop(P, n=60): return curve(P, n, closed=True)
def disc(c, r, n=40, sq=1., R=0): a = np.linspace(0, 2 * math.pi, n, endpoint=False); x, z = r * np.cos(a), r * sq * np.sin(a); R = math.radians(R); return np.c_[c[0] + x * math.cos(R) - z * math.sin(R), c[1] + x * math.sin(R) + z * math.cos(R)]
def snip(P, j=.006): return np.asarray(P) + Q.normal(0, j, (len(P), 2))  # scissors are never quite sure
def torn(P, y, m, white=.035, thick=.02): P = np.asarray(P, float); k = len(P); back = card(P + np.c_[np.zeros(k), np.abs(np.convolve(Q.normal(0, 1, k + 4), np.ones(5) / 5, "valid")) * white * 1.6 + white * .3], y + .012, sheet("#f6f1e6"), thick); back.rotation_euler = card(P + Q.normal(0, .008, (k, 2)), y, m, thick).rotation_euler  # or the white pokes through the blue
def land(f, y, m, x0=-1.2, x1=13.2, z=14.6, n=150, tear=False): x = np.linspace(x0, x1, n); P = np.r_[np.c_[x, f(x)], [(x1, z), (x0, z)]]; (torn if tear else card)(P, y, m)
def leaf(c, a, l, wd=.35): t = np.linspace(0, 1, 9); u = np.sin(math.pi * t ** .85) * wd * l * .5; d = np.array((math.cos(a), math.sin(a))); n = np.array((-d[1], d[0])); return np.r_[np.asarray(c) + np.outer(t * l, d) + np.outer(u, n), (np.asarray(c) + np.outer(t * l, d) - np.outer(u, n))[-2:0:-1]]
def pin(c, y, r=.055):
    a, b = np.meshgrid(np.linspace(0, math.pi / 2, 7), np.linspace(0, 2 * math.pi, 25), indexing="ij"); V = np.stack([c[0] + r * np.sin(a) * np.cos(b), y - r * .5 * np.cos(a), c[1] + r * np.sin(a) * np.sin(b)], -1).reshape(-1, 3); i = np.arange(7 * 25).reshape(7, 25)
    if "brass" not in _m: _m["brass"] = w.Mat("brass").bsdf(Base_Color=w.rgb("#d9a441"), Metallic=1., Roughness=.24)
    w.mesh("pin", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), _m["brass"])
def thread(P, r=.006, colour="#fbfaf5"): import china; k = "thread" + colour; _m.setdefault(k, w.Mat("thread").bsdf(Base_Color=w.rgb(colour), Roughness=.9)); china.tube(P, r, _m[k], 6)


def flower(x, z, y, s, petals, middle, kind=0):
    h = Q.uniform(.38, .62) * s; b = Q.normal(0, .06); stem = curve([(x, z), (x + b * .4, z + h * .5), (x + b, z + h)], 12); card(np.r_[stem + (-.014 * s, 0), stem[::-1] + (.014 * s, 0)], y + .02, sheet("#2f7d3c")); card(leaf((x, z + h * .2), Q.uniform(.6, 1.0), .26 * s), y + .01, sheet("#4c9b46", "crayon", "#3a8038")); card(leaf((x, z + h * .3), Q.uniform(2.1, 2.5), .24 * s), y + .015, sheet("#3f8f42")); c = np.array((x + b, z + h))
    if kind == 0:
        for r, n, l, o in ((0, 9, .17, 0), (1, 9, .125, .35)): [card(leaf(c, 2 * math.pi * i / n + o + Q.normal(0, .05), l * s, .5), y - .012 * r - .004 * (i % 2), sheet(petals[r]), lean=.05) for i in range(n)]
        card(snip(disc(c, .05 * s, 14), .003), y - .04, sheet(middle, "dots", "#7a2a12"), .03)
    else: [card(leaf(c + (dx * s, -.02), 1.57 + a, .22 * s, .55), y - .012 * k, sheet(petals[k % 2])) for k, (dx, a) in enumerate(((-.05, .22), (.05, -.22), (0, 0)))]


def hind(gx):
    """what the garden can see of him, which is his behind"""
    coat, dark, light = sheet("#cf6320", "crayon", "#b44f14"), sheet("#8f3c10", "crayon", "#7a300c"), sheet("#f0b06a", "crayon", "#e39c52"); pad = sheet("#4a2116", "crayon", "#35150d"); P, d = w.spine(16.05, float(w.edge(1, gx)) - .03, 30); r = .60; at = lambda *p: [(gx + x, z) for x, z in p]
    fluff = lambda c, a0, a1, n, l, m, y: [card(leaf((c[0] + q * math.cos(a), c[1] + q * math.sin(a)), a + Q.normal(0, .2), l * Q.uniform(.7, 1.2), .30), y - .003 * (i % 3), m) for i, a in enumerate(np.linspace(a0, a1, n)) for q in (c[2],)]
    # one leg braced on the lawn, one going like a windmill
    card(loop(at((.30, 16.20), (.72, 16.26), (1.06, 15.98), (1.02, 15.66), (.70, 15.52), (.34, 15.60)), 44), .02, dark); card(loop(at((.78, 15.92), (1.10, 15.90), (1.16, 15.52), (1.08, 15.18), (.86, 15.18), (.86, 15.55)), 40), -.01, coat); card(loop(at((.80, 15.32), (1.06, 15.36), (1.40, 15.26), (1.50, 15.12), (1.36, 15.03), (.86, 15.03)), 40), -.035, light); [card(leaf((gx + 1.30 + .075 * i, 15.06), .9, .13, .2), -.05, dark) for i in range(3)]
    card(loop(at((-.30, 16.22), (-.66, 16.42), (-1.02, 16.36), (-1.10, 16.06), (-.78, 15.82), (-.34, 15.80)), 44), .02, dark); card(loop(at((-.86, 16.10), (-1.12, 16.06), (-1.34, 16.44), (-1.52, 16.80), (-1.34, 16.92), (-1.12, 16.66)), 40), -.01, coat); f = np.array((gx - 1.52, 17.02)); card(loop([f + p for p in ((-.24, -.10), (-.27, .12), (-.10, .27), (.12, .24), (.24, .05), (.17, -.17), (-.04, -.22))], 44), -.035, light)
    card(loop([f + p for p in ((-.10, -.10), (-.11, .03), (.0, .07), (.11, .0), (.07, -.12), (-.02, -.14))], 24), -.052, pad); [card(disc(f + p, .050, 14, 1.25, R), -.054, pad) for p, R in (((-.185, .055), 40), ((-.085, .165), 15), ((.045, .17), -10), ((.155, .085), -40))]
    # the rest of him, straight down
    t = np.linspace(0, math.pi, 30); dome = np.c_[gx + np.cos(t) * r * 1.05, 16.02 + np.abs(np.sin(t)) ** .85 * .47 - .055 * np.exp(-((t - math.pi / 2) / .16) ** 2)]; body = np.r_[dome, [(gx - r * 1.06, 15.7)], P[8:] - (r, 0), P[8:][::-1] + (r, 0), [(gx + r * 1.06, 15.7)]]; card(snip(body, .004), -.10, coat, .024)
    tail = curve(at((.0, 16.36), (.10, 16.80), (.42, 17.18), (.86, 17.30)), 26); g = np.gradient(tail, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); nn = np.c_[-g[:, 1], g[:, 0]]; tw = np.linspace(.125, .03, 26)[:, None]
    for k, (rot, m, y) in enumerate(((.62, sheet("#f4d7b0"), -.03), (.32, sheet("#eab77c"), -.045))): R = np.array(((math.cos(rot), -math.sin(rot)), (math.sin(rot), math.cos(rot)))); q = (np.r_[tail + nn * tw, (tail - nn * tw)[::-1]] - tail[0]) @ R.T + tail[0]; card(q, y, m)  # where it was a moment ago
    # under the tail, the pale patch they have, and the seam between
    card(loop(at((0, 16.30), (-.17, 16.24), (-.33, 16.02), (-.30, 15.76), (-.13, 15.68), (0, 15.80), (.13, 15.68), (.30, 15.76), (.33, 16.02), (.17, 16.24)), 60), -.125, light); card(np.r_[np.c_[np.full(8, gx - .012), np.linspace(16.2, 15.5, 8)], [(gx, 15.30)], np.c_[np.full(8, gx + .012), np.linspace(15.5, 16.2, 8)]], -.142, dark)
    card(np.r_[tail + nn * tw, (tail - nn * tw)[::-1]], -.155, coat); card(np.r_[(tail + nn * tw * .9)[17:], (tail - nn * tw * .9)[17:][::-1]], -.172, light); pin(tail[0] + (.0, .05), -.17, .06); [pin(p, y, .045) for p, y in (((gx + .98, 15.76), -.03), ((gx + .95, 15.28), -.05), ((gx - 1.04, 16.20), -.03), ((gx - 1.42, 16.80), -.05))]
    for i in range(150):
        x, z = gx + Q.uniform(-.54, .54), Q.uniform(14.5, 16.4)
        if abs(x - gx) < .36 and 15.6 < z < 16.35 or z > 16.02 + .40 * math.sqrt(max(0, 1 - ((x - gx) / .6) ** 2)): continue
        card(leaf((x + float(w.dog(min(z, 15.4))) - gx if z < 15.2 else x, z), -1.57 + (x - gx) * .9 + Q.normal(0, .18), Q.uniform(.10, .19), .22), -.124 - .003 * (i % 5), (dark, sheet("#e27a2e"), sheet("#b44f14"))[i % 3], .010, lean=Q.normal(0, .10))


def build(S):
    top = 15.10; ground = lambda x: top + .05 * np.sin(1.1 * x + .4) + .03 * np.sin(2.9 * x); gx = float(w.dog(15.1))
    w.lamp((4.5, -4.2, 18.6), (6, .4, 16.3), 190, 2.2, (1, .97, .92))
    # sky, in sheets, each a little nearer
    for i, (c, z, p) in enumerate((("#3d97d6", 19.0, None), ("#5fb0e2", 17.75, None), ("#82c5ec", 17.15, None), ("#a2d6f2", 16.62, None), ("#c0e5f6", 16.18, None))): land(lambda x, z=z, i=i: z + .20 * np.sin(.62 * x + 1.7 * i) + .10 * np.sin(1.7 * x + i), 1.9 - .16 * i, sheet(c, p), tear=i > 0)
    c = np.array((1.75, 17.02)); [card(snip([c + 1.0 * np.array((math.cos(a - .13), math.sin(a - .13))) * .62, c + np.array((math.cos(a), math.sin(a))) * (1.12 if i % 2 else .94), c + np.array((math.cos(a + .13), math.sin(a + .13))) * .62]), 1.02 + .006 * (i % 2), sheet("#ff8a4c" if i % 2 else "#ff6a3d"), lean=.04) for i, a in enumerate(np.linspace(0, 2 * math.pi, 22, endpoint=False))]; card(snip(disc(c, .60, 46)), .98, sheet("#ff7a45", "crayon", "#ff935c")); card(snip(disc(c, .46, 40)), .95, sheet("#ff9a5e")); card(snip(disc(c + (.02, .01), .31, 34)), .92, sheet("#ffb57c", "crayon", "#ffc794"))
    for x, z, s, y in ((6.35, 17.32, 1.0, .85), (11.1, 17.45, .82, .95), (8.55, 16.72, .55, 1.1)):  # clouds on threads
        for k, (g, col) in enumerate(((1., "#e4eef4"), (.86, "#ffffff"))): t = np.linspace(0, math.pi, 60); up = np.abs(np.sin(t * 2.5)) ** .7 * .16 + np.sin(t) ** .6 * .42; card(snip(np.r_[np.c_[x - np.cos(t) * .95 * s * g, z + up * s * g - .06 * k], [(x + .9 * s * g, z - .10 * s), (x - .9 * s * g, z - .10 * s)]], .004), y - .07 * k, sheet(col), lean=.03)
        [thread(np.array([(x + dx * s, y - .02, z + .35 * s), (x + dx * s, y - .02, 18.6)])) for dx in (-.42, .42)]
    for i, (z, c, p, ik, f) in enumerate(((16.0, "#8fc9a0", None, None, .7), (15.82, "#6db57c", "crayon", "#5fa86f", 1.05), (15.62, "#4f9f5c", "crayon", "#438f50", .85))): land(lambda x, z=z, i=i, f=f: z + .22 * np.sin(f * x + 2.2 * i) + .05 * np.sin(3 * x + i), 1.0 - .14 * i, sheet(c, p, ik))
    for x in np.r_[np.arange(.15, 2.6, .27), np.arange(5.3, 12.4, .27)]:  # fence
        h = 15.98 + Q.normal(0, .025); d = Q.normal(0, .006); card(snip([(x - .10, 14.9), (x - .10 + d, h), (x + d, h + .13), (x + .10 + d, h), (x + .10, 14.9)], .003), .42 + Q.normal(0, .006), sheet("#fdfbf4", "lines", "#e9e2d2")); [pin((x, z), .405, .013) for z in (15.45, 15.80)]
    for z in (15.45, 15.80): [card(snip([(a, z - .045), (a, z + .045), (b, z + .045), (b, z - .045)], .003), .46, sheet("#f0eadb")) for a, b in ((-.5, 2.75), (5.15, 13))]
    # a tree of leaves, every one cut out
    tx = 10.55; card(loop([(tx - .30, 14.9), (tx - .15, 15.5), (tx - .16, 16.2), (tx - .45, 16.75), (tx - .34, 16.80), (tx - .02, 16.42), (tx + .34, 16.95), (tx + .44, 16.86), (tx + .14, 16.1), (tx + .16, 15.4), (tx + .36, 14.9)], 90), .24, sheet("#7a4a2a", "crayon", "#5f3619")); G = ("#2f8a45", "#46a552", "#6cbf5a", "#8fd06a", "#257a3e")
    for i in range(420): a, r = Q.uniform(0, 6.28), Q.uniform(0, 1) ** .55; x, z = tx + .02 + 1.18 * r * math.cos(a), 17.02 + .80 * r * math.sin(a) + .10 * math.sin(3 * a); card(leaf((x, z), Q.uniform(-2.4, -.7) if Q.uniform() < .7 else Q.uniform(0, 6.28), Q.uniform(.17, .28), .55), .22 - .30 * Q.uniform() * (1 - .4 * r), sheet(G[int(Q.integers(5))], "crayon" if i % 3 == 0 else None, "#2f8a45"), .010, lean=Q.normal(0, .22))
    [card(snip(disc((tx + a, b), .085, 18), .002), -.10, sheet("#e23b3b", "crayon", "#c92c34"), .03) or card(leaf((tx + a, b + .07), .9, .09, .5), -.11, sheet("#2f7d3c")) for a, b in ((-.72, 16.85), (.35, 17.35), (.72, 16.72), (-.22, 17.22), (.12, 16.62))]
    # his house, his dish
    kx = 7.65; card([(kx - .72, 14.95), (kx - .72, 15.95), (kx, 16.55), (kx + .72, 15.95), (kx + .72, 14.95)], .12, sheet("#e8574a", "lines", "#c9423a"), .03); card(np.r_[[(kx - .30, 14.95)], np.c_[kx - .30 * np.cos(np.linspace(0, math.pi, 20)), 15.52 + .32 * np.sin(np.linspace(0, math.pi, 20))], [(kx + .30, 14.95)]], .095, sheet("#43201c")); [card(snip([(kx + s * .05, 16.70), (kx + s * .92, 15.93), (kx + s * .84, 15.80), (kx + s * -.03, 16.50)], .003), .07 - .01 * s, sheet("#3d6fb6", "check", "#6f9bd6"), .03) for s in (-1, 1)]; t = np.linspace(0, 2 * math.pi, 40); card(np.c_[kx + .0085 * 16 * np.sin(t) ** 3, 16.13 + .0085 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], .085, sheet("#fff3df"))
    bx = 8.85; card(snip([(bx - .30, 15.02), (bx - .22, 15.24), (bx + .22, 15.24), (bx + .30, 15.02)], .003), -.02, sheet("#4b86d4", "dots", "#dfeaf8"), .03); [card(snip(disc((bx - .16 + .08 * i, 15.25 + .03 * (i % 2)), .055, 10)), .0, sheet("#9a5a30")) for i in range(5)]
    b = np.array((kx + .02, 16.74)); card(loop([b + p for p in ((-.20, .05), (-.06, .02), (.10, .03), (.17, .13), (.13, .24), (.02, .24), (-.05, .14))], 40), .0, sheet("#2f9fb8", "crayon", "#278aa2")); card(leaf(b + (-.02, .12), 3.5, .19, .5), -.015, sheet("#1f7d94")); card([b + (.165, .18), b + (.26, .15), b + (.165, .13)], -.005, sheet("#ff8a4c")); card(disc(b + (.10, .185), .016, 10), -.02, sheet("#16202a")); [card([b + (x, .03), b + (x - .006, -.06), b + (x + .006, -.06)], .0, sheet("#e0703a")) for x in (.02, .07)]
    # what he has thrown out: a heap, and what is still in the air
    for i in range(130): r = Q.uniform(); x = gx + 1.42 + Q.normal(0, .42) * (1 - .55 * r); card(snip(disc((x, float(ground(x)) + r * max(0, .62 - .55 * abs(x - gx - 1.42)) + .02), Q.uniform(.04, .12), int(Q.integers(4, 7)), Q.uniform(.5, 1), Q.uniform(0, 180)), .012), .10 - .20 * Q.uniform(), sheet(("#7b4a2b", "#94613b", "#5f3820", "#b58154", "#c9a27a")[i % 5], "crayon" if i % 2 else None, "#5f3820"), .02, lean=Q.normal(0, .3))
    for i in range(64): t = Q.uniform(.08, 1); v = Q.uniform(.7, 1.25); x = gx - .55 - 2.7 * t * v; z = 15.4 + 4.6 * t * v - 4.2 * t * t * v; card(snip(disc((x, z), Q.uniform(.025, .085), int(Q.integers(4, 7)), Q.uniform(.5, 1), Q.uniform(0, 180)), .01), -.25 + .5 * Q.uniform(), sheet(("#7b4a2b", "#94613b", "#5f3820", "#b58154")[i % 4]), .02, lean=Q.normal(0, .5)) if z > 15.2 else None
    hind(gx)
    # lawn: blades, in rows
    hole = lambda x: abs(x - gx) < .60
    for row, (y, c, l) in enumerate(((.30, "#2f8a45", .34), (.12, "#46a552", .30), (-.06, "#6cbf5a", .26), (-.20, "#3a9a4c", .22))):
        for x in np.arange(-.4, 12.5, .062):
            if hole(x) and row > 0: continue
            x = x + Q.normal(0, .02); h = l * Q.uniform(.6, 1.25); b = Q.normal(0, .07); z = float(ground(x)) - .10; card([(x - .026, z), (x - .014 + b * .4, z + h * .6), (x + b, z + h), (x + .018 + b * .4, z + h * .6), (x + .030, z)], y + Q.normal(0, .02), sheet(c if Q.uniform() < .7 else ("#8fd06a", "#257a3e", "#5cb356", "#2f8a45")[row], "crayon" if row == 2 else None, "#5cae4e"), .008, lean=Q.normal(-.08, .14))
    for x, s, k, pt, md in ((.35, 1., 0, ("#ffffff", "#f3eefc"), "#f0803c"), (.95, .9, 1, ("#e8427c", "#f26c9b"), None), (1.5, .8, 0, ("#f7a6c6", "#ffd0e0"), "#d9442f"), (5.95, .9, 1, ("#8b54c8", "#a878dd"), None), (6.35, .75, 0, ("#ffffff", "#f3eefc"), "#f0803c"), (9.45, .95, 0, ("#ff7f66", "#ffb09c"), "#8a2f1c"), (9.95, .8, 1, ("#e8427c", "#f26c9b"), None), (11.35, 1., 0, ("#ffffff", "#eef3fc"), "#f0803c"), (11.8, .85, 1, ("#5a78e0", "#88a0f0"), None)): flower(x, 15.02, -.26, s, pt, md, k)
    # under it: packing card, seen from the side, with things in it
    import china
    kr = [sheet(c, "crayon", d) for c, d in (("#b98a5c", "#a97a4c"), ("#a87547", "#98663a"), ("#8a5a34", "#7a4c28"))]; e = lambda x: np.asarray(w.edge(1, x)) + .02; n = 4
    for a, b in ((-.6, gx - .68), (gx + .66, 12.6)):
        X = np.linspace(a, b, int((b - a) * 70)); lo, hi = e(X), ground(X) - .06; rag = lambda i: slice(int(Q.integers(0, 14)) if a > 0 else 0, len(X) - (int(Q.integers(1, 14)) if a < 0 else 1))
        card(np.r_[np.c_[X, hi], np.c_[X, lo][::-1]], .34, sheet("#5a3820"))
        for i in range(n):
            s = rag(i); x = X[s]; h = (hi - lo)[s] / n; z = lo[s] + h * (i + .5); m = kr[(i * 2) % 3]
            for o in (-.40, .40): c = z + o * h; card(np.r_[np.c_[x, c + .013], np.c_[x, c - .013][::-1]], .02, m, .62)
            f = z + .36 * h * np.sin(x * (34 + 3 * i) + i); card(np.r_[np.c_[x, f + .009], np.c_[x, f - .009][::-1]], .03, kr[(i + 1) % 3], .60)
    for x, z, r, c in ((.75, 14.78, .13, "#9aa3ad"), (2.55, 14.92, .10, "#b8bfc6"), (6.05, 14.80, .15, "#8b949e"), (8.2, 14.72, .11, "#aab2ba"), (11.65, 14.86, .14, "#98a1ab")): card(snip(loop([(x + r * q * math.cos(a), z + r * .72 * q * math.sin(a)) for a, q in zip(np.linspace(0, 5.4, 7), Q.uniform(.85, 1.15, 7))], 24), .003), -.33, sheet(c, "crayon", "#7d8791"), .03); card(loop([(x + r * .5 * math.cos(a) - .02, z + .03 + r * .3 * math.sin(a)) for a in np.linspace(0, 5.4, 6)], 18), -.355, sheet("#cfd5da"))
    b = np.array((7.15, 14.84)); a = .25; R = np.array(((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))); card(loop([b + R @ np.array(p) for p in ((-.30, .035), (-.36, .10), (-.44, .06), (-.42, 0), (-.44, -.06), (-.36, -.10), (-.30, -.035), (.30, -.035), (.36, -.10), (.44, -.06), (.42, 0), (.44, .06), (.36, .10), (.30, .035))], 70), -.34, sheet("#fbf4e2", "crayon", "#efe5cc"), .03)  # one from before
    for x, z, s in ((1.7, 14.80, 1), (9.35, 14.86, -1), (5.35, 14.62, 1)): t = np.linspace(0, 1, 40); p = np.c_[x + s * .5 * t, np.full(40, -.36), z + .055 * np.sin(t * 13)]; [china.tube(p, np.interp(t, [0, .1, .9, 1], [.012, .034, .034, .010]) * (1 + .12 * np.sin(t * 150)), _m.setdefault("worm", w.Mat("worm").bsdf(Base_Color=w.rgb("#f08a94"), Roughness=.8)), 10)]
