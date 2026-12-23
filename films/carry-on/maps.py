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


def lining():
    """What the cases are lined with. His: herringbone, quilted in diamonds with a stitched button at every crossing. Hers: a net. Where one lies over the other the two weaves make a third pattern, which is in neither."""
    P = 5600; h, w = int(.70 * P), int(.50 * P); v, u = np.mgrid[0:h, 0:w].astype(np.float32) / P; g = np.random.default_rng(5)
    s = .0062; k = np.floor(u / s); d = np.where(k % 2 == 0, u, -u) + v; a = .55 + .75 * (np.sin(d * 2 * np.pi / .0021) > 0); a *= 1 + .5 * line((u / s) % 1 - .5, .06) * 0; n = cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2); a *= 1 + .22 * n / n.std(); q = .062; p1, p2 = (u + v * .72) / q, (u - v * .72) / q; r = np.minimum(np.abs(p1 % 1 - .5), np.abs(p2 % 1 - .5)) * q; along = v; a *= .72 + .55 * np.clip(r / .018, 0, 1); a += 1.7 * stitch(r, along, .0046, .0006); c = np.hypot(((p1 + .5) % 1 - .5), ((p2 + .5) % 1 - .5)) * q; cv2.imwrite(OUT + "lining_his.png", (np.clip(a / 6, 0, 1) * 65535).astype(np.uint16))
    s = .0036; x = u / s; y = v / (s * .866); R = np.minimum.reduce([np.abs((x * np.cos(t) + v / s * np.sin(t)) % 1 - .5) for t in np.radians((0, 60, 120))]); n = cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), 2.); a = 2.1 * np.exp(-(R / .085) ** 2) * (1 + .2 * n / n.std()) + .10; e = np.abs(u - .25) < .25; pocket = v > .455; a *= 1 + .45 * pocket; a += 2.2 * band(v, .452, .462, .0004) + 3. * band(np.minimum(np.minimum(u, .5 - u), np.minimum(v, .7 - v)), .0195, .0240, .0004); cv2.imwrite(OUT + "lining_hers.png", (np.clip(a / 6, 0, 1) * 65535).astype(np.uint16))


if __name__ == "__main__": os.makedirs(OUT, exist_ok=True); shirt_body(); shirt_arm(); dress(); lining()
