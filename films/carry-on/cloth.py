"""Clothes, cut and dropped. Every piece is a flat tube, a front and a back joined at the sides, laid out in the pose it is in and given more cloth than it needs, so Blender has to find somewhere to put the rest: creases, gathers, an
elbow. Seams, hems and lace are a map of how thick the cloth is.   ./blend.sh cloth.py shirt|limp|bodice|skirt   -> out/cloth/"""
import sys, os, math, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out/cloth/"
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def smooth_path(P, n):
    """A curve through points, n places evenly along it, with the way it faces"""
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; c = CubicSpline(t, P); f = np.linspace(0, t[-1], 2000); q = c(f); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.interp(np.linspace(0, s[-1], n), s, f); d = c(x, 1); d /= np.linalg.norm(d, axis=1, keepdims=True); return c(x), d, s[-1]


def tube(cen, side, half, nu, fat=.012, pleat=None, seed=0):
    """cen (nv,2), side (nv,2) unit across, half (nv,): grid (2, nv, nu, 3), front then back, the edges shared in place"""
    nv = len(cen); u = np.sin(np.linspace(-1, 1, nu) * np.pi / 2) * .35 + np.linspace(-1, 1, nu) * .65; g = np.random.default_rng(seed); X = np.zeros((2, nv, nu, 3))
    for k, s in ((0, 1), (1, -1)):
        X[k, ..., :2] = cen[:, None] + side[:, None] * (half[:, None] * u)[..., None]; X[k, ..., 2] = s * fat * np.sqrt(np.clip(1 - u ** 2, 0, 1))
        if pleat is not None: X[k, ..., 2] += pleat(k, np.linspace(0, 1, nv)[:, None], u[None]) * (1 - u[None] ** 6)
    n = g.standard_normal((2, nv, nu)); from scipy.ndimage import gaussian_filter; n = gaussian_filter(n, (0, 3, 3)); X[..., 2] += .0035 * n / n.std() * (1 - u ** 8); X[..., 2] -= X[..., 2].min() - .001; return X, u


def drop(name, X, R, pin, **k):
    """One flat tube, dropped"""
    _, nv, nu, _ = X.shape; idx = np.arange(2 * nv * nu).reshape(2, nv, nu); idx[1, :, 0] = idx[0, :, 0]; idx[1, :, -1] = idx[0, :, -1]; return settle(X.reshape(-1, 3), R.reshape(-1, 3), [idx], np.stack([pin, pin]).reshape(-1), **k)[..., idx, :]


def settle(X, R, grids, pin, frames=36, bend=.4, gravity=.25, tension=12., film=None):
    """X start and R at rest, every place in the garment; grids: which places make up each piece, (2, nv, nu) of them, pieces sharing places where they are sewn. film: a list of X, one a frame, that the pinned parts follow"""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; used = np.unique(np.concatenate([g.ravel() for g in grids])); to = -np.ones(len(X), int); to[used] = np.arange(len(used))
    F = [(a, b, c, d) if k == 0 else (d, c, b, a) for g in grids for k in (0, 1) for a, b, c, d in zip(*(to[q].ravel() for q in (g[k, :-1, :-1], g[k, :-1, 1:], g[k, 1:, 1:], g[k, 1:, :-1])))]
    flat = lambda A: np.asarray(A)[used]; me = bpy.data.meshes.new("cloth"); me.from_pydata(flat(X).tolist(), [], [tuple(map(int, f)) for f in F]); o = bpy.data.objects.new("cloth", me); S.collection.objects.link(o); o.shape_key_add(name="Basis"); k = o.shape_key_add(name="rest"); k.data.foreach_set("co", flat(R).ravel().astype(np.float32)); k.value = 0
    vg = o.vertex_groups.new(name="pin"); P = pin[used]; [vg.add([int(i)], float(P[i]), "REPLACE") for i in np.nonzero(P > 0)[0]]
    if film is not None:
        for f, Y in enumerate(film):
            q = o.shape_key_add(name=f"f{f}"); q.data.foreach_set("co", flat(Y).ravel().astype(np.float32))
            for t, v in ((f, 0.), (f + 1, 1.), (f + 2, 0.)): q.value = v; q.keyframe_insert("value", frame=t)
    m = o.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 7; s.mass = .15; s.air_damping = 2.; s.tension_stiffness = s.compression_stiffness = tension; s.shear_stiffness = tension / 2; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = 8.; s.bending_damping = .8; s.vertex_group_mass = "pin"; s.pin_stiffness = 1.; s.rest_shape_key = k; s.effector_weights.gravity = gravity; m.collision_settings.use_self_collision = False; m.collision_settings.distance_min = .002; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); fl = bpy.context.object; fl.modifiers.new("c", "COLLISION"); fl.collision.thickness_outer = .002; fl.collision.cloth_friction = 12; out = []
    for f in range(1, frames + 1):
        S.frame_set(f)
        if film is None and f < frames: continue
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(used) * 3, np.float32); e.data.vertices.foreach_get("co", a); B = np.zeros((len(X), 3), np.float32); B[used] = a.reshape(-1, 3); out.append(B)
    return np.stack(out) if film is not None else out[0]


