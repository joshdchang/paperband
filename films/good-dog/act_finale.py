"""Back in the garden, with everybody. Paper, and in it a rug, a plate, a floor, a lump of plasticine, a bit of cave and a drawing."""
import bpy, json, math, os, numpy as np, world as w, paper, puppet as p_, wear
from sculpt import Lump, turn, curve
from puppet import key, snap, pop, bounce, pose
from act_party import tball
from act_garden import Yard, paperdog, cut, stuff, GX
HERE = os.path.dirname(os.path.abspath(__file__)); SP = f"{HERE}/out/draw/sprites"; END = 288; WIDE = (.95, 9.15, 13.74, 18.3525); SHOTS = [(0, 48, 2, WIDE, 2100), (48, 90, 2, (2.0, 7.2, 14.75, 17.675), 2100), (90, 262, 2, WIDE, 2100), (262, 272, 2, (2.3, 6.3, 15.0, 17.25), 2100), (272, 288, 2, WIDE, 2100)]
X = GX + .10  # where he comes up
# who, where the middle of them goes, how high their top is, how deep in the picture, when, how big, and which way they lean
CAST = (("pal", 2.55, 16.95, .16, 96, .66), ("lady", 1.78, 17.55, .30, 108, .84), ("gent", 5.98, 17.20, .18, 114, .80), ("soldier", 7.42, 17.10, .24, 120, .86), ("rex", 8.80, 17.76, .38, 126, .86), ("hunter", 6.62, 17.62, .44, 132, .72))
THROW = 180; BALL = [(THROW, 5.30, 17.35), (192, 8.0, 17.64), (204, 7.42, 17.02), (216, 6.44, 17.20), (234, 1.75, 17.49), (246, 3.42, 15.36), (254, 3.46, 13.6)]
HIT = dict(rex=192, soldier=204, gent=216, lady=234)
def dog(f):
    if f < 18 or f >= 283: return None
    up = float(key(f, (18, 0.), (25, 1.12), (30, .95), (34, 1.))); hz = 14.10 + 2.42 * up; pat = sum(math.exp(-((f - t) / 2.2) ** 2) for t in (62, 72, 82)); hz -= .13 * pat + .012 * math.sin(f * .3); yaw = float(snap(f, (0, -86.), (98, -152.), (110, -30.), (134, -86.), (156, -86.), (190, -32.), (222, -86.), (232, -150.), (258, -86.), n=5)); hx = X + float(snap(f, (0, 0.), (98, -.30), (110, .34), (134, 0.), (190, .32), (222, 0.), (232, -.28), (258, 0.), n=5)); roll = float(snap(f, (0, 0.), (98, 4.), (110, 4.), (134, 0.), (190, -14.), (222, 0.), (232, -6.), (246, 24.), (258, 0.), n=5))
    drop = 0. if f < 274 else -.10 * math.sin((f - 274) * math.pi / 4) if f < 276 else .045 * (f - 276) ** 2 + .06 * (f - 276); hz -= drop; guilt = float(snap(f, (0, 0.), (136, 1.), (168, .3), (260, 1.), n=5)); look = (.96, 0., .10 + .05 * guilt) if yaw < -60 and yaw > -120 else (.9, -.35, .15 if f < 186 else .45 if f < 246 else -.45)
    if 156 <= f < 186: look = (.90, .30 if f > 168 else .12, .42)
    if 222 <= f < 230: look = (.92, 0., .5)
    ears = (170, 190) if f < 24 or f >= 276 else (60, 60) if f < 27 else (-10 * guilt + 4 * math.sin(f * .3) * (f < 90), -10 * guilt); m = f < 166; z = hz - .62
    return dict(pose(path=np.c_[np.full(8, X), np.full(8, .02), np.linspace(12.4, z, 8)], thick=.86, neck=z, shoulder=(X, .0, min(15.70, z - .1)), head=(hx, -.12, hz), yaw=yaw, roll=roll, s=.90, jaw=20 if m else 16 if 186 <= f < 246 else 5, tongue=0. if m or f >= 246 else .7, swing=math.sin(f * .6), ears=ears, look=look, brow=.10 * guilt, lid=1. if 60 <= f < 88 or f in (150, 266, 268) else 0., paws=None or (((X - .86, -.20, 15.42 - .3 * (drop > .4)), (X + .86, -.20, 15.42 - .3 * (drop > .4))) if 24 <= f < 280 else (None, None))), front=1)
