"""The first test: one cloth, both sides. On the front a woman at a window, a man walking off, and snow between them. The snow is where the thread went through."""
import sys, time, cv2, numpy as np
import sew, thread

S = 2; W, H = 3200, 1340; R = 1.75  # drawn at twice the size; R is half a thread, in the finished picture's pixels
PLATES = "../../songs/stay-till-the-static/film/plates/"
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
RED, INK = ["#2c050c", "#6b0b14", "#b0161b", "#dc3325", "#f56a45"], ["#05070d", "#0b1224", "#14244a", "#2b4f8a", "#7fb0dc"]
SKIN, BONE = ["#7d4a35", "#b06f4e", "#d79a72", "#eec09a", "#f9dfc2"], ["#6d6457", "#a59a86", "#d2c7b0", "#ece3cf", "#fffaf0"]
GOLD, HAIR = ["#5a3208", "#9c5c0c", "#d8900f", "#f4b92e", "#ffdd77"], ["#14100f", "#2b211d", "#4a392f", "#715946", "#a08468"]
SNOW = lin("#f4efe2")


def ramp(cols, v):
    c = np.array([lin(h) for h in cols]); v = np.clip(v, 0, .999) * (len(c) - 1); i = int(v); return c[i] * (1 - v + i) + c[i + 1] * (v - i)


def plate(n, f, scale, ox, oy):
    """A traced person, set down on the cloth: their picture and where they are."""
    g, a = (np.array(np.load(f"{PLATES}{n}_{k}.npy", mmap_mode="r")[f]).astype(np.float32) for k in "ga"); M = np.float32([[scale, 0, ox], [0, scale, oy]])
    return tuple(cv2.warpAffine(z, M, (W, H), flags=cv2.INTER_CUBIC) for z in (g, a)) + (lambda x, y: (x * scale + ox, y * scale + oy),)


def even(g, m, lo=3, hi=97):
    a, b = np.percentile(g[m], [lo, hi]); return np.clip((g - a) / (b - a + 1e-6), 0, 1)


