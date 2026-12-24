"""Him, as one puppet. The same dog gives the same performance in every layer; the layer decides what he is made of.

A pose is a dict: neck (how far down his body has got), head (where), yaw, roll (90 is straight down), jaw, tongue, ears, look, lid, paws.
`hound` puts all of him into one Lump, for the layers that only look at him (wool, stones, paint, pencil).
`part` gives one stiff piece of him, for the layers that build him once and move him about (clay, china, paper)."""
import numpy as np, math, world as w
from sculpt import Lump, turn, curve
FPS = 24; BEAT = 12  # frames; everything lands on these


def key(f, *P):
    """a value on its way between marks (frame, value), slow out and slow in"""
    F = [p[0] for p in P]; V = [np.asarray(p[1], float) for p in P]
    if f <= F[0]: return V[0]
    for a, b, u, v in zip(F, F[1:], V, V[1:]):
        if f < b: t = (f - a) / (b - a); return u + (v - u) * t * t * (3 - 2 * t)
    return V[-1]
def snap(f, *P, n=5, over=.18):
    """holds, then goes quickly to the next mark, a little too far, and settles"""
    v = np.asarray(P[0][1], float)
    for (a, x), prev in zip(P[1:], P):
        if f >= a: t = (f - a) / n; x = np.asarray(x, float); p = np.asarray(prev[1], float); g = 1. if t > 3 else (1 - math.exp(-3.2 * t) * math.cos(3.6 * t) if over else min(1., t)); v = p + (x - p) * g
    return v
def pop(f, at, n=5): return 0. if f < at else 1. if f > at + 4 * n else 1 - math.exp(-3.0 * (f - at) / n) * math.cos(3.4 * (f - at) / n)
def bounce(f, *hits, g=.030):
    """where a thing is that comes down at each of (frame, x, z), and how it is squashed: (x, z, squash)"""
    for (a, x0, z0), (b, x1, z1) in zip(hits, hits[1:]):
        if a <= f < b: n = b - a; t = f - a; v = (z1 - z0) / n + .5 * g * n; return x0 + (x1 - x0) * t / n, z0 + v * t - .5 * g * t * t, .28 * max(0, 1 - t / 1.5) if a > hits[0][0] else 0.
    return hits[-1][1], hits[-1][2], 0.


# ---- pieces, each in its own place: x is the way he looks, y away from us, z up
def skull(h, brow=0.):
    h.egg("coat", (0, 0, .05), (.56, .47, .47), k=.1).cone("coat", (.3, 0, .02), (1.18, 0, -.10), .33, .20, k=.14).egg("coat", (.22, -.17, .36), (.24, .2, .2), k=.12).egg("coat", (.22, .17, .36), (.24, .2, .2), k=.12)
    h.cone("tan", (.62, -.05, -.16), (1.24, -.02, -.17), .19, .185, k=.05).cone("tan", (.62, .05, -.16), (1.24, .02, -.17), .19, .185, k=.05).egg("nose", (1.40, 0, -.01), (.15, .165, .125), k=.03)
EYE = ((-.27, .215, .36), (.20, .20, .47))
def eyes(h, look=(.93, -.52, .10), lid=0., brow=0., mirror=False):
    for y, r, x in EYE:
        y = -y if mirror else y; c = np.array((x, y, .33)); d = np.asarray(look, float) * (1, -1 if mirror else 1, 1); d /= np.linalg.norm(d)
        if lid > .8: h.egg("coat", c, r * 1.02, k=.02).limb("black", [c + np.array(p) * r for p in ((-.75, -.75, -.10), (0, -1.02, -.34), (.75, -.75, -.10))], r * .10, k=0, n=7)
        else:
            h.egg("white", c, r, k=0).egg("black", c + d * r * .72, r * .46, k=0).egg("white", c + d * r * 1.12 + np.array((-.22, 0, .26)) * r, r * .12, k=0)
            if lid > .1: h.egg("coat", c + np.array((-.05, 0, .16 + .5 * (1 - lid))) * r, r * np.array((1.12, 1.12, .9)), k=0)
        s = -1 if mirror else 1; h.limb("tan", [(x - .20, y - .06 * s, .57 + brow * .4), (x - .02, y - .11 * s, .655 + brow), (x + .15, y - .09 * s, .59 + brow * .8)], [.045, .07, .045], k=.03, n=6)
