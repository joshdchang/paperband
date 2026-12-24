"""Hair, cloth and skin as strokes. Every body gets the same number of strokes, laid the way its hair grows, each remembering where it stands and what it moves with.   python fur.py N -> out/line/*.npz (everybody in the line)"""
import numpy as np, math, os, sys, body, cv2
from numba import njit, prange
from sculpt import one, noise
STUFF = dict(skin=0, hair=1, cloth=2)


smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


@njit(parallel=True, cache=True)
def near(V, K, M, P, C, R, flow, fur, part, stuff, h):
    """at each point: which way the hair lies, how long it is, and how much it goes with the neck, head, each ear, the tail"""
    n = len(V); W = np.zeros((n, 3)); L = np.zeros(n); G = np.zeros((n, 6)); N = len(K)
    for i in prange(n):
        s = 1e-12; x, y, z = V[i]
        for j in range(N):
            if M[j] != stuff: continue
            if math.sqrt((C[j, 0] - x) ** 2 + (C[j, 1] - y) ** 2 + (C[j, 2] - z) ** 2) - R[j] > 6 * h: continue
            d = one(K[j], P[j], x, y, z); w = math.exp(-max(d, 0.) / h); s += w; p = part[j]; q = math.sqrt(flow[j, 0] ** 2 + flow[j, 1] ** 2 + flow[j, 2] ** 2) + 1e-9
            for a in range(3): W[i, a] += w * flow[j, a] / q
            L[i] += w * fur[j]
            if 1 <= p < 5: G[i, int(p) - 1] += w
            if p >= 10: G[i, 4] += w; G[i, 5] += w * (p - 10)
        for a in range(3): W[i, a] /= s
        L[i] /= s
        for a in range(6): G[i, a] /= s
    return W, L, G


@njit(parallel=True, cache=True)
def dist(V, K, M, P, C, R, k, stuff):
    """how far each point is from one stuff, less than nothing if inside it"""
    out = np.full(len(V), 1e3)
    for i in prange(len(V)):
        for j in range(len(K)):
            if M[j] != stuff or math.sqrt((C[j, 0] - V[i, 0]) ** 2 + (C[j, 1] - V[i, 1]) ** 2 + (C[j, 2] - V[i, 2]) ** 2) - R[j] > .3: continue
            v = one(K[j], P[j], V[i, 0], V[i, 1], V[i, 2]); h = max(k[j] - abs(out[i] - v), 0.) / k[j]; out[i] = min(out[i], v) - h * h * k[j] * .25
    return out


