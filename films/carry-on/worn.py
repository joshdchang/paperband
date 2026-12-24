"""Their clothes with nobody in them, dancing: cut to the size of two real people, put on them, and dropped; then the people are taken away.
Movement: CMU motion library, subjects 60 and 61, a real couple (mocap.cs.cmu.edu, free for any use), as in films/through-the-wall. Metres; y is up, as it is on the belt seen from above.

./blend.sh worn.py cut                    the clothes, at rest                     -> out/worn/cut_*.npz
./blend.sh worn.py drop TAKE FROM TO SPEED [his|hers]   the clothes, moving        -> out/worn/TAKE_{his,hers}.npz"""
import os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out/worn/"; os.makedirs(OUT, exist_ok=True); sys.path += [HERE, HERE + "/../through-the-wall"]
import bodies
from bodies import cone, join, turn
bodies.LONG = dict(Leg=1.05, Foot=1.05, Neck1=1.25, LowerBack=1.03, Spine=1.03)
WHO = dict(his=dict(hair="none", top="tight", legs="bare", girth=.88, hands=.8), hers=dict(hair="none", top="tight", legs="bare", girth=.80, bust=1, hands=.8)); SUB = dict(his="60", hers="61")
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))


def rest(name):
    """Arms straight out, nobody moving"""
    names, par, off, chan, mo = bodies.load(name); off = bodies.drawn(name)[0]; P = []
    for j in range(len(names)): P.append(np.array(off[j], float) + (P[par[j]] if par[j] >= 0 else 0) if j else np.zeros(3))
    return dict(zip(names, P)), {n: np.eye(3) for n in names}


def bones(name):
    names, par, *_ = bodies.load(name); return [(names[par[j]], n) for j, n in enumerate(names) if par[j] >= 0 and not any(k in n for k in ("Thumb", "Index", "Finger"))]
def weights(V, P, B, soft=.045):
    D = np.stack([np.linalg.norm(V - P[a] - np.clip((V - P[a]) @ (P[b] - P[a]) / max(1e-9, (P[b] - P[a]) @ (P[b] - P[a])), 0, 1)[:, None] * (P[b] - P[a]), axis=1) for a, b in B], 1); W = np.exp(-((D - D.min(1, keepdims=True)) / soft) ** 2); return W / W.sum(1, keepdims=True)
def follow(V, W, B, P0, P, Q):
    """Where the skin goes when the bones do"""
    o = np.zeros_like(V)
    for i, (a, b) in enumerate(B): w = W[:, i:i + 1]; k = w[:, 0] > 1e-4; o[k] += w[k] * ((V[k] - P0[a]) @ Q[a].T + P[a])
    return o


# ---- cutting
def even(V, F, f, n=14):
    """A mesh of the surface f=0, relaxed until its cells are all about the same size"""
    from scipy.sparse import coo_matrix
    E = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]); N = len(V); A = coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel()[:, None]; e = 2e-3; grad = lambda V: np.stack([(f(V + q) - f(V - q)) / (2 * e) for q in np.eye(3) * e], 1)
    for _ in range(n): V = .4 * V + .6 * (A @ V) / d; g = grad(V); V = V - f(V)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), .2)
    return V
def skinned(f, lo, hi, cell):
    """The surface f=0 in quads: one point in every cell it goes through, one quad across every edge"""
    n = np.ceil((np.array(hi) - lo) / cell).astype(int); D = f((np.stack(np.meshgrid(*[np.arange(q) for q in n], indexing="ij"), -1) * cell + np.array(lo)).reshape(-1, 3)).reshape(n); I = np.stack(np.meshgrid(*[np.arange(q - 1) for q in n], indexing="ij"), -1); C = np.zeros((*(n - 1), 3)); K = np.zeros(n - 1); F = []; c = [np.array(q) for q in np.ndindex(2, 2, 2)]; g = lambda q: D[q[0]:q[0] + n[0] - 1, q[1]:q[1] + n[1] - 1, q[2]:q[2] + n[2] - 1]
    for a in range(3):
        for p in c:
            if p[a]: continue
            u, v = g(p), g(p + np.eye(3, dtype=int)[a]); x = (u < 0) != (v < 0); h = np.where(x, u / np.where(x, u - v, 1), 0)[..., None]; C += x[..., None] * (p + np.eye(3)[a] * h); K += x
    at = -np.ones(n - 1, int); k = K > 0; at[k] = np.arange(k.sum()); V = (I[k] + C[k] / K[k][:, None]) * cell + np.array(lo)
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3; e = np.eye(3, dtype=int); q = np.argwhere(((D < 0) != (np.roll(D, -1, a) < 0)) & (np.arange(n[a]).reshape([-1 if m == a else 1 for m in range(3)]) < n[a] - 1)); q = q[(q[:, b] > 0) & (q[:, d] > 0) & (q[:, b] < n[b] - 1) & (q[:, d] < n[d] - 1)]; R = np.stack([at[tuple((q - w).T)] for w in (e[b] + e[d], e[d], 0 * e[b], e[b])], 1); o = D[tuple(q.T)] < 0; F.append(np.where(o[:, None], R, R[:, ::-1]))
    F = np.concatenate(F); F = F[(F >= 0).all(1)]; return even(V, F, f), F
