"""The two hands that draw the film. `woodcut` cuts what is outside: gouges that follow the grain of each thing, swell with the light and taper out, over a second block in mid blue. `wax` rubs what the glass gives back on
top, in lamp colours, and it only takes where the print is dark.   press.py RAW.exr OUT.png  prints one frame without anybody in it."""
import sys, math, cv2, numpy as np, numba as nb
from pathlib import Path
from scipy.ndimage import gaussian_filter

TEX = Path(__file__).resolve().parents[2] / "banks/video/tex"; W, H = 1920, 1080; f32 = np.float32
GROUND, LEAF, WOOD, STONE, WATER, WIRE, LAMP, ROOM, IRON, PAPER, MIST, EARTH, FIG = range(1, 14); SKY = 0
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (5, 3, 1)], f32)  # BGR
_y, _x = np.mgrid[0:H, 0:W].astype(f32); RAY = None


def read(path):
    a = np.load(path); what = a[4].astype(np.int32); no = ((what == LAMP) & (a[0] < .9)) | ((what == WIRE) & (a[0] < .3))  # where two things share a pixel their numbers are averaged, and a lamp is what half iron and half water comes to
    if no.any(): m = cv2.medianBlur(np.where(no, 0, what).astype(np.uint8), 5).astype(np.int32); what = np.where(no, np.where((m == LAMP) | (m == WIRE), WOOD, m), what)
    return dict(lum=a[0], cut=a[1], run=a[2], z=a[3], what=what)


_N = np.random.default_rng(4).random((512, 512)).astype(f32)
@nb.njit(fastmath=True, inline="always")
def _vn(N, x, y):
    i = int(math.floor(x)); j = int(math.floor(y)); u = x - i; v = y - j; u = u * u * (3 - 2 * u); i &= 511; j &= 511; i2 = (i + 1) & 511; j2 = (j + 1) & 511; return (N[i, j] * (1 - u) + N[i2, j] * u) * (1 - v) + (N[i, j2] * (1 - u) + N[i2, j2] * u) * v