def dress(B, count=42000, seed=0, h=None):
    """the body as drawn: mesh and strokes"""
    q = B.q; M = B.solid(h); K, Ms, _, O, P, C, R = B.L.pack(); flow, fur, part = np.array(B.flow), np.array(B.fur), np.array(B.part); g = np.random.default_rng(seed); VV, NN, FF, GG, SS, AA = [], [], [], [], [], []; todo = []; off = 0
    for name, (V, F) in M.items():
        V = V.astype(float); T = V[F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); vn = np.zeros_like(V); [np.add.at(vn, F[:, k], fn) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-15
        if (vn * (V - V.mean(0))).sum() < 0: vn = -vn; fn = -fn
        W, L, G = near(V, K, Ms, P, C, R, flow, fur, part, B.L.names.index(name), .035 * q.U); ar = np.linalg.norm(fn, axis=1) / 2
        VV.append(V); NN.append(vn); FF.append(F + off); GG.append(G); SS.append(np.full(len(V), STUFF[name])); off += len(V); todo.append((name, V, F, vn, W, L, G, ar))
    if "cloth" in M or "hair" in M:  # nothing shows through what is worn over it
        for a in range(len(todo)):
            name, V, F, vn, W, L, G, ar = todo[a]; hid = np.zeros(len(V), bool); gone = np.zeros(len(V), bool)
            for over in dict(skin=("cloth", "hair"), cloth=("hair",), hair=())[name]:
                if over in M:
                    e = dist(V, K, Ms, P, C, R, np.maximum(B.L.pack()[2], 1e-6), B.L.names.index(over)); hid |= (e < (.006 + .016 * min(1, max(0, (q.cloth - .10) / .45))) * q.U) & (V[:, 2] > B.folds[1] + .05 * q.U) if over == "cloth" else e < -.012 * q.U
                    if over == "cloth": gone = (e < -.001 * q.U) & (V[:, 2] > B.folds[1] + .05 * q.U)
            if name == "skin": FF[a] = FF[a][~gone[F].any(1)]
            ar[hid[F].all(1)] = 0
    # how many strokes go where: by area, more on heads, fewer on the side nobody sees
    tot = sum((a[-1]).sum() for a in todo); out = []
    for name, V, F, vn, W, L, G, ar in todo:
        cen = V[F].mean(1); fnn = vn[F].mean(1); w = ar * (1 + 1.3 * G[F, 1].mean(1)) * np.where(fnn[:, 1] > .55, .35, 1.) * dict(skin=1, hair=2.2, cloth=1.1)[name]; n = int(count * ar.sum() / tot * dict(skin=1, hair=1.8, cloth=1.1)[name]); t = g.choice(len(F), n, p=w / w.sum()); a, b = g.random((2, n)); fl = a + b > 1; a[fl], b[fl] = 1 - a[fl], 1 - b[fl]; bc = np.stack([1 - a - b, a, b], 1)
        mix = lambda A: (A[F[t]] * bc.reshape(n, 3, *[1] * (A.ndim - 1))).sum(1); p, nn, d, l, gg = mix(V), mix(vn), mix(W), mix(L), mix(G); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
        d += .16 * np.stack([noise(p / q.U, 5, 3 + k + q.seed, 2) for k in range(3)], 1) + g.normal(0, .10 if name != "cloth" else .03, (n, 3)); d -= nn * (d * nn).sum(1)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        bald = smooth(.016, .004, l / q.U); lift = dict(skin=.42, hair=.13, cloth=.022)[name] * g.uniform(.6, 1.4, n) * (1 - .96 * bald); l = np.maximum(l * (1 + .5 * (name == "cloth")), np.where(bald > .5, .007, .022) * q.U) * np.exp(g.normal(0, .28, n)); clump = noise(p / q.U, 16, 11 + q.seed, 1); l *= 1 + .25 * clump; pat = noise(p / q.U, 1.6, 40, 2) * .5 + clump * .5
        out.append(np.c_[p, nn, d, l, lift, g.random(n), pat, np.full(n, STUFF[name]), gg])
    S = np.concatenate(out).astype(np.float32); return dict(V=np.concatenate(VV).astype(np.float32), N=np.concatenate(NN).astype(np.float32), F=np.concatenate(FF).astype(np.int32), G=np.concatenate(GG).astype(np.float32), T=np.concatenate(SS).astype(np.int8), S=S, neck=B.neck, head=B.head, U=q.U, tone=q.tone, top=max(v[0][:, 2].max() for v in M.values()), face=q.face)


# ---- the row: who stands where, and where their hands meet
def row(n):
    """u, place along the beach, and where the hands of each two meet. Everybody is the same small step from the next. The n-th is the girl again: the line is a circle"""
    v = np.linspace(.036, 1, 1200); A = [body.at(z) for z in v]; w = dict(hip=1.1, lean=1 / 40., arch=2., hw=2., sh=3., nk=2., hr=6., sl=4., eh=1., er=5., flop=1., hold=.9, tl=.7, tfur=3., fur=6., hair=.5, hem=.5, cloth=.7, tone=1.5, face=.6); step = np.sqrt(sum((np.diff([a[k] for a in A]) * c) ** 2 for k, c in w.items()) + (np.diff(np.log([a.U for a in A])) * 1.6) ** 2 + 1e-7) * np.interp(v[1:], [.036, .12, .20, .24], [2.6, 2.2, 1.7, 1.]); L = np.r_[0, np.cumsum(cv2.GaussianBlur(step.reshape(1, -1), (0, 0), 30)[0])]
    half = n // 2; mid = np.interp(.5, v, L); u = np.r_[0, np.interp(np.r_[np.linspace(0, mid, half), np.linspace(mid, L[-1], n - half)[1:]], L, v)]; Q = [body.at(z, i) for i, z in enumerate(u)]; g = np.random.default_rng(4)
    for k, c in ((1, .66), (2, .88)):  # the one they all come from has two daughters
        for i in (half - k, half + k): Q[i]["U"] = Q[half].U * c; Q[i]["hr"] *= 1 + (1 - c) * .4; Q[i]["er"] *= 1 + (1 - c) * .4
    x = [0.]
    for a, b in zip(Q[:-1], Q[1:]): x.append(x[-1] + (a.gap * a.U + b.gap * b.U) / 2 * (1 + .02 * g.normal()))
    x = np.array(x); y = np.array([g.normal() * .045 * q.U for q in Q]); y[0] = y[-1] = 0; J = []
    for i in range(n - 1): z = (Q[i].jz * Q[i].U + Q[i + 1].jz * Q[i + 1].U) / 2; J.append(np.array([(x[i] + x[i + 1]) / 2, (y[i] + y[i + 1]) / 2 + .02 * Q[i].U, z if i else Q[0].U * 1.92]))
    hd = body.Body(Q[-1]).head; J.append(np.array([x[-1] + hd[0] + .035, hd[1] - .075, hd[2] + Q[-1].hr * Q[-1].U + .030])); return u, Q, x, y, J, x[-1] + .33
def make(i, n, where="out/line"):
    u, Q, x, y, J, end = row(n); q = Q[i]; me = np.array([x[i], y[i], 0.]); left = J[i - 1] - me if i else J[-1] - (end, 0, 0); right = J[i] - me if i < n - 1 else None
    B = body.Body(q, left, right); d = dress(B, 78000 if i < 4 or i > n - 4 else 60000 if u[i] < .2 else 42000, i, (.0042 if i < 4 else .0050) if i < 4 or i == n - 1 else .0075 if u[i] < .2 else None); d["at"] = me; d["u"] = u[i]; np.savez(f"{where}/{i:03d}.npz", **d)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
    n = int(sys.argv[1]); who = [int(v) for v in sys.argv[2:]] or range(n); os.makedirs("out/line", exist_ok=True)
    if len(who) == n: make(0, n)
    with ProcessPoolExecutor(8, mp_context=mp.get_context("spawn")) as ex: list(ex.map(make, who, [n] * len(who)))
    u, Q, x, y, J, end = row(n); s = abs(np.diff(np.log([q.U for q in Q]))); s[0] = 0; s[n // 2 - 3:n // 2 + 3] = 0; print(n, "in the line,", round(end, 2), "m; biggest step in size between two neighbours, children apart:", s.max().round(3), "the usual one", np.median(s).round(3))
