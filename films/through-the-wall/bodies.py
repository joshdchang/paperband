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


LONG = dict(ForeArm=1.24, Hand=1.20, FingerBase=1.3, HandIndex1=1.35, HandIndex1_=1.35, Thumb=1.3, Thumb_=1.3, Leg=1.20, Foot=1.18, ToeBase=1.15, ToeBase_=1.2, Neck=1.0, Neck1=1.5, Head=1.35, LowerBack=1.0, Spine=1.08, Spine1=1.08)  # drawn out: how much longer than life each bone is


@lru_cache(None)
def drawn(name):
    names, par, off, chan, mo = load(name); o = off.copy()
    for j, n in enumerate(names): b = n.replace("Left", "").replace("Right", ""); b = "Thumb" + b[6:] if b[1:].startswith("Thumb") else b; o[j] *= LONG.get(b, 1.)
    legs = lambda q: sum(abs(q[names.index("Left" + k)][1]) for k in ("Leg", "Foot", "ToeBase")); return o, legs(o) / legs(off)


def pose(name, t):
    """Where every joint is, and which way it is turned, t seconds in."""
    names, par, off, chan, mo = load(name); off, up = drawn(name); f = mo[min(len(mo) - 1, 1 + int(round(t * 120)))]; P, Q = [], []
    for j in range(len(names)):
        p, r = np.array(off[j], float), np.eye(3)
        if chan[j]:
            a, c = chan[j]
            for q, ch in enumerate(c):
                if a + q >= len(f): break
                if ch[1:] == "pos": p["XYZ".index(ch[0])] = f[a + q] * M * up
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
        a, e, w, h = P[S + "Arm"], P[S + "ForeArm"], P[S + "Hand"], P[S + "HandIndex1_"]; add(cone(X, a, e, .046 * g + top, .034 + top * .8), .03); add(cone(X, e, w, .035 + top * .7, .023 + top * .3), .02); n = (h - w) / max(1e-6, np.linalg.norm(h - w))
        t = P[("L" if S == L else "R") + "Thumb_"]; t = t - w; l = t - n * (t @ n); l = l / max(1e-6, np.linalg.norm(l)); eye = who.get("eye"); big = who.get("hands", 1.); wk = big ** .5
        if eye is not None: e_ = np.cross(np.array(eye, float), n); k_ = np.linalg.norm(e_); l = l * .35 + e_ / max(1e-6, k_) * (1 if e_ @ l >= 0 else -1) * min(1., k_ * 1.6); l = l - n * (l @ n); l = l / max(1e-6, np.linalg.norm(l))
        add(cone(X, w, w + n * .11 * big, .026, .036 * big), .02); add(cone(X, w + n * .03 * big, w + (n * .085 + l * .115) * big, .017 * wk, .011 * wk), .015); [add(cone(X, w + (n * .10 + l * .021 * i) * big, w + (n * (.225 - .014 * abs(i - .3)) + l * .044 * i) * big, .0165 * wk, .0120 * wk), .006) for i in (-1.5, -.5, .5, 1.5)]
        u, k, f, b = P[S + "UpLeg"], P[S + "Leg"], P[S + "Foot"], P[S + "ToeBase_"]; add(cone(X, u, k, .088 * g + lg, .056 + lg), .04); add(cone(X, k, f, .056 + lg, .036 + lg * 1.2), .03); add(cone(X, f - [0, .02, 0], b, .036, .024), .02); add(np.linalg.norm(X - (f + (f - b) * np.array([.25, 0, .25]) - [0, .035, 0]), axis=-1) - .034, .02)
    if who.get("legs") in ("skirt", "dress"):
        kn = (P["LeftLeg"] + P["RightLeg"]) / 2; an = (P["LeftFoot"] + P["RightFoot"]) / 2; long = who.get("hem", .15); lo = kn + (an - kn) * long; sp = np.linalg.norm(P["LeftLeg"] - P["RightLeg"]); fl = who.get("flare", .30); sw = np.array(who.get("swing", (0, 0, 0)), float); u = np.linspace(0, 1, 7); C = [hips + np.array([0, .07, 0]) + (lo - hips - [0, .07, 0]) * q + sw * q ** 2 for q in u]; r = [.098 * g + (fl + sp * .22) * q ** 1.7 for q in u]; d = None
        for i in range(6): e = cone(X, C[i], C[i + 1], r[i], r[i + 1]); d = e if d is None else np.minimum(d, e)
        n = C[-1] - C[-2]; n = n / np.linalg.norm(n); add(np.maximum(d, (X - C[-1]) @ n), .02)
    # the head: skull, face, jaw, nose
    N, H = P["Neck"], P["Head_"]; q = Q["Head"]; c = P["Head"] + (H - P["Head"]) * .55 + q @ np.array([0, .018, .014]); f, up, side = q[:, 2], q[:, 1], q[:, 0]
    add(cone(X, N - [0, .02, 0], c - up * .05, .054, .050), .03); add(egg(X, c + up * .02 - f * .008, q, (.074, .098, .094)), .02); add(egg(X, c - up * .045 + f * .030, q, (.056, .072, .064)), .03); add(cone(X, c - up * .012 + f * .088, c - up * .034 + f * .110, .009, .012), .012); add(cone(X, c - up * .062 + f * .086, c - up * .078 + f * .082, .010, .010), .012); add(np.linalg.norm(X - (c - up * .105 + f * .070), axis=-1) - .020, .02)
    [add(egg(X, c + side * s * .076 - up * .012 - f * .008, q, (.012, .032, .02)), .008) for s in (-1, 1)] if hair in ("short", "none", "bun", "hat") else None
    if hair == "short": add(egg(X, c + up * .042 - f * .016, q, (.082, .090, .098)), .01)
    if hair == "mop": add(egg(X, c + up * .050 - f * .014, q, (.094, .086, .108)), .012); [add(cone(X, c + up * .085 + side * a + f * b, c + up * (.085 + h) + side * a * 1.3 + f * (b + k), .034, .016), .02) for a, b, h, k in ((0, .05, .045, .055), (.03, .02, .06, .02), (-.03, -.02, .055, -.035), (.02, -.06, .03, -.05), (-.02, -.085, -.02, -.045))]; add(cone(X, c - f * .078, c - f * .080 - up * .075, .046, .028), .02)
    if hair == "bun": add(egg(X, c + up * .038 - f * .014, q, (.080, .090, .096)), .01); add(np.linalg.norm(X - (c + up * .118 - f * .098), axis=-1) - .056, .012)
    if hair == "bob": add(egg(X, c + up * .016 - f * .024, q, (.102, .118, .106)), .01); add(egg(X, c - up * .05 - f * .034, q, (.104, .07, .088)), .02)
    if hair == "big": add(egg(X, c + up * .05 - f * .03, q, (.160, .155, .155)), .01)
    if hair == "long": back = P["Spine1"] - f * .10 - np.array([0, .10, 0]); add(egg(X, c + up * .026 - f * .02, q, (.092, .106, .104)), .01); add(cone(X, c - f * .062, back, .080, .060), .03); [add(cone(X, c + side * s * .062 - f * .03, c + side * s * .075 - f * .03 - np.array([0, .24, 0]), .045, .034), .02) for s in (-1, 1)]
    if hair == "hat": add(egg(X, c + up * .085 - f * .005, q, (.085, .062, .098)), .005); add(egg(X, c + up * .052 + f * .0, q, (.140, .012, .165)), .006)
    return o


