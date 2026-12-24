"""How thick the cloth is, everywhere: weave, seams, stitches, hems, lace. Drawn flat, before it is worn. Each is (front | back) side by side, top of the picture = far end of the piece; 1 is one layer of it."""
import os, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out/cloth/"; W, H = 1024, 2048
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def grid(w, h): v, u = np.mgrid[0:H, 0:W]; return ((u + .5) / W * 2 - 1) * w / 2, (1 - (v + .5) / H) * h  # metres: x from the middle, y from the near end
band = lambda x, a, b, e=.0006: ss(a - e, a + e, x) * (1 - ss(b - e, b + e, x))
line = lambda d, w=.0007: np.exp(-(d / w) ** 2)
def stitch(d, along, gap=.0042, w=.00065): return line(d, w) * (np.sin(along * 2 * np.pi / gap) > -.35)
def weave(x, y, seed, amount=.20):
    n = np.random.default_rng(seed); a = cv2.GaussianBlur(n.standard_normal((H, W)), (0, 0), sigmaX=.8, sigmaY=22); b = cv2.GaussianBlur(n.standard_normal((H, W)), (0, 0), sigmaX=16, sigmaY=.8); return 1 + amount * (a / a.std() + b / b.std())
def save(n, f, b, top=4.): cv2.imwrite(OUT + n + ".png", (np.clip(np.concatenate([f, b], 1) / top, 0, 1) * 65535).astype(np.uint16))  # stored as a quarter


def shirt_body():
    x, y = grid(.30, .467); s = 1 + (.55 + .35 * np.sin(y * 2 * np.pi / .0032 + 6 * np.sin(x * 900))) * (np.sin(x * 2 * np.pi / .0105) > .25); f = weave(x, y, 1) * s; b = weave(x, y, 2) * s
    for m in (f, b): m += 1.3 * band(y, 0, .009) + .9 * stitch(y - .0095, x)
    f += 1.7 * band(np.abs(x), -.1, .0135) + 1.1 * stitch(np.abs(x) - .0105, y) + 1. * line(np.abs(x) - .0135)
    px, py = x - .082, y - .325; inside = band(np.abs(px), -.1, .036) * band(py, -.046, .044); f += inside * 1.05 + 1.4 * stitch(np.maximum(np.abs(px) - .034, np.maximum(-py - .044, -.09)), px + py) * (py < .044) * (py > -.05) * (np.abs(px) < .037) + 1.3 * band(np.abs(px), -.1, .036) * band(py, .034, .044)
    for m in (f, b): m += .8 * line(y - .165, .0011) + .8 * line(y - .318, .0011) + .7 * line(np.abs(x) - .088, .0011) - .25 * line(y - .1675, .0016) - .25 * line(y - .3205, .0016)
    b += .95 * band(y, .372, 1) + 1.2 * stitch(y - .372, x) + .9 * band(np.abs(x), .008, .0095) * (y < .372); save("shirt_body", f, b)


def shirt_arm(n="shirt_arm"):
    x, y = grid(.11, .47); s = 1 + (.55 + .35 * np.sin(y * 2 * np.pi / .0032 + 6 * np.sin(x * 900))) * (np.sin(x * 2 * np.pi / .0105) > .25); f = weave(x, y, 3) * s; b = weave(x, y, 4) * s; k = .47 - y  # y is counted from the shoulder here, k from the cuff
    for m in (f, b): m += 2.0 * band(k, -1, .040) + 1.2 * stitch(k - .037, x) + 1.2 * stitch(k - .004, x) + 1.2 * line(k - .040) + 1.5 * band(y, 0, .0032) + 1.1 * stitch(y - .0062, x)
    f += 1.1 * band(np.abs(x - .012), -1, .006) * band(k, .04, .115); save(n, f, b)