# ---- his shirt, her dress: everything in the case's own metres, x across, y up, the case's middle at 0,0
# His arm goes out of the case: caught in the lid, with the cuff on the belt behind him
ARM = [(.120, .146), (.186, .128), (.240, .074), (.286, .012), (.350, -.020), (.448, -.004)]
ARM2 = [(-.120, .146), (-.178, .118), (-.198, .035), (-.176, -.052), (-.100, -.082)]


def folds(seed, amp, waves):
    g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, (2, len(waves))); am = g.uniform(.6, 1.4, (2, len(waves))); return lambda k, v, x: amp(v) * sum(am[k, i] * np.sin(q * x * np.pi + ph[k, i] + 1.3 * np.sin(3.1 * v + i)) for i, q in enumerate(waves)) / len(waves) ** .5
def longer(X, side, along, more=1.05, y=None):
    """The same piece at rest: as wide as the way across really is, folds and all, and a bit more"""
    d = np.linalg.norm(np.diff(X, axis=2), axis=-1); w = np.concatenate([np.zeros(d.shape[:2] + (1,)), np.cumsum(d, 2)], 2); w -= w[..., -1:] / 2; R = np.zeros_like(X); R[..., 0] = w * more * side; R[..., 1] = along[None, :, None]; R[..., 2] = np.array([.004, 0])[:, None, None]; m = (R[0] + R[1]) / 2; R[:, :, 0, :2] = m[None, :, 0, :2]; R[:, :, -1, :2] = m[None, :, -1, :2]; return R