def mouth(p): return np.asarray(p["head"], float) + p_.frame(p) @ np.array((1.20, 0, -.36)) * p["s"]
def hand(f):
    """whose ball it is: (where the wrist is, which way it points, what it is doing)"""
    if f < 46 or f >= 194: return None
    if f < 92: z = float(key(f, (46, 18.6), (58, 17.34), (62, 16.98), (67, 17.30), (72, 16.98), (77, 17.30), (82, 16.98), (90, 17.5))); return (4.72, z), -24. - 60 * min(z - 16.98, .36 if f < 58 else 9.), "pat"
    if f < 154: return (5.25 + .02 * math.sin(f * .8), float(key(f, (92, 17.6), (100, 19.2)))), -18., "open"
    if f < 180: x = float(key(f, (154, 5.25), (164, 4.72), (168, 4.72), (174, 5.05), (180, 5.75))); z = float(key(f, (154, 19.2), (164, 16.34), (168, 16.34), (174, 17.0), (180, 17.45))); return (x, z), float(key(f, (154, -18.), (164, -8.), (172, -20.), (176, 40.), (180, -40.))), "grip"
    return (float(key(f, (180, 5.75), (186, 4.9), (194, 5.4))), float(key(f, (180, 17.50), (186, 17.35), (194, 19.2)))), float(key(f, (180, -40.), (186, 30.))), "open"
def paperhand(at, roll, how, y=-.62):
    from act_garden import WIDE as B
    R = turn(roll=-roll); o = np.array((at[0], 0, at[1])); B = (.95, 11.5, 13.74, 20.4); P = lambda *q: [o + R @ np.array((a, 0, b), float) for a, b in q]; arm = Lump(); d = R @ np.array((.55, 0, .84)); arm.limb("sleeve", [o + d * .42, o + d * 1.2, o + d * 3.4], [.20, .24, .30], k=.02); cut(arm, y + .02, B); L = Lump(); L.limb("cuff", [o + d * .30, o + d * .46], [.205, .215], k=.0); cut(L, y - .005, B)
    L = Lump(); L.limb("skin", [o + d * .34, o + d * .1, *P((-.10, -.02), (-.26, -.04))], [.115, .125, .19, .20], k=.05); cut(L, y - .02, B); grip = how == "grip"
    for i in range(4): L = Lump(); b = .11 - .085 * i; q = P((-.28, b), (-.46, b + .02 + (.05 if grip else 0)), (-.62 + .02 * i, b - .12), (-.60, b - .26)) if grip else P((-.28, b), (-.50, b + .03 * (how == "open") * (1.5 - i) + .02), (-.74 + .05 * abs(i - 1.2), b - (.05 if how == "pat" else -.05 * (1.5 - i)))); L.limb("skin", q, [.075, .070, .064, .056][:len(q)], k=.03, n=10); L.egg("nail", q[-1] + (q[-1] - q[-2]) * .12, .034, k=0); cut(L, y - .035 - .012 * i, B)
    L = Lump(); q = P((-.12, -.12), (-.26, -.27), (-.44, -.33 if not grip else -.40)); L.limb("skin", q, [.085, .072, .058], k=.03, n=8); cut(L, y - .09, B); return o + R @ np.array((-.44, 0, -.20))