def fill(needle, m, F, tone, cols, sep=2 * R * .80, long=(13, 30), shortest=5, seed=1, start=None, r=R, odd=.05):
    P, st = sew.rows(F, m.astype(np.uint8), sep, seed, shortest); rng = needle.rng
    R_, _ = sew.order(P, st, start if start is not None else (needle.at if needle.at is not None else P[0]))
    for row in R_:
        i = 0; n = len(row); first = True
        while i < n - 2:
            l = rng.uniform(*long) * (rng.uniform(.35, 1) if first else 1); j = min(n - 1, int(i + l)); first = False
            if n - 1 - j < 6: j = n - 1
            a, b = row[i], row[j]; mid = row[(i + j) // 2]; x, y = int(mid[0]), int(mid[1])
            c = cols(tone[y, x] + rng.normal(0, odd), x, y) * rng.uniform(.88, 1.12)
            needle.stitch(row[max(0, i - 5)] * 1. + rng.normal(0, .35, 2) if i else a, b + rng.normal(0, .35, 2), c, r * rng.uniform(.92, 1.08), arch=.9 + .02 * (j - i)); i = j + 1
    return len(R_)


def her(needle):
    g, a, at = plate("45110", 16, 1.3, -70, H - 720 * 1.3); in_ = a > 128; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (xx + 70) / 1.3, (yy - H + 936) / 1.3
    head = in_ & (X < 700) & (Y < 448 + .00055 * (X - 440) ** 2 * (X < 440) + .0016 * (X - 440) ** 2 * (X >= 440)) | in_ & (X > 596) & (X < 700) & (Y < 505)
    hand = in_ & (X > 850) & (Y < 474); band = in_ & ~head & (X > 280) & (X < 625) & (Y < 497 + .0009 * (X - 440) ** 2)
    shirt = in_ & ~head & ~hand & ~band
    crown = (xx - at(415, -10)[0], (yy - at(415, -10)[1]) * 1.0); hang = np.clip((Y - 60) / 260, 0, 1); px, py = crown[0] * (1 - hang) + .0 * xx - .10 * crown[0] * hang, np.abs(crown[1]) * (1 - hang) + 260 * hang + 30
    F = sew.grain(g, head, (px, py), 3, 9, .35); t = even(cv2.GaussianBlur(g, (0, 0), 1.4), head) ** .62; strand = needle.rng.normal(0, 1, 900); part = np.arctan2(xx - at(415, -60)[0], yy - at(415, -60)[1]) * (1 - hang * .7) + (X - 415) * .0022 * hang
    shine = np.exp(-((Y - 150 - .0011 * (X - 430) ** 2) / 62) ** 2) + .55 * np.exp(-((Y - 372) / 40) ** 2); lock = np.sin(part * 41) * .5 + np.sin(part * 97 + 2) * .3 + np.sin(part * 173 + 1) * .2
    t = .10 + .22 * t + .62 * shine * (.42 + .58 * np.clip(lock + .25, 0, 1)) + .10 * lock; edge = cv2.distanceTransform(head.astype(np.uint8), cv2.DIST_L2, 5)
    fill(needle, head, F, np.clip(t, 0, 1), lambda v, x, y: ramp(INK, v + .5 * np.exp(-edge[y, x] / 7) * (X[y, x] > 430)), long=(30, 74), seed=2, start=at(415, 20))
    rng = needle.rng; rim = np.argwhere((edge > 2) & (edge < 6) & (Y > 40) & (Y < 430))
    for k in rng.choice(len(rim), 46, replace=False):  # strands that got away
        y, x = rim[k]; d = F[y, x]; out = np.sign(x - at(440, 0)[0]); l = rng.uniform(26, 70); a = np.array([x, y], float) - d * l * .4; b = a + d * l + np.array([out, 0]) * rng.uniform(2, 11); needle.stitch(a, b, ramp(INK, rng.uniform(.3, .85)), R * .6, arch=2)
    F = sew.grain(g, band, (np.ones_like(xx), (X - 440) * .0011), 3, 9, .2); fill(needle, band, F, even(g, band), lambda v, x, y: ramp(GOLD, v * .8 + .1), seed=3)
    F = sew.grain(g, hand, (np.clip(X - 980, -120, 120) * .0035, -np.ones_like(xx)), 3, 7, .8); fill(needle, hand, F, even(cv2.GaussianBlur(g, (0, 0), 1), hand), lambda v, x, y: ramp(SKIN, v * .85 + .1), long=(9, 22), seed=4)
    cuff = X > 880; px = np.where(cuff, .12, np.clip((X - 440) / 260, -1, 1)); py = np.where(cuff, 1., .75 + 0 * xx)
    F = sew.grain(g, shirt, (px, py), 4, 12, .3); base = cv2.GaussianBlur(g, (0, 0), 9); t = even(base, shirt) ** .6; line = even(g - base, shirt, 40, 98)
    fill(needle, shirt, F, t, lambda v, x, y: ramp(BONE, .35 + v * .6) if line[y, x] > .60 and X[y, x] > 690 or line[y, x] > .74 else ramp(RED, v * .85 + .06), long=(11, 26), seed=5, start=at(40, 700))
    return at


def him(needle, start):
    s = 1.5; ox, oy = 1800, H - 720 * s; g, a, at = plate("134", 155, s, ox, oy); in_ = a > 128; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (xx - ox) / s, (yy - oy) / s
    in_ &= (X > 340) & (X < 905); n, lab = cv2.connectedComponents(in_.astype(np.uint8)); in_ = lab == lab[int(at(650, 600)[1]), int(at(650, 600)[0])]
    poly = lambda *p: cv2.fillPoly(np.zeros((H, W), np.uint8), [np.int32([at(*q) for q in p])], 1) > 0
    hood = in_ & poly((545, 352), (590, 312), (640, 306), (700, 306), (738, 316), (742, 345), (775, 360), (800, 378), (790, 402), (740, 410), (700, 414), (668, 436), (632, 442), (604, 424), (572, 384))
    head = in_ & ~hood & (Y < 330) & (X > 590) & (X < 780); coat = in_ & ~hood & ~head
    px = np.clip((X - 640) / 330, -1, 1) * .55; F = sew.grain(g, coat, (px, np.ones_like(xx)), 4, 13, .55); t = even(cv2.GaussianBlur(g, (0, 0), 2), coat, 2, 98) ** .8
    fill(needle, coat, F, t, lambda v, x, y: ramp(RED, v * .95 + .02), long=(16, 38), seed=6, start=start)
    F = sew.grain(g, hood, (np.full_like(xx, .9), np.full_like(xx, .75)), 3, 8, .8); fill(needle, hood, F, even(g, hood), lambda v, x, y: ramp(BONE, v * .9 + .06), long=(11, 26), seed=7)
    skull = (X - 685) * .9, (Y - 165) * .75 + 28; F = sew.grain(g, head, skull, 3, 8, .3); t = even(cv2.GaussianBlur(g, (0, 0), 1.2), head)
    fill(needle, head, F, t, lambda v, x, y: ramp(HAIR, v * 1.1) if Y[y, x] < 232 - .25 * abs(X[y, x] - 685) and 606 < X[y, x] < 764 else ramp(SKIN, v * .8 + .05), long=(8, 19), seed=8)
    return at


def together():
    """The two of them walking off hand in hand, as one line, with a hole wherever the line turns."""
    g, a, at = plate("939", 112, 1.62, 830, H - 720 * 1.62 + 6); m = cv2.GaussianBlur(a, (0, 0), 3) > 128; n, lab, stats, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); m = lab == 1 + np.argmax(stats[1:, 4])
    cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); lines = []
    for c in sorted(cs, key=len, reverse=True):
        c = c[:, 0].astype(np.float32)
        if len(c) < 160: continue
        if c[:, 1].max() > H - 3:  # open along the bottom of the cloth
            c = np.roll(c, -int(np.argmax((c[:, 1] > H - 3) * 1e4 - c[:, 0] * (c[:, 1] > H - 3))), 0); k = [p for p in c if p[1] < H - 14]; c = np.array(k)
        k = cv2.approxPolyDP(c.reshape(-1, 1, 2), 3.4, False)[:, 0]; out = [k[0]]
        for p in k[1:]:
            d = np.hypot(*(p - out[-1])); q = out[-1]
            if d < 15: continue
            for i in range(1, max(1, int(round(d / 46))) + 1): out.append(q + (p - q) * i / max(1, int(round(d / 46))))
        lines.append(np.array(out))
    way = np.array(lines[0]); hands = np.array([1886., 985.]); way = np.roll(way, -int(np.argmin(np.hypot(*(way - hands).T))), 0); way = list(way) + [way[0] + [5, 3]]  # it starts and ends where they hold hands
    for l in lines[1:]:
        d = np.array([[np.hypot(*(p - q)) for q in l] for p in way[2:-2]]); i, j = np.unravel_index(np.argmin(d), d.shape); i += 2; l = np.roll(l, -j, 0); way = way[:i + 1] + list(l) + [l[0] + 3] + way[i + 1:]
    return [np.array(way)], m


