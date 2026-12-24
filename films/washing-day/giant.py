"""Somebody twelve metres tall made of washing. A recorded walk, slowed to a giant's pace; every garment pegged to him by its own pegs and left to the wind.   ./blend.sh giant.py TAKE [seconds] -> out/TAKE.npz"""
import sys, time, math, numpy as np, numba as nb
from pathlib import Path
from sew import piece
HERE = Path(__file__).parent; M = .056444; S = 7.9; SLOW = 2.5; FPS = 24


# ---- how he moves (CMU motion library, free for any use)
def load(name):
    names, par, off, chan, st, n = [], [], [], [], [], 0; L = (HERE / f"ref/{name}.bvh").read_text().split("\n"); i = 0
    while not L[i].startswith("MOTION"):
        w = L[i].split(); i += 1
        if not w: continue
        if w[0] in ("ROOT", "JOINT", "End"): names.append(w[1] if w[0] != "End" else names[-1] + "_"); par.append(st[-1] if st else -1); off.append(None); chan.append(None)
        elif w[0] == "{": st.append(len(names) - 1)
        elif w[0] == "}": st.pop()
        elif w[0] == "OFFSET": off[-1] = [float(q) for q in w[1:4]]
        elif w[0] == "CHANNELS": chan[-1] = (n, [q[:4] for q in w[2:]]); n += int(w[1])
    return names, par, np.array(off) * M, chan, np.array([[float(q) for q in l.split()] for l in L[i + 3:] if l.strip()])[1:]
def rot(ax, d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return np.array({"X": [[1, 0, 0], [0, c, -s], [0, s, c]], "Y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "Z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
LONG = dict(UpLeg=1.0, Leg=1.0, Foot=1.25, ToeBase=1.3, Arm=1.08, ForeArm=1.12, Hand=1.25, Neck1=2.1, Head=1.9, Head_=1.9)  # his build
class Walk:
    """z up, he walks towards -y, feet on the ground"""
    def __init__(s, name, a=0., b=None):
        s.names, s.par, s.off, s.chan, s.mo = load(name); s.mo = s.mo[int(a * 120):int(b * 120) if b else None]; s.long = len(s.mo) / 120 * SLOW; s.k = [LONG.get(n.replace("Left", "").replace("Right", "").rstrip("_"), 1.) for n in s.names]; s.turn = np.eye(3); s.shift = np.zeros(3); s.lift = np.zeros(3)
        T = np.linspace(0, s.long - .1, 60); H = [s.at(t)[0] for t in T]; d = H[-1][0] - H[0][0]; th = math.atan2(d[1], d[0]); c, n = math.cos(-math.pi / 2 - th), math.sin(-math.pi / 2 - th); s.turn = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]]); H = [s.at(t)[0] for t in T]; feet = [s.names.index(q) for q in ("LeftToeBase", "RightToeBase", "LeftFoot", "RightFoot")]
        s.lift = np.array([-np.mean([h[0][0] for h in H]), -H[0][0][1], -np.percentile([h[feet][:, 2].min() for h in H], 30) + .10 * S])
    def raw(s, f):
        P, Q = [], []
        for j in range(len(s.names)):
            p, r = s.off[j] * s.k[j], np.eye(3)
            if s.chan[j]:
                a, c = s.chan[j]
                for q, ch in enumerate(c):
                    if ch[1:] == "pos": p = p.copy(); p["XYZ".index(ch[0])] = f[a + q] * M
                    else: r = r @ rot(ch[0], f[a + q])
            if s.par[j] >= 0: p = P[s.par[j]] + Q[s.par[j]] @ p; r = Q[s.par[j]] @ r
            P.append(p); Q.append(r)
        return np.array(P), np.array(Q)
    def at(s, t):
        u = np.clip(t / SLOW * 120, 0, len(s.mo) - 1.001); i = int(u); (P, Q), (p, q) = s.raw(s.mo[i]), s.raw(s.mo[i + 1]); w = u - i; P = P * (1 - w) + p * w; U, _, V = np.linalg.svd(Q * (1 - w) + q * w); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); R = s.turn @ C; return P @ R.T * S + s.lift, R @ (U @ V)