def chin(j, tongue=1., swing=0., mirror=False):
    j.cone("tan", (0, 0, -.06), (.72, 0, -.05), .20, .135, k=.05).egg("mouth", (.42, 0, .055), (.42, .15, .05), k=0); s = -1 if mirror else 1
    if tongue > .05: t = tongue; j.limb("pink", [(.35, -.02 * s, .08), (.72, -.05 * s, .12), (.72 + .20 * t, -.12 * s, .10 - .08 * t), (.72 + .26 * t + swing * .12, -.17 * s, .10 - .34 * t), (.72 + .24 * t + swing * .30, -.18 * s, .10 - .54 * t)], [.10, .12, .125, .13, .12], k=.03, n=12)
def flap(e, side=-1): e.limb("coat2", [(0, 0, .02), (-.16, side * .10, .06), (-.30, side * .15, -.20), (-.34, side * .17, -.58), (-.26, side * .18, -.88)], [.12, .17, .22, .25, .16], k=.1, n=11)
def foot(q, claws=True):
    """toes along x, sole down"""
    q.egg("tan", (0, 0, 0), (.27, .25, .19), k=.08)
    for t in (-1, 0, 1): q.egg("tan", (.20 - .04 * abs(t), .15 * t, -.03), .098, k=.05); claws and q.cone("nose", (.27 - .04 * abs(t), .16 * t, -.04), (.40 - .04 * abs(t), .17 * t, -.10), .042, .012, k=0)
def aim(d, up=(0, 0, 1)):
    """a turn that points x along d"""
    x = np.asarray(d, float); x = x / (np.linalg.norm(x) + 1e-9); y = np.cross(up, x); y = np.array((0, 1., 0)) if np.linalg.norm(y) < .05 else y / np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)], 1)


# ---- all of him
REST = dict(top=None, neck=4.6, head=(5.78, -.12, 3.93), yaw=-24, roll=-9, s=1., jaw=17, tongue=1., swing=0., ears=(0, 70), look=(.93, -.52, .10), lid=0., brow=0., paws=(None, None), shoulder=None, x=0., y=.24, at=None, path=None, thick=1.)
def pose(**k): p = dict(REST); p.update(k); return p
def frame(p): return turn(yaw=p["yaw"], roll=0) if p["roll"] == 0 else turn(roll=p["roll"]) @ turn(yaw=p["yaw"]) if abs(((p["yaw"] + 180) % 360) - 180) < 90 else turn(roll=-p["roll"]) @ turn(yaw=p["yaw"])
def spine(p, n=40):
    """down the middle of him, from the ceiling to the back of his head: points, and how thick"""
    R = frame(p); H = np.asarray(p["head"], float); s = p["s"]; back = H + R @ np.array((-.28, .04, -.02)) * s; into = R @ np.array((1., 0, -.05)); top = p["neck"] + 2. if p["top"] is None else p["top"]; zn = min(p["neck"], top - .05); Z = np.linspace(top, zn, 8); A = np.c_[(w.dog(Z) if p["at"] is None else np.full(8, float(p["at"]))) + p["x"] * w.ease((top - Z) / max(.3, top - zn)), np.full(8, p["y"]), Z]; A, rA = (A, w.thick(Z)) if p["path"] is None else (np.asarray(p["path"], float), np.full(len(p["path"]), .60 * p["thick"])); d = A[-1] - A[-2]; d /= np.linalg.norm(d) + 1e-9; L = np.linalg.norm(back - A[-1]); t = np.linspace(0, 1, 9)[1:, None]; m = L * .9
    B = (2 * t ** 3 - 3 * t ** 2 + 1) * A[-1] + (t ** 3 - 2 * t ** 2 + t) * d * m + (-2 * t ** 3 + 3 * t ** 2) * back + (t ** 3 - t ** 2) * into * m; P = np.r_[A, B]; r = np.r_[rA, rA[-1] + (.47 * s - rA[-1]) * w.ease(t[:, 0])]; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, g[-1], n); return np.stack([np.interp(u, g, P[:, i]) for i in range(3)], 1), np.interp(u, g, r)
def arm(p, i, P=None):
    """shoulder, elbow, wrist, and which way the foot points"""
    c = np.asarray(p["paws"][i], float); P = spine(p)[0] if P is None else P; j = int(np.argmin(np.abs(P[:, 2] - (p["neck"] - .05)))) if p["shoulder"] is None else None; o = P[j] if j is not None else np.asarray(p["shoulder"], float); a = o + np.array(((-.24, .24)[i], -.32, -.08)); d = c - a; L = np.linalg.norm(d) + 1e-9; bend = max(0., .95 - L) * .55 + .10; side = np.array(((-1, 1)[i] * abs(d[2]) / L, -.35, .25)); e = (a + c) / 2 + side * bend; f = c - e; return a, e, c, f / (np.linalg.norm(f) + 1e-9)
