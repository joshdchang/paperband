"""What things are made of, close to: paint on paper, creases, fibres, packing card, and the marks fingers leave in clay. Each is drawn once as a picture, four things to a picture, and kept."""
import os, cv2, numpy as np, math
from scipy import ndimage as nd
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "maps")
def soft(q, N, s, a=0): g = nd.gaussian_filter(q.normal(size=(N // 4, N // 4)), np.maximum(np.asarray(s, float) / 4, .3), mode="wrap"); g = cv2.resize(g.astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC); return g / g.std()
def fine(q, N, s): g = nd.gaussian_filter(q.normal(size=(N, N)).astype(np.float32), s, mode="wrap"); return g / g.std()
def unit(a, k=2.6): return np.clip(a / (2 * k) + .5, 0, 1)


def creased(q, N, *layers):
    """a sheet screwed up and smoothed out again: flat facets that meet in creases"""
    from scipy.interpolate import LinearNDInterpolator
    from scipy.spatial import Delaunay
    H = np.zeros((N, N), np.float32); M = N // 2; y, x = np.mgrid[0:M, 0:M] / M; wx, wy = (nd.gaussian_filter(q.normal(size=(M, M)), 9) for _ in range(2)); x = x + wx / wx.std() * .0012; y = y + wy / wy.std() * .0012
    for n, a in layers:
        p = q.uniform(0, 1, (n, 2)); p = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); z = np.tile(q.normal(0, 1, n), 9); on = np.all((p > -.3) & (p < 1.3), 1); H += a * cv2.resize(LinearNDInterpolator(Delaunay(p[on]), z[on])(x, y).astype(np.float32), (N, N), interpolation=cv2.INTER_LINEAR)
    H = nd.gaussian_filter(H, 1.0); fold = nd.gaussian_laplace(H, 2.0); return H / H.std(), fold / fold.std()


def brushed(q, N, n=210):
    """a wide dry brush, over and over: how light the paint is, and how thick"""
    T = .5 + .06 * soft(q, N, (260, 60)); D = np.zeros((N, N), np.float32)
    for i in range(n):
        l = q.uniform(.22, .62) * N; wd = q.uniform(.035, .095) * N; a = q.normal(0, .13) + (.25 if q.uniform() < .12 else 0); c = q.uniform(0, N, 2); R = int(l * .56 + wd); o = np.arange(-R, R); V, U = np.meshgrid(o, o); u = U * math.cos(a) + V * math.sin(a); v = -U * math.sin(a) + V * math.cos(a) + .06 * wd * np.sin(u / l * 5 + i)
        k = int(wd) + 8; hair = nd.gaussian_filter1d(q.normal(size=k), 1.1); hair /= hair.std(); load = nd.gaussian_filter1d(q.normal(size=k), 5.); load /= load.std(); j = np.clip((v / wd + .5) * (k - 1), 0, k - 1); hv = np.interp(j, np.arange(k), hair); lv = np.interp(j, np.arange(k), load); t = u / l + .5
        dry = np.clip((1.02 - t + .10 * hv + .06 * lv) / .16, 0, 1) * np.clip((t + .02 + .02 * hv) / .03, 0, 1) * np.clip((.5 - np.abs(v / wd) + .03 * hv) / .05, 0, 1); al = np.clip(dry - np.clip((t - .55) * 1.5, 0, 1) * (hv > .1) * .8, 0, 1) * q.uniform(.55, .95); tone = np.clip(q.normal(.5, .20), .06, .94) + .060 * hv + .045 * lv
        ix = np.arange(int(c[0]) - R, int(c[0]) + R) % N; iy = np.arange(int(c[1]) - R, int(c[1]) + R) % N; g = np.ix_(ix, iy); T[g] = T[g] * (1 - al) + tone * al; D[g] = D[g] * (1 - al) + al * (.5 + .22 * hv + .3 * np.exp(-((np.abs(v / wd) - .47) / .03) ** 2))
    for i in range(200): c = tuple(int(v) for v in q.uniform(0, N, 2)); r = float(q.exponential(1.5) + 1); s = q.choice((.04, .97)); cv2.ellipse(T, c, (int(r * q.uniform(.8, 1.6)), int(r)), q.uniform(0, 180), 0, 360, float(s), -1, cv2.LINE_AA)  # flicked off the end of it
    return np.clip(T, 0, 1), np.clip(D, 0, 1)


def threads(q, N, n, l, w=(1, 2), curl=.6):
    """loose fibres lying about in the pulp"""
    A = np.zeros((N, N), np.float32)
    for i in range(n): k = 14; a = q.uniform(0, 2 * math.pi) + np.cumsum(q.normal(0, curl, k)) * .5; s = q.uniform(*l) / k; p = q.uniform(0, N, 2) + np.cumsum(np.c_[np.cos(a), np.sin(a)] * s, 0); cv2.polylines(A, [(p * 16).astype(np.int32)], False, float(q.uniform(.35, 1)), int(q.integers(w[0], w[1] + 1)), cv2.LINE_AA, 4)
    return A


def paper(N=2048):
    q = np.random.default_rng(3); T, D = brushed(q, N); H, fold = creased(q, N, (34, .8), (190, .62), (800, .30)); tooth = np.clip(fine(q, N, 1.5) * .6 + fine(q, N, 3.2) * .6, -2, 2); lint = threads(q, N, 5200, (24, 90)); B = unit(tooth * .75 + lint * 1.5 + (D - .5) * 1.6, 3.2); worn = np.clip(np.abs(fold) - 1.2, 0, 3) / 3 * np.clip(.7 + .4 * soft(q, N, 30), 0, 1); speck = threads(q, N, 900, (8, 26), (2, 3), .2)
    return np.stack([T, unit(H), B, np.clip(worn * .9 + 0 * speck, 0, 1)], -1)


def card(N=2048):
    """packing card: brown pulp with everything in it; the ribs showing through; where the face of it has been torn away"""
    q = np.random.default_rng(8); tone = .5 + .10 * soft(q, N, (90, 220)) + .06 * soft(q, N, 14); f = threads(q, N, 9000, (14, 60), (1, 2), .35); d = threads(q, N, 5200, (5, 24), (1, 2), .3); tone = tone + .20 * f - .24 * d; blot = np.clip(soft(q, N, 150) - 1.1, 0, 1); tone -= .16 * nd.gaussian_filter(blot, 2) + .14 * np.exp(-((blot - .12) / .05) ** 2)
    H, fold = creased(q, N, (26, 1.), (90, .3)); height = unit(fine(q, N, 1.4) * .7 + f * 1.5 + d * .8, 3.); r = nd.gaussian_filter(q.normal(size=(N, N)), (22, 40), mode="wrap"); r = r / r.std() + .30 * soft(q, N, 7); return np.stack([np.clip(tone, 0, 1), unit(H), height, unit(r, 2.)], -1)


def thumbs(N=2048, n=150):
    """clay that has been handled: ridges off real fingers, never whole; dents; nicks from a nail; scratches; lint"""
    q = np.random.default_rng(14); R = np.zeros((N, N), np.float32); P = np.zeros((N, N), np.float32); S = np.zeros((N, N), np.float32)
    for i in range(n):
        rx, ry = q.uniform(.045, .075) * N, q.uniform(.060, .105) * N; k = int(ry * 1.5); o = np.arange(-k, k); X, Y = np.meshgrid(o, o); a = q.uniform(0, 2 * math.pi); x, y = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); slip = q.uniform(-.5, .5); x = x + slip * y * .4
        wob = nd.gaussian_filter(q.normal(size=(2 * k, 2 * k)), 16); wob = wob / wob.std(); cx, cy = q.uniform(-.35, .35) * rx, q.uniform(.15, 1.2) * ry; rr = np.hypot((x - cx) * 1.25, (y - cy) * (.75 if q.uniform() < .6 else 1.1)) + 5.5 * wob; per = q.uniform(10.5, 13.5); e = np.hypot(x / rx, y / ry); br = nd.gaussian_filter(q.normal(size=(2 * k, 2 * k)), 5); br = br / br.std()
        m = np.clip((1.0 - e) / .35, 0, 1) * np.clip(.75 + .55 * wob * .6 + .35 * br, 0, 1) * q.uniform(.25, 1.); rid = np.sin(2 * math.pi * rr / per); rid = np.clip(rid * 1.3 + .3, -1, 1); dent = -np.exp(-(e / .85) ** 4) + .55 * np.exp(-((e - 1.12) / .16) ** 2) * np.clip(.5 + .5 * np.cos(np.arctan2(y, x) - q.uniform(0, 6)), 0, 1)
        c = q.integers(0, N, 2); g = np.ix_((c[0] + o) % N, (c[1] + o) % N); al = np.clip((1.05 - e) / .3, 0, 1); R[g] = R[g] * (1 - al) + rid * m; P[g] = P[g] * (1 - .7 * al) + dent * q.uniform(.4, 1.)
    for i in range(120):  # a nail
        c = q.uniform(0, N, 2); a = q.uniform(0, 6.28); r = q.uniform(16, 34); t = np.linspace(-.8, .8, 14); p = c + r * np.c_[np.cos(t + a), np.sin(t + a)]; cv2.polylines(S, [(p * 16).astype(np.int32)], False, float(q.uniform(.5, 1)), int(q.integers(2, 5)), cv2.LINE_AA, 4)
    drag = threads(q, N, 420, (60, 260), (1, 2), .04); lint = threads(q, N, 260, (16, 60), (1, 1), 1.); pit = fine(q, N, 2.2); S = np.clip(nd.gaussian_filter(S, .8) + .45 * drag + .8 * np.clip(pit - 2.5, 0, 1), 0, 1)
    return np.stack([R * .5 + .5, unit(nd.gaussian_filter(P, 2), 1.4), S, lint], -1)


def get(name):
    f = os.path.join(HERE, name + ".npy"); src = os.path.getmtime(__file__)
    if not os.path.exists(f) or os.path.getmtime(f) < src: os.makedirs(HERE, exist_ok=True); a = globals()[name](); t = f + f".{os.getpid()}.npy"; np.save(t, np.clip(a, 0, 1).astype(np.float16)); os.replace(t, f)
    return np.load(f).astype(np.float32)
def image(name):
    import bpy
    if name in bpy.data.images: return bpy.data.images[name]
    a = get(name); im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(a.ravel()); im.pack(); return im
if __name__ == "__main__":
    for n in ("paper", "card", "thumbs"): a = get(n); cv2.imwrite(os.path.join(HERE, n + ".png"), np.vstack([np.hstack([a[:1024, :1024, 0], a[:1024, :1024, 1]]), np.hstack([a[:1024, :1024, 2], a[:1024, :1024, 3]])]) * 255)