# from which joint to which, how thick at each end (metres on somebody ordinary), and how far towards the next one it goes
LIMBS = [("Hips", "Spine", .185, .175), ("Spine", "Spine1", .175, .20), ("Spine1", "Neck1", .20, .11), ("LeftShoulder", "LeftArm", .13, .11), ("RightShoulder", "RightArm", .13, .11), ("Neck1", "Head", .075, .11), ("Head", "Head_", .15, .150), *[(a + b, a + c, r, q) for a in ("Left", "Right") for b, c, r, q in (("UpLeg", "Leg", .115, .085), ("Leg", "Foot", .085, .06), ("Foot", "ToeBase", .065, .06), ("ToeBase", "ToeBase_", .06, .045), ("Arm", "ForeArm", .075, .06), ("ForeArm", "Hand", .06, .05), ("Hand", "HandIndex1_", .05, .035))], ("LeftUpLeg", "RightUpLeg", .14, .14), ("LeftArm", "RightArm", .12, .12)]


# ---- what hangs where
def dressed(w, seed=3):
    """-> the pieces: what it is, which limb it is pegged to, how far along, which way round, how big, and a number from 0 at his feet to 1 on his head that the colours are chosen by"""
    q = np.random.default_rng(seed); P, Q = w.at(0); ix = w.names.index; out = []
    def rows(limb, kinds, gap, round_, k=1., a=0., b=1., arc=(0, 1), lay=0.):
        i, j, ra, rb = LIMBS[limb]; L = np.linalg.norm(P[ix(j)] - P[ix(i)]); n = max(1, int(round(L * (b - a) / gap)))
        for r in range(n):
            u = a + (b - a) * (r + .5) / n; R = (ra + (rb - ra) * u) * S; m = max(2, int(round(2 * math.pi * R * (arc[1] - arc[0]) / round_)))
            for c in range(m): kd = kinds[int(q.integers(len(kinds)))]; out.append(dict(kind=kd, limb=limb, u=float(np.clip(u + q.normal(0, .12) / n, 0, 1)), th=2 * math.pi * (arc[0] + (arc[1] - arc[0]) * (c + .5 * (r % 2) + q.normal(0, .12)) / m), k=k * q.uniform(.92, 1.12), lay=lay + r * .012))
    A = {n: i for i, (a, b, *_) in enumerate(LIMBS) for n in [a + ">" + b]}
    for s in ("Left", "Right"):
        rows(A[f"{s}Foot>{s}ToeBase"], ["towel", "pillow", "towel", "shorts"], .5, .55, 1.1); rows(A[f"{s}ToeBase>{s}ToeBase_"], ["sock", "pillow", "towel"], .4, .5, 1.)
        rows(A[f"{s}Leg>{s}Foot"], ["trousers", "towel", "skirt", "shorts", "trousers", "scarf"], .5, .62, 1.25); rows(A[f"{s}UpLeg>{s}Leg"], ["trousers", "skirt", "dress", "trousers"], .62, .72, 1.45)
        rows(A[f"{s}Arm>{s}ForeArm"], ["shirt", "tee", "towel", "vest"], .5, .58, 1.2); rows(A[f"{s}ForeArm>{s}Hand"], ["shirt", "tee", "stocking", "towel", "scarf"], .42, .5, 1.1); rows(A[f"{s}Hand>{s}HandIndex1_"], ["stocking", "sock", "stocking"], .24, .24, 1.35)
        rows(A[f"{s}Shoulder>{s}Arm"], ["shirt", "tee", "dress"], .6, .7, 1.45)
    rows(A["Hips>Spine"], ["dress", "skirt", "shirt", "trousers"], .55, .75, 1.55); rows(A["Spine>Spine1"], ["dress", "shirt", "shirt", "tee"], .55, .75, 1.5); rows(A["Spine1>Neck1"], ["shirt", "dress", "tee"], .5, .62, 1.35)
    rows(A["LeftUpLeg>RightUpLeg"], ["skirt", "dress"], .6, .8, 1.5); rows(A["Neck1>Head"], ["scarf", "pillow", "tee"], .32, .5, 1.); rows(A["Head>Head_"], ["pillow", "vest", "pillow", "tee", "romper"], .30, .5, 1.05)
    # sheets off his shoulders, and two off his hips
    for limb, u, th, k in ((A["LeftShoulder>LeftArm"], .6, None, 1.15), (A["RightShoulder>RightArm"], .6, None, 1.15), (A["Spine1>Neck1"], .35, 0., 1.3), (A["Spine1>Neck1"], .1, .55, 1.1), (A["Spine1>Neck1"], .1, -.55, 1.1), (A["Hips>Spine"], .5, .5, 1.1), (A["Hips>Spine"], .5, -.5, 1.1)): out.append(dict(kind="sheet", limb=limb, u=u, th=("back", th or 0.), k=k, lay=.10))
    for i, (x, y, z, k) in enumerate(((0, -1, .5, 1.5), (.7, -.8, .6, 1.4), (-.7, -.8, .6, 1.4), (0, -.7, 1.6, 1.7), (.8, -.2, 1.3, 1.6), (-.8, -.2, 1.3, 1.6), (0, .4, 1.6, 1.8), (.5, .7, 1.2, 1.7), (-.5, .7, 1.2, 1.7))): out.append(dict(kind=("towel", "pillow", "vest")[i % 3] if i < 3 else "towel", limb=A["Head>Head_"], u=1., th=("at", (x, y, z)), k=k, lay=.04 + .006 * i))
    for s in ("Left", "Right"):
        o = 1 if s == "Left" else -1  # his shoulders, over the top
        for i, (x, y, z) in enumerate(((.9, -.5, .5), (.3, -.9, .8), (.9, .4, .6), (.2, -.2, 1.5), (.6, -.1, 1.2), (-.3, -.5, 1.4))): out.append(dict(kind=("shirt", "tee", "dress")[i % 3], limb=A[f"{s}Shoulder>{s}Arm"], u=1., th=("at", (o * x, y, z)), k=1.5, lay=.05 + .01 * i))
    for s, seed, long, o, v in (("Left", 4, 9.5, .10, .1), ("Right", 7, 11., -.06, .2), ("Right", 12, 7.5, .16, .9)): out.append(dict(kind="line", seed=seed, long=long, out=o, limb=A[f"{s}Shoulder>{s}Arm"], u=v, th=("at", (0, .8, 1.)), k=1., lay=.25))
    return out