def head(L, p, only=None):
    """his head where it is; only: just these of skull, eyes, jaw, ears"""
    R = frame(p); h = L.sub(p["head"], R, p["s"]); left = abs(((p["yaw"] + 180) % 360) - 180) > 90; on = lambda n: only is None or n in only
    if on("skull"): skull(h)
    if on("eyes"): eyes(h, p["look"], p["lid"], p["brow"], left)
    if on("jaw"): chin(h.sub((.38, 0, -.24), turn(roll=p["jaw"])), p["tongue"], p["swing"], left)
    if on("ears"):
        for i, y in enumerate((-.40, .40)): sg = -1 if left else 1; e = L.sub(np.asarray(p["head"], float) + R @ np.array((-.10, y * sg, .30)) * p["s"], turn(yaw=p["yaw"]) @ turn(roll=p["ears"][i]), p["s"]); flap(e, (-1 if y * sg < 0 else 1))
    return h
def hound(L, p, claws=True, far=None):
    P, r = spine(p); L.limb("coat", P, r, k=.12); A = P[-8:] + np.array((0, -.02, 0)); head(L, p)
    k = len(P) - 9; b = np.array((0, -.30, -.06)); L.limb("tan", [P[k - 5] + b, P[k] + b * 1.25, P[-3] + b * .9 + (0, 0, -.10)], [.10, .22, .15], k=.1)
    for i in (0, 1):
        if p["paws"][i] is None: continue
        a, e, c, d = arm(p, i, P); L.limb("coat", [a, e, c], [.30, .23, .17], k=.12, n=7); q = L.sub(c + d * .10, aim(d + np.array((0, -.35, -.15))), 1.); foot(q, claws)
    return L
def dig(f, at, r=(.30, .42), y=-.62, per=12):
    """both front feet going, one after the other, round a place"""
    a = 2 * math.pi * f / per; return tuple((at[0] + (-.42, .42)[i] + r[0] * .4 * math.cos(a + i * math.pi) * (-1, 1)[i], y - .14 * math.cos(a + i * math.pi), at[1] + r[1] * math.sin(a + i * math.pi)) for i in (0, 1))


if __name__ == "__main__":  # how he looks, without any material:  ./blend.sh puppet.py OUT
    import sys, cv2
    INK = dict(coat="#b4501a", coat2="#7f3410", tan="#e39a52", nose="#17130f", white="#f8f4ea", black="#15120f", pink="#ee6f86", mouth="#7c1430"); X, Z = float(w.dog(13.4)), 13.3; T = 14.4
    P = [pose(top=T, neck=13.9, head=(X, -.1, 13.0), yaw=-20, roll=88, jaw=4, tongue=0, ears=(170, 190), paws=((X - .5, -.7, 12.7), (X + .5, -.7, 13.3)), s=.9),
         pose(top=T, neck=13.35, head=(X + .75, -.3, 13.05), yaw=-28, roll=-4, s=.9, tongue=0, jaw=3, ears=(0, 10)),
         pose(top=T, neck=13.35, head=(X - .7, -.3, 13.05), yaw=-152, roll=-4, s=.9, ears=(0, 10), paws=((X - .75, -.7, 12.4), (X + .45, -.6, 12.4))),
         pose(top=T, neck=13.3, head=(X + .05, -.75, 12.95), yaw=-84, roll=0, s=.9, look=(.95, .05, .1), jaw=8, tongue=.8, ears=(0, 0), paws=((X - .7, -.8, 12.35), (X + .7, -.8, 12.35))),
         pose(top=T, neck=13.35, head=(X + .75, -.3, 13.05), yaw=-28, roll=10, s=.9, lid=1, tongue=0, jaw=2, ears=(0, 0)),
         pose(top=T, neck=13.1, head=(X + .4, -.3, 12.6), yaw=-26, roll=48, s=.9, tongue=1, jaw=24, ears=(-60, -80), paws=dig(3, (X + .5, 12.2)))]
    out = []
    for p in P:
        L = hound(Lump(), p); what, near, face, names = L.look(X - 2.2, X + 2.2, 11.8, 14.6, .008, -4, 3); C = np.array([w.rgb(INK[n]) for n in names] + [(.75, .82, .88)])[what]; lit = np.where(what < 0, 1., np.clip(face @ np.array((-.45, -.6, .65)), 0, 1) * .85 + .25); out.append((np.clip(C * lit[..., None], 0, 1) ** (1 / 2.2) * 255)[..., ::-1])
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(out[:3]), np.hstack(out[3:])]))
