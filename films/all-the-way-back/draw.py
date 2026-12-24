"""One picture of the walk.   python draw.py [w=1280] P ...   -> out/try/*.jpg; P is how far along the line we are, 0 (the girl) to 1 (the girl again)
Everybody is drawn hair by hair, the far ones first, with the light behind them. Nothing here is a photograph of light: a hair burns if the sun could reach it from the other side."""
import numpy as np, cv2, math, sys, os, functools, time
from numba import njit, prange
import fur
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

# ---- the light, by how far along the line: evening, night in the middle, morning
#       u     sky at the edge of the sea | a hand above it   | overhead          | sun or moon colour, how strong | how high it stands (in picture heights) | stars
LIGHT = [(0.00, (1.00, .46, .13), (.62, .20, .15), (.115, .070, .120), (1.00, .56, .20), 1.00, .075, 0.),
         (0.10, (1.00, .36, .11), (.52, .13, .15), (.085, .050, .110), (1.00, .44, .15), 1.00, .030, 0.),
         (0.20, (.80, .19, .14), (.32, .075, .15), (.050, .032, .090), (1.00, .30, .15), .85, -.03, .05),
         (0.30, (.30, .10, .19), (.11, .050, .14), (.022, .022, .062), (.80, .38, .52), .55, -.16, .45),
         (0.39, (.070, .085, .19), (.030, .040, .105), (.010, .013, .038), (.50, .62, 1.0), .62, .60, 1.),
         (0.50, (.072, .110, .20), (.026, .044, .100), (.008, .012, .032), (.62, .76, 1.0), .80, .37, 1.),
         (0.61, (.075, .100, .20), (.030, .046, .110), (.010, .015, .040), (.52, .66, 1.0), .62, .60, 1.),
         (0.70, (.32, .17, .22), (.10, .080, .17), (.022, .030, .072), (.95, .52, .52), .55, -.16, .45),
         (0.80, (.92, .36, .20), (.38, .16, .20), (.055, .050, .110), (1.00, .42, .22), .85, -.03, .05),
         (0.90, (1.00, .47, .17), (.58, .22, .18), (.095, .070, .130), (1.00, .52, .20), 1.00, .030, 0.),
         (1.00, (1.00, .46, .13), (.62, .20, .15), (.115, .070, .120), (1.00, .56, .20), 1.00, .075, 0.)]
def light(u):
    """the sun goes down and comes up in the same place; in between the moon climbs over from the right and goes down on the left"""
    k = [l[0] for l in LIGHT]; g = lambda i: np.array([np.interp(u, k, [np.ravel(l[i])[c] for l in LIGHT]) for c in range(np.size(LIGHT[0][i]))]); m = float(smooth(.27, .36, u) * (1 - smooth(.64, .73, u))); return dict(low=g(1), mid=g(2), high=g(3), sun=g(4), power=float(g(5)[0]), stars=float(g(7)[0]), moon=m, sunup=float(np.interp(u, [0, .10, .20, .28, .72, .80, .90, 1], [.075, .030, -.03, -.2, -.2, -.03, .030, .075])), moonup=float(np.interp(u, [.25, .31, .40, .5, .60, .69, .75], [-.12, .05, .27, .37, .27, .05, -.12])), moonx=float(np.interp(u, [.25, .5, .75], [.83, .36, .10])))


@njit(parallel=True, cache=True)
def tris(X, Y, D, F, C, Z, I):
    H, W = Z.shape; B = 24
    for b in prange(B):
        y0 = H * b // B; y1 = H * (b + 1) // B
        for f in range(len(F)):
            i, j, k = F[f]; ay, by, cy = Y[i], Y[j], Y[k]; lo = min(ay, by, cy); hi = max(ay, by, cy)
            if hi < y0 or lo > y1: continue
            ax, bx, cx = X[i], X[j], X[k]; l = min(ax, bx, cx); r = max(ax, bx, cx)
            if r < 0 or l > W: continue
            A = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(A) < 1e-9: continue
            for y in range(max(int(lo), y0), min(int(hi) + 2, y1)):
                for x in range(max(int(l), 0), min(int(r) + 2, W)):
                    u = ((bx - x) * (cy - y) - (by - y) * (cx - x)) / A; v = ((cx - x) * (ay - y) - (cy - y) * (ax - x)) / A; w = 1 - u - v
                    if u < -.02 or v < -.02 or w < -.02: continue
                    z = u * D[i] + v * D[j] + w * D[k]
                    if z < Z[y, x]:
                        Z[y, x] = z
                        for c in range(3): I[y, x, c] = u * C[i, c] + v * C[j, c] + w * C[k, c]