# ---- cloth
@nb.njit(fastmath=True, inline="always")
def noise(x, y, z, t):
    return math.sin(.9 * x + 1.3 * t) * math.cos(.7 * y - .9 * t) + .6 * math.sin(2.1 * y + 1.7 * z + 2.3 * t) + .45 * math.sin(3.7 * x - 2.9 * z + 3.9 * t) * math.cos(3.1 * y + 2.7 * t)
@nb.njit(fastmath=True, parallel=True, cache=True)
def step(X, V, W, im, area, go, E, L, eo, D, K, do, T, to, pin, po, A0, A1, B0, B1, CA0, CA1, CB0, CB1, CR0, CR1, lay, wind, t, dt, n):
    """n small steps. Each garment is worked out on its own, so they can all be done at once. im: 0 for a peg. A, B: where the pegs are at the start and the end; C: the limbs"""
    G = len(go) - 1; nc = len(CR0)
    for g in nb.prange(G):
        a, b = go[g], go[g + 1]; O = np.empty((b - a, 3), np.float32); F = np.empty((b - a, 3), np.float32)
        for s in range(n):
            u = (s + 1) / n; tt = t + s * dt; F[:] = 0
            for k in range(to[g], to[g + 1]):
                i, j, l = T[k]; ux, uy, uz = X[j, 0] - X[i, 0], X[j, 1] - X[i, 1], X[j, 2] - X[i, 2]; vx, vy, vz = X[l, 0] - X[i, 0], X[l, 1] - X[i, 1], X[l, 2] - X[i, 2]; nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; ar = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
                cx, cy, cz = X[i, 0], X[i, 1], X[i, 2]; gs = noise(cx * .55, cy * .55, cz * .55, tt * 1.1); g2 = noise(cy * 1.1 + 5, cz * 1.1, cx * 1.1, tt * 1.7); wx = wind[0] * (1 + .42 * gs) + .55 * g2; wy = wind[1] * (1 + .42 * gs) - .5 * gs; wz = wind[2] + .75 * g2
                rx, ry, rz = wx - (V[i, 0] + V[j, 0] + V[l, 0]) / 3, wy - (V[i, 1] + V[j, 1] + V[l, 1]) / 3, wz - (V[i, 2] + V[j, 2] + V[l, 2]) / 3; q = (rx * nx + ry * ny + rz * nz) / ar; f = .5 * 1.2 * q * abs(q) * .55 + .35  # and a little air inside, to fill it
                f = f * .5 / 3; fx, fy, fz = f * nx, f * ny, f * nz
                for m in (i, j, l): F[m - a, 0] += fx; F[m - a, 1] += fy; F[m - a, 2] += fz
            for i in range(a, b):
                O[i - a] = X[i]
                if im[i] == 0: continue
                V[i, 0] += dt * F[i - a, 0] * im[i]; V[i, 1] += dt * F[i - a, 1] * im[i]; V[i, 2] += dt * (F[i - a, 2] * im[i] - 9.8); d = 1 - .6 * dt
                for c in range(3): V[i, c] *= d; X[i, c] += dt * V[i, c]
            for k in range(po[g], po[g + 1]):
                i = pin[k]
                for c in range(3): X[i, c] = (A0[k, c] * (1 - u) + A1[k, c] * u)
            for it in range(2):
                for Z, R, z0, z1, al in ((E, L, eo[g], eo[g + 1], 2e-7), (D, K, do[g], do[g + 1], 9e-3)):
                    al = al / (dt * dt)
                    for k in range(z0, z1):
                        i, j = Z[k]; w = im[i] + im[j]
                        if w == 0: continue
                        dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; l = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; h = -(l - R[k]) / (w + al) / l; p, r = h * im[i], h * im[j]; X[i, 0] += p * dx; X[i, 1] += p * dy; X[i, 2] += p * dz; X[j, 0] -= r * dx; X[j, 1] -= r * dy; X[j, 2] -= r * dz
            for i in range(a, b):
                if im[i] == 0: continue
                hit = 0.; bx = by = bz = 0.
                for c in range(nc):
                    p0, p1, p2 = CA0[c, 0] * (1 - u) + CA1[c, 0] * u, CA0[c, 1] * (1 - u) + CA1[c, 1] * u, CA0[c, 2] * (1 - u) + CA1[c, 2] * u; q0, q1, q2 = CB0[c, 0] * (1 - u) + CB1[c, 0] * u - p0, CB0[c, 1] * (1 - u) + CB1[c, 1] * u - p1, CB0[c, 2] * (1 - u) + CB1[c, 2] * u - p2
                    d0, d1, d2 = X[i, 0] - p0, X[i, 1] - p1, X[i, 2] - p2; h = (d0 * q0 + d1 * q1 + d2 * q2) / (q0 * q0 + q1 * q1 + q2 * q2 + 1e-9); h = 0. if h < 0 else 1. if h > 1 else h; d0 -= h * q0; d1 -= h * q1; d2 -= h * q2; r = CR0[c] + (CR1[c] - CR0[c]) * h + lay[g]; l2 = d0 * d0 + d1 * d1 + d2 * d2
                    if l2 < r * r: l = math.sqrt(l2) + 1e-9; k = (r - l) / l; X[i, 0] += k * d0; X[i, 1] += k * d1; X[i, 2] += k * d2; hit = 1.; bx = (CA1[c, 0] - CA0[c, 0]) * (1 - h) + (CB1[c, 0] - CB0[c, 0]) * h; by = (CA1[c, 1] - CA0[c, 1]) * (1 - h) + (CB1[c, 1] - CB0[c, 1]) * h; bz = (CA1[c, 2] - CA0[c, 2]) * (1 - h) + (CB1[c, 2] - CB0[c, 2]) * h
                if X[i, 2] < .02: X[i, 2] = .02; hit = 1.; bx = by = bz = 0.
                for c in range(3): V[i, c] = (X[i, c] - O[i - a, c]) / dt
                if hit: T_ = n * dt; V[i, 0] += .25 * (bx / T_ - V[i, 0]); V[i, 1] += .25 * (by / T_ - V[i, 1]); V[i, 2] += .25 * (bz / T_ - V[i, 2])
                sp = V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2
                if sp > 900: q = 30 / math.sqrt(sp); V[i, 0] *= q; V[i, 1] *= q; V[i, 2] *= q
            for k in range(po[g], po[g + 1]): i = pin[k]; V[i, 0] = (A1[k, 0] - A0[k, 0]) / (n * dt); V[i, 1] = (A1[k, 1] - A0[k, 1]) / (n * dt); V[i, 2] = (A1[k, 2] - A0[k, 2]) / (n * dt)


