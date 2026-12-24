"""From how much of everything there is to a picture on black.   python develop.py IN.exr OUT.png"""
import sys, math, numpy as np, cv2
hexa = lambda h: (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255) ** 2.2
HIS, HERS, PINK, STEEL, GLASS, COLD = map(hexa, ("#ff7012", "#ffc02a", "#ff2f93", "#2a63ff", "#22e07c", "#dfeaff"))
def blur(a, s):
    """A wide blur is done small: it comes out the same and takes a tenth of the time"""
    k = 2 ** int(math.log2(max(s / 4, 1))); h, w = a.shape[:2]
    if k == 1: return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_CONSTANT)
    H, W = -(-h // k) * k, -(-w // k) * k; p = cv2.copyMakeBorder(a, 0, H - h, 0, W - w, cv2.BORDER_CONSTANT) if (H, W) != (h, w) else a
    return cv2.resize(cv2.GaussianBlur(cv2.resize(p, (W // k, H // k), interpolation=cv2.INTER_AREA), (0, 0), s / k, borderType=cv2.BORDER_CONSTANT), (W, H), interpolation=cv2.INTER_CUBIC)[:h, :w]
lit = lambda d, k: 1 - np.exp(-k * d)


def read(path):
    import OpenEXR, numpy as np
    f = OpenEXR.File(path); out = {}
    for p in f.parts:
        for k, v in p.channels.items():
            a = v.pixels; n = k.split(".")[0] if "." in k else (p.name() or "x").split(".")[0]
            if a.ndim == 3: out[n] = a[..., :3].astype(np.float32)
    return out


def mend(a):
    """The odd ray that met two faces in the same place: take its neighbours' word"""
    bad = (a < -.02) | (a > 60); return np.maximum(np.where(bad, cv2.medianBlur(np.where(bad, 0, a).astype(np.float32), 5), a), 0) if bad.any() else np.maximum(a, 0)


def scan(d, seed, s, roll=0., rough=1.):
    """What the machine does to it: every row is one detector and none are quite alike, rays arrive one at a time, and it sharpens. roll: how many pixels the belt has gone, so the grain goes with the things on it"""
    h, w = d.shape; g = np.random.default_rng(seed); W = w + 64; n = np.random.default_rng((seed, 1)).standard_normal((h, W)).astype(np.float32); n = np.roll(n, -int(roll) % W, 1)[:, :w]; fine = blur(n, .55 * s); fine /= fine.std(); mid = blur(n[:, ::-1], 1.7 * s); mid /= mid.std(); row = g.standard_normal(h).astype(np.float32); row = np.convolve(np.pad(row, 2, "edge"), np.ones(5) / 5 if s > 1.4 else np.array([0, .25, .5, .25, 0]), "valid").astype(np.float32); row /= row.std()
    e = d + .85 * (d - blur(d, 1.5 * s)) + .45 * (d - blur(d, 6 * s)); return np.maximum(e * (1 + rough * (.075 * row[:, None] + .10 * mid)) + rough * fine * (.030 * np.sqrt(np.maximum(d, 0)) + .055 * np.minimum(d, 1.2)), 0)


def plate(h, w, s, k=0):
    """The film it lands on: grain, dust, a few scratches, never quite black"""
    g = np.random.default_rng((77, k)); n = blur(g.standard_normal((h, w)).astype(np.float32), .6 * s); n /= n.std(); q = np.random.default_rng(78); c = cv2.resize(q.standard_normal((h // 90 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); base = np.clip(.0022 + .0009 * c + .0019 * n, 0, None).astype(np.float32); D = np.zeros((h, w), np.float32)
    for _ in range(34): x, y, a, l = q.uniform(0, w), q.uniform(0, h), q.normal(1.45, .25), q.exponential(120 * s) + 14 * s; b = q.normal(0, .06); t = np.linspace(-.5, .5, 24); P = np.stack([x + l * (t * np.cos(a) - b * t * t), y + l * (t * np.sin(a) + b * t * t)], 1); cv2.polylines(D, [np.round(P * 8).astype(np.int32)], False, float(q.uniform(.02, .10)), 1, cv2.LINE_AA, 3)
    for _ in range(150): cv2.circle(D, (int(q.uniform(0, w) * 8), int(q.uniform(0, h) * 8)), int(q.exponential(.8 * s) * 8 + 4), float(q.uniform(.03, .16)), -1, cv2.LINE_AA, 3)
    return base, blur(D, .5 * s)


def drag(a, n):
    """How far it went while the shutter was open, along the belt"""
    n = abs(n); return a if n < 1.2 else cv2.blur(a, (int(round(n)) | 1, 1), borderType=cv2.BORDER_REPLICATE)


SILVER = np.array([.78, .90, 1.], np.float32)
def only(o, c):
    """The machine as it was before anything happened: one colour. c is where the colour is (across, down, how far out it has got), all in picture heights from the middle"""
    h, w = o.shape[:2]; x, y, r = c; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((X - w / 2) / h - x, (Y - h / 2) / h - y); e = .035 + .10 * max(r, 0); m = (1 / (1 + np.exp(np.clip((d - r) / e * 4, -40, 40))) if r > 0 else 0 * d)[..., None]; v = (o @ np.array([.50, .45, .46], np.float32))[..., None]
    front = np.exp(-((d - r) / (e * .8)) ** 2)[..., None] * (1 if r > 0 else 0); return o * m + v * SILVER * (1 - m) + PINK * front * v * .55
def develop(L, roll=(0., 0.), k=0, rough=1., smear=(0., 0.), colour=None):
    h, w = next(iter(L.values())).shape[:2]; s = h / 1080; z = np.zeros((h, w, 3), np.float32); R = dict(his=roll[0], hers=roll[1], ours=roll[1], belt=roll[0], belt2=roll[1]); V = dict(his=smear[0], hers=smear[1], ours=smear[1], belt=smear[0], belt2=smear[1]); his, hers, ours, belt, belt2 = (np.stack([scan(drag(mend(L[n][..., c]), V[n]), 10 * j + c, s, R[n], rough) for c in range(3)], 2) if n in L else z for j, n in enumerate(("his", "hers", "ours", "belt", "belt2"))); belt = belt + belt2; met = his[..., 2] + hers[..., 2] + ours[..., 2] + belt[..., 2]; gls = his[..., 1] + hers[..., 1] + ours[..., 1] + belt[..., 1]
    def tone(q, a=.80, knee=.62, crisp=1.5):
        """However much is piled up, what is in the pile can be read: the pile is held down and the differences in it are not"""
        b = blur(q, 11 * s) * .55 + blur(q, 34 * s) * .45 + .02; held = a * (1 - np.exp(-b / knee)) ** 1.12; return held * np.clip(q / b, 0, 7) ** crisp
    his[..., 0], hers[..., 0], ours[..., 0], belt[..., 0] = (tone(his[..., 0]), tone(hers[..., 0]), tone(ours[..., 0], .85), 1.25 * belt[..., 0] ** 1.32); met = tone(met, 2.1, 1.4, 1.6); a, b, c = his[..., 0], hers[..., 0], ours[..., 0]; both = 2 * np.minimum(a, b) / (a + b + 1e-4); both = np.clip(both * 1.5, 0, 1) * np.clip((a + b) / .15, 0, 1); d = a + b + c
    ramp = lambda col, d, k=1.15, hot=.10: col * lit(d, k)[..., None] + (1 - col) * (lit(np.maximum(d - 1.1, 0), .55) ** 1.4)[..., None] * hot * 5
    share = both + (c / (d + 1e-5)) * (1 - both); pink = ramp(PINK, np.where(c > a + b, d * .95, d * 1.45 + .05 * both), 1.35, .16) * share[..., None] * 1.15
    o = (ramp(HIS, d) * (a / (d + 1e-5))[..., None] + ramp(HERS, d) * (b / (d + 1e-5))[..., None]) * (1 - both[..., None]) + pink
    shell = HIS * .0 + ramp(HIS, belt[..., 0], .8) * .75; o = o + shell
    over = lit(c, 5.)[..., None]; o = o * (1 - .62 * over) + pink * .62 * over
    m = lit(met, .85)[..., None]; core = lit(np.maximum(met - 1.0, 0), .55)[..., None]; steel = STEEL * (1.15 * m) + (COLD - STEEL) * core * .92 + (COLD - STEEL) * .30 * m * np.clip(1.4 * d, 0, 1)[..., None]; g = lit(gls, 1.0)[..., None]; glass = GLASS * g * .95 + (1 - GLASS) * lit(np.maximum(gls - 1.4, 0), .5)[..., None] * .55
    o = o * (1 - .97 * lit(met, 4.5)[..., None]) + steel * 1.12 + STEEL * .20 * lit(met, 6.)[..., None]; o = o * (1 - .30 * g) + glass * (1 - .72 * np.clip(o.max(2, keepdims=True) * 1.6, 0, 1))
    own = (1 - .7 * lit(met, 3.))[..., None]; glow = .16 * blur(o.astype(np.float32), 5 * s) + .13 * blur(o.astype(np.float32), 22 * s) + .09 * blur(o.astype(np.float32), 80 * s); o = o + glow * own + .30 * blur((pink * (1 - .8 * m)).astype(np.float32), 9 * s) + .34 * blur((pink * (1 - .8 * m)).astype(np.float32), 46 * s); o = o if colour is None else only(o.astype(np.float32), colour); base, marks = plate(h, w, s, k); lum = o.max(2, keepdims=True); o = o * (1 - .5 * marks[..., None] * np.clip(lum * 3, 0, 1)) + (base[..., None] + marks[..., None] * .35) * np.array([.62, .80, 1.], np.float32) * (1 - np.clip(lum * 1.5, 0, 1)); return np.clip(o, 0, None)


def show(o): o = o / (1 + np.maximum(o.max(2, keepdims=True) - .8, 0) * .5); return (np.clip(o, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)[..., ::-1]
if __name__ == "__main__": cv2.imwrite(sys.argv[2], show(develop(read(sys.argv[1]))))