def swung(name, t, who, much=.55, late=.16):
    """The dress goes on where she was going a moment ago"""
    if who.get("legs") not in ("skirt", "dress"): return who
    a, b = pose(name, max(0, t - late))[0], pose(name, t)[0]; mid = lambda p: (p["LeftLeg"] + p["RightLeg"]) / 2; v = (mid(a) - mid(b)) / late * much * .5; v[1] = abs(v[1]) * .2; return dict(who, swing=tuple(np.clip(v, -.45, .45)))


def body(P, Q, who, step=.011):
    """(points, triangles). Looked at coarsely first, then closely only where the skin is"""
    A = np.array(list(P.values())); far = .40 if who.get("legs") not in ("skirt", "dress") else .80; lo, hi = A.min(0) - [far, .15, far], A.max(0) + [far, .4, far]; K = 8; n = np.ceil((hi - lo) / step / K).astype(int); I = np.stack(np.meshgrid(*[np.arange(q) for q in n], indexing="ij"), -1); c = shape((lo + (I + .5) * K * step).astype(np.float32), P, Q, who); D = np.broadcast_to(c[..., None, None, None], (*n, K, K, K)).astype(np.float32)
    close = np.abs(c) < K * step * .87 + .05; at = I[close]; o = np.stack(np.meshgrid(*[np.arange(K)] * 3, indexing="ij"), -1); D[close] = shape((lo + (at[:, None, None, None] * K + o) * step).astype(np.float32), P, Q, who); D = D.transpose(0, 3, 1, 4, 2, 5).reshape(n * K); v, f, *_ = marching_cubes(D, 0.); return v * step + lo, f


if __name__ == "__main__":  # a look at some of them, flat, from the front and from the side:  bodies.py NAME@SECONDS ...
    import sys, cv2
    o = []
    for a in sys.argv[1:]:
        n, t, *w = a.split("@"); who = dict(q.split("=") for q in w[0].split(",")) if w else {}; who = {k: float(v) if k in ("girth", "hem", "bust", "flare") else v for k, v in who.items()}; P, Q = pose(n, float(t)); v, f = body(P, Q, swung(n, float(t), who), .016); c = v.mean(0); y0 = v[:, 1].min()
        for ax in (0, 2): im = np.full((400, 260), 235, np.uint8); s = 168; p = np.c_[130 + (v[:, ax] - c[ax]) * s, 385 - (v[:, 1] - y0) * s]; [cv2.fillConvexPoly(im, q, 30) for q in p[f].astype(np.int32)]; cv2.putText(im, a[:22], (4, 12), 0, .36, 0, 1); o.append(im)
    k = 8; o += [np.zeros_like(o[0])] * (-len(o) % k); cv2.imwrite(f"{HERE}/out/{os.environ.get(chr(78),chr(98))}.jpg", np.vstack([np.hstack(o[i:i + k]) for i in range(0, len(o), k)]))
