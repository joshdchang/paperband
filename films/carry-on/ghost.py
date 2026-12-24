"""Clothes with nobody in them, for the X-ray: what worn.py dropped, sewn, buttoned and zipped, with shoes, glasses, a hat and pearls where the people would be.
g = Pair("01"); g.at(k) puts everything where it is in picture k of the dance (24 a second)."""
import numpy as np, math, bpy, xray, things as t, more as m, worn
from things import M, STEEL, put, held, at, rod, curve, ring
from mathutils import Matrix
from scipy.sparse import coo_matrix
O = worn.OUT; ss = worn.ss


def finer(F, nv):
    """The usual way to make a coarse net of quads smooth: (what each new point is made of, the new quads)"""
    nf = len(F); E = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); u, inv, cnt = np.unique(E, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(4, nf); ne = len(u); I, J, W = [], [], []
    def add(i, j, w): i, j, w = np.broadcast_arrays(i, j, w); I.append(i.ravel()); J.append(j.ravel()); W.append(w.ravel().astype(float))
    add(nv + np.arange(nf)[:, None], F, .25); rim = cnt == 1; e = nv + nf + np.arange(ne); add(e[rim][:, None], u[rim], .5); add(e[~rim][:, None], u[~rim], .25)
    for i in range(4): k = ~rim[inv[i]]; add(e[inv[i]][k][:, None], F[k], .0625)
    n = np.bincount(F.ravel(), minlength=nv).astype(float); edge = np.zeros(nv, bool); edge[u[rim].ravel()] = True; add(np.nonzero(edge)[0], np.nonzero(edge)[0], .75); [add(u[rim][:, a], u[rim][:, 1 - a], .125) for a in (0, 1)]
    inn = np.nonzero(~edge & (n > 0))[0]; add(inn, inn, (n[inn] - 3) / n[inn])
    for i in range(4): v = F[:, i]; k = ~edge[v]; add(v[k][:, None], F[k], .25 / n[v[k]][:, None] ** 2)
    for a in (0, 1): v = u[:, a]; k = ~edge[v]; add(v[k][:, None], u[k], .5 * 2 / n[v[k]][:, None] ** 2)
    S = coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), (nv + nf + ne, nv)).tocsr(); E_ = nv + nf + inv; f = nv + np.arange(nf); return S, np.concatenate([np.stack([F[:, i], E_[i], f, E_[i - 1]], 1) for i in range(4)])


def stuff(tex, mm):
    """A cloth with its picture of how thick it is, and a weave that goes with it"""
    k = f"worn_{tex}_{mm}"
    if k in bpy.data.materials: return bpy.data.materials[k]
    m_ = M("org", 1., mm).copy(); m_.name = k; n = m_.node_tree; L = n.links.new; i = n.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{worn.HERE}/out/cloth/{tex}.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; i.interpolation = "Cubic"; i.extension = "REPEAT"; e = next(q for q in n.nodes if q.type == "EMISSION"); was = e.inputs[1].links[0].from_socket; q = n.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 4.; r = n.nodes.new("ShaderNodeMath"); r.operation = "MULTIPLY"; L(i.outputs[0], q.inputs[0]); L(q.outputs[0], r.inputs[0]); L(was, r.inputs[1]); L(r.outputs[0], e.inputs[1])
    c = next(q for q in n.nodes if q.type == "TEX_COORD"); mp = next(q for q in n.nodes if q.type == "MAPPING"); L(c.outputs["UV"], mp.inputs[0]); return m_