class Act(Yard):
    def __init__(A, S):
        super().__init__(S); A.vis(("h_body", "h_tail", "h_legL", "h_legR"), False); A.dug(True, 1.); A.crown = wear.wreath(); A.shoe = wear.cup(); A.where = {n: json.load(open(f"{SP}/where-{n}.json")) for n, *_ in CAST if os.path.exists(f"{SP}/where-{n}.json")}; A.card = {}
        for n in A.where:
            for k in range(6):
                i = bpy.data.images.load(f"{SP}/{n}-{k}.png"); m = w.Mat("cut " + n); t = m.new("TexImage"); t.image = i; t.extension = "CLIP"; m.put(t.inputs[0], m.attr("uv2").outputs["Vector"]); e = m.new("Emission"); m.put(e.inputs[0], t.outputs[0]); e.inputs[1].default_value = 1.; tr = m.new("BsdfTransparent"); x = m.new("MixShader"); m.put(x.inputs[0], t.outputs[1]); m.put(x.inputs[1], tr.outputs[0]); m.put(x.inputs[2], e.outputs[0]); m.l.new(x.outputs[0], m.out.inputs[0]); A.card[n, k] = m
    def guest(A, f, n, cx, top, y, t0, s):
        if n not in A.where or f < t0: return
        g = f - t0; st = 0 if f < 160 else 2 if f < 240 else 4 if f < 258 else 0 if f < 276 else 4; k = st + (f // 4) % 2; x0, x1, z0, z1 = A.where[n][str(k)]; a0, a1, b0, b1 = A.where[n]["0"]; mid = (a0 + a1) / 2; up = float(key(g, (0, 0.), (4, 1.12), (7, .96), (10, 1.))); r = np.random.default_rng(f // 2 + len(n)); hit = HIT.get(n); q = math.exp(-(f - hit) / 4.) if hit and f >= hit else 0.; shake = (.012, .30)[0] * r.normal(0, 1) * (f < 160 or f >= 258); H = b1 - b0; dz = top - b1 * 1 - (1 - up) * 2.6
        Z = lambda z: top - (b1 - z) * s * (1 - .16 * q) - (1 - up) * 2.7 - .30 * q * s * 0 - .16 * q; Xx = lambda x: cx + (x - mid) * s * (1 + .08 * q) + shake; rr = math.radians(3.2 * math.sin((f // 4) * 2.1 + len(n)) * (1 if f < 160 else .4)); c = np.array((cx, 15.2)); V = []
        for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)): p = np.array((Xx(x), Z(z))) - c; V.append((c[0] + p[0] * math.cos(rr) - p[1] * math.sin(rr), y, c[1] + p[0] * math.sin(rr) + p[1] * math.cos(rr)))
        w.mesh("guest", V, [(0, 1, 2, 3)], A.card[n, k], smooth=False, uv2=[(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)])
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); paper.Q = np.random.default_rng(900 + f % 6); p = dog(f); [setattr(o, "hide_render", p is None or p["paws"][0] is None) for o in A.shoe.children]; A.crown.hide_render = p is None
        A.fly(f, 12, 26, (X, 15.2), 1, 60, 3); A.fly(f, 12, 26, (X, 15.2), -1, 60, 4); [A.fly(f, t0 - 3, t0 + 3, (cx, 15.1), sd, 9, len(n) + sd) for n, cx, _, _, t0, _ in CAST for sd in (-1, 1)]
        if p:
            box = (1.8, 6.4, 13.74, 18.4); paperdog(p, .0, box); wear.scarf(p, f // 2 * 2, (0, 0, -.6) if f < 24 else (0, 0, .9) if f >= 276 else (0, 0, 0), .8); wear.crown(A.crown, p); A.crown.location.y -= .30
            if p["paws"][0]: wear.shod(A.shoe, p, 0, .27); A.shoe.location.y -= .16
            z = p["neck"] - .52; M = Lump((X + .04, 0, z), turn(roll=-64), .40); M.egg("white", (0, 0, -.1), (.34, .1, .36), k=.05); [M.cone("white", (.20 * math.sin(a), 0, .1), (.20 * math.sin(a) + l * math.sin(a * 1.05), 0, .12 + l * math.cos(a)), .085, .06, k=.03) for a, l in ((-.42, .56), (-.12, .68), (.16, .64), (.45, .50))]; M.cone("white", (.22, 0, -.2), (.60, 0, .16), .09, .065, k=.05); cut(M, -.125, box)
        [A.guest(f, *c) for c in CAST]
        h = hand(f); g = paperhand(*h) if h else None
        if f < 166 and p: b = mouth(p); tball(A.felt, (b[0], -.60, b[2]), 0, 0.)
        elif 166 <= f < THROW and g is not None: tball(A.felt, (g[0], -.60, g[2]), 0, 0.)
        elif THROW <= f < 254: x, z, sq = bounce(f, *BALL, g=.022); tball(A.felt, (x, -.45 if f < 240 else -.30, z), f - THROW, sq)
        A.old = [o for o in bpy.data.objects if o not in before]
