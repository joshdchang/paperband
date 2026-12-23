"""A person: how somebody really moved, and the build, hair and clothes we give them. Only ever seen as a shadow, so it is shape that matters.

Movement is from the CMU motion library (mocap.cs.cmu.edu, free for any use), as BVH by Bruce Hahne, in ref/. Metres; y is up, z is the way they face at rest."""
import os, numpy as np
from functools import lru_cache
from skimage.measure import marching_cubes

HERE = os.path.dirname(os.path.abspath(__file__)); M = .056444


@lru_cache(None)
def load(name):
    """names, parents, offsets, which numbers belong to whom, and all the numbers (120 to the second)"""
    names, par, off, chan, stack, n = [], [], [], [], [], 0; lines = open(f"{HERE}/ref/{name}.bvh").read().split("\n"); i = 0
    while not lines[i].startswith("MOTION"):
        w = lines[i].split(); i += 1
        if not w: continue
        if w[0] in ("ROOT", "JOINT", "End"): names.append(w[1] if w[0] != "End" else names[-1] + "_"); par.append(stack[-1] if stack else -1); off.append(None); chan.append(None)
        elif w[0] == "{": stack.append(len(names) - 1)
        elif w[0] == "}": stack.pop()
        elif w[0] == "OFFSET": off[-1] = [float(q) for q in w[1:4]]
        elif w[0] == "CHANNELS": chan[-1] = (n, [q[:4] for q in w[2:]]); n += int(w[1])
    return names, par, np.array(off) * M, chan, np.array([[float(q) for q in l.split()] for l in lines[i + 3:] if l.strip()], np.float32)


