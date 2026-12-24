"""The very middle, moving: a pencil test nobody has cleaned up. There is no down here, so his ball swings through the centre until it stops, and the dog digging the other way arrives feet first from where we are standing.
./blend.sh middle.py FROM TO [every] -> out/draw/middle"""
import os, sys, cv2, math, time, numpy as np, puppet as p_
from scipy import ndimage as nd
from skimage.measure import find_contours
from sculpt import Lump, turn
from puppet import key, snap, pop, pose, dig
import pencil
HERE = os.path.dirname(os.path.abspath(__file__)); END = 324; WIDE = (-.4, 9.2, -3.4, 2.0); C = np.array((4.4, -.7)); HOLE = 6.3; D = 340; TOP, LOW = 1.62, -3.02
NEAR = (1.35, 7.45, -2.42, 1.01125)
SHOTS = [(0, 132, 2, WIDE, 2100), (132, 204, 2, NEAR, 2100), (204, 264, 2, WIDE, 2100), (264, 288, 2, NEAR, 2100), (288, 324, 2, WIDE, 2100)]
TUG = ((216, 0, 0), (228, .42, .26), (240, -.40, -.24), (252, .34, .20), (258, 0., 0.))
def tug(f): return np.array([float(snap(f, (0, 0.), *((a, v[i]) for a, *v in TUG), n=6)) for i in (0, 1)]) + (np.random.default_rng(f // 2).normal(0, .018, 2) if 218 <= f < 252 else 0)
def ball(f):
    """nothing pulls it but the middle, and the middle is all round it"""
    if f < 6: return None
    if f < 216: t = f - 6; k = math.exp(-t / 34.); a = t * 2 * math.pi / 40.; return C + ((HOLE - C[0]) * math.exp(-t / 20.) * math.cos(a * .8), (2.35 - C[1]) * k * math.cos(a) + .035 * math.sin(f * .16) * (1 - k))
    if f < 258: return C + tug(f)
    p = dog(f); R = p_.frame(p); m = np.asarray(p["head"]) + R @ np.array((1.27, -.05, -.30)) * p["s"]; m0 = C; k = float(key(f, (258, 0.), (266, 1.))); return m0 * (1 - k) + m[[0, 2]] * k
def beat(f, *v): return snap(f, *v, n=4)
def dog(f):
    if f < 74: return None
    d = float(key(f, (74, 0.), (90, 1.))); u = tug(f) if 216 <= f < 258 else np.zeros(2); wag = .035 * math.sin(f * math.pi / 6); near = float(snap(f, (0, 0.), (215, 1.), (258, .55), (276, .45), n=4)); x = 6.42 - .50 * near + u[0]; z = float(key(f, (74, 2.9), (90, -.42))) + wag * (f < 216) + u[1] - .12 * near
    roll = float(beat(f, (0, 88.), (88, -4.), (144, 15.), (156, -13.), (168, 0.), (180, -26.), (187, 22.), (194, 0.), (252, -8.), (266, 4.))); neck = float(key(f, (74, 2.95), (90, .35))); ears = (0, 10)
    if f < 86: ears = (180, 200)
    elif f < 144: ears = (24 * math.sin(f * .2) + 60, 24 * math.sin(f * .2 + 1) + 80)
    elif f < 180: ears = (50 + 30 * (156 <= f < 168), 60 - 40 * (156 <= f < 168))
    elif f < 186: ears = (40, 40)
    elif f < 196: ears = (150 - 9 * (f - 186), 160 - 9 * (f - 186))
    elif f >= 250: k = pop(f, 252); ears = (20 + 150 * k, 30 + 160 * k)
    if f >= 290: q = float(key(f, (290, 0.), (308, 1.))); z += 3.6 * q * q; neck += 3.6 * q * q; ears = (20, 40); roll = -30 * min(1, q * 3)
    bite = f >= 214; look = (.95, -.30, -.12) if f < 130 else (.97, -.22, .02) if f < 202 else (.92, -.30, -.30) if f < 252 else (.80, -.34, .55) if f < 266 else (.95, -.2, .25) if f < 290 else (.90, -.4, -.30); paws = dig(f, (HOLE, float(key(f, (74, 2.2), (90, .1)))), y=-.6) if f < 88 else tuple((HOLE + a + u[0] * .3, -.6, b + .06 * math.sin(f * .13 + i) + u[1] * .3 + (3.6 * float(key(f, (290, 0.), (308, 1.))) ** 2)) for i, (a, b) in enumerate(((-.62, -1.38), (.62, -1.30))))
    return pose(at=HOLE, top=8.0, neck=neck, head=(x, -.2 - .32 * float(key(f, (86, 0.), (94, 1.))), z), yaw=float(beat(f, (0, -32.), (92, -152.))), roll=roll, s=.95, jaw=22 if bite else 30 if 180 <= f < 187 else 16 if 168 <= f < 178 or 96 <= f < 128 else 4, tongue=1. if 168 <= f < 178 or 98 <= f < 128 else 0., swing=math.sin(f * math.pi / 6), ears=ears, look=look, lid=1. if f in (138, 140, 160, 188, 190, 270) or 184 <= f < 188 else 0., brow=.10 if f >= 252 or 128 <= f < 140 else 0., paws=paws)
def twin(f):
    """in his own world, which is this one turned over: so he is written the right way up"""
    if f < 118: return None
    p = dog(max(f, 100)) if f < 258 else dog(256); d = float(key(f, (118, 0.), (132, 1.)))
    if f < 134: g = 74 + (f - 118) * 16 / 14.; q = dog(max(74, min(g, 90))); p = dict(q, paws=dig(f, (HOLE, 2.2 - 2.1 * d), y=-.6) if f < 130 else q["paws"], ears=(180, 200) if f < 130 else (60, 70), yaw=float(beat(f, (0, -32.), (130, -152.))), roll=float(beat(f, (0, 88.), (128, -4.))), tongue=0., jaw=4)
    p = dict(p); u = tug(f) if 216 <= f < 258 else np.zeros(2); near = float(snap(f, (0, 0.), (215, 1.), (258, .1), (276, .62), (284, 0.), n=4)); h = np.array(p["head"], float)
    if f >= 134: h = np.array((6.42 - .50 * near - u[0], -.52, -.42 - .12 * near - u[1] - .035 * math.sin(f * math.pi / 6))); p["brow"] = .10 if 128 <= f < 142 else 0.
    if 180 <= f < 204: h += np.array((.30, 0, .10)) * float(key(f, (187, 0.), (191, 1.), (204, 0.))); p.update(roll=float(beat(f, (180, 0.), (188, -10.), (198, 0.))), ears=(10, 20) if f < 188 else (80, 100) if f < 194 else (10, 20), jaw=4, lid=1. if 196 <= f < 198 or f == 200 else 0., look=(.97, -.2, .02), tongue=0.)
    if f >= 258: lick = 276 <= f < 286; p.update(jaw=26 if lick else 10, tongue=1.7 if lick else 0., swing=math.sin(f * 1.4), roll=10. if lick else float(beat(f, (258, -4.), (268, 6.), (286, 0.))), ears=(20 + 140 * pop(f, 254) * (f < 270), 30 + 140 * pop(f, 254) * (f < 270)), look=(.96, -.2, .1) if f < 292 else (.70, -.5, -.50), lid=0., brow=.08 if f > 290 else 0.); h = np.array((6.42 - .50 * near, -.52, -.42 + .05 * math.sin(f * .3)))
    p["paws"] = tuple((HOLE + a - u[0] * .3, -.6, b - .06 * math.sin(f * .13 + i) - u[1] * .3) for i, (a, b) in enumerate(((-.62, -1.38), (.62, -1.30)))) if f >= 130 else p["paws"]
    if f >= 292: # he can see where that goes
        k = float(key(f, (292, 0.), (300, 1.))); us = 298 <= f < 308; p.update(yaw=-152. if f < 298 else -86. if us else -152., look=(.95, -.1, .1) if us else (.75, -.5, -.4), ears=(20, 30), jaw=16 if us else 6, tongue=1. if us else 0.); h = np.array((6.42 - .5 * k * (not us), -.62 if us else -.52, -.42 - .2 * k))
        if f >= 308: q = float(key(f, (308, 0.), (322, 1.))); a = np.array((6.42, -.2, -.6)); b = np.array((2 * C[0] - HOLE, -.2, 2 * C[1] - 3.6)); h = a + (b - a) * q ** 1.3; p.update(yaw=-150., roll=20 + 40 * min(1, q * 2), neck=.35 - .6 * q, ears=(150, 170), paws=dig(f, (h[0] + .3, h[2] + .4), y=-.6), jaw=4, tongue=0., lid=0.)
    p["head"] = tuple(h); return p
def over(p=None):
    """where a thing of his is, here"""
    return (2 * C[0], 0, 2 * C[1]), turn(roll=180)
def hat(L, p, f):
    """what they wear where he comes from: corks, for the flies"""
    up = .34 * pop(f, 254) * (254 <= f < 270); h = L.sub(p["head"], p_.frame(p), p["s"]); R = p_.frame(p).T; h.egg("hat", (-.12, 0, .68 + up), (.64, .62, .045), k=.02).egg("hat", (-.14, 0, .86 + up), (.38, .36, .29), k=.06).limb("band", [(-.14 + .36 * math.cos(a), .34 * math.sin(a), .76 + up) for a in np.linspace(0, 2 * math.pi, 17)], .028, k=0, n=24)
    for i, a in enumerate((-2.8, -2.0, -1.25, 1.25, 2.0, 2.8)): c = np.array((-.12 + .60 * math.cos(a), .58 * math.sin(a), .66 + up)); sw = .10 * math.sin(f * .30 + i * 1.7); d = np.array((.24 * math.cos(a) + sw, .16 * math.sin(a), -.16 + .10 * math.sin(f * .23 + i))); h.cone("string", c, c + d, .010, .010, k=0); h.egg("cork", c + d, (.055, .055, .075), k=0)


class Page(pencil.Sheet):
    def __init__(s, seed): s.x0, s.x1, s.z0, s.z1 = WIDE; s.W, s.H = int(round((s.x1 - s.x0) * D)), int(round((s.z1 - s.z0) * D)); s.lead = np.zeros((s.H, s.W), np.float32); s.blue = np.zeros((s.H, s.W), np.float32); s.q = np.random.default_rng(seed); s.left = 1e9
    def line(s, P, **k):
        s.left -= 1
        if s.left >= 0: super().line(P, **k)
    def see(s, L): return L.root.look(*WIDE, G, -5, 5)
    def trace(s, seen, passes, dark, r, inner=True, wob=.006):
        """feeling round everything there is in it"""
        what, near, face, names = seen; m = what >= 0; near = np.where(m, near, 6)
        for i, n in enumerate(names + ["all"]):
            g = m if n == "all" else what == i
            if not g.any() or (n != "all" and not inner): continue
            for c in find_contours(nd.gaussian_filter(np.pad(g, 1).astype(np.float32), 1.3), .5):
                if len(c) > 14: s.rough(np.c_[s.x0 + (c[:, 1] - .5) * G, s.z1 - (c[:, 0] - .5) * G][::3], passes if n != "all" else passes + 1, r=r * (1.35 if n == "all" else .9), dark=dark, wob=wob)
        if not inner: return
        e = np.maximum(np.abs(np.diff(near, axis=0, append=9)), np.abs(np.diff(near, axis=1, append=9))) > .06; e &= nd.binary_erosion(m, iterations=5); lab, n = nd.label(e, np.ones((3, 3)))
        for i, bx in enumerate(nd.find_objects(lab)):
            p = np.argwhere(lab[bx] == i + 1)
            if len(p) < 25: continue
            P = p + np.array([bx[0].start, bx[1].start], float); free = np.ones(len(P), bool); o = [0]; free[0] = False
            while free.any():
                c = np.nonzero(free)[0]; d = np.hypot(*(P[c] - P[o[-1]]).T); j = d.argmin()
                if d[j] >= 6: break
                o.append(int(c[j])); free[c[j]] = False
            if len(o) > 14: s.rough(np.c_[s.x0 + P[o, 1] * G, s.z1 - P[o, 0] * G][::2], passes, r=r * .9, dark=dark, wob=wob)
        for n in (n for n in ("black", "nose", "band") if n in names): g = nd.gaussian_filter((what == names.index(n)).astype(np.float32), 1.); g = cv2.resize(g, (s.W, s.H)); s.lead = np.maximum(s.lead, g * .80 * (.75 + .25 * np.sin((np.arange(s.W)[None] + np.arange(s.H)[:, None]) * .5)))
    def hatch(s, seen, n, seed, dark=1., clear=None, tone=dict(coat2=.30, tan=-.22, hat=.22, cork=.0, fur=.0), l=(.07, .17), keep=None):
        what, near, face, names = seen; q = np.random.default_rng(seed); lit = np.clip(face @ np.array((-.5, -.62, .60)), 0, 1); skip = {names.index(k) for k in ("white", "black", "nose", "pink", "string", "band", "mouth") if k in names}; inn = np.argwhere(what >= 0); a, s.q = s.q, q
        for r, c in inn[q.integers(0, len(inn), n)] if len(inn) else ():
            o = what[r, c]; x, z = s.x0 + c * G, s.z1 - r * G
            if o in skip or (keep is not None and keep[r, c]): continue
            d = 1 - lit[r, c] + tone.get(names[o], .06)
            if q.uniform() > d * (.42 if clear is not None and math.hypot(x - clear[0], z - clear[1]) < 1.35 else 1.05): continue
            f = face[r, c]; t = np.array((f[2], -f[0])) + (.35, .55); t /= np.linalg.norm(t) + 1e-9; k = q.uniform(*l); p = np.array((x, z)); s.line([p - t * k * .5, p + t * k * .5 + (0, .012)], r=.0048, dark=(.26 + .50 * d) * dark, wob=.002)
        s.q = a
G = .0085; pencil.D_ = D


class Paper:
    """the sheet itself, which stays: it has been rubbed out on, and somebody has put a mug down"""
    def __init__(A):
        q = np.random.default_rng(12); W, H = int(round((WIDE[1] - WIDE[0]) * D)), int(round((WIDE[3] - WIDE[2]) * D)); nz = lambda s: (lambda a: cv2.resize((a / a.std()).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC))(nd.gaussian_filter(q.normal(size=(H // 4, W // 4)), s)); g = nd.gaussian_filter(q.normal(size=(H, W)).astype(np.float32), 1.); g /= g.std(); g2 = nd.gaussian_filter(q.normal(size=(H, W)).astype(np.float32), 2.6); g2 /= g2.std(); A.tooth = np.clip(1 + .20 * g + .12 * g2, 0, 1.5); XX, ZZ = np.meshgrid(np.linspace(WIDE[0], WIDE[1], W), np.linspace(WIDE[3], WIDE[2], H)); A.XX, A.ZZ = XX.astype(np.float32), ZZ.astype(np.float32)
        h = np.zeros((H, W), np.float32)  # folded in four once, and handled since
        for (a, c, k) in ((0., 4.52, 1.), (math.pi / 2, -.86, 1.)): d = XX * math.cos(a) + ZZ * math.sin(a) - c + .012 * np.sin(5 * (XX + ZZ)); h += .035 * np.exp(-np.abs(d) / .05) * k
        for _ in range(16): a = q.uniform(0, math.pi); c = q.uniform(-3, 9); d = XX * math.cos(a) + ZZ * math.sin(a) - c + .05 * nz(20); h += .006 * q.uniform(.3, 1) * np.tanh(d / .05) * np.clip(nz(24) * .6 + .3, 0, 1)
        h += .016 * nz(26) + .005 * nz(9); gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 2.) * D); sh = np.clip(1 + (-gx * .55 + gy * .8) * .75, .72, 1.16); fib = 1 + .012 * g2 + .030 * nd.gaussian_filter1d(q.normal(size=(H, W)).astype(np.float32), 9, axis=1)
        d = np.hypot(XX - 8.15, ZZ - .75); an = np.arctan2(ZZ - .75, XX - 8.15); cup = np.exp(-((d - .50 - .006 * np.sin(3 * an)) / .016) ** 2) * (.45 + .35 * np.sin(an + 1) + .2 * np.sin(an * 5)) + .10 * (d < .5) * np.exp(-((d - .5) / .10) ** 2); cup = np.clip(cup * (1 + .3 * g2), 0, 1)[..., None] * .5
        lit = 1.02 - .20 * np.clip(np.hypot((XX - 3.6) / 7.5, (ZZ - .2) / 4.6), 0, 1.2) ** 2; import world as w; c = lambda v: np.array(w.rgb(v), np.float32); A.pap = c("#f8f2e4") * fib[..., None]; A.pap = A.pap * (1 - cup) + c("#8a5526") * cup; A.light = (sh * lit)[..., None].astype(np.float32); A.gr, A.bl, A.hand = c("#2b2a2e"), c("#3d86dc"), c("#e9c391"); A.H, A.W = H, W
        # what was already there, a stroke at a time, so that it can be watched being put down
        s = A.back = Page(5); X = np.linspace(WIDE[0] - .1, WIDE[1] + .1, 120); A.fixed = []; add = lambda t, fn: A.fixed.append((t, fn))
        for z0, hx, up in ((TOP, HOLE, 1), (LOW, 2 * C[0] - HOLE, -1)):
            Z = z0 + .05 * np.sin(1.7 * X + up)
            for sd in (X < hx - .72, X > hx + .72): add(0 if up > 0 else 26, lambda s, Z=Z, sd=sd: s.rough(np.c_[X, Z][sd], 2, r=.0085, dark=.62))
            for i in range(46): x = q.uniform(-.4, 9.2); l = q.uniform(.15, .50); add((0 if up > 0 else 26) + i // 6, lambda s, x=x, l=l, z0=z0, up=up, hx=hx: abs(x - hx) > .8 and s.line([(x, z0 + .06 * up), (x + l * .5, z0 + (.06 + l) * up)], r=.007, dark=.46))
        add(8, lambda s: s.circle(C, .62, 0, 1., 2.6, r=.008, dark=.50, blue=True, wob=.012)); add(12, lambda s: s.line([C - (1.0, 0), C + (1.0, 0)], r=.007, dark=.45, blue=True)); add(14, lambda s: s.line([C - (0, 1.0), C + (0, 1.0)], r=.007, dark=.45, blue=True)); add(18, lambda s: s.circle(C, 1.75, 0, 1., 1.4, r=.007, dark=.26, blue=True, wob=.02)); [add(20 + i, lambda s, a=a: s.line([C + np.array((math.cos(a), math.sin(a))) * 1.68, C + np.array((math.cos(a), math.sin(a))) * 1.86], r=.007, dark=.45, blue=True)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 13)[:-1])]
        A.fix = {}
    def under(A, f):
        """as much of it as has been drawn by now, wavering between two goes"""
        t = min(f, 40); k = (t, (f // 6) % 2)
        if k not in A.fix:
            s = Page(50 + k[1])
            for t0, fn in A.fixed: s.q = np.random.default_rng(abs(hash((t0, k[1], len(A.fixed)))) % 2 ** 31); t0 <= t and fn(s)
            A.fix = {k: (s.lead, s.blue)} if t < 40 else {**{a: b for a, b in A.fix.items() if a[0] == 40}, k: (s.lead, s.blue)}
        return A.fix[k]
    def drawing(A, f):
        s = Page(100 + (f // 2) % 7); L0, B0 = A.under(f); cyc = (f // 4) % 3
        # the two that nobody got round to: they turn over as they float
        g = float(key(f, (10, 0.), (56, 1.)))
        if g > 0:
            a = 196 + f * .55; L = Lump(); r = turn(roll=a); at = np.array((1.42 + .1 * math.sin(f * .03), 0, .32 + .08 * math.sin(f * .05))); pencil.roo(L.sub(at - r @ np.array((.1, 0, .95)) * .82, r, .82)); seen = s.see(L); s.left = 40 + g * 900
            here = lambda x, z: tuple((at + r @ (np.array((x, 0, z)) - (.1, 0, .95)) * .82)[[0, 2]])
            for (x, z), rr, sq in (((.0, 1.0), .36, 1.), ((.14, 1.5), .22, 1.), ((.34, 1.72), .28, .9)): s.circle(here(x, z), rr * .82, a, sq, r=.008, dark=.50, blue=True, wob=.009)
            s.trace(seen, 1, .60, .0068); s.left = 1e9; g > .75 and s.hatch(seen, 1500, 7 + cyc, .62, l=(.05, .12))
        g = float(key(f, (24, 0.), (66, 1.)))
        if g > 0:
            a = math.radians(-20 - f * .5); c = np.array((8.15 + .06 * math.sin(f * .04), -1.92 + .10 * math.sin(f * .045 + 1))); T = lambda x, z: (c[0] + x * math.cos(a) - z * math.sin(a), c[1] + x * math.sin(a) + z * math.cos(a)); s.left = 3 + g * 60; r = .50; s.circle(c, r, 0, 1., 2.6, r=.008, dark=.34, blue=True, wob=.012); s.circle(c, r * .97, 0, 1., 2.2, r=.011, dark=.62); s.line([T(-r * 1.25, 0), T(r * 1.25, 0)], r=.007, dark=.32, blue=True); s.line([T(0, -r * 1.25), T(0, r * 1.25)], r=.007, dark=.32, blue=True)
            [s.circle(T(.47 * o, .36), .22, 0, 1., 1.9, r=.009, dark=.58) for o in (-1, 1)]; [s.circle(T(.19 * o, .06), .085, 0, 1., 2., r=.008, dark=.62) for o in (-1, 1)]; b = ball(f); d = np.array((0., 0.)) if b is None else (b - c) / (np.linalg.norm(b - c) + 1e-6) * .035; [s.circle(np.array(T(.19 * o, .06)) + d, .030, 0, 1., 4, r=.012, dark=.85) for o in (-1, 1)]; s.circle(T(0, -.10), .11, math.degrees(a), 1.35, 3., r=.010, dark=.70); s.circle(T(.02, -.78), .36, 0, 1.1, 1.6, r=.008, dark=.42, blue=True); s.left = 1e9
        # where the ball has been: the way it was worked out
        if ball(f) is not None and f < 216:
            for i in range(1, 9):
                b = ball(f - 2 * i) if f - 2 * i >= 6 else None
                if b is not None and np.hypot(*(b - ball(f))) > .10: s.circle(b, .19, 0, 1., 1.3, r=.007, dark=.46 * (1 - i / 9.5), blue=True)
            if f < 90: P = np.array([ball(t) for t in np.arange(6, f + .1, 1.)]); len(P) > 3 and s.line(P[-60:], r=.006, dark=.34, blue=True)
        # him, and the other one
        seen = []; p = dog(f); q = twin(f); face = lambda p, o=False: np.asarray(p["head"])[[0, 2]] if not o else 2 * C - np.asarray(p["head"])[[0, 2]]
        for who, was, turned in ((p, dog(f - 4) if f > 78 else None, False), (q, twin(f - 4) if f > 122 else None, True)):
            if who is None: continue
            def make(v, hats=True):
                L = Lump(); b = L.sub(*over()) if turned else L; p_.hound(b, v); turned and hats and hat(b, v, f); return L
            if was: s.trace(s.see(make(was)), 0, .17, .007, False)
            S_ = s.see(make(who)); h = face(who, turned); keep = None
            if not turned and h[1] < 1.6:  # the hand that patted him is still there
                P, r = p_.spine(who); g_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; i = int(np.argmin(np.abs((g_[-1] - g_) - 1.30))); M = Lump((P[i, 0] - .06, 0, P[i, 2]), turn(roll=-72), .42); M.egg("g", (0, 0, -.1), (.34, .1, .36), k=.05); [M.cone("g", (.20 * math.sin(a), 0, .1), (.20 * math.sin(a) + l * math.sin(a * 1.05), 0, .12 + l * math.cos(a)), .085, .06, k=.03) for a, l in ((-.42, .56), (-.12, .68), (.16, .64), (.45, .50))]; M.cone("g", (.22, 0, -.2), (.60, 0, .16), .09, .065, k=.05); F_ = Lump(); p_.head(F_, who); keep = (M.look(*WIDE, G, -3, 3)[0] >= 0) & (S_[0] >= 0) & (F_.look(*WIDE, G, -3, 3)[0] < 0)
            R = p_.frame(who); hd = lambda x, z: (lambda v: v[[0, 2]] if not turned else 2 * C - v[[0, 2]])(np.asarray(who["head"]) + R @ np.array((x, 0, z)) * who["s"]); s.circle(hd(0, .05), .54 * who["s"], 20, .94, 1.7, r=.009, dark=.46, blue=True, wob=.009); s.circle(hd(1.15, -.12), .24 * who["s"], 0, .9, 1.6, r=.008, dark=.42, blue=True, wob=.009); s.line([hd(-.55, .12), hd(1.65, -.13)], r=.007, dark=.36, blue=True)
            a = Page(200 + (f // 2) % 5); a.trace(S_, 1, .72, .0086); a.trace(S_, 1, .40, .0066, wob=.017); mk = cv2.resize((S_[0] >= 0).astype(np.float32), (s.W, s.H)); s.lead = np.maximum(s.lead * (1 - .85 * mk), a.lead); s.hatch(S_, 7500, 31 + cyc, .80, h, keep=keep); seen.append(mk); L0 = L0 * (1 - .9 * mk); B0 = B0 * (1 - .55 * mk)
            if keep is not None and keep.any(): A.print = cv2.GaussianBlur(cv2.resize(keep.astype(np.float32), (s.W, s.H)), (0, 0), 1.6)
            else: A.print = None if not turned else getattr(A, "print", None)
        if p is None and q is None: A.print = None
        # knocks
        for t0, c, up in ((74, (HOLE, TOP), -1), (118, (2 * C[0] - HOLE, LOW), 1)):
            if t0 <= f < t0 + 14:
                for i in range(18): r = np.random.default_rng(i + (f // 4) * 40); a = r.uniform(.15, math.pi - .15); u = np.array((math.cos(a), math.sin(a) * up)); l0 = .75 + .05 * (f - t0) + r.uniform(0, .2); s.line([np.array(c) + u * l0, np.array(c) + u * (l0 + r.uniform(.2, .55))], r=.010, dark=.75)
        if 187 <= f < 198:  # a sneeze
            n = hd_ = np.asarray(p["head"])[[0, 2]] + (p_.frame(p) @ np.array((1.5, 0, -.12)) * p["s"])[[0, 2]]
            for i in range(26): r = np.random.default_rng(i); a = math.pi + r.normal(.25, .34); u = np.array((math.cos(a), math.sin(a))); l0 = .10 + .13 * (f - 187) * r.uniform(.5, 1.2); s.line([n + u * l0, n + u * (l0 + .16 * r.uniform(.5, 1.4))], r=.009, dark=.8 * (1 - (f - 187) / 14))
        if 252 <= f < 262 or 288 <= f < 296: h = np.asarray(p["head"])[[0, 2]]; [s.line([h + np.array((math.cos(a), math.sin(a))) * 1.05, h + np.array((math.cos(a), math.sin(a))) * (1.05 + .22)], r=.011, dark=.8) for a in np.linspace(.5, 1.5, 5)]
        lead = 1 - (1 - s.lead) * (1 - L0 * .96); blue = 1 - (1 - s.blue) * (1 - B0); smear = np.clip(cv2.GaussianBlur(lead, (0, 0), 14, sigmaY=4) * .16, 0, .14)[..., None]; lead = np.clip(lead * A.tooth, 0, .93)[..., None]; blue = np.clip(blue * A.tooth, 0, .9)[..., None]; c = A.pap * (1 - smear) + A.gr * smear
        if A.print is not None: k = (np.clip(A.print * (.75 + .25 * A.tooth), 0, 1) * .9)[..., None]; c = c * (1 - k) + A.hand * k
        c = c * (1 - blue) + A.bl * blue; c = c * (1 - lead) + A.gr * lead; c = np.clip(c * A.light, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def shot(f): return next(s for s in SHOTS if s[0] <= f < s[1])
def film(a, b, every=1):
    out = os.path.join(HERE, "out", "draw", "middle"); os.makedirs(out, exist_ok=True); A = Paper()
    for f in range(a - a % 2, b, 2 * every):
        t = time.time(); c = A.drawing(f); x0, x1, z0, z1 = shot(f)[3]; im = c[max(0, int(round((WIDE[3] - z1) * D))):int(round((WIDE[3] - z0) * D)), int(round((x0 - WIDE[0]) * D)):int(round((x1 - WIDE[0]) * D))]; im = cv2.resize(im[..., ::-1].astype(np.float32), (2100, int(round(2100 * (z1 - z0) / (x1 - x0)))), interpolation=cv2.INTER_AREA if x1 - x0 > 7 else cv2.INTER_CUBIC); cv2.imwrite(f"{out}/{f:04d}.png", (np.clip(im, 0, 1) * 255).round().astype(np.uint8)); print("frame", f, round(time.time() - t, 1), flush=True)
if __name__ == "__main__": film(int(sys.argv[1]), int(sys.argv[2]), *(int(v) for v in sys.argv[3:4]))