def trim(V, F, keep, snap):
    """Leave the cells that are inside, and bring the edge to the line"""
    k = keep(V); F = F[k[F].all(1)]; E = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); u, c = np.unique(E, axis=0, return_counts=True); lab = np.arange(len(V))
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n, lab = connected_components(coo_matrix((np.ones(len(u)), (u[:, 0], u[:, 1])), (len(V), len(V)))); big = np.bincount(lab[F[:, 0]]).argmax(); F = F[lab[F[:, 0]] == big]; E = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); u, c = np.unique(E, axis=0, return_counts=True); rim = np.unique(u[c == 1]); V = V.copy(); V[rim] = snap(V[rim])
    for _ in range(6):  # a smooth edge
        A = {i: [] for i in rim}; [(A[a].append(b), A[b].append(a)) for a, b in u[c == 1]]; V[rim] = snap(np.array([.5 * V[i] + .5 * V[A[i]].mean(0) for i in rim]))
    used = np.unique(F); to = -np.ones(len(V), int); to[used] = np.arange(len(used)); return V[used], to[F]


def cut():
    for who in ("his", "hers"):
        P, Q = rest(SUB[who] + "_01"); V, F = bodies.body(P, Q, WHO[who], .016); V = V.astype(float); np.savez_compressed(OUT + f"cut_{who}_body.npz", V=V, F=F); print(who, "body", len(V), {k: np.round(P[k], 3).tolist() for k in ("Hips", "Spine1", "Neck", "Neck1", "Head", "LeftArm", "LeftForeArm", "LeftHand", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase")}, flush=True)
    P, Q = rest("60_01"); H = (P["LeftUpLeg"] + P["RightUpLeg"]) / 2; L, R = "Left", "Right"; wrist = abs(P["LeftHand"][0]) - .012; nk = P["Neck1"] + np.array([0, .030, .012]); hem = H[1] - .155
    def shirt(X):
        o = bodies.shape(X, P, Q, dict(WHO["his"], hands=.4)) - .017
        for a, b, r, q in ((H - [0, .20, 0], P["Spine1"], .152, .150),): o = join(o, cone(X * [.92, 1, 1.30], a * [.92, 1, 1.30], b * [.92, 1, 1.30], r, q), .03)
        for S in (L, R): o = join(o, cone(X, P[S + "Arm"], P[S + "ForeArm"], .076, .066), .035); o = join(o, cone(X, P[S + "ForeArm"], P[S + "Hand"], .066, .047), .02)
        return o
    neck = lambda V: np.linalg.norm((V - nk) * [1, .9, 1], axis=1) - .078
    keep = lambda V: (V[:, 1] > hem) & (np.abs(V[:, 0]) < wrist) & (neck(V) > 0) & (V[:, 1] < nk[1] + .02)
    def snap(V):
        V = V.copy(); a = np.abs(V[:, 1] - hem) < .02; V[a, 1] = hem; b = np.abs(V[:, 0]) > wrist - .02; V[b, 0] = np.sign(V[b, 0]) * wrist; c = np.abs(neck(V)) < .02; d = V[c] - nk; V[c] = nk + d * (.078 / np.linalg.norm(d * [1, .9, 1], axis=1))[:, None]; return V
    A = np.array(list(P.values())); V, F = skinned(shirt, [-wrist - .05, hem - .06, -.24], [wrist + .05, nk[1] + .16, .26], .0125); V, F = trim(V, F, keep, snap); pin = np.maximum(1 - ss(0, .035, neck(V)), .8 * ss(wrist - .055, wrist - .03, np.abs(V[:, 0]))); np.savez_compressed(OUT + "cut_shirt.npz", V=V, F=F, pin=pin); print("shirt", V.shape, F.shape, flush=True)
    top = .062; shin = (P["LeftFoot"] - P["LeftLeg"]); shin /= np.linalg.norm(shin); down = lambda V: (V * [1, 1, 1] * np.where(np.arange(3) == 0, np.sign(V[:, :1]) + (V[:, :1] == 0), 1) - P["LeftFoot"]) @ shin - .022
    def trousers(X):
        o = cone(X, P["LeftUpLeg"] - [0, .01, 0], P["RightUpLeg"] - [0, .01, 0], .112, .112); o = join(o, cone(X * [.95, 1, 1.15], (H - [0, .03, 0]) * [.95, 1, 1.15], (H + [0, .16, 0]) * [.95, 1, 1.15], .142, .128), .03)
        for S in (L, R): o = join(o, cone(X, P[S + "UpLeg"] - [0, .06, 0], P[S + "Leg"], .092, .090), .02); o = join(o, cone(X, P[S + "Leg"], P[S + "Foot"] - [0, .06, 0], .090, .092), .02)
        return o
    keep = lambda V: (down(V) < 0) & (V[:, 1] < top)
    def snap(V): V = V.copy(); a = np.abs(down(V)) < .02; V[a] -= down(V)[a, None] * shin * np.stack([np.sign(V[a, 0]), 0 * V[a, 0] + 1, 0 * V[a, 0] + 1], 1); b = np.abs(V[:, 1] - top) < .02; V[b, 1] = top; return V
    V, F = skinned(trousers, [-.56, P["LeftFoot"][1] - .10, -.24], [.56, top + .08, .26], .0125); V, F = trim(V, F, keep, snap); np.savez_compressed(OUT + "cut_trousers.npz", V=V, F=F, pin=ss(top - .06, top - .03, V[:, 1])); print("trousers", V.shape, F.shape, flush=True)
    # the dress: one tube, fitted to the waist and from there a whole circle of cloth
    P, Q = rest("61_01"); H = (P["LeftUpLeg"] + P["RightUpLeg"]) / 2; NT = 256; th = np.arange(NT) / NT * 2 * np.pi; dr = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); waist = .052; bust = .240; ys = np.linspace(bust, waist, 30); shape = lambda X: bodies.shape(X, P, Q, dict(WHO["hers"], hands=.4)) - .006; cz = H[2]; rows = []
    for y in ys:
        c = np.array([0, y, P["Spine"][2]]); lo, hi = np.full(NT, .02), np.full(NT, .26)
        for _ in range(16): m = (lo + hi) / 2; inside = shape(c + dr * m[:, None]) < 0; lo = np.where(inside, m, lo); hi = np.where(inside, hi, m)
        lim = .150; r = np.minimum(lo, lim); r = np.convolve(np.r_[r[-6:], r, r[:6]], np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), "same")[6:-6]; rows.append(c + dr * r[:, None])
    B = np.array(rows); dip = .030 * np.cos(th * 2) * ss(6, 0, np.arange(30.))[:, None]; B[..., 1] += dip * .5; LEN = .68; NS = 52; w = B[-1]; rw = np.linalg.norm(w - w.mean(0), axis=1); s = np.linspace(0, LEN, NS + 1)[1:]; c = w.mean(0); lean = np.radians(38)
    S = np.stack([w + dr * (q * np.sin(lean)) + np.array([0, -q * np.cos(lean), 0]) for q in s]); flat = np.stack([w + dr * q * .98 for q in s]); V = np.concatenate([B, S]); Rr = np.concatenate([B, flat]); n = len(V); idx = np.arange(n * NT).reshape(n, NT); F = np.stack([idx[:-1], idx[1:], np.roll(idx, -1, 1)[1:], np.roll(idx, -1, 1)[:-1]], -1).reshape(-1, 4); pin = np.repeat(1 - ss(27, 31, np.arange(n)), NT); np.savez_compressed(OUT + "cut_dress.npz", V=V.reshape(-1, 3), F=F, R=Rr.reshape(-1, 3), pin=pin, shape=(n, NT), waist=30); print("dress", V.shape, flush=True)


# ---- wearing
def poses(take, a, b, speed, lead=36):
    """Both of them, 24 pictures a second: arms out, into the first step, then the dance"""
    n = int((b - a) / speed * 24); out = {}
    for who in ("his", "hers"):
        name = f"{SUB[who]}_{take}"; P0, _ = rest(name); L = []; q0 = bodies.pose(name, a); names, par, *_ = bodies.load(name); off = bodies.drawn(name)[0]
        from scipy.spatial.transform import Rotation as Ro, Slerp
        for i in range(lead + n):
            t = a + max(0, i - lead) * speed / 24; P, Q = bodies.pose(name, t)
            if i < lead:
                u = ss(4, lead - 4, i); loc = [Q[m] if par[j] < 0 else Q[names[par[j]]].T @ Q[m] for j, m in enumerate(names)]; P1, Q1 = [], []
                for j, m in enumerate(names):
                    r = Ro.from_matrix(loc[j]).as_rotvec(); r = Ro.from_rotvec(r * u).as_matrix() if j else loc[j]; P1.append(P[m] if j == 0 else P1[par[j]] + Q1[par[j]] @ off[j]); Q1.append(r if j == 0 else Q1[par[j]] @ r)
                P, Q = dict(zip(names, P1)), dict(zip(names, Q1))
            L.append((P, Q))
        for k in range(len(names)):  # take the shake out of the recording
            pass
        out[who] = L
    return out


def cache(path, X):
    """A .pc2: where every point is, picture by picture"""
    import struct
    X = np.asarray(X, "<f4"); open(path, "wb").write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, X.shape[1], 0., 1., X.shape[0]) + X.tobytes())