def flower(X, Y):
    """One cell of lace, X and Y -1 to 1: how thick (holes 0, corded edges 3)"""
    r, a = np.hypot(X, Y), np.arctan2(Y, X); hole = r - .13; hx = [np.hypot(X - .43 * np.cos(q), Y - .43 * np.sin(q)) for q in np.arange(6) * np.pi / 3 + .52]; pet = np.min([np.hypot(((X * np.cos(q) + Y * np.sin(q)) - .45) / 1.5, (-X * np.sin(q) + Y * np.cos(q))) for q in np.arange(6) * np.pi / 3 + .52], 0) - .135
    dots = np.min([np.hypot(np.abs(X) - i, np.abs(Y) - j) for i, j in ((1, 0), (0, 1), (.78, .78))], 0) - .09; d = np.minimum(np.minimum(hole, pet), dots); return np.where(d < 0, .06, 1.) + 2.5 * np.exp(-((d - .035) / .035) ** 2)


def dress():
    x, y = grid(.41, .262); f = weave(x, y, 5, .17) * .8; b = weave(x, y, 6, .17) * .8; n = 15; cell = .41 / n; k = .262 - y  # k from the hem up
    X = ((x / cell + 50.5) % 1 - .5) * 2; row = lambda c, h: (k - c) / (h / 2)
    for i, m in enumerate((f, b)):
        XX = X if i == 0 else ((x / cell + 50) % 1 - .5) * 2; A = np.abs(row(.0225, .029)) < 1; m[:] = np.where(A, flower(XX, row(.0225, .029)), m); m += 1.6 * line(k - .0385, .0008) + 1.6 * line(k - .0425, .0008) + 1.3 * line(k - .0068, .0008)
        X2 = ((x / (cell / 2) + 50.5) % 1 - .5) * 2; B = np.abs(row(.062, .012)) < 1; m[:] = np.where(B, flower(X2, row(.062, .012)), m); m += 1.3 * line(k - .0555, .0007) + 1.3 * line(k - .0685, .0007)
        edge = .0052 * np.abs(np.sin((x / cell + (.5 if i == 0 else 0)) * np.pi)) ** .6; cut = (.0062 - k) > edge * 1.05; m += 2.2 * np.exp(-(((.0062 - k) - edge) / .0009) ** 2) * (k < .0075); m[cut & (((.0062 - k) - edge) > .0009)] = 0
        for q in range(9): xx = -.17 + .0425 * q + (.02 if i else 0); m += 1.5 * line(np.hypot(x - xx, (k - .105 - .012 * (q % 2)) * .8) - .0032, .0008) - .7 * (np.hypot(x - xx, (k - .105 - .012 * (q % 2)) * .8) < .0025)
        m += 1.2 * band(y, 0, .004)
    save("dress_skirt", np.maximum(f, 0), np.maximum(b, 0))
    x, y = grid(.16, .155); f = weave(x, y, 7, .16) * 1.05; b = weave(x, y, 8, .16) * 1.05; c = .0165; X = ((x / c + 50.5) % 1 - .5) * 2; Y = ((y / c + 50.5) % 1 - .5) * 2; f = np.where((y > .062) & (np.abs(x) < .062), flower(X, Y) * .9, f)
    for m in (f, b): m += 1.8 * band(y, .148, 1) + 1.6 * band(y, 0, .006) + 1.2 * stitch(y - .0085, x) + 1.3 * line(np.abs(x) - .034 - .10 * np.clip(.07 - y, -.03, .1) * -.18, .0009)
    f += 1.6 * line(y - .062, .0009) * (np.abs(x) < .062) + 1.6 * line(np.abs(x) - .062, .0009) * (y > .062); save("dress_body", f, b)


def stitches(x, y, p):
    """Plain knitting: every stitch two legs leaning together"""
    u = (x / p) % 1 - .5; v = (y / (p * .72)); a = np.abs(u); leg = np.exp(-(((a - .24) - .20 * ((v % 1) - .5)) / .13) ** 2); return .42 + .95 * leg * (.72 + .28 * np.cos((v % 1 - .5) * 2 * np.pi))