def strung(seed, long, h):
    """a whole washing line, torn off at one end, with everything still pegged to it. Along x; -> a piece like the others, and where each garment on it begins"""
    q = np.random.default_rng(seed); st = .14; n = int(long / st) + 1; X = [np.c_[np.arange(n) * st, np.zeros(n), np.zeros(n)]]; E = [np.c_[np.arange(n - 1), np.arange(1, n)]]; L = [np.full(n - 1, st)]; D = [np.c_[np.arange(n - 2), np.arange(2, n)]]; K = [np.full(n - 2, 2 * st)]; T, uv, side, mark, kinds = [], [np.zeros((n, 2))], [np.zeros(n)], [], []; at = .9; m = n; last = None
    while at < long - .5:
        kd = [k for k in ("shirt", "trousers", "dress", "tee", "sock", "sock", "pants", "vest", "skirt", "romper", "shorts") if k != last][int(q.integers(9))]; last = kd; p = piece(kd, h, 1.25); mid = p["X"][p["pin"]].mean(0); w = np.ptp(p["X"][p["pin"]][:, 0]); at += np.ptp(p["X"][:, 0]) * .38 if kd not in ("shirt", "tee") else .42
        if at > long - .3: break
        f = p["X"] - mid; X.append(np.c_[at + f[:, 0], p["side"] * .02, f[:, 1]]); E.append(p["E"] + m); L.append(p["L"]); D.append(p["D"] + m); K.append(p["K"]); mark.append(sum(len(t) for t in T)); kinds.append(kd); T.append(p["T"] + m); uv.append(p["X"]); side.append(p["side"])
        for i in p["pin"]: j = int(np.clip(round((at + f[i, 0]) / st), 0, n - 1)); E.append([[m + i, j]]); L.append([.03])
        m += len(f); at += np.ptp(p["X"][:, 0]) * .38 + .12 if kd not in ("shirt", "tee") else .5
    c = np.concatenate; return dict(X3=c(X), X=c(uv), side=c(side), T=c(T).astype(np.int32), E=c(E).astype(np.int32), L=c(L).astype(np.float32), D=c(D).astype(np.int32), K=c(K).astype(np.float32), pin=np.array([0, 1], np.int32), mark=mark, kinds=kinds, rope=n)