@nb.njit(fastmath=True, parallel=False, cache=True)
def gouge(tone, cut, run, idn, want, long, rag, N):
    """tone 0..1: how much wood goes. cut: lines lie along its whole numbers. want: how many pixels apart. long: strokes per unit of run. rag: how much a stroke swells and breaks. -> pale, mid"""
    h, w = tone.shape; out = np.zeros((h, w), np.float32); mid = np.zeros((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            i = idn[y, x]
            if i < 0: continue
            x0 = x - 1 if x > 0 and idn[y, x - 1] == i else x; x1 = x + 1 if x < w - 1 and idn[y, x + 1] == i else x; y0 = y - 1 if y > 0 and idn[y - 1, x] == i else y; y1 = y + 1 if y < h - 1 and idn[y + 1, x] == i else y
            gx = (cut[y, x1] - cut[y, x0]) / max(1, x1 - x0); gy = (cut[y1, x] - cut[y0, x]) / max(1, y1 - y0); g = math.sqrt(gx * gx + gy * gy) + 1e-7; T = want[y, x]
            s = math.log2(g * T); k = math.floor(s); f = s - k; sc = 2. ** k; c = cut[y, x] / sc; px = sc / g; n = math.floor(c); d = abs(c - n - .5) * 2; odd = int(n) & 1; lv = int(k)
            r = run[y, x] * long[y, x]; e = N[int(n * 7 + lv * 131) & 511, int(n) >> 9 & 511] * 40; q = _vn(N, r + e, n * 3.7 + lv * 11.) - .5; q2 = _vn(N, r * 3.1 + e, n * 5.3 + 90.) - .5; t = tone[y, x]; a = t + rag[y, x] * (q * 1.25 + q2 * .45) * min(1., 4 * t) * min(1., 5 * (1.04 - t) if t < 1.04 else 0.)
            if odd: a *= 1 - max(0., min(1., (f - .45) / .55))
            hp = px * .5; v = (a - d) * hp + .5; out[y, x] = 0. if v < 0 else 1. if v > 1 else v; b = 1.5 * t + .16 + rag[y, x] * q * .5; b = 0. if t < .035 else b; v = (b - d) * hp + .5; mid[y, x] = 0. if v < 0 else 1. if v > 1 else v
    return out, mid


def fields_of(x, y):
    """the ploughed ground: patches, each with furrows its own way. Near the line everything is cut along it, so speed draws it"""
    wx = x + 9 * np.sin(y / 31.) + 5 * np.sin(x / 47. + 1); wy = y + 7 * np.sin(x / 53. + 2); a, b = wx / 74., np.log(np.maximum(wy, 4.) / 13.) / .52; b = np.maximum(b, 0); i, j = np.floor(a + .37 * np.floor(b)), np.floor(b)
    k = (i * 12.9898 + j * 78.233); r = np.modf(np.abs(np.sin(k) * 43758.5453))[0]; r2 = np.modf(np.abs(np.sin(k + 5.1) * 9631.17))[0]; th = np.where(b <= 0, 0., (r - .5) * 2.3); c, s = np.cos(th), np.sin(th)
    return ((-x * s + y * c) / 1.1).astype(f32), ((x * c + y * s)).astype(f32), (i * 31 + j * 7).astype(np.int32) % 997, r2.astype(f32), np.minimum(np.modf(a + .37 * np.floor(b) + 50)[0], 1).astype(f32)


def sky(t, moon=(1330, 235, 74), light=1., mist=0., rays=0., level=560):
    """long gouges that bend round the moon, as rings near it and as weather further off. In the morning they turn and run straight out from the sun"""
    mx, my, r = moon; dx, dy = _x - mx, _y - my; d = np.sqrt(dx * dx + dy * dy); near = np.exp(-(d / 330.) ** 2); band = _y + 26 * np.sin(_x / 290. + t * .04) + 13 * np.sin(_x / 117. + _y / 90. + 2 - t * .06); c = band / 11. * (1 - near) + d / 11. * near; run = (_x + 40 * np.sin(_y / 60)) * (1 - near) + np.arctan2(dy, dx) * 260 * near
    g = .50 * np.exp(-(np.maximum(d - r, 0) / 190.) ** 1.1) + .30 * _cloud(t) + .10 * ss(120, 640, _y); g = np.maximum(light * g, mist * np.exp(-((_y - level) / 300.) ** 2) * (.72 + .28 * np.sin(_x / 170. + 1 + t * .1) * np.sin(_y / 47. + _x / 400.)))
    if rays > 0: a = np.arctan2(dy, dx + 1e-3); c2 = a * 46 + .5 * np.sin(d / 160.); g2 = .30 + .66 * np.exp(-np.maximum(d - r, 0) / 430.) - .52 * ss(.35, .75, _cloud(t + 60)) * ss(r, r + 420, d) - .22 * ss(300, 0, _y); w = d - r < rays ** 1.4 * 2300 * (.62 + .5 * _dith); c, run, g = np.where(w, c2, c), np.where(w, d, run), np.where(w, g2 * light, g)
    else: w = None
    return c.astype(f32), run.astype(f32), g.astype(f32), d - r, w
_dith = cv2.resize(np.random.default_rng(31).random((9, 16)).astype(f32), (W, H), interpolation=cv2.INTER_CUBIC); _dith = .04 + .92 * (_dith - _dith.min()) / np.ptp(_dith)
_fb = None
def _cloud(t):
    global _fb
    if _fb is None: q = np.random.default_rng(8); _fb = sum(cv2.resize(q.random((5 * 2 ** k, 4 * 2 ** k)).astype(f32), (W + 900, H), interpolation=cv2.INTER_CUBIC) / 2 ** k for k in range(5)); _fb = blur((_fb - _fb.min()) / np.ptp(_fb), 14)
    o = np.clip(t * 5, 0, 890); i = int(o); return ss(.46, .76, _fb[:, i:i + W])


def stand(raw, tone, a, z, slant=.5, fine=1., bend=2.5):
    """somebody outside: they are cut like everything else, in strokes that bend with the light on them. tone, a: full size; z: how far off, so that what is nearer still covers them"""
    m = (a > .5) & (raw["z"] > z); v = blur(tone, 5); raw["lum"] = np.where(m, -np.log(np.clip(1 - np.clip(tone, 0, .97), .02, 1)) / 1.55, raw["lum"]).astype(f32); raw["cut"] = np.where(m, (_y + slant * _x) / 7. * fine + bend * v, raw["cut"]).astype(f32); raw["run"] = np.where(m, _x / 90., raw["run"]).astype(f32); raw["z"] = np.where(m, z, raw["z"]).astype(f32); raw["what"] = np.where(m, FIG, raw["what"]); return raw


GRAIN = None
def mixed(a, b, u): return {k: hexa(a[k]) + (hexa(b[k]) - hexa(a[k])) * u for k in a}
INK = dict(night="#0a0f1c", mid="#1f4170", pale="#a9c9d8", white="#eef1e6"); MORNING = dict(night="#3d5f80", mid="#93b4c4", pale="#eee6d2", white="#fbf3e2")
def woodcut(raw, t=0., moon=(1330, 235, 74), sky_light=1., expo=1., ink=INK, dusk=.75, haze=0., mist=0., rays=0., level=560, morning=0., disc=None, up=1., beat=0):
    """-> the print (BGR 0..1), how bright it is to stand behind (0..1), which is what the wax feels, and where the wood is cut away. haze: metres to where the mist has eaten half. disc: the ink of the sun, if it is up"""
    global GRAIN
    lum, z, what, cut, run = raw["lum"], raw["z"], raw["what"], raw["cut"].copy(), raw["run"].copy(); idn = what * 1000; T = np.full((H, W), 8.5, f32); lon = np.full((H, W), 1., f32); rag = np.full((H, W), .55, f32); rm = (what == ROOM) | (what == PAPER) | (what == STONE)
    if rm[::4, ::4].mean() > .1: m = rm.astype(f32); lum = np.where(rm, blur(lum * m, 2.2) / np.maximum(blur(m, 2.2), .05), lum)  # few samples: smooth the lamplight, within the room
    tone = 1 - np.exp(-np.maximum(lum, 0) * expo * 1.55); tone = ss(.03, .93, tone) * .97
    g = what == GROUND; X, Y = raw["run"], raw["cut"]
    if g.any(): c, r, f, r2, _ = fields_of(X, np.where(g, Y, 50.)); cut[g], run[g], idn[g] = c[g], r[g], (GROUND * 1000 + f)[g]; tone[g] *= ((.30 + .80 * r2) * (1 - dusk * ss(70, 11, Y)))[g]; lon[g] = np.clip(9 / np.maximum(z[g], 6), .02, .5); T[g] = 9.5
    e = what == EARTH; cut[e] = ((Y + .35 * np.sin(X * 1.1 + Y) + .5 * np.sin(X * .31)) / .22)[e]; run[e] = X[e]; lon[e] = .55; T[e] = 8.5; tone[e] *= .8
    q = what == WATER
    if q.any():
        yy = np.maximum(_y - level, 1); col = np.exp(-((_x - moon[0]) / (46 + .42 * yy)) ** 2) * .95; lm = what == LAMP
        if lm.sum() > 3: ly, lx = (np.nonzero(lm)[i].mean() for i in (0, 1)); col = np.maximum(col, (_y > ly) * np.exp(-((_x - lx) / (7 + .10 * (_y - ly))) ** 2) * np.exp(-(_y - ly) / 260.))
        cut[q] = (yy / 10. + .5 * np.sin(_x / 60. + t * 2.1 + yy * .05) * np.minimum(1, yy / 120.) + .3 * np.sin(_x / 23. - t * 3. + yy * .11) * np.minimum(1, yy / 200.))[q]; run[q] = (X * .9 + t * .6)[q]; lon[q] = np.clip(20 / np.maximum(z[q], 10), .05, 1.); rag[q] = 1.5; T[q] = 10; tone[q] = (.05 + .72 * col)[q]
    for k, sp, l, rg in ((LEAF, 7, 1.5, 1.05), (WOOD, 7, .9, .55), (STONE, 8, .6, .45), (ROOM, 8.5, .8, .4), (PAPER, 7, 1., .4), (IRON, 7, .9, .5), (FIG, 6.2, 1., .32)): w = what == k; T[w] = sp; lon[w] = l; rag[w] = rg
    if haze: m = (what != SKY) & (what != LAMP); tone[m] += ((mist * .80 - tone) * (1 - np.exp(-np.maximum(z - 9, 0) / haze)))[m]
    s = what == SKY; c, r, g2, dm, turned = sky(t, moon, sky_light, mist, rays, level); cut[s], run[s], tone[s] = c[s], r[s], g2[s]; idn[s] = 1 if turned is None else (1 + turned)[s]; lon[s] = 1 / 150.; rag[s] = .95; T[s] = 11
    if morning: tone = np.clip(tone * (1 + .25 * morning) + .10 * morning, 0, 1)
    pale, mid = gouge(np.ascontiguousarray(tone, f32), np.ascontiguousarray(cut, f32), np.ascontiguousarray(run, f32), idn.astype(np.int32), T, lon, rag, _N)
    # the key block: a black line left standing where one thing ends in front of another
    lz = np.log(np.minimum(z, 3000) + .5); e = np.maximum(np.abs(cv2.Sobel(lz, cv2.CV_32F, 1, 0)), np.abs(cv2.Sobel(lz, cv2.CV_32F, 0, 1))); e = ss(.35, .9, e) + ((cv2.morphologyEx(np.where(s, 0, idn).astype(f32), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0) & (what != LAMP) & (what != WIRE)) * .9; e = np.clip(blur(np.minimum(e, 1), 1.) * 1.6, 0, 1); solid = (what == LAMP) | (what == WIRE); pale *= 1 - e; mid *= 1 - .8 * e
    pale[solid] = np.where(what == LAMP, 1., .8)[solid]; mn = s & (dm < 0); inside = np.clip(-dm, 0, 1) * mn * up; pale = np.where(mn, inside, pale); mid = np.where(mn, up, mid); ring = s & (dm >= 0) & (dm < 7); pale[ring] = 0
    # how ink sits: edges give a little, the press misses here and there, and the mid blue is never quite in register
    if GRAIN is None: q = np.random.default_rng(2); n = lambda sx, sy: (lambda a: a / a.std())(gaussian_filter(q.standard_normal((H, W)).astype(f32), (sy, sx), mode="wrap")); GRAIN = (n(.8, .8), n(60, .9), n(5, 5), n(1.6, 1.6))
    oy, ox = np.random.default_rng(beat + 900).integers(0, 1000, 2); fine, wood, slow, nub = (np.roll(a, (oy, ox), (0, 1)) for a in GRAIN); edge = lambda a, k: np.clip((blur(a, .8) - .5 + .10 * nub * k) * 3.2 + .5, 0, 1); pale = edge(pale, .8); mid = cv2.warpAffine(edge(mid, 1.), np.array([[1, 0, 3], [0, 1, 2]], f32), (W, H), borderMode=cv2.BORDER_REPLICATE); ks = mixed(ink, MORNING, morning)
    miss = ss(1.25, 2.6, fine + .55 * slow + .3 * wood); A, B, C, D_ = (ks[k] for k in ("night", "mid", "pale", "white")); base = A * (1 + .16 * np.clip(wood, -2, 2) + .05 * fine)[..., None]; base = base + (B * .5 - base) * (.25 * miss * (1 - morning))[..., None]
    v = base + (B * (1 + .05 * slow + .05 * wood)[..., None] - base) * (mid * (1 - .45 * miss))[..., None]; hot = ss(.75, 1., tone)[..., None]; p = C + (D_ - C) * np.maximum(hot, mn[..., None] | (what == LAMP)[..., None]); v = v + (p * (1 + .035 * fine)[..., None] - v) * (pale * (1 - .12 * miss))[..., None]
    if disc is not None: v = v + (disc * (1 + .03 * fine + .02 * wood)[..., None] - v) * inside[..., None]
    v = np.clip(v, 0, 1).astype(f32); return v, np.clip(blur(v[..., 1], 5) / .80, 0, 1).astype(f32), pale.astype(f32)


LAMP_INKS = [("#5d1420", .05, .42, 0, 1.), ("#d43a1c", .20, .68, 2, 1.), ("#f39a2a", .44, .94, 1, 1.), ("#fbe3b0", .70, 1.12, 3, 1.)]  # ink, from, to, which sheet of strokes, how hard
_S = {}
def sheet(n): return _S.setdefault(n, np.asarray(np.load(TEX / f"{n}.npy"), f32))
def rubbed(name, seed):
    """a fresh piece of a sheet of wax strokes, or of the paper, wherever the hand happened to be"""
    a = sheet(name); q = np.random.default_rng(seed); y, x = int(q.integers(a.shape[0])), int(q.integers(a.shape[1])); return np.roll(a, (-y, -x), (0, 1))[:H, :W]
def wax(im, light, pale, lit, beat, inks=LAMP_INKS, k=1., cut=.55, seed=0, sharp=.13, keep=0.):
    """lit: how bright this is in the glass. It is rubbed on in a few colours, dark ones first; the bright parts of the print shine it away, and it skips the lines that are cut into the wood"""
    hold = np.maximum(np.clip(1.12 - 1.25 * ss(.18, .92, light), 0, 1) * (1 - cut * pale), keep); pap = sheet("paper")[:H, :W]; v = lit
    for n, (ink, a, b, s, hard) in enumerate(inks):
        m = ss(a, b, v) * hold * hard * k
        if m.max() < .02: continue
        d = rubbed(f"crayon{s}", (beat, n, seed)); need = .74 * (1 - d) + .30 * (1 - pap) + .02; c = np.clip((m * 1.04 - need) / sharp + .5, 0, 1) * (m > .015); im = im + (hexa(ink) * (.80 + .20 * d + .09 * (pap - .5))[..., None] - im) * (c * .97)[..., None]
    return np.clip(im, 0, 1)


if __name__ == "__main__": r = read(sys.argv[1]); cv2.imwrite(sys.argv[2], (woodcut(r)[0] * 255).astype(np.uint8))