def knits():
    x, y = grid(.285, .330); f = stitches(x, y, .0046); k = np.floor((x + .1425) / .0475); cx = (x + .1425) % .0475 - .02375; ph = y * 2 * np.pi / .052 + (k % 2) * np.pi
    rope = sum(np.exp(-((cx - .0075 * np.sin(ph + q)) / .0031) ** 2) * (1.0 + .45 * np.cos(ph + q)) * (.75 + .35 * np.sin((y + (cx - .0075 * np.sin(ph + q)) * 1.4 * np.cos(ph + q)) * 2 * np.pi / .0036)) for q in (0, np.pi * 2 / 3, np.pi * 4 / 3)); on = np.abs(cx) < .0125; f = np.where(on, .35 + 1.25 * rope, f); f += 1.1 * line(np.abs(cx) - .0145, .0011); rib = y < .034; f = np.where(rib, .5 + 1.3 * (np.sin(x * 2 * np.pi / .0062) > 0) * stitches(x, y, .0031), f); neck = np.hypot(x / 1.25, y - .345) ; f = np.where((neck < .062) & (neck > .046), .6 + 1.3 * (np.sin(np.arctan2(y - .345, x) * 60) > 0), f); f[neck < .046] *= .25; b = stitches(x + .002, y, .0046); save("knit", f, b)
    x, y = grid(.075, .30); f = stitches(x, y, .0046); ph = y * 2 * np.pi / .052; rope = sum(np.exp(-((x - .0075 * np.sin(ph + q)) / .0031) ** 2) * (1. + .45 * np.cos(ph + q)) for q in (0, np.pi * 2 / 3, np.pi * 4 / 3)); f = np.where(np.abs(x) < .0125, .35 + 1.2 * rope, f); cuff = y > .262; f = np.where(cuff, .5 + 1.4 * (np.sin(x * 2 * np.pi / .0062) > 0), f); save("knit_arm", f, np.where(cuff, .5 + 1.4 * (np.sin(x * 2 * np.pi / .0062 + 1) > 0), stitches(x, y, .0046)))
    x, y = grid(.033, .16); r = .55 + 1.25 * (np.sin(x * 2 * np.pi / .0030) > .1) * (.8 + .2 * np.sin(y * 2 * np.pi / .0016)); f = np.where(y < .050, r, stitches(x, y, .0022)); f += 1.2 * band(y, 0, .004) + 1.1 * band(y, .148, 1) + .9 * (band(y, .012, .016) + band(y, .022, .026)); save("sock", f, f[:, ::-1])
    x, y = grid(.270, .190); d = np.sin((x + y) * 2 * np.pi / .0019) * .28 + 1.; f = weave(x, y, 31, .16) * d; b = weave(x, y, 32, .16) * d
    for m in (f, b): m += 1.5 * band(y, .166, 1) + 1.2 * stitch(y - .1675, x, .0036) + 1.2 * stitch(y - .186, x, .0036) + 1.7 * band(np.abs(x), .124, 1) + 1.1 * stitch(np.abs(x) - .1225, y, .0036) + sum(1.9 * band(np.abs(x - q), -1, .0055) * band(y, .160, 1) for q in (-.095, -.04, .04, .095))
    pk = np.hypot((np.abs(x) - .130) / .072, (y - .172) / .056); f += (1.4 * stitch((pk - 1) * .06, np.arctan2(y - .172, np.abs(x) - .13) * .06, .0036) + 1.4 * stitch((pk - 1.09) * .06, np.arctan2(y - .172, np.abs(x) - .13) * .06, .0036) + .8 * (pk < 1)) * (y < .166); f += 1.2 * band(x, -.004, .014) * (y > .085) + 1.2 * stitch(np.hypot(x - .002, np.minimum(y - .098, 0)) - .017, y, .0036) * (x > -.004)
    pw, ph_ = np.abs(np.abs(x) - .068), y - .085; b += (1. * (pw < .034) * (np.abs(ph_) < .040) + 1.3 * stitch(np.maximum(pw - .032, np.abs(ph_) - .038), x + y, .0036) + 1.1 * stitch(np.abs(ph_ - .004 - .008 * np.cos(np.clip(pw / .034, 0, 1) * np.pi)), x, .0036) * (pw < .032)); save("jeans", f, b)
    x, y = grid(.330, .250); s = .0165; X = ((x / s + 50) % 1 - .5) * 2; Y = (((y / s) + (np.floor(x / s) % 2) * .5 + 50) % 1 - .5) * 2; r = np.hypot(X, Y); leaf = np.minimum(np.abs(X - .55 * np.cos(Y * 1.7)), np.abs(X + .55 * np.cos(Y * 1.7))); f = .30 + 1.5 * np.exp(-(leaf / .15) ** 2) + .9 * np.exp(-((r - .22) / .07) ** 2) - .22 * (r < .17); f *= .8 + .35 * np.sin(y * 2 * np.pi / .0017); rb = (np.abs(x) < .013) | (y < .022); f = np.where(rb, .6 + 1.2 * (np.sin(np.where(y < .022, x, y) * 2 * np.pi / .0036) > 0), f); save("lace", np.maximum(f, 0), np.maximum(f[:, ::-1], 0) * (np.abs(x) > .013) + .7 * (np.abs(x) <= .013))