class Wash:
    """all the garments in one heap, and the pegs that hold them to him"""
    def __init__(s, w, items, h=.06):
        s.w, s.items = w, items; X, E, L, D, K, T, uv, side, pin, loc = [], [], [], [], [], [], [], [], [], []; s.go, s.eo, s.do, s.to, s.po = [[0] for _ in range(5)]; P, Q = w.at(0); ix = w.names.index; s.limbs = [(ix(a), ix(b)) for a, b, *_ in LIMBS]; s.R0, s.R1 = (np.array([l[i] for l in LIMBS]) * S for i in (2, 3)); n = 0; s.bone = []
        s.co, s.ck, s.cr, s.ropes = [0], [], [], []
        for it in items:
            line = it["kind"] == "line"; p = strung(it["seed"], it["long"], h) if line else piece(it["kind"], h, round(it["k"] * 12) / 12); i, j = s.limbs[it["limb"]]; ax = P[j] - P[i]; ln = np.linalg.norm(ax); ax = ax / ln; up = np.array([0, 0, 1.]); e = np.array([1., 0, 0]) if abs(ax[2]) > .5 else np.array([0, 0, 1.]); e = e - ax * (e @ ax); e /= np.linalg.norm(e); f = np.cross(ax, e); r = s.R0[it["limb"]] + (s.R1[it["limb"]] - s.R0[it["limb"]]) * it["u"] + it["lay"] + .02
            nrm = e * math.cos(it["th"]) + f * math.sin(it["th"]) if not isinstance(it["th"], tuple) else np.array([math.sin(it["th"][1]), math.cos(it["th"][1]), .15]) if it["th"][0] == "back" else np.array(it["th"][1], float); nrm = nrm / np.linalg.norm(nrm); it["rest"] = float((P[i] + ax * ln * it["u"])[2] / P[:, 2].max()); tan = np.cross(up, nrm); tan = tan / np.linalg.norm(tan) if np.linalg.norm(tan) > .2 else np.cross(ax, nrm); tan = np.array(tan); c = P[i] + ax * ln * it["u"] + nrm * r; mid = p["X"][p["pin"]].mean(0); fl = p["X"] - mid; bend = np.abs(fl[:, 0]) ** 2 / (2 * max(r, .3)); x = c + fl[:, :1] * tan + fl[:, 1:] * up + nrm * (p["side"][:, None] * .012 + .03) - nrm * np.minimum(bend, .25)[:, None]
            if line: a = p["X3"]; back = np.array([it["out"], 1., .18]); back /= np.linalg.norm(back); x = c + a[:, :1] * back + a[:, 2:] * up + a[:, 1:2] * np.array([1., 0, 0]); s.ropes.append((n, p["rope"]))
            for m_, kd in (zip(p["mark"], p["kinds"]) if line else [(0, it["kind"])]): s.co.append(s.to[-1] + m_); s.ck.append(kd); s.cr.append(it["rest"] if not line else -1.)
            X.append(x); E.append(p["E"] + n); L.append(p["L"]); D.append(p["D"] + n); K.append(p["K"]); T.append(p["T"] + n); uv.append(p["X"]); side.append(p["side"]); pin.append(p["pin"] + n); loc.append(((x[p["pin"]] - P[i]) @ Q[i], np.full(len(p["pin"]), i))); n += len(x)
            for o, v in ((s.go, len(x)), (s.eo, len(p["E"])), (s.do, len(p["D"])), (s.to, len(p["T"])), (s.po, len(p["pin"]))): o.append(o[-1] + v)
        c = lambda a, t=np.float32: np.concatenate(a).astype(t); s.X, s.E, s.L, s.D, s.K, s.T, s.uv, s.side, s.pin = c(X), c(E, np.int32), c(L), c(D, np.int32), c(K), c(T, np.int32), c(uv), c(side), c(pin, np.int32); s.loc = np.concatenate([a for a, _ in loc]); s.bone = np.concatenate([b for _, b in loc]); s.go, s.eo, s.do, s.to, s.po = (np.array(o, np.int32) for o in (s.go, s.eo, s.do, s.to, s.po)); s.V = np.zeros_like(s.X); s.lay = np.array([i["lay"] for i in items], np.float32)
        s.co = np.array(s.co[1:] + [len(s.T)]); u, v = s.X[s.T[:, 1]] - s.X[s.T[:, 0]], s.X[s.T[:, 2]] - s.X[s.T[:, 0]]; ar = np.linalg.norm(np.cross(u, v), axis=1) / 2; m = np.bincount(s.T.ravel(), np.repeat(ar / 3, 3), minlength=len(s.X)) * .17 + 1e-5; m[[i for a, k in s.ropes for i in range(a, a + k)]] = .012; s.im = (1 / m).astype(np.float32); s.im[s.pin] = 0; s.now = s.where(0.)
    def where(s, t): P, Q = s.w.at(t); return (np.einsum("nij,nj->ni", Q[s.bone], s.loc) + P[s.bone]).astype(np.float32), P[[a for a, _ in s.limbs]].astype(np.float32), P[[b for _, b in s.limbs]].astype(np.float32)
    def go_to(s, t, clock, wind, dt=1 / FPS, n=14):
        new = s.where(t); (A0, C0, D0), (A1, C1, D1) = s.now, new; step(s.X, s.V, 0., s.im, 0., s.go, s.E, s.L, s.eo, s.D, s.K, s.do, s.T, s.to, s.pin, s.po, A0, A1, A0, A1, C0, C1, D0, D1, s.R0.astype(np.float32), s.R1.astype(np.float32), s.lay, np.array(wind, np.float32), clock, dt / n, n); s.now = new