NV, NU, NA = 104, 78, 100; HALF = ([-.235, -.05, .066, .084, .120, .165, .196, .210, .232], [.156, .148, .148, .140, .125, .122, .127, .112, .056])
def shirt_parts(arm=ARM, arm2=ARM2):
    """One garment: the body is open down the side from the armpit to the shoulder, and there each sleeve begins, stitch for stitch, in the same places the body ends"""
    y = np.linspace(-.235, .232, NV); half = np.interp(y, *HALF); half = np.convolve(np.pad(half, 1, "edge"), np.ones(3) / 3, "valid"); r0, r1 = np.searchsorted(y, .076), np.searchsorted(y, .203); m = r1 - r0 + 1; fat = .016
    B, u = tube(np.stack([y * 0, y], 1), np.tile([[1., 0]], (NV, 1)), half, NU, fat, folds(9, lambda v: .0080 * (1 - ss(.80, .97, v)) * (.55 + .45 * np.sin(5 * v + 1)), (2.7, 4.4, 6.3, 8.9)), seed=4); RB = longer(B, 1, y * 1.09); a = np.linspace(-1, 1, m); mid = B[..., 2].mean()
    for side in (0, -1):  # open the sides
        w = ss(.62, 1., u if side else -u)
        for k, s in ((0, 1), (1, -1)): z = mid + s * .013 * np.sqrt(1 - a ** 2); B[k, r0:r1 + 1, :, 2] = B[k, r0:r1 + 1, :, 2] * (1 - w) + z[:, None] * w; RB[k, r0:r1 + 1, side, 2] = .002 + s * .002 * np.sqrt(1 - a ** 2)
    idx = np.arange(2 * NV * NU).reshape(2, NV, NU); inn = np.r_[np.arange(0, r0 + 1), np.arange(r1, NV)]; idx[1, inn, 0] = idx[0, inn, 0]; idx[1, inn, -1] = idx[0, inn, -1]; X, R, G, pin = [B.reshape(-1, 3)], [RB.reshape(-1, 3)], [idx], np.zeros((2, NV, NU)); pin[:, -3:] = 1; pin[:, :, NU // 2 - 1:NU // 2 + 1] = .5; pin = [pin.ravel()]; at = 2 * NV * NU
    for path, side, sg, seed in ((arm, -1, 1, 1), (arm2, 0, -1, 7)):
        rows = np.arange(r0, r1 + 1)[::sg]; edge = B[:, rows, side]; redge = RB[:, rows, side]; P = np.array(path, float); P[0] = edge[0, :, :2].mean(0); c, d, L = smooth_path(P, NA); t = np.linspace(0, 1, NA); hw = .5 * np.linalg.norm(edge[0, -1, :2] - edge[0, 0, :2]); h = hw + (.034 - hw) * t ** .62; sd = np.stack([-d[:, 1], d[:, 0]], 1); A, au = tube(c, sd, h, m, .013, folds(seed, lambda v: .0052 * ss(.02, .16, v) * (1 - ss(.86, .92, v)), (2.3, 3.6, 5.1)), seed=seed); A[..., 2] += mid - A[:, :8, :, 2].mean()
        keep = (1 - ss(0, .17, t))[None, :, None, None]; A = A + (edge[:, None] - A[:, :1]) * keep; w = longer(A, 1, t)[..., 0]; w = w - (w[:, :, :1] + w[:, :, -1:]) / 2; ry = redge[..., 1]; ym = (ry[0, 0] + ry[0, -1]) / 2; RA = np.zeros_like(A); RA[..., 1] = ym + (ry[:, None] - ym) * keep[..., 0] + sg * w * (1 - keep[..., 0]); RA[..., 0] = redge[:, None, :, 0] * keep[..., 0] + redge[0, m // 2, 0] * (1 - keep[..., 0]) + sg * (t * L * 1.12)[None, :, None]; RA[..., 2] = redge[:, None, :, 2]
        g = np.arange(2 * NA * m).reshape(2, NA, m) + at; g[1, :, 0] = g[0, :, 0]; g[1, :, -1] = g[0, :, -1]; g[:, 0] = idx[:, rows, side]; p = np.zeros((2, NA, m)); p[:, -9:] = 1; X.append(A.reshape(-1, 3)); R.append(RA.reshape(-1, 3)); G.append(g); pin.append(p.ravel()); at += 2 * NA * m
    return np.concatenate(X), np.concatenate(R), G, np.concatenate(pin)
def shirt(): X, R, G, pin = shirt_parts(); Y = settle(X, R, G, pin, frames=22, bend=.12, gravity=.2); np.savez_compressed(OUT + "shirt.npz", body=Y[G[0]], arm=Y[G[1]], arm2=Y[G[2]])


LIMP = [(.120, .146), (.186, .130), (.250, .085), (.292, .015), (.312, -.065), (.318, -.150)]
def limp(): X, R, G, pin = shirt_parts(LIMP); Y = settle(X, R, G, pin, frames=22, bend=.12, gravity=.2); np.savez_compressed(OUT + "shirt_limp.npz", arm=Y[G[1]])


class Arm:
    """His arm, anywhere between hanging out of the case and round her. Both ends of that were dropped as cloth; between them it turns at every inch of its length, elbow first and cuff last, and never gets longer or shorter"""
    def __init__(s):
        s.B, s.A = np.load(OUT + "shirt.npz")["arm"], np.load(OUT + "shirt_limp.npz")["arm"]; s.t = np.linspace(0, 1, NA); s.q = []
        for X, P in ((s.A, LIMP), (s.B, ARM)): c, d, L = smooth_path(P, NA); n = np.stack([-d[:, 1], d[:, 0]], 1); v = X[..., :2] - c[None, :, None]; s.q.append((np.unwrap(np.arctan2(d[:, 1], d[:, 0])), L, np.stack([(v * d[None, :, None]).sum(-1), (v * n[None, :, None]).sum(-1), X[..., 2]], -1), c))
    def at(s, f):
        """f: frames since it began to move"""
        u = np.clip((f - 13 * s.t) / 44., 0, 1); w = u * u * (3 - 2 * u); k = np.maximum(f - 44 - 13 * s.t, 0) / 24.; w = w + .05 * np.exp(-3.2 * k) * np.sin(9 * k) * s.t; (a, La, qa, ca), (b, Lb, qb, cb) = s.q
        th = lambda w: a * (1 - w) + b * w; go = lambda h: np.concatenate([[[0, 0]], np.cumsum(np.stack([np.cos((h[1:] + h[:-1]) / 2), np.sin((h[1:] + h[:-1]) / 2)], 1), 0)]) / (NA - 1); h = th(w); L = La * (1 - w) + Lb * w; c = cb[0] + go(h) * L.mean() + (cb - cb[0] - go(b) * Lb) * w[:, None] + (ca - ca[0] - go(a) * La) * (1 - w)[:, None]
        m = np.maximum(w, 1 - ss(0, .16, s.t))[None, :, None, None]; q = qa * (1 - m) + qb * m; d = np.stack([np.cos(h), np.sin(h)], 1); n = np.stack([-d[:, 1], d[:, 0]], 1); return np.concatenate([c[None, :, None] + q[..., :1] * d[None, :, None] + q[..., 1:2] * n[None, :, None], q[..., 2:]], -1).astype(np.float32)


def bodice():
    nv, nu = 60, 60; y = np.linspace(-.005, .150, nv); half = np.interp(y, [-.005, .012, .06, .105, .150], [.054, .054, .066, .080, .064]); half = np.convolve(np.pad(half, 3, "edge"), np.ones(7) / 7, "valid"); X, u = tube(np.stack([y * 0, y], 1), np.tile([[1., 0]], (nv, 1)), half, nu, .018, folds(2, lambda v: .0030 * (1 - ss(.35, .7, v)), (3.1, 5.2, 7.7)), seed=11); R = longer(X, 1, y * 1.05, 1.02); pin = np.zeros((nv, nu)); pin[-1] = 1; pin[:2] = 1; np.savez_compressed(OUT + "dress_body.npz", body=drop("bodice", X, R, pin, frames=22, bend=.12, gravity=.2))
def skirt():
    nv, nu = 110, 170; t = np.linspace(0, 1, nv); y = .004 - .262 * t; half = .054 + (.205 - .054) * t ** .80; g = np.random.default_rng(3); ph = g.uniform(0, 6.28, (2, 4)); am = g.uniform(.6, 1.3, (2, 4))
    def pleat(k, v, x): return (.0035 + .017 * v ** .8) * sum(am[k, i] * np.sin(q * x * np.pi + ph[k, i] + .5 * np.sin(2.2 * v + i)) for i, q in enumerate((4.3, 6.1, 9.2, 12.7))) / 2.1
    X, u = tube(np.stack([y * 0, y + .012 * 0], 1), np.tile([[1., 0]], (nv, 1)), half, nu, .012, pleat, seed=5); X[..., 1] += .018 * (X[..., 0] / .205) ** 2 * t[None, :, None]  # the hem curves up at the sides
    d = np.linalg.norm(np.diff(X, axis=2), axis=-1); wide = np.concatenate([np.zeros((2, nv, 1)), np.cumsum(d, 2)], 2); wide -= wide[..., -1:] / 2; R = X.copy(); R[..., 0] = wide * 1.06; R[..., 1] = y[None, :, None] * 1.03; R[..., 2] = np.array([.004, 0])[:, None, None]; R[1, :, 0] = R[0, :, 0]; R[1, :, -1] = R[0, :, -1]; pin = np.zeros((nv, nu)); pin[:2] = 1
    np.savez_compressed(OUT + "dress_skirt.npz", skirt=drop("skirt", X, R, pin, frames=22, bend=.12, gravity=.2))


if __name__ == "__main__": os.makedirs(OUT, exist_ok=True); [globals()[a]() for a in sys.argv[1:]]