CELLO = ([(0, -.3775), (.09, -.372), (.17, -.335), (.212, -.265), (.219, -.195), (.207, -.125), (.187, -.075), (.180, -.045)], [(.180, -.045), (.146, -.018), (.122, .028), (.116, .060), (.121, .094), (.137, .122), (.158, .137)], [(.158, .137), (.162, .165), (.170, .215), (.170, .260), (.152, .315), (.112, .352), (.060, .370), (.022, .3765), (0, .3775)])
def round_(P, n=60):
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(t, P)(np.linspace(0, t[-1], n))
def cello_outline(): R = np.concatenate([round_(p)[:-1] for p in CELLO] + [np.array(CELLO[2][-1:], float)]); return np.concatenate([R, (R * [-1, 1])[::-1][1:-1]])
def cello():
    """The two faces of it: spruce with its f-holes in front, two halves of flamed maple behind, and a label glued inside where you can read it through the hole"""
    w, h = .46, .78; x, y = grid(w, h); y = y - h / 2; O = cello_outline(); px = np.stack([(O[:, 0] / w + .5) * W, (.5 - O[:, 1] / h) * H], 1); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(px * 16).astype(np.int32)], 255, cv2.LINE_8, 4); big = cv2.resize(m, (W, int(W * h / w))); d = cv2.resize(cv2.distanceTransform(big, cv2.DIST_L2, 5) * (w / W), (W, H)); g = np.random.default_rng(3)
    c = cv2.GaussianBlur(g.standard_normal((H, W)), (0, 0), sigmaX=1.1, sigmaY=90); c /= c.std(); e = cv2.GaussianBlur(g.standard_normal((H, W)), (0, 0), sigmaX=22, sigmaY=30); e /= e.std(); arch = 1. + .55 * np.exp(-(d / .016) ** 2) + .25 * ss(.03, .12, d); f = arch * (1 + .20 * np.sin(x * 2 * np.pi / .0023 + .6 * e) + .16 * c); b = arch * 1.15 * (1 + .30 * np.sin(y * 2 * np.pi / .0125 + np.abs(x) * 26 + 1.1 * e) + .10 * c)
    for q in (f, b): q += .9 * band(d, .0040, .0052, .0004) + .8 * band(d, -1, .0026, .0004)
    b += 1.1 * line(x, .0009) + sum(1.0 * band(np.abs(x), -1, .009) * band(y, q - .006, q + .006) for q in np.linspace(-.29, .30, 9)); lab = band(x, -.092, -.032) * band(y, -.052, -.012); b += .8 * lab + .9 * lab * (np.sin(y * 2 * np.pi / .0072) > .55) * (np.sin(x * 900 + 40 * y) > -.3)
    S = 4; hole = np.zeros((H, W), np.uint8)
    for s in (-1, 1):
        C = round_([(.060, .062), (.052, .050), (.055, .036), (.070, .024), (.077, .000), (.082, -.028), (.094, -.046), (.105, -.060), (.104, -.076), (.094, -.082)], 80) * [s, 1]; wd = .0022 + .0030 * np.sin(np.linspace(0, np.pi, 80)); to = lambda p: (np.array([(p[0] / w + .5) * W, (.5 - p[1] / h) * H]) * 16).round().astype(int)
        for p, r in list(zip(C, wd)) + [(C[0] + [s * .003, -.003], .0062), (C[-1] + [-s * .002, .004], .0078)]: cv2.ellipse(hole, tuple(int(v) for v in to(p)), (int(r / w * W * 16), int(r / h * H * 16)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
        for k in (-1, 1): a, z = to((s * (.0765 + k * .0085), -.004)), to((s * (.0765 + k * .003), -.004)); cv2.line(hole, tuple(int(v) for v in a), tuple(int(v) for v in z), 255, 5, cv2.LINE_AA, 4)
    k = cv2.GaussianBlur(hole, (0, 0), 1.) / 255.; rim = cv2.GaussianBlur(hole, (0, 0), 4.) / 255. * (1 - k); f = f * (1 - k) + 1.2 * rim; save("cello", np.maximum(f, 0), np.maximum(b, 0))


def grains(n=1024):
    """The grain of things, as tiles that meet at their edges: what matter() lays over every surface"""
    g = np.random.default_rng(21); fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    def cloud(lo, hi, ax=1., ay=1., p=1.): r = np.hypot(fx * ax, fy * ay); k = np.where((r > lo) & (r < hi), 1 / np.maximum(r, 1e-6) ** p, 0); a = np.real(np.fft.ifft2(np.fft.fft2(g.standard_normal((n, n))) * k)); return a / a.std()
    from scipy.spatial import cKDTree
    P = g.uniform(0, n, (5200, 2)); Q = np.concatenate([P + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, _ = cKDTree(Q).query(np.stack(np.mgrid[0:n, 0:n], -1).reshape(-1, 2), k=2); v = np.clip((d[:, 1] - d[:, 0]) / 7., 0, 1).reshape(n, n); T = dict(leather=.62 * v + .16 * cloud(.004, .06) + .33, cast=.42 + .26 * cloud(.01, .3, p=.8), glass=.42 + .26 * cloud(.004, .08), cloth=.42 + .26 * cloud(.03, .4, p=.6), brushed=.42 + .28 * cloud(.004, .5, 14., 1., .5), card=.42 + .26 * cloud(.006, .4, 1., 9., .6))
    w = cloud(.002, .012, 7., 1.); T["wood"] = .45 + .30 * np.sin(5. * w + 1.) + .16 * cloud(.01, .5, 9., 1., .4)
    for k, a in T.items(): cv2.imwrite(OUT + f"grain_{k}.png", (np.clip(a / 2, 0, 1) * 65535).astype(np.uint16))


def lining():
    """What the cases are lined with. His: herringbone, quilted in diamonds with a stitched button at every crossing. Hers: a net. Where one lies over the other the two weaves make a third pattern, which is in neither."""
    P = 5600; h, w = int(.70 * P), int(.50 * P); v, u = np.mgrid[0:h, 0:w].astype(np.float32) / P; g = np.random.default_rng(5)
    s = .0062; k = np.floor(u / s); d = np.where(k % 2 == 0, u, -u) + v; a = .55 + .75 * (np.sin(d * 2 * np.pi / .0021) > 0); a *= 1 + .5 * line((u / s) % 1 - .5, .06) * 0; n = cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2); a *= 1 + .22 * n / n.std(); q = .062; p1, p2 = (u + v * .72) / q, (u - v * .72) / q; r = np.minimum(np.abs(p1 % 1 - .5), np.abs(p2 % 1 - .5)) * q; along = v; a *= .72 + .55 * np.clip(r / .018, 0, 1); a += 1.7 * stitch(r, along, .0046, .0006); c = np.hypot(((p1 + .5) % 1 - .5), ((p2 + .5) % 1 - .5)) * q; cv2.imwrite(OUT + "lining_his.png", (np.clip(a / 6, 0, 1) * 65535).astype(np.uint16))
    s = .0036; x = u / s; y = v / (s * .866); R = np.minimum.reduce([np.abs((x * np.cos(t) + v / s * np.sin(t)) % 1 - .5) for t in np.radians((0, 60, 120))]); n = cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), 2.); a = 2.1 * np.exp(-(R / .085) ** 2) * (1 + .2 * n / n.std()) + .10; e = np.abs(u - .25) < .25; pocket = v > .455; a *= 1 + .45 * pocket; a += 2.2 * band(v, .452, .462, .0004) + 3. * band(np.minimum(np.minimum(u, .5 - u), np.minimum(v, .7 - v)), .0195, .0240, .0004); cv2.imwrite(OUT + "lining_hers.png", (np.clip(a / 6, 0, 1) * 65535).astype(np.uint16))


if __name__ == "__main__": os.makedirs(OUT, exist_ok=True); shirt_body(); shirt_arm(); dress(); lining(); grains(); knits(); cello()
