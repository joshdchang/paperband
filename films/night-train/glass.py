"""One picture: the print outside, and what the glass gives back rubbed over it in wax."""
import cv2, numpy as np, press as p
from press import f32, W, H, ss, blur
_P = {}
def plate(n, k): g, a = _P.setdefault(n, (np.load(p.TEX.parents[2] / f"films/night-train/plates/{n}_g.npy", mmap_mode="r"), np.load(p.TEX.parents[2] / f"films/night-train/plates/{n}_a.npy", mmap_mode="r"))); k = int(np.clip(k, 0, len(g) - 1)); return g[k].astype(f32) / 255, a[k].astype(f32) / 255
def place(a, at, s, flip=False):
    """at: where the plate's middle goes, s: how much bigger than 1280 wide"""
    M = np.array([[-s if flip else s, 0, at[0] + (s if flip else -s) * 640], [0, s, at[1] - s * 360]], f32); return cv2.warpAffine(a if s > 1 else blur(a, .45 / s), M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_LINEAR, borderValue=0)
def grey(g, gain=1.): v = np.clip(g[..., 1] * gain, 0, 1.1); return np.clip(v + .8 * (v - blur(v, 10)), 0, .97)
PAD = 120
def sitter(n, k, gain=1., lo=.0, hi=1., crown=120):
    """somebody whose clip cut the top of their head off: only them, the crown put back, and their light stretched until a face has its darks. Taller than a plate by PAD at the top: use put()"""
    g, a = plate(n, k); m = (a > .5).astype(np.uint8); q, lab, st, _ = cv2.connectedComponentsWithStats(m); i = 1 + np.argmax(st[1:, 4]) if q > 1 else 0; a = a * (lab == i); g = np.r_[g[PAD:0:-1], g]; a = np.r_[np.zeros((PAD, 1280), f32), a]; row = np.nonzero(a[PAD + 3] > .5)[0]
    if len(row) > 40: x0, x1 = row[0], row[-1]; w = (x1 - x0) / 2 + 6; h = .42 * w; cap = ((_cx - (x0 + x1) / 2) / w) ** 2 + ((PAD + 6 - _cy) / h) ** 2 < 1; a = np.where(cap & (_cy < PAD + 6), 1, a).astype(f32)
    v = ss(lo, hi, g[..., 1] * gain); v = v + .9 * (v - blur(v, 12)) + .5 * (v - blur(v, 3)); v = v * (.22 + .78 * ss(PAD - 30, PAD + crown, _cy)); return np.clip(v, 0, .97).astype(f32), blur(a, 1.)
_cy, _cx = np.mgrid[0:720 + PAD, 0:1280].astype(f32)
def put(a, at, s, flip=False): return place(a, (at[0], at[1] - PAD * s / 1.), s, flip)
def her(k, at=(760, 640), s=1.35, flip=False, foot=False):
    """how lit she is: skin by the lamp, hair by its red edge, and the hoop. Two streaks on the bus window she was filmed behind are taken out, and her hair goes dark where the frame of it cut her off"""
    g, a = plate("her", k); r, gr = g[..., 2], g[..., 1]; v = np.maximum(.55 * r + .45 * gr, .62 * r); x0, x1 = 405, 512; q = v[:560, x0 - 40:x1 + 40]; o = blur(cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((1, 27), np.uint8)), 2.); w = (ss(x0 - 40, x0, _px[:560, x0 - 40:x1 + 40]) * (1 - ss(x1, x1 + 40, _px[:560, x0 - 40:x1 + 40]))) * ss(.030, .0, q - o - .07); v = v.copy(); v[:560, x0 - 40:x1 + 40] = q + (np.minimum(q, o + .012) - q) * np.clip(ss(x0 - 40, x0, _px[:560, x0 - 40:x1 + 40]) * (1 - ss(x1, x1 + 40, _px[:560, x0 - 40:x1 + 40])), 0, 1)
    v = np.clip(v * 1.95, 0, 1.2) ** .92; v = v + .9 * (v - blur(v, 9)) + .5 * (v - blur(v, 2)); a = ss(.35, .75, a); top = np.argmax(a > .5, 0).astype(f32); top = np.where(a.max(0) > .5, top, 720); t0 = np.percentile(top[top < 700], 4); v = v * ss(t0 - 4, t0 + 62, _py) * (1 - foot * ss(610, 712, _py)); return place(np.clip(v, 0, 1.1) * a, at, s, flip), np.clip(place(a, at, s, flip), 0, 1)
_py, _px = np.mgrid[0:720, 0:1280].astype(f32); edges = ss(2, 90, _py) * (1 - ss(600, 712, _py))
def old(path):
    import OpenEXR; c = {k.removeprefix("ViewLayer."): v.pixels for q in OpenEXR.File(str(path)).parts for k, v in q.channels.items()}; return dict(lum=c["Combined"][..., 0].astype(f32), z=c["Depth.Z"].astype(f32))
def carriage(view, gain=1.):
    r = _P.setdefault(view, old(p.TEX.parents[2] / f"films/night-train/out/raw/inside_{view}.exr")); l = np.maximum(r["lum"], 0); v = 1 - np.exp(-(l * 1.5) ** 1.7 * gain); return np.clip(v, 0, 1) * .94, r


if __name__ == "__main__":
    import sys; w, view, k, out = sys.argv[1:5]; t = int(k) / 24; raw = p.read(w); im, light, pale = p.woodcut(raw, t); c, r = carriage(view); hl, ha = her(int(k)); front = (r["z"] < 1.05).astype(f32); lit = np.where(ha > .02, hl + c * (1 - ha), c); cv2.imwrite(out.replace(".png", "_lit.png"), cv2.resize((np.clip(lit, 0, 1) * 255).astype(np.uint8), (960, 540)))
    im = p.wax(im, light, pale, lit, int(k) // 3); cv2.imwrite(out, (im * 255).astype(np.uint8))