CLOTH = dict(shirt=dict(mass=.17, t=16., b=.45, air=1.5), trousers=dict(mass=.26, t=22., b=1.2, air=1.2), dress=dict(mass=.17, t=16., b=.38, air=1.3))
def drop(take, a, b, speed, only=None, tag=""):
    import bpy, time
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; T = poses(take, a, b, speed); n = len(T["his"]); lead = 36; S.frame_start = 0; S.frame_end = n; S.gravity = (0, -9.81, 0); g = .60; tmp = f"{OUT}tmp_{os.getpid()}_"
    def mesh(name, V, F, film):
        me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); cache(tmp + name + ".pc2", film); m = o.modifiers.new("film", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = tmp + name + ".pc2"; m.frame_start = 0; m.interpolation = "LINEAR"; return o
    made = {}
    for who in ("his", "hers"):
        P0, _ = rest(f"{SUB[who]}_{take}"); B = bones(f"{SUB[who]}_{take}"); z = np.load(OUT + f"cut_{who}_body.npz"); W = weights(z["V"], P0, B); o = mesh(who, z["V"], z["F"], [follow(z["V"], W, B, P0, *q) for q in T[who]]); c = o.modifiers.new("hit", "COLLISION"); o.collision.thickness_outer = .004; o.collision.cloth_friction = 6; o.collision.damping = .4
        for name in dict(his=("shirt", "trousers"), hers=("dress",))[who]:
            if only and who != only: continue
            z = np.load(OUT + f"cut_{name}.npz"); V = z["V"]; W = weights(V, P0, B, .06); o = mesh(name, V, z["F"], [follow(V, W, B, P0, *q) for q in T[who]]); vg = o.vertex_groups.new(name="pin"); [vg.add([int(i)], float(z["pin"][i]), "REPLACE") for i in np.nonzero(z["pin"] > .01)[0]]; k = CLOTH[name]
            m = o.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 9; s.time_scale = 1.; s.mass = k["mass"]; s.air_damping = k["air"]; s.tension_stiffness = s.compression_stiffness = k["t"]; s.shear_stiffness = k["t"] / 2.5; s.bending_stiffness = k["b"]; s.tension_damping = s.compression_damping = 6.; s.shear_damping = 4.; s.bending_damping = .5; s.vertex_group_mass = "pin"; s.pin_stiffness = 1.5; s.effector_weights.gravity = g; m.collision_settings.use_self_collision = False; m.collision_settings.distance_min = .004; m.collision_settings.collision_quality = 3; m.point_cache.frame_start = 0; m.point_cache.frame_end = n
            if "R" in z: o.shape_key_add(name="Basis"); q = o.shape_key_add(name="rest"); q.data.foreach_set("co", z["R"].ravel().astype(np.float32)); q.value = 0; s.rest_shape_key = q
            made.setdefault(who, {})[name] = (o, [])
    t0 = time.time()
    for f in range(n):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for d in made.values():
            for o, L in d.values(): e = o.evaluated_get(dg); x = np.empty(len(o.data.vertices) * 3, np.float32); e.data.vertices.foreach_get("co", x); L.append(x.reshape(-1, 3).copy())
        if f % 24 == 0: print(f"drop {f}/{n} {time.time() - t0:.0f}s", flush=True)
    for who, d in made.items(): names = list(T[who][0][0]); np.savez(OUT + f"{take}{tag}_{who}.npz", names=names, P=np.array([[p[k] for k in names] for p, q in T[who][lead:]], np.float32), Q=np.array([[q[k] for k in names] for p, q in T[who][lead:]], np.float32), **{k: np.array(L[lead:], np.float32) for k, (o, L) in d.items()})
    [os.remove(OUT + q) for q in os.listdir(OUT) if q.startswith(f"tmp_{os.getpid()}_")]


if __name__ == "__main__": cut() if sys.argv[1] == "cut" else drop(sys.argv[2], *(float(q) for q in sys.argv[3:6]), *sys.argv[6:])
