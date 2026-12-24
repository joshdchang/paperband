"""A quick flat look at the clothes, from the front and from the side:  python peek.py cut | TAKE f f f ... -> out/peek.png"""
import sys, numpy as np, cv2
O = "out/worn/"; Z = lambda n: np.load(O + n + ".npz"); s = 300
def draw(im, V, F, ax, x0, y0, col):  # the sheets add up, as they will in the X-ray
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; k = np.clip(.10 / np.maximum(np.abs(n[:, 2 if ax == 0 else 0]), .12), 0, .8); p = np.round(np.c_[x0 + V[:, ax] * s, y0 - V[:, 1] * s] * 16).astype(np.int32); t = np.zeros(im.shape[:2], np.float32)
    for f, q in zip(F, k):
        a = p[f]; lo = np.maximum(a.min(0) // 16 - 1, 0); hi = a.max(0) // 16 + 2; m = np.zeros((max(1, hi[1] - lo[1]), max(1, hi[0] - lo[0])), np.float32); cv2.fillConvexPoly(m, (a - lo * 16).astype(np.int32), float(q), 8, 4); r = t[lo[1]:hi[1], lo[0]:hi[0]]; r += m[:r.shape[0], :r.shape[1]]
    im += t[..., None] * np.array(col)
C = dict(shirt=(.1, .45, 1.), trousers=(.1, .3, .7), dress=(.15, .75, 1.)); o = []
if sys.argv[1] == "cut":
    for names in (("shirt", "trousers"), ("dress",)):
        for ax in (0, 2): im = np.zeros((640, 640, 3), np.float32); [draw(im, Z("cut_" + n)["V"], Z("cut_" + n)["F"], ax, 320, 210, C[n]) for n in names]; o.append(im)
    print({n: (Z("cut_" + n)["V"].min(0).round(2).tolist(), Z("cut_" + n)["V"].max(0).round(2).tolist()) for n in C})
else:
    import os; D = {w: Z(f"{sys.argv[1]}_{w}") for w in ("his", "hers") if os.path.exists(O + f"{sys.argv[1]}_{w}.npz")}; F = {n: Z("cut_" + n)["F"] for n in C}
    for f in map(int, sys.argv[2:]): im = np.zeros((640, 640, 3), np.float32); c = np.mean([d["P"][f, 0] for d in D.values()], 0); c[1] = min(d["P"][f, :, 1].min() for d in D.values()); [draw(im, d[n][f] - c, F[n], 0, 320, 610, C[n]) for d in D.values() for n in C if n in d]; o.append(im)
k = min(4, len(o)); o += [o[0] * 0] * (-len(o) % k); cv2.imwrite("out/peek.png", np.clip(np.vstack([np.hstack(o[i:i + k]) for i in range(0, len(o), k)]) * 255, 0, 255))