if __name__ == "__main__":
    take, secs = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 6.; nb.set_num_threads(8); t0 = time.time(); w = Walk("08_11"); items = dressed(w); s = Wash(w, items); print("pieces", len(items), "points", len(s.X), "triangles", len(s.T), "walk", round(w.long, 1), "s", flush=True); clock = 0.; F, C = [], []; wind = (1.0, 1.7, .25)
    for k in range(36): s.go_to(0., clock, wind); clock += 1 / FPS
    print("settled", round(time.time() - t0, 1), "s", flush=True); t = 0.; v = 0.
    for k in range(int(secs * FPS)): v = min(1., v + 1 / 14); t += v / FPS; s.go_to(t, clock, wind); clock += 1 / FPS; F.append(np.round(s.X / 40 * 32767).clip(-32767, 32767).astype(np.int16)); C.append(np.r_[s.now[1], s.now[2]])
    print("walked", round(time.time() - t0, 1), "s, moved at most", np.abs(np.diff(np.array(F[-3:]).astype(float), axis=0)).max() * 40 / 32767, flush=True)
    np.savez(HERE / f"out/{take}.npz", X=np.array(F), C=np.array(C, np.float32), R=np.r_[s.R0, s.R1], T=s.T, uv=s.uv, side=s.side, go=s.go, to=s.co, kind=s.ck, rest=s.cr, ropes=np.array(s.ropes))