def turn(ax, d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return np.array({"X": [[1, 0, 0], [0, c, -s], [0, s, c]], "Y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "Z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def pose(name, t):
    """Where every joint is, and which way it is turned, t seconds in."""
    names, par, off, chan, mo = load(name); f = mo[min(len(mo) - 1, 1 + int(round(t * 120)))]; P, Q = [], []
    for j in range(len(names)):
        p, r = np.array(off[j], float), np.eye(3)
        if chan[j]:
            a, c = chan[j]
            for q, ch in enumerate(c):
                if a + q >= len(f): break
                if ch[1:] == "pos": p["XYZ".index(ch[0])] = f[a + q] * M
                else: r = r @ turn(ch[0], f[a + q])
        if par[j] >= 0: p = P[par[j]] + Q[par[j]] @ p; r = Q[par[j]] @ r
        P.append(p); Q.append(r)
    return dict(zip(names, P)), dict(zip(names, Q))


def cone(X, a, b, ra, rb):
    """How far from a limb that is ra thick at one end and rb at the other"""
    d = b - a; l = max(1e-6, float(d @ d)); h = np.clip(((X - a) @ d) / l, 0, 1); return np.linalg.norm(X - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def egg(X, c, Q, r): q = ((X - c) @ Q) / np.array(r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def join(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def shape(X, P, Q, who):
    """The whole of somebody as one soft surface. who: girth, hair (short, bob, long, bun, big, hat, none), top (tight, shirt, jumper), legs (trousers, wide, skirt, dress, bare)"""
    g = who.get("girth", 1.); top = {"tight": 0, "shirt": .014, "jumper": .026}[who.get("top", "shirt")]; lg = {"trousers": .012, "wide": .03, "bare": 0, "skirt": 0, "dress": 0}[who.get("legs", "trousers")]; hair = who.get("hair", "short"); L, R = "Left", "Right"
    mid = lambda a, b, u=.5: P[a] * (1 - u) + P[b] * u; hl, hr = P["LeftUpLeg"], P["RightUpLeg"]; sl, sr = P["LeftArm"], P["RightArm"]; chest = P["Spine1"]; o = None
    def add(d, k=.03): nonlocal o; o = d if o is None else join(o, d, k)
    hips = (hl + hr) / 2; add(cone(X, hl, hr, .098 * g, .098 * g)); add(cone(X, hips + [0, .04, 0], P["Spine"], .108 * g + top, .100 * g + top), .05)
    for s in (sl, sr): u = chest * .55 + s * .45; add(cone(X, P["Spine"] * .7 + u * .3, u - (u - P["Spine"]) * .08, .096 * g + top, .094 * g + top), .06); add(cone(X, P["Neck"] * .75 + s * .25 - [0, .02, 0], s - [0, .02, 0], .055 + top * .5, .046 + top), .05); add(cone(X, P["Neck1"] - [0, .015, 0], P["Neck"] * .45 + s * .55, .034, .040), .05)
    if who.get("bust"): f = Q["Spine1"] @ np.array([0, 0, 1.]); w = (sl - sr) / np.linalg.norm(sl - sr); [add(np.linalg.norm(X - (chest * .8 + P["Spine"] * .2 + f * .075 + w * .065 * q), axis=-1) - .072, .04) for q in (-1, 1)]
    for S in (L, R):
        a, e, w, h = P[S + "Arm"], P[S + "ForeArm"], P[S + "Hand"], P[S + "HandIndex1_"]; add(cone(X, a, e, .046 * g + top, .034 + top * .8), .03); add(cone(X, e, w, .035 + top * .7, .023 + top * .3), .02); n = (h - w) / max(1e-6, np.linalg.norm(h - w)); add(cone(X, w, w + n * .10, .027, .030), .02); add(cone(X, w + n * .10, w + n * .175, .024, .012), .02)
        t = P[("L" if S == L else "R") + "Thumb_"]; t = (t - w) / max(1e-6, np.linalg.norm(t - w)); add(cone(X, w + n * .03, w + n * .05 + t * .07, .014, .010), .015)
        u, k, f, b = P[S + "UpLeg"], P[S + "Leg"], P[S + "Foot"], P[S + "ToeBase_"]; add(cone(X, u, k, .088 * g + lg, .056 + lg), .04); add(cone(X, k, f, .056 + lg, .036 + lg * 1.2), .03); add(cone(X, f - [0, .02, 0], b, .036, .024), .02); add(np.linalg.norm(X - (f + (f - b) * np.array([.25, 0, .25]) - [0, .035, 0]), axis=-1) - .034, .02)
    if who.get("legs") in ("skirt", "dress"):
        kn = (P["LeftLeg"] + P["RightLeg"]) / 2; an = (P["LeftFoot"] + P["RightFoot"]) / 2; long = who.get("hem", .15); lo = kn + (an - kn) * long; sp = np.linalg.norm(P["LeftLeg"] - P["RightLeg"]); d = cone(X, hips + [0, .06, 0], lo - [0, .10, 0], .105 * g, .16 + sp * .42); add(np.maximum(d, lo[1] - X[..., 1]), .025)
    # the head: skull, face, jaw, nose
    N, H = P["Neck"], P["Head_"]; q = Q["Head"]; c = P["Head"] + (H - P["Head"]) * .55 + q @ np.array([0, .018, .014]); f, up, side = q[:, 2], q[:, 1], q[:, 0]
    add(cone(X, N - [0, .02, 0], c - up * .05, .054, .050), .03); add(egg(X, c + up * .02 - f * .008, q, (.074, .098, .094)), .02); add(egg(X, c - up * .045 + f * .030, q, (.056, .072, .064)), .03); add(cone(X, c - up * .012 + f * .088, c - up * .034 + f * .110, .009, .012), .012); add(cone(X, c - up * .062 + f * .086, c - up * .078 + f * .082, .010, .010), .012); add(np.linalg.norm(X - (c - up * .105 + f * .070), axis=-1) - .020, .02)
    [add(egg(X, c + side * s * .076 - up * .012 - f * .008, q, (.012, .032, .02)), .008) for s in (-1, 1)] if hair in ("short", "none", "bun", "hat") else None
    if hair == "short": add(egg(X, c + up * .042 - f * .016, q, (.082, .090, .098)), .01)
    if hair == "bun": add(egg(X, c + up * .038 - f * .014, q, (.080, .090, .096)), .01); add(np.linalg.norm(X - (c + up * .105 - f * .085), axis=-1) - .050, .012)
    if hair == "bob": add(egg(X, c + up * .016 - f * .024, q, (.102, .118, .106)), .01); add(egg(X, c - up * .05 - f * .034, q, (.104, .07, .088)), .02)
    if hair == "big": add(egg(X, c + up * .05 - f * .03, q, (.160, .155, .155)), .01)
    if hair == "long": back = P["Spine1"] - f * .10 - np.array([0, .10, 0]); add(egg(X, c + up * .026 - f * .02, q, (.092, .106, .104)), .01); add(cone(X, c - f * .062, back, .080, .060), .03); [add(cone(X, c + side * s * .062 - f * .03, c + side * s * .075 - f * .03 - np.array([0, .24, 0]), .045, .034), .02) for s in (-1, 1)]
    if hair == "hat": add(egg(X, c + up * .085 - f * .005, q, (.085, .062, .098)), .005); add(egg(X, c + up * .052 + f * .0, q, (.140, .012, .165)), .006)
    return o


def body(P, Q, who, step=.011):
    """(points, triangles)"""
    A = np.array(list(P.values())); lo, hi = A.min(0) - .28, A.max(0) + .28; n = np.ceil((hi - lo) / step).astype(int); X = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * step for i in range(3)], indexing="ij"), -1).astype(np.float32); v, f, *_ = marching_cubes(shape(X, P, Q, who).astype(np.float32), 0.); return v * step + lo, f


if __name__ == "__main__":  # a look at some of them, flat, from the front and from the side:  bodies.py NAME@SECONDS ...
    import sys, cv2
    o = []
    for a in sys.argv[1:]:
        n, t, *w = a.split("@"); who = dict(q.split("=") for q in w[0].split(",")) if w else {}; who = {k: float(v) if k in ("girth", "hem", "bust") else v for k, v in who.items()}; P, Q = pose(n, float(t)); v, f = body(P, Q, who, .016); c = v.mean(0); y0 = v[:, 1].min()
        for ax in (0, 2): im = np.full((400, 260), 235, np.uint8); s = 190; p = np.c_[130 + (v[:, ax] - c[ax]) * s, 385 - (v[:, 1] - y0) * s]; [cv2.fillConvexPoly(im, q, 30) for q in p[f].astype(np.int32)]; cv2.putText(im, a[:22], (4, 12), 0, .36, 0, 1); o.append(im)
    k = 8; o += [np.zeros_like(o[0])] * (-len(o) % k); cv2.imwrite(f"{HERE}/out/bodies.jpg", np.vstack([np.hstack(o[i:i + k]) for i in range(0, len(o), k)]))