@njit(parallel=True, cache=True)
def strokes(P, Q, w0, a0, Z, I, order):
    """P: (n, k, 3) places on the picture and distance; Q: (n, 2, 3) colour at the root and at the tip; thinner towards the tip"""
    H, W = Z.shape; B = 48; K = P.shape[1]
    for b in prange(B):
        y0 = H * b // B; y1 = H * (b + 1) // B
        for o in range(len(order)):
            i = order[o]; lo = 1e9; hi = -1e9
            for k in range(K): lo = min(lo, P[i, k, 1]); hi = max(hi, P[i, k, 1])
            if hi < y0 - 2 or lo > y1 + 2: continue
            for k in range(K - 1):
                ax, ay, az = P[i, k]; bx, by, bz = P[i, k + 1]; t0 = k / (K - 1.); dt = 1 / (K - 1.); wa = w0[i] * (1 - .75 * t0); r = wa + 1
                l = max(int(min(ax, bx) - r), 0); h = min(int(max(ax, bx) + r) + 1, W - 1); m = max(int(min(ay, by) - r), y0); n = min(int(max(ay, by) + r) + 1, y1 - 1)
                if l > h or m > n: continue
                dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy + 1e-9
                for y in range(m, n + 1):
                    for x in range(l, h + 1):
                        s = ((x - ax) * dx + (y - ay) * dy) / q
                        if (s < 0 and k > 0) or s > 1.0001 and k < K - 2: continue
                        s = min(max(s, 0.), 1.); e = math.sqrt((x - ax - s * dx) ** 2 + (y - ay - s * dy) ** 2); t = t0 + s * dt; ww = w0[i] * (1 - .75 * t); c = min(max(ww * .5 + .5 - e, 0.), 1.) * min(1., ww * 1.3 + .2)
                        if c <= 0 or az + s * (bz - az) > Z[y, x]: continue
                        a = c * a0[i] * (1 - .5 * t * t)
                        for j in range(3): I[y, x, j] = I[y, x, j] * (1 - a) + (Q[i, 0, j] * (1 - t) + Q[i, 1, j] * t) * a


def swing(p, v, g, piv, yaw, nod, ears, wag, U, t, seed):
    """what moves: the head on the neck, the ears, the tail. p places, v directions that turn with them"""
    wh = np.clip(g[:, 0] * .4 + g[:, 1] + g[:, 2] + g[:, 3], 0, 1); a = wh * yaw; b = wh * nod; c, s = np.cos(a), np.sin(a); cb, sb = np.cos(b), np.sin(b)
    def R(q): x, y, z = q.T; y, z = y * cb - z * sb, y * sb + z * cb; return np.stack([x * c - y * s, x * s + y * c, z], 1)
    k = wh > 1e-3; out = p.copy(); r = R(p - piv) + piv; out[k] = r[k]; vs = []
    for q in v: z = q.copy(); m = R(q); z[k] = m[k]; vs.append(z)
    tl = g[:, 4] * g[:, 5] / np.maximum(g[:, 4], 1e-6); tl = np.where(g[:, 4] > .2, np.clip(tl, 0, 1), 0) ** 1.6 * U; out[:, 0] += tl * wag * .25; out[:, 1] += tl * wag * .35; out[:, 2] += tl * abs(wag) * .10; return out, vs


