"""The picture as a print: Blender's light decides what is lit and whose shadow falls where, then the whole thing is cut out of a black block.

    .venv/bin/python carve.py SHOT [canvas height] [beat] [seed]     out/SHOT.png + out/SHOT_empty.png + out/SHOT.json -> out/SHOT_cut.png

Everything is black until it is cut. The cuts all follow one grain: rings spreading from her horn, bent round every body they meet, so the song is the wood the building is made of.
Nothing is a filter over the render: every cut is its own tapered shape, and every edge of a shadow is a knife line."""
import sys, json, cv2, numpy as np
from functools import lru_cache
from pathlib import Path
from scipy.interpolate import RBFInterpolator
from contourpy import contour_generator

HERE = Path(__file__).resolve().parent; BLOCK = np.array([20, 11, 12], np.float32)  # BGR, the black ink
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), float(s), borderType=cv2.BORDER_REFLECT)
step = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
@lru_cache(40)
def noise(h, w, s, seed): g = np.random.default_rng(seed); q = max(1, int(s / 4)); n = blur(g.standard_normal((h // q + 9, w // q + 9)).astype(np.float32), s / q); n = (n - n.mean()) / n.std(); return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
bgr = lambda h: np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)


# the inks: what is flat behind the cloth, and the second one laid on where the lamp is
INK = {"#ff3a20": ("#f0180f", "#ff6a2a"), "#ff9238": ("#ff7a12", "#ffc23c"), "#ffb83a": ("#f2a516", "#ffe07a"), "#ff6a6a": ("#f2527a", "#ffb09a"), "#ffdc9a": ("#efd9a4", "#fff6da"), "#3a62ff": ("#2f52ff", "#7fb4ff"), "#4fd0b0": ("#27b094", "#a8f0d0"), "#ffffff": ("#1c2a5c", "#31468c")}


def crooked(meta, h, w, seed, how=.075, sway=0.):
    """Nobody ruled these windows. Moves every corner a little, and everything between goes with it. -> maps to read the render through, and the moved corners"""
    g = np.random.default_rng(seed); A = np.array([m["at"] for m in meta]) * [w, h]; W = np.linalg.norm(A[:, 1] - A[:, 0], axis=1)[:, None, None]; B = A + np.clip(g.normal(0, how, A.shape), -.13, .13) * W; mid = np.array([w / 2, h / 2]); r = (B - mid) / h
    B = B + np.stack([.020 * h * np.sin(r[..., 1] * 3.3 + .7), .016 * h * np.sin(r[..., 0] * 2.6 - .4)], -1); B = B + np.stack([sway * h * (.6 - B[..., 1] / h), 0 * B[..., 1]], -1); fit = RBFInterpolator(B.reshape(-1, 2), (A - B).reshape(-1, 2), kernel="thin_plate_spline", smoothing=.0, degree=1); n = 28; gy, gx = np.mgrid[0:h:n * 1j, 0:w:(n * 16 // 9) * 1j]; f = fit(np.c_[gx.ravel(), gy.ravel()]).reshape(*gx.shape, 2).astype(np.float32); f = cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC); y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x + f[..., 0], y + f[..., 1], B, lambda p: np.array(p) - fit(np.array(p)[None])[0]


def knife(soft, at, eps, least):
    """A soft shadow, cut out with a blade: straight strokes, hard corners"""
    m = (soft < at).astype(np.uint8); C, H = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = np.zeros_like(m); keep = [cv2.approxPolyDP(c, eps, True) for c in C if cv2.contourArea(c) > least]; cv2.fillPoly(out, keep, 1) if keep else None; return out


def cuts(phi, along, s, long, q, tone, colour, canvas, seed=0, only=None):
    """Along every line of the grain, one gouge after another: goes in at a point, widens as far as the light asks, lifts out. phi, tone, colour are small maps, q times smaller than the canvas.
    along: how far round the grain a place is, in gouges; it and phi decide where each one starts, so a gouge keeps its place in the wood from drawing to drawing"""
    gy, gx = np.gradient(phi); steep = np.hypot(gx, gy) + 1e-4; room = np.minimum(s / steep, 3.4 * s / q) * q; h, w = phi.shape; lines = contour_generator(z=phi); d_ = s / q; hand = noise(h, w, 2.5, 900 + seed)
    for K in range(int(np.floor(phi.min() / d_)), int(np.ceil(phi.max() / d_)) + 1):
        R = np.random.default_rng((seed, K + 5000)); u0 = R.uniform(); L = (K + .5 + R.uniform(-.12, .12)) * d_
        for P in lines.lines(L):
            i, j = np.clip(P[:, 1].round().astype(int), 0, h - 1), np.clip(P[:, 0].round().astype(int), 0, w - 1); u = along(P[:, 0], P[:, 1], L) / long + u0; u = u + .30 * np.sin(u * 2.1 + K); n = np.floor(u).astype(int); br = np.r_[0, np.flatnonzero(np.diff(n)) + 1, len(n)]; dist = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] * q; back = u[-1] < u[0]
            for a, b in zip(br[:-1], br[1:]):
                if b - a < 3: continue
                b1 = min(b, len(n) - 1); l = dist[b1] - dist[a]
                if l < s * .9 or (only is not None and not only[i[a:b], j[a:b]].any()): continue
                t = np.linspace(dist[a], dist[b1] + s * .12, max(5, int(l / (s * .5)))); x, y = np.interp(t, dist, P[:, 0]), np.interp(t, dist, P[:, 1]); ii, jj = np.clip(y.round().astype(int), 0, h - 1), np.clip(x.round().astype(int), 0, w - 1); v = (t - t[0]) / (t[-1] - t[0]); v = 1 - v if back else v
                k = tone[ii, jj] * room[ii, jj]; k = np.minimum(k, room[ii, jj] * 1.25) * np.minimum(1, np.minimum(v * l / s / 2.6, (1 - v) * l / s / 1.1) ** .7) * (1 + .13 * hand[ii, jj])
                if k.max() < 1.1: continue
                tx, ty = np.gradient(x), np.gradient(y); m = np.hypot(tx, ty) + 1e-6; nx, ny = -ty / m * k / 2, tx / m * k / 2; X, Y = x * q + q / 2, y * q + q / 2; m = len(t) // 2; c = colour[ii[m], jj[m]] * (.90 + .16 * ((n[a] * .618 + K * .381) % 1))
                cv2.fillPoly(canvas, [np.round(np.r_[np.c_[X + nx, Y + ny], np.c_[X - nx, Y - ny][::-1]] * 16).astype(np.int32)], tuple(map(float, np.clip(c, 0, 255))), cv2.LINE_AA, 4)
    return canvas


def carve(lit, empty, meta, H=2160, beat=0., seed=3, s=None, sway=0., reach=9., loud=1.):
    """lit, empty: the render with everybody in it and with nobody, BGR 0 to 1. beat: how many rings have left the horn; reach: how far the song has got, in window widths; loud: how deep it cuts the wall"""
    W = H * 16 // 9; q = 4; h, w = H // q, W // q; g = np.random.default_rng(seed); mx, my, B, moved = crooked(meta, H, W, seed + 1, sway=sway); fx, fy = mx * lit.shape[1] / W, my * lit.shape[0] / H; see = lambda a: cv2.remap(a, fx, fy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    A, E = see(lit), see(empty); win = np.zeros((H, W), np.uint8); which = np.full((H, W), 255, np.uint8); on = [i for i, m in enumerate(meta)]; size = np.median(np.linalg.norm(B[:, 1] - B[:, 0], axis=1)); s = s or max(11., size / 34)
    for i in on: P = B[i] + g.normal(0, .006, (4, 2)) * size; cv2.fillPoly(win, [P.round().astype(np.int32)], 1); cv2.fillPoly(which, [P.round().astype(np.int32)], i)
    lum = lambda a: cv2.max(cv2.max(a[..., 0], a[..., 1]), a[..., 2]); lit_ = np.zeros((H, W), np.uint8); [lit_.__setitem__(which == i, 1) for i in on if meta[i]["on"]]; ratio = np.where(lit_ > 0, blur(lum(A), size / 260) / (blur(lum(E), size / 260) + 1e-3), 1).astype(np.float32); body = knife(ratio, .60, size / 330, (size / 26) ** 2) * lit_ * (lum(E) > .30)
    small = lambda a, i=cv2.INTER_AREA: cv2.resize(a, (w, h), interpolation=i); near = lambda a: a[q // 2::q, q // 2::q][:h, :w]; bs, ws, wh, ls = near(body), near(win), near(which), near(lit_); y, x = np.mgrid[0:h, 0:w].astype(np.float32); sz = size / q; across = lambda x, y, L: x; down = lambda x, y, L: y

    # the grain: rings from the horn, never quite round, and every body a knot in it
    src = moved(np.array(next(m["horn"] for m in meta if m.get("horn"))) * [W, H]) / q; r = np.hypot(x - src[0], (y - src[1]) * 1.06); far = cv2.distanceTransform((bs == 0).astype(np.uint8), cv2.DIST_L2, 5); R = r + .030 * h * noise(h, w, .11 * h, seed + 5) + .0055 * h * noise(h, w, .03 * h, seed + 6)
    round_ = lambda x, y, L: np.unwrap(np.arctan2(y - src[1], x - src[0])) * max(abs(L), 6.); ring = R + 1.5 * (.11 * sz) * np.exp(-far / (.11 * sz)); lam = .34 * sz if sz > .2 * w else .55 * sz; band = .5 + .5 * np.cos(2 * np.pi * (R / lam - beat)); got = step(reach + .30, reach - .10, R / sz); band = band ** 1.25 * got + .30 * (1 - got); fade = np.exp(-r / (.75 * w))

    # what each part is lit by
    ink = np.zeros((h, w, 3), np.float32); hot = ink.copy(); pool = np.zeros((h, w), np.float32)
    for i, m in enumerate(meta): a, b = INK[m["light"]]; k = wh == i; ink[k], hot[k] = bgr(a), bgr(b); c = moved(np.array(m["lamp"]) * [W, H]) / q; pool[k] = np.exp(-(((x - c[0]) / (.50 * sz)) ** 2 + ((y - c[1]) / (.62 * sz)) ** 2))[k]
    E_ = lum(small(E)); stone = near(((lum(E) > .20) & (win == 0)).astype(np.uint8)); glow = np.where(ls[..., None] > 0, ink, 0).astype(np.float32); spill = blur(glow, .10 * sz) * 1.5 + blur(glow, .35 * sz) * .5; song = bgr("#ff1f1a") * step(.30, .85, fade)[..., None] + bgr("#8a1fb8") * (step(.12, .5, fade) * step(.85, .45, fade))[..., None] + bgr("#2b3fe0") * step(.45, .12, fade)[..., None]; k = np.clip(blur((ls > 0).astype(np.float32), .06 * sz) * 1.6, 0, 1)[..., None]; wall = np.clip(song * (1 - k) + spill * k, 0, 255); crest = step(.5, 1., band)
    edge = cv2.distanceTransform((ws > 0).astype(np.uint8), cv2.DIST_L2, 5)

    room_ = np.zeros((H, W, 3), np.uint8) + 0; room_[:] = 0; t_in = np.where(ls > 0, .80 + .24 * band + .22 * pool - .16 * step(.07 * sz, 0, edge) + .5 * np.exp(-far / (.035 * sz)), .10 + .20 * band * fade); cuts(ring, round_, s, 9 * s / q, q, t_in, ink, room_, 1, ws > 0)
    second = np.where(ls > 0, .62 * pool * (.35 + .65 * band), 0); cuts(ring + 1.7, round_, s, 6 * s / q, q, second, hot, room_, 2, second > .12)
    out_ = np.zeros((H, W, 3), np.uint8); t_out = np.clip(.50 * loud * crest * (.40 + .60 * fade) + .02 + .03 * got + .16 * step(.10 * sz, 0, cv2.distanceTransform((ls == 0).astype(np.uint8), cv2.DIST_L2, 5)), 0, .8); cuts(ring, round_, s, 7 * s / q, q, t_out, wall, out_, 3, ws == 0)
    sill = np.zeros((H, W, 3), np.uint8); cuts(y + .010 * h * noise(h, w, .10 * h, seed + 8), across, s * .8, 10 * s / q, q, .26 + .22 * crest, np.clip(bgr("#33449a") * .75 + spill * .25 + wall * crest[..., None] * .5, 0, 255), sill, 4, stone > 0)
    skin = np.zeros((H, W, 3), np.uint8); inn = cv2.distanceTransform(bs, cv2.DIST_L2, 5); cloth = step(.4, .9, blur((cv2.dilate((inn > .125 * sz).astype(np.uint8), cv2.getStructuringElement(2, (int(.25 * sz) | 1,) * 2))).astype(np.float32), .02 * sz)); gx, gy = cv2.Sobel(blur(inn, .02 * sz), cv2.CV_32F, 1, 0), cv2.Sobel(blur(inn, .02 * sz), cv2.CV_32F, 0, 1); n = np.hypot(gx, gy) + 1e-3; face = -(gx * (src[0] - x) + gy * (src[1] - y)) / n / (r + 1); lit_side = step(.1, .8, face) * step(.012 * sz, .03 * sz, inn) * step(.12 * sz, .05 * sz, inn) * cloth; cuts(inn + .01 * sz * noise(h, w, .05 * h, seed + 9), down, s * .8, 4.5 * s / q, q, .42 * lit_side, ink * .92, skin, 5, lit_side > .2)

    paper = np.clip(.95 + .028 * noise(H, W, 2.2, seed + 11) , .72, 1.04)[..., None]; st = cv2.resize(stone, (W, H), interpolation=cv2.INTER_NEAREST)
    st = knife(1. - blur(st.astype(np.float32), 5), .5, size / 170, 400); pic = np.where(win[..., None] > 0, room_, np.where(st[..., None] > 0, sill, out_)).astype(np.float32); pic = np.where(body[..., None] > 0, skin, pic).astype(np.float32); rim = cv2.morphologyEx(win, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8), iterations=max(2, int(size / 95))); pic[(rim > 0)] = 0
    pic = pic * paper; c = H // 40; return np.clip(np.maximum(pic, BLOCK * (.8 + .25 * paper)), 0, 255)[c:-c, c * 16 // 9:-(c * 16 // 9)]  # the ragged border goes


if __name__ == "__main__":
    a = sys.argv[1:]; n = a[0]; H = int(a[1]) if len(a) > 1 else 2160; rd = lambda p: cv2.imread(str(p), -1)[..., :3].astype(np.float32) / 65535; o = carve(rd(HERE / f"out/{n}.png"), rd(HERE / f"out/{n}_empty.png"), json.load(open(HERE / f"out/{n}.json")), H, float(a[2]) if len(a) > 2 else 0., int(a[3]) if len(a) > 3 else 3); cv2.imwrite(str(HERE / f"out/{n}_cut.png"), cv2.resize(o, (H * 8 // 9, H // 2), interpolation=cv2.INTER_AREA).round().astype(np.uint8))