def snow(rng, lines, taken):
    """Snow everywhere, so that nothing gives them away."""
    P = np.array([p for l in lines for p in l]); Q = np.zeros((len(P) + 4000, 2)); n0 = n = len(P); Q[:n] = P
    for p in rng.uniform([14, 12], [W - 14, H - 12], (26000, 2)):
        if taken[int(p[1]), int(p[0])]: continue
        if np.min((Q[:n, 0] - p[0]) ** 2 + (Q[:n, 1] - p[1]) ** 2) > (25 + 26 * rng.random() + .055 * max(0, np.hypot(p[0] - 1690, (p[1] - 860) * 1.1) - 420)) ** 2: Q[n] = p; n += 1
    return Q[n0:n]


def flake(needle, p, r, col, rng, **how):
    a = rng.uniform(0, 3.14); v = np.array([np.cos(a), np.sin(a)]) * r * rng.uniform(1.2, 2.3); needle.stitch(p - v, p + v, col, r * rng.uniform(.85, 1.1), arch=1.6, **how)


def make():
    t0 = time.time(); needle = sew.Needle(4); rng = np.random.default_rng(11); say = lambda *a: print("%5.1f s" % (time.time() - t0), *a, flush=True)
    at = her(needle); say("her", len(needle.front)); needle.knot(at(415, 30), ramp(INK, .7), R, 70)
    lines, both = together(); body = np.zeros((H, W), np.uint8)
    g, a, _ = plate("45110", 16, 1.3, -70, H - 936); body |= (a > 90).astype(np.uint8); g, a, _ = plate("134", 155, 1.5, 1800, H - 1080); x = np.arange(W)[None]; body |= ((a > 90) & (x > 1800 + 340 * 1.5) & (x < 1800 + 905 * 1.5)).astype(np.uint8)
    taken = cv2.dilate(body, np.ones((21, 21), np.uint8)) > 0
        # her sleeve's own red goes to their hands, turns white on its way round them, and is red again when it leaves for his coat. So one stitch of the snow is red.
    for path, p in enumerate(lines[0]):
        ends = path in (0, len(lines[0]) - 1); flake(needle, p, R * 1.3, ramp(RED, .72) if ends else SNOW, rng, lift=7 if path == 0 else 2.6, loose=.05 if path == 0 else .03, drop=.05 if path == 0 else .01)
    say("the two of them:", path, "holes")
    him(needle, (1800 + 366 * 1.5, H - 1080 + 520 * 1.5)); say("him", len(needle.front)); needle.knot(needle.at, needle.col, R, 90)
    keep = needle.at, needle.col; loose = snow(rng, lines, taken)
    for p in loose:
        needle.at = None; r = R * rng.choice([.55, .75, 1., 1.25, 1.35]); flake(needle, p, r, SNOW * rng.uniform(.45, 1), rng); needle.knot(needle.at, SNOW * np.array([.10, .12, .17]), r * .62, 0)
    say("snow", len(loose)); return np.array(needle.front, np.float32), np.array(needle.back, np.float32)