class Walk:
    def __init__(W, n, folder="out/line"): W.n = n; W.u, W.Q, W.x, W.y, W.J, W.end = fur.row(n); W.folder = folder; W.tops = np.array([float(np.load(f"{folder}/{i:03d}.npz")["top"]) for i in range(n)]); W.shells = shells(W); W.steps()
    def steps(W):
        """how far we have walked, counted in the height of whoever we were passing: what the sea and the sand go by, so that they pass at the right pace while everybody shrinks and grows"""
        W.gi = np.arange(-3, W.n + 4, .1); c = [W.cam(i) for i in W.gi]; x = np.array([a['x'] for a in c]); s = np.array([a['s'] for a in c]); W.gx = np.r_[0, np.cumsum(np.diff(x) / np.sqrt(s[1:] * s[:-1]))]
    @functools.lru_cache(40)
    def who(W, i):
        """somebody, without the hair on the side nobody sees; the head turns, so it keeps all of its own"""
        d = np.load(f"{W.folder}/{i:03d}.npz"); d = {k: d[k] for k in d.files}; S = d["S"]; d["S"] = S[(S[:, 4] < .45) | (S[:, 14:18].sum(1) > .05)]; return d
    def X(W, i): return W.x[i % W.n] + W.end * (i // W.n)
    def cam(W, i, close=1., aside=0.):
        """where we stand at the i-th of them: as far off as they are tall"""
        k = np.arange(int(i) - 9, int(i) + 11); w = np.exp(-.5 * ((k - i) / 2.4) ** 2); s = np.exp((w * np.log(W.tops[k % W.n])).sum() / w.sum()); near = float(smooth(W.n - 7, W.n - 1.2, i)) if i > W.n / 2 else 1 - float(smooth(3, 7, i)); s = s * (1 - near) + near * 1.60; x = (np.exp(-.5 * ((k - i) / .8) ** 2) * [W.X(j) for j in k]).sum() / np.exp(-.5 * ((k - i) / .8) ** 2).sum(); u = np.interp(i % W.n, np.arange(W.n), W.u); return dict(x=x + aside * s, s=s, d=3.05 * s * close, h=.56 * s, u=u, i=i)

    def draw(W, i0, t=0., w=1280, close=1., aside=0., horizon=.50, look=None, dense=1., f=0, pan=0.):
        H = w * 9 // 16; c = W.cam(i0, close, aside); s, D, hc, u = c["s"], c["d"], c["h"], c["u"]; L = light(u); foc = 1.83 * H; hy = horizon * H; day = c["x"]; cx = c["x"]; k = w / 1280
        import sea; view = dict(xi=float(np.interp(i0, W.gi, W.gx)), cx=cx, D=D, hc=hc, foc=foc, hy=hy, w=w, H=H, s=s, t=t, u=u, f=f); m_ = L["moon"]; sunx = w * (.66 * (1 - m_) + L["moonx"] * m_); L["up"] = L["sunup"] * (1 - m_) + L["moonup"] * m_; view["sunx"] = sunx; I = sea.behind(view, L); Z = np.full((H, w), np.float32(1e9)); M = np.zeros((H // 2, w // 2, 3), np.float32); MZ = np.full((H // 2, w // 2), np.float32(1e9)); S = []; 
        half = (w / 2 / foc) * D * 1.12 + 1.1 * s; who = [i for i in range(int(i0) - 40, int(i0) + 41) if abs(W.X(i) - cx) < half]; sd = np.array([(sunx - w / 2) / foc, 1., max(L["up"], .05) * H / foc + .10]); sd /= np.linalg.norm(sd); sun = L["sun"] * L["power"]; sky = L["mid"] * .55 + L["high"] * .7
        for i in who:
            lap, i = divmod(i, W.n); d = W.who(i); U = float(d["U"]); top = float(d["top"]); at = d["at"] + (W.end * lap, 0, 0); g = np.random.default_rng(i + 70); ph = g.uniform(0, 6.28, 6); face = float(d["face"])
            rest = g.choice([-1, 1]) * g.uniform(.7, 1.45) if g.uniform() < .62 else g.uniform(-.25, .25); turned = float(smooth(W.n - 2.5, W.n - .8, i0)); m = W.n // 2; rest = {0: .95 - 1.95 * turned, 1: -1.05, W.n - 1: 1.05, W.n - 2: 1.1, m: .10 + .5 * math.sin(t * .45), m - 1: 1.2, m + 1: -1.2, m - 2: 1., m + 2: -1.}.get(i, rest); yaw = -rest + .12 * np.sin(t * .5 + ph[0]) + .05 * np.sin(t * 1.3 + ph[1]); nod = -.05 + .06 * np.sin(t * .4 + ph[2]) - {1: .26, 0: -.34 + .62 * turned, W.n - 1: -.42, m - 1: -.16, m + 1: -.16}.get(i, 0); wag = .5 * np.sin(t * (.6 + .5 * g.uniform()) + ph[3]) if i < W.n - 1 else 1.5 * np.sin(t * 9.); tone = float(d["tone"]); g2 = np.random.default_rng(i + 7)
            warm = np.array([.50, .30, .16]) * (.35 + 1.5 * tone) * (1 + .10 * g2.normal(size=3)); skin = np.array([.55, .34, .24]) * g2.uniform(.45, 1.05); hair = np.array([.30, .17, .09]) * g2.uniform(.35, 1.6); import colorsys; cl = np.array(colorsys.hsv_to_rgb(g2.uniform(-.05, .17) % 1 if g2.uniform() < .6 else g2.uniform(.5, .65), g2.uniform(.25, .75), g2.uniform(.35, .8)))
            hide = smooth(.06, .115, d['u']) if d['u'] < .5 else 0; worn = float(smooth(.095, .150, d['u'])) if d['u'] < .5 else 1.; cl = cl * (1 - hide) + np.array([.42, .27, .16]) * g2.uniform(.7, 1.15) * hide; cl = cl * (1 - worn) + warm * worn
            if i == 0: cl = np.array([.95, .16, .10]); hair = np.array([.24, .11, .05])
            if i == 1: cl = np.array([.80, .62, .36])
            flop = W.Q[i].flop; bare = np.clip(1 - (d["u"] - .095) / .055, 0, 1) if d["u"] < .5 else 0.; pelt = skin * bare + warm * (1 - bare)
            def place(p, vs, G, stuff):
                br = np.sin(t * (1.2 + .5 * (1 - min(U / .5, 1)) * 2) + ph[4]) * .010 * U; p = p + vs[0] * (br * (1 - np.clip(G[:, :5].sum(1), 0, 1)) * np.clip(p[:, 2] / top, 0, 1))[:, None]; p, vs = swing(p, vs, G, d["neck"], yaw, nod, None, wag, U, t, i); q = p + at; z = np.clip(p[:, 2] / top, 0, 1); q[:, 0] += .012 * s * np.sin(.7 * t - (q[:, 0] - at[0]) / s * .9 - i * .8) * z ** 1.5
                cw = (stuff == 2) * np.clip(1 - z / .55, 0, 1) ** 1.3 * U; q[:, 0] += cw * (.10 * np.sin(1.7 * t + p[:, 2] / U * 3 + ph[5] + p[:, 0] / U * 2) + .08); q[:, 1] -= cw * .10 * np.sin(1.3 * t + p[:, 0] / U * 5 + ph[1]); return q, vs
            # the solid part, nearly dark
            v, (nn,) = place(d["V"], [d["N"]], d["G"], d["T"]); X, Y, dd = project(v, view); base = np.stack([pelt, hair, cl])[d["T"]]; ear = np.clip(d["G"][:, 2] + d["G"][:, 3], 0, 1) * (1 - .9 * flop) * (1 - .8 * face); col = shade(nn, base, sd, sun, sky, 0., ear, d["T"], .55, 1 - worn); F = d["F"]; tris(X, Y, dd - .0, F, col.astype(np.float32), Z, I); mv = v.copy(); mv[:, 2] *= -1; X, Y, dm = project(mv, view); tris(X / 2, Y / 2, dm, F, col.astype(np.float32), MZ, M)
            # and its hair
            A = d["S"]; A = A[: int(len(A) * dense)] if dense < 1 else A; q, (nn, dr) = place(A[:, :3], [A[:, 3:6], A[:, 6:9]], A[:, 14:20], A[:, 13].astype(int)); l, lift, rnd, pat, st = A[:, 9], A[:, 10], A[:, 11], A[:, 12], A[:, 13].astype(int); base = np.stack([pelt, hair, cl])[st] ; bald = ((st == 0) & (l < .0125 * U)) * 1.; vary = (1 + .75 * pat) * (.55 + .9 * rnd); base = base * (vary * (1 - bald) + bald)[:, None]; soft = 1 - .88 * (st == 2) - .9 * bald; e = dr * np.cos(lift)[:, None] + nn * np.sin(lift)[:, None]; ks = np.linspace(0, 1, 4); wind = np.array([.35 + .25 * np.sin(1.1 * t + i * .7), 0, 0]); long = (st == 1) * 1.
            P = np.stack([q + e * (l * z)[:, None] + (np.array([0, 0, -.35]) - e * .1) * (l * z * z * .55)[:, None] + wind * (l * z * z * (.18 + .5 * long))[:, None] for z in ks], 1); ear = np.clip(A[:, 16] + A[:, 17], 0, 1) * (1 - .9 * flop) * (1 - .8 * face); c0 = shade(nn, base, sd, sun, sky, -.05, ear, st, rnd, 1 - worn); tipn = nn + e * (.55 * soft)[:, None]; tipn /= np.linalg.norm(tipn, axis=1)[:, None] + 1e-9; c1 = shade(tipn, base, sd, sun, sky, .16 * np.clip(soft, .15, 1), ear, st, rnd, 1 - worn); S.append((P, c0, c1, rnd, st + 3 * (bald > 0), l))
        for sx, sy, V0, F0, N0, c0 in W.shells:
            if abs((sx - cx + W.end / 2) % W.end - W.end / 2) > half * 1.2 or max(abs(V0).max(0)) * foc / D < .8: continue
            v = V0 + ((sx - cx + W.end / 2) % W.end - W.end / 2 + cx, sy, 0); X, Y, dd = project(v, view); up = np.clip(N0[:, 2], 0, 1); e = smooth(-.3, .5, N0 @ sd); col = c0 * (sky * (.18 + .8 * up)[:, None] + sun * (e ** 1.5 * 1.1)[:, None] + sun * .10); tris(X, Y, dd, F0, col.astype(np.float32), Z, I); v[:, 2] *= -1; X, Y, dd = project(v, view); tris(X / 2, Y / 2, dd, F0, col.astype(np.float32), MZ, M)
        if S:
            P = np.concatenate([a[0] for a in S]); n = len(P); X, Y, dd = project(P.reshape(-1, 3), view); R = np.stack([X, Y, dd], 1).reshape(n, 4, 3); ok = (R[:, :, 0].max(1) > -5) & (R[:, :, 0].min(1) < w + 5); C = np.stack([np.concatenate([a[1] for a in S]), np.concatenate([a[2] for a in S])], 1); rn = np.concatenate([a[3] for a in S]); st = np.concatenate([a[4] for a in S]); R[:, :, 2] -= .012 * s; wd = (1.05 + .9 * rn) * k * min(2., max(1., 1 / close) ** .75) * np.where(st == 1, .85, 1.); al = np.choose(np.minimum(st, 3), [.85, .85, .55, .22]); o = np.flatnonzero(ok); o = o[np.argsort(-R[o, 0, 2], kind="stable")]; strokes(R.astype(np.float32), C.astype(np.float32), wd.astype(np.float32), al.astype(np.float32), Z, I, o)
            P[:, :, 2] *= -1; o2 = o[::3]; X, Y, dd = project(P.reshape(-1, 3), view); R = np.stack([X / 2, Y / 2, dd - .012 * s], 1).reshape(n, 4, 3); strokes(R.astype(np.float32), C.astype(np.float32), (wd * .8).astype(np.float32), al.astype(np.float32), MZ, M, o2)
        view["pan"] = pan; return sea.finish(I, Z, M, MZ, view, L)
def shells(W):
    """shells and small stones, the same real size wherever they lie: two to four centimetres. Beside a woman nothing, beside the smallest of them as big as she is"""
    g = np.random.default_rng(12); out = []; na, nr = 60, 22; A, R = np.meshgrid(np.linspace(-1.25, 1.25, na), np.linspace(.02, 1, nr), indexing="ij"); F = np.array([[i * nr + j, (i + 1) * nr + j, i * nr + j + 1] for i in range(na - 1) for j in range(nr - 1)] + [[(i + 1) * nr + j, (i + 1) * nr + j + 1, i * nr + j + 1] for i in range(na - 1) for j in range(nr - 1)], np.int32)
    def normals(V): T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N = np.zeros_like(V); [np.add.at(N, F[:, k], n) for k in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; return N * np.sign(N[:, 2:] + 1e-9)
    for i in range(W.n):
        s = W.tops[i]
        for _ in range(3 if s > .5 else 1):
            if g.uniform() > (.8 if s > .5 else .42): continue
            z = g.uniform(.010, .020); rib = 1 + .045 * np.cos(A * 22) * R; r = R * rib; V = np.stack([np.sin(A) * r, np.cos(A) * r - .5, (.62 * np.sqrt(np.clip(1 - (R * .98) ** 2.2, 0, 1)) * (.55 + .45 * np.cos(A * .9)) + .03 * np.cos(A * 22) * R) * .62 * np.minimum(1, R * 6)], 2).reshape(-1, 3) * z; a = g.uniform(0, 6.28); ti = g.uniform(-.25, .5); c, q = np.cos(a), np.sin(a); y, zz = V[:, 1] * np.cos(ti) - V[:, 2] * np.sin(ti), V[:, 1] * np.sin(ti) + V[:, 2] * np.cos(ti); V = np.stack([V[:, 0] * c - y * q, V[:, 0] * q + y * c, zz], 1); V[:, 2] -= max(V[:, 2].min(), -.004) ; N = normals(V); band = (.75 + .25 * np.cos(R * 26 + g.uniform(0, 6))).reshape(-1, 1); out.append((W.x[i] + g.uniform(-.5, .5) * s, -g.uniform(.42, 1.05) * s, V, F, N, np.array([.95, .72, .60]) * g.uniform(.6, 1.1) * band * (1 + .25 * g.normal(size=3))))
    return out
def project(v, V): d = v[:, 1] + V["D"]; d = np.maximum(d, V["D"] * .1); return V["w"] / 2 + V["foc"] * (v[:, 0] - V["cx"]) / d, V["hy"] - V["foc"] * (v[:, 2] - V["hc"]) / d, d
def shade(n, base, sd, sun, sky, more, ear, stuff, rnd, cloth=1.):
    """burning where the light comes round the edge, a little of the sky from above, and through what is thin: ears, skirts"""
    a = n @ sd + more; edge = smooth(-.34, .30, a); up = np.clip(n[:, 2] * .5 + .5, 0, 1); side = np.clip(-n[:, 1] * .75 + n[:, 0] * -.45 + n[:, 2] * .35, 0, 1); c = base * sky * (.07 + .42 * up ** 2 + .26 * side ** 2)[:, None]; c = c + (base * .55 + .45 * base.max(1)[:, None]) * sun * (edge ** 1.6 * 3.4)[:, None]
    thin = np.where(stuff == 2, .24 * cloth * np.clip(.35 + .65 * (1 - np.abs(n[:, 1])) + .4 * np.abs(n[:, 0]), 0, 1), 0) + ear * .55; return c + base * sun * np.array([1.05, .75, .65]) * thin[:, None]
if __name__ == "__main__":
    a = sys.argv[1:]; w = 1280
    if a and a[0].startswith("w="): w = int(a.pop(0)[2:])
    os.makedirs("out/try", exist_ok=True); W = Walk(len([f for f in os.listdir("out/line") if f.endswith(".npz")]))
    for p in a: t0 = time.time(); I = W.draw(float(p) * W.n, t=float(p) * 40, w=w); cv2.imwrite(f"out/try/{float(p):.3f}.jpg", I, [1, 93]); print(p, round(time.time() - t0, 1), "s")