class Piece:
    """One garment: its net, made smooth, and what is sewn along it"""
    def __init__(s, name, uv, tex, mm, level):
        z = np.load(O + f"cut_{name}.npz"); s.z, s.V, F = z, z["V"], z["F"]; s.S = None
        for _ in range(level): S, F = finer(F, len(s.V) if s.S is None else s.S.shape[0]); s.S = S if s.S is None else S @ s.S
        s.S = s.S.astype(np.float32); s.F = F; s.R = s.S @ s.V; s.rows = []; s.o = put(s.R, F, stuff(tex, mm), uv(s.R, F), name); s.X = s.R; s.o.matrix_local = Matrix.Identity(4)
    def set(s, X):
        s.X = s.S @ X; me = s.o.data; me.vertices.foreach_set("co", s.X.ravel().astype(np.float32)); me.update(); N = np.zeros_like(s.X); a = np.cross(s.X[s.F[:, 2]] - s.X[s.F[:, 0]], s.X[s.F[:, 3]] - s.X[s.F[:, 1]]); [np.add.at(N, s.F[:, i], a) for i in range(4)]; s.N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12); [r.set(s) for r in s.rows]
    def near(s, P): from scipy.spatial import cKDTree; return cKDTree(s.R).query(P)[1]


class Row:
    """Stitches, or the teeth of a zip: along places in a garment, wherever they go"""
    def __init__(s, piece, idx, gap, l, w, h, m, off=0., up=.0008):
        s.i = np.asarray(idx); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(piece.R[s.i], axis=0), axis=1))]; n = int(d[-1] / gap); x = (np.arange(n) + .5) * d[-1] / n; s.a = np.clip(np.searchsorted(d, x) - 1, 0, len(d) - 2); s.f = ((x - d[s.a]) / np.maximum(d[s.a + 1] - d[s.a], 1e-9))[:, None]; s.k = (l, w, h, off, up); s.n = n; q = np.arange(n)[:, None] * 8; F = np.concatenate([q + f for f in ([3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7])]); s.at_(piece); s.o = put(s.B, F, m, smooth=False); s.o.matrix_local = Matrix.Identity(4); piece.rows.append(s)
    def at_(s, p):
        X, N = p.X[s.i], getattr(p, "N", None); N = N[s.i] if N is not None else np.tile([0, 0, 1.], (len(X), 1)); T = np.gradient(X, axis=0); go = lambda A: A[s.a] * (1 - s.f) + A[s.a + 1] * s.f; P, T, N = go(X), go(T), go(N); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; B = np.cross(N, T); l, w, h, off, up = s.k; off = off * np.where(np.arange(s.n) % 2, 1, -1)[:, None] if w > l else off
        s.P, s.T, s.Nn, s.Bn = P, T, N, B; s.B = np.stack([P + T * a * l / 2 + B * (off + b * w / 2) + N * (up + c * h) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3)
    def set(s, p): s.at_(p); s.o.data.vertices.foreach_set("co", s.B.ravel().astype(np.float32)); s.o.data.update()


def half(a):
    """An angle round something, 0 in front: which side it is on, and how far across, -1 to 1"""
    a = (a + np.pi) % (2 * np.pi) - np.pi; return a / (np.pi / 2)
def two(ang_f, ang_v, F, v):
    """Front and back halves side by side in one picture"""
    back = np.abs((ang_f + np.pi) % (2 * np.pi) - np.pi) > np.pi / 2; a = ang_v[F]; u = np.where(back[:, None], ((np.pi - a + np.pi) % (2 * np.pi) - np.pi) / (np.pi / 2), half(a)); return np.stack([(np.clip(u, -.995, .995) + 1) / 4 + .5 * back[:, None], v], -1).reshape(-1, 2)


class Pair:
    def __init__(s, take="01"):
        s.h, s.w = np.load(O + f"{take}_his.npz"), np.load(O + f"{take}_hers.npz"); s.h, s.w = ({k: d[k] for k in d.files} for d in (s.h, s.w)); s.n = len(s.h["P"]); s.J = {k: [str(q) for q in d["names"]] for k, d in (("his", s.h), ("hers", s.w))}; s.rigid = []; s.skin = []; take = take[:2]
        with held("the two of them") as s.o:
            with held("him", who="his"): s.him(take)
            with held("her", who="hers"): s.her(take)
    # ---- him
    def him(s, take):
        P, _ = worn.rest("60_" + take); B = worn.bones("60_" + take); z = np.load(O + "cut_shirt.npz")["V"]; hem, top = z[:, 1].min(), P["Neck1"][1] - .02; wr = np.abs(z[:, 0]).max(); arm = P["LeftArm"]; A0 = .185
        def uv(R, F):
            c = R[F].mean(1); sl = np.abs(c[:, 0]) > A0 + .10 * (.28 - c[:, 1]).clip(0, 1); X = R[F]; ang = np.arctan2(R[:, 0], R[:, 2] - .005); body = two(np.arctan2(c[:, 0], c[:, 2] - .005), ang, F, np.clip((X[..., 1] - hem) / (top - hem), 0, .999)).reshape(-1, 4, 2); a = np.arctan2(R[:, 1] - arm[1], R[:, 2] - arm[2]); ac = np.arctan2(c[:, 1] - arm[1], c[:, 2] - arm[2]); slv = two(ac, a, F, np.clip((np.abs(X[..., 0]) - A0) / (wr - A0), 0, .999)).reshape(-1, 4, 2); s.sl = sl; return np.where(sl[:, None, None], slv, body).reshape(-1, 2)
        s.shirt = Piece("shirt", uv, "shirt_body", 1.15, 2); me = s.shirt.o.data; me.materials.append(stuff("shirt_arm", 1.15)); me.polygons.foreach_set("material_index", s.sl.astype(np.int32)); me.update()
        R = s.shirt.R; line = lambda f, lo, hi, n=160: s.shirt.near(np.array([f(q) for q in np.linspace(lo, hi, n)])); fr = lambda x: (lambda y: (x, y, R[(np.abs(R[:, 0] - x) < .02) & (np.abs(R[:, 1] - y) < .02) & (R[:, 2] > .03)][:, 2].mean() if ((np.abs(R[:, 0] - x) < .02) & (np.abs(R[:, 1] - y) < .02) & (R[:, 2] > .03)).any() else .1)); uniq = lambda i: i[np.r_[True, np.diff(i) != 0]]
        front = s.front = Row(s.shirt, uniq(line(fr(0.), hem + .01, .300)), .078, .0004, .0004, .0002, M("org", 1.)); s.buttons = []
        for i in range(front.n):
            with held("button") as e: t.button((0, 0, 0), .0066)
            s.buttons.append(e)
        # collar: a band standing round the neck, and the leaf folded down over it
        nk = P["Neck1"] + [0, .030, .012]; ph = np.linspace(.10, 2 * np.pi - .10, 90); rimy = lambda a: np.interp(np.abs((a + np.pi) % (2 * np.pi) - np.pi), [0, np.pi], [-.052, .012]); base = np.stack([np.sin(ph) * .079, rimy(ph) - .004, np.cos(ph) * .079 * .98], 1) + nk; outw = np.stack([np.sin(ph), 0 * ph, np.cos(ph)], 1); a = np.abs((ph + np.pi) % (2 * np.pi) - np.pi); point = np.exp(-(a / .42) ** 2)[:, None]
        rows = [base, base - outw * .004 + [0, .030, 0], base + outw * .001 + [0, .036, 0], base + outw * .008 + [0, .030, 0], base + outw * (.017 + .004 * point) + [0, .006, 0] - np.array([0, .020, 0]) * point, base + outw * (.022 + .016 * point) + [0, -.012, 0] - np.array([0, .046, 0]) * point]; C = np.array(rows); fine = np.linspace(0, 5, 26); C = np.stack([np.stack([np.interp(fine, range(6), C[:, j, c]) for c in range(3)], 1) for j in range(90)], 1); s.sheet(C, P, B, "his", M("org", 1.7, 2.1, "cloth"), "60_" + take); s.edge(C[-1], P, B, "his", "60_" + take)
        # trousers
        c0 = (P["LeftUpLeg"] + P["RightUpLeg"]) / 2; tp = .062; crotch = -.185; d = P["LeftFoot"] - P["LeftUpLeg"]
        def uv(R, F):
            c = R[F].mean(1); X = R[F]; leg = c[:, 1] < crotch; ax = lambda V: np.where(leg[:, None], np.sign(c[:, :1]) * (P["LeftUpLeg"][0] + (V[..., 1] - P["LeftUpLeg"][1]) / d[1] * d[0]), 0) if V.ndim == 3 else np.where(leg, np.sign(c[:, 0]) * (P["LeftUpLeg"][0] + (V[:, 1] - P["LeftUpLeg"][1]) / d[1] * d[0]), 0); x = X[..., 0] - ax(X); xc = c[:, 0] - ax(c); a = np.arctan2(x, X[..., 2] - .03); ac = np.arctan2(xc, c[:, 2] - .03); back = np.abs(ac) > np.pi / 2; u = np.where(back[:, None], ((np.pi - a + np.pi) % (2 * np.pi) - np.pi) / (np.pi / 2), a / (np.pi / 2)); v = 1 - (tp - X[..., 1]) / .315; vl = .03 + .20 * np.abs(((crotch - X[..., 1]) / .06) % 2 - 1); return np.stack([(np.clip(u, -.995, .995) + 1) / 4 + .5 * back[:, None], np.where(leg[:, None], vl, np.clip(v, .03, .998))], -1).reshape(-1, 2)
        s.trousers = Piece("trousers", uv, "jeans", 1.25, 2)
        # his belt, with its buckle in front
        z = np.load(O + "cut_trousers.npz")["V"]; rim = z[z[:, 1] > tp - .03]; a = np.arctan2(rim[:, 0], rim[:, 2] - .03); q = np.linspace(-np.pi, np.pi, 121); r = np.array([np.hypot(rim[:, 0], rim[:, 2] - .03)[np.abs((a - k + np.pi) % (2 * np.pi) - np.pi) < .12].mean() for k in q]) + .006; L = np.stack([np.stack([np.sin(q) * r, 0 * q + tp - .044 + h, np.cos(q) * r + .03], 1) for h in np.linspace(0, .034, 5)]); s.sheet(L, P, B, "his", M("org", .8, 3.4), "60_" + take); [s.edge(L[k], P, B, "his", "60_" + take) for k in (0, -1)]
        with s.on("his", "60_" + take, "Hips", (0, tp - .027, r[60] + .034)): t.band(t.rrect(.050, .044, .006), .0045, -.002, .003, STEEL()); rod([(-.024, 0, .004), (.012, 0, .005)], .0021, STEEL(), 8)
        for S in ("Left", "Right"):
            f = P[S + "Foot"]
            with s.on("his", "60_" + take, S + "Foot", (f[0] * 1.01, -.982, f[2] - .062), np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]), 1.58): t.brogue()
        h = P["Head"] + (P["Head_"] - P["Head"]) * .55 + np.array([0, .018, .014])
        with s.on("his", "60_" + take, "Head", h + [0, .004, .036], None, 1.50): m.glasses()
    # ---- her
    def her(s, take):
        P, Q0 = worn.rest("61_" + take); B = worn.bones("61_" + take); z = np.load(O + "cut_dress.npz"); n, nt = z["shape"]; w = int(z["waist"]); V = z["V"].reshape(n, nt, 3)
        def uv(R, F):
            th = np.arctan2(s.TH[F][..., 0], s.TH[F][..., 1]); r = s.VV[F]; rc = r.mean(1); sk = rc > w - .5; c = np.arctan2(np.sin(th).mean(1), np.cos(th).mean(1)); d = (th - c[:, None] + np.pi) % (2 * np.pi) - np.pi; a = c[:, None] + d; back = np.abs(c) > np.pi / 2; u = np.where(back[:, None], (np.sign(c)[:, None] * np.pi - a) / (np.pi / 2), a / (np.pi / 2)); bod = np.stack([(np.clip(u, -.995, .995) + 1) / 4 + .5 * back[:, None], np.clip(1 - r / (w - .5), .001, .999)], -1); k = np.stack([a / (2 * np.pi) * 4, np.clip((r - (w - .5)) / (n - w - .5), .001, .999)], -1); s.sk = sk; return np.where(sk[:, None, None], k, bod).reshape(-1, 2)
        # how far round and how far down every fine point is
        F = z["F"]; S = None
        for _ in range(2 if n * nt < 1 else 1): A, F = finer(F, n * nt if S is None else S.shape[0]); S = A if S is None else A @ S
        th = np.tile(np.arange(nt) / nt * 2 * np.pi, n); s.TH = S @ np.stack([np.sin(th), np.cos(th)], 1); s.VV = S @ np.repeat(np.arange(n), nt).astype(float); s.dress = Piece("dress", uv, "dress_body", 1.1, 1); me = s.dress.o.data; me.materials.append(stuff("dress_skirt", 1.0)); me.polygons.foreach_set("material_index", s.sk.astype(np.int32)); me.update()
        i = np.array([k * nt + nt // 2 for k in range(1, w + 14)]); Row(s.dress, i, .0042, .0028, .0056, .0022, M("met", 3.4), .0020)
        Row(s.dress, np.r_[np.arange(nt), 0] + (w - 1) * nt, .006, .0036, .0010, .0006, M("org", 8.)); Row(s.dress, np.r_[np.arange(nt), 0] + (n - 2) * nt, .007, .0040, .0011, .0006, M("org", 8.))
        # straps, over her shoulders
        f = lambda X: worn.bodies.shape(X, P, Q0, dict(worn.WHO["hers"], hands=.4))
        for q in (-1, 1):
            a = np.linspace(-1.05, 1.05, 60); c = np.array([q * .088, .235, .008]); D = np.stack([-q * .10 * np.abs(np.sin(a)) * 0, np.cos(a * 1.35), np.sin(a * 1.35)], 1); r = np.full(60, .02)
            for r_ in np.linspace(.03, .20, 90): x = c + D * r_; r = np.where(f(x) < 0, r_, r)
            C = c + D * (r[:, None] + .004); L = np.stack([C + [o, 0, 0] for o in np.linspace(-.007, .007, 5)]); s.sheet(L, P, B, "hers", M("org", 1.2, 1.9, "cloth"), "61_" + take)
        for S in ("Left", "Right"):
            f = P[S + "Foot"]
            with s.on("hers", "61_" + take, S + "Foot", (f[0] * 1.01, -.915, f[2] - .050), np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]), 1.55): t.stiletto()
        h = P["Head"] + (P["Head_"] - P["Head"]) * .55 + np.array([0, .018, .014]); c, k = math.cos(math.radians(-82)), math.sin(math.radians(-82))
        with s.on("hers", "61_" + take, "Head", h + [0, .062, -.018], np.array([[1, 0, 0], [0, c, -k], [0, k, c]]), 1.75): m.straw_hat()
        a = np.linspace(0, 2 * np.pi, 13)[:-1]; nk = P["Neck1"]
        with s.on("hers", "61_" + take, "Neck1", nk): N = np.stack([np.sin(a) * .072, -.028 - .052 * (np.cos(a) > 0) * np.cos(a) ** 2 + .012 * (np.cos(a) < 0), np.cos(a) * (.060 + .032 * (np.cos(a) > 0))], 1); C = curve(N, 74, True); [s.pearl(p, .0056 if j % 9 else .0074) for j, p in enumerate(C)]; rod(C, .0005, M("met", 2.4), 5, close=True)
    def pearl(s, p, r):
        with at(*p): t.lathe([(r * math.sqrt(max(0, 1 - a * a)), r * a) for a in np.linspace(-1, 1, 9)], M("gls", 1.5), 12)
    # ---- fixed to a bone, or following the skin
    class _on:
        def __init__(s, e): s.e = e
        def __enter__(s): return s.e.__enter__()
        def __exit__(s, *a): return s.e.__exit__(*a)
    def on(s, who, name, bone, p, R=None, size=1.):
        P, _ = worn.rest(name); e = held(bone); X = Matrix.Identity(4); R = np.eye(3) if R is None else R; A = np.eye(4); A[:3, :3] = R * size; A[:3, 3] = np.asarray(p, float) - P[bone]; s.rigid.append((e.o, who, s.J[who].index(bone), A)); return e
    def sheet(s, G, P, B, who, m_, name):
        """A strip that lies on somebody, given where they stand with their arms out"""
        a, b, _ = G.shape; I = np.arange(a * b).reshape(a, b); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); V = G.reshape(-1, 3); o = put(V, F, m_); o.matrix_local = Matrix.Identity(4); s.skin.append((o, V, worn.weights(V, P, B, .06), B, P, who))
    def edge(s, L, P, B, who, name):
        """A row of stitches just inside an edge"""
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = int(d[-1] / .0055); x = (np.arange(n) + .5) * d[-1] / n; q = lambda x: np.stack([np.interp(x, d, L[:, c]) for c in range(3)], 1); a, b = q(x - .0018), q(x + .0018); V = np.concatenate([a + [0, .0028, .0008], b + [0, .0028, .0008], b + [0, .0038, .0008], a + [0, .0038, .0008]]); I = np.arange(n); o = put(V, np.stack([I, I + n, I + 2 * n, I + 3 * n], 1), M("org", 1., 6.), smooth=False); o.matrix_local = Matrix.Identity(4); s.skin.append((o, V, worn.weights(V, P, B, .06), B, P, who))
    def at(s, k):
        """Picture k, which may lie between two"""
        k = float(np.clip(k, 0, s.n - 1.001)); i = int(k); u = k - i; mix = lambda A: A[i] * (1 - u) + A[i + 1] * u; s.shirt.set(mix(s.h["shirt"])); s.trousers.set(mix(s.h["trousers"])); s.dress.set(mix(s.w["dress"])); PQ = {}
        for who, d in (("his", s.h), ("hers", s.w)): Q = mix(d["Q"]); a, _, b = np.linalg.svd(Q); PQ[who] = (mix(d["P"]), a @ b)
        for o, who, j, A in s.rigid: P, Q = PQ[who]; X = np.eye(4); X[:3, :3], X[:3, 3] = Q[j], P[j]; o.matrix_local = Matrix((X @ A).tolist())
        for o, V, W, B, P0, who in s.skin: P, Q = PQ[who]; n = s.J[who]; Y = worn.follow(V, W, B, P0, dict(zip(n, P)), dict(zip(n, Q))); o.data.vertices.foreach_set("co", Y.ravel().astype(np.float32)); o.data.update()
        f = s.front
        for j, e in enumerate(s.buttons): X = np.eye(4); X[:3, 0], X[:3, 1], X[:3, 2], X[:3, 3] = f.Bn[j], f.T[j], f.Nn[j], f.P[j] + f.Nn[j] * .002; e.matrix_local = Matrix(X.tolist())
        s.mid = {w: PQ[w][0][0] for w in PQ}; s.low = min(PQ[w][0][:, 1].min() for w in PQ); return PQ


if __name__ == "__main__":  # a look:  ./blend.sh ghost.py TAKE K WIDE SAMPLES [height in metres seen across]
    import sys, develop, cv2, os
    take, k, w, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); wide = float(sys.argv[5]) if len(sys.argv) > 5 else 3.4; xray.start(w, w * 9 // 16, n); g = Pair(take); g.at(k); c = (g.mid["his"] + g.mid["hers"]) / 2; y = g.low + .86; xray.camera((c[0], y + .15, c[2] + 7), (c[0], y, c[2]), wide); xray.shoot(worn.HERE + "/out/ghost.exr"); cv2.imwrite(worn.HERE + "/out/ghost.png", develop.show(develop.develop(develop.read(worn.HERE + "/out/ghost.exr"))))