def lie(st, flip, seed, S=S):
    """What there is to light: one side of the sewn cloth, laid flat."""
    st = st.copy(); h, w = H * S, W * S
    if flip: st[:, [0, 2]] = W - st[:, [0, 2]]; st[:, 4:7] *= -1
    st[:, :10] *= S; Z, T, U, A, C, I = thread.lay(st, h, w); CZ, CT = thread.cloth(h, w, 5.2 * S, seed)
    ao = .5 * cv2.GaussianBlur(Z, (0, 0), 5 * S) + .5 * cv2.GaussianBlur(Z, (0, 0), 1.6 * S); rng = np.random.default_rng(seed + 5)
    fold = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (30, 70)).astype(np.float32), (0, 0), 2.2), (w, h), interpolation=cv2.INTER_CUBIC); fold /= np.abs(fold).max()
    return Z, T, U, A, C, I, CZ, CT, ao, fold


def lit(on, light, S=S, at=(.45, .45)):
    """Light on it, from `light`: one direction, or one for every column of the cloth where it bends."""
    *m, ao, fold = on; h, w = ao.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pool = np.clip(1.18 - .62 * (((xx / w - at[0]) / .62) ** 2 + ((yy / h - at[1]) / .72) ** 2), .25, 2) * (1 + .20 * fold)
    L = np.broadcast_to(np.array(light, np.float32).reshape(-1, 3), (w, 3)).copy(); L /= np.linalg.norm(L, axis=1, keepdims=True)
    return thread.shade(*m, pool.astype(np.float32), ao, L, np.array([.0075, .0080, .0125]), 6.2 * S) * 2.3


def develop(im, rng):
    im = im + cv2.GaussianBlur(np.maximum(im - .55, 0), (0, 0), 14 * im.shape[1] / W) * np.array([.045, .03, .02], np.float32); im = im * (1 + im / 6) / (1 + im)
    im = np.clip(im, 0, 1) ** (1 / 2.2) + rng.normal(0, .010, (*im.shape[:2], 1)).astype(np.float32); return (np.clip(im, 0, 1)[:, :, ::-1] * 255).astype(np.uint8)


def side(st, name, flip=False, seed=0):
    im = cv2.resize(lit(lie(st, flip, seed), (-.74, -.50, .52)), (W, H), interpolation=cv2.INTER_AREA); cv2.imwrite(f"out/{name}.png", develop(im, np.random.default_rng(seed))); print(name, flush=True)


if __name__ == "__main__":
    if "sew" in sys.argv: front, back = make(); np.savez_compressed("out/sewn.npz", front=front, back=back)
    z = np.load("out/sewn.npz")
    if "front" in sys.argv: side(z["front"], "front")
    if "back" in sys.argv: side(z["back"], "back", flip=True, seed=3)
