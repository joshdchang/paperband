"""From Blender's light to a print: a few inks, laid on black paper with a greasy crayon, so every edge of tone breaks up on the tooth of the paper.  finish.py IN.png OUT.png [drawing number]"""
import sys, cv2, numpy as np

blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)
step = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def tooth(h, w, seed):
    """The paper: fine and coarse together, 0 to 1 with every value as common as any other"""
    g = np.random.default_rng(seed); n = lambda s: (lambda q: q / q.std())(blur(g.standard_normal((h, w)).astype(np.float32), s)); t = n(.8) + .7 * n(1.5) + .5 * n(4.); r = np.argsort(np.argsort(t[::4, ::4].ravel())); o = np.sort(t[::4, ::4].ravel()); return np.interp(t, o, np.linspace(0, 1, len(o))).astype(np.float32)


def finish(im, k=0):
    """im: BGR, 0 to 1, as it is looked at"""
    h, w = im.shape[:2]; s = h / 1080; lin = im ** 2.2; glow = .20 * blur(lin, 14 * s) + .16 * blur(lin, 60 * s) + .10 * blur(lin, 170 * s); T = tooth(h, w, 11 + k % 3); T2 = tooth(h, w, 51 + k % 3)[:, ::-1]
    soft = blur(im, .7 * s); V = soft.max(2); hue = blur(im, 1.4 * s); hue = hue / (hue.max(2, keepdims=True) + 1e-3)
    # the wall keeps its own light, rubbed; in the windows the ink goes on flat, a second one where the lamp is, and the tooth decides at the edge of each
    lay = lambda at, wide: step(-.16, .16, (V - at) / wide + .8 * (T - .5)); c, d = lay(.47, .16), lay(.86, .46); wall = V * (.80 + .34 * T) * (1 - c)
    v = wall * np.where(V > .2, .62, 1.12) + c * (.80 + .13 * d) * (1 - .07 * step(.80, 1., T2)); out = hue * v[..., None]; lum = out.max(2, keepdims=True); cold = np.array([.090, .062, .058], np.float32)  # the paper itself is not quite black
    o = np.maximum(out, 0) ** 2.2 + glow * (.20 + .45 * T[..., None]) * (1 - np.clip(lum * 1.1, 0, 1)) + (cold * (.8 + .4 * T2[..., None])) ** 2.2; y, x = np.mgrid[0:h, 0:w]; vg = 1 - .42 * (((x / w - .5) * 1.15) ** 2 + (y / h - .5) ** 2) * 1.6
    return np.clip(o * vg[..., None], 0, 1) ** (1 / 2.2)


if __name__ == "__main__": i, o, *k = sys.argv[1:]; a = cv2.imread(i, -1)[..., :3].astype(np.float32); cv2.imwrite(o, (finish(a / (65535 if a.max() > 255 else 255), int(k[0]) if k else 0) ).clip(0, 1).__mul__(255).round().astype(np.uint8))
