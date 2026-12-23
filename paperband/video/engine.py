"""Simulated paper, graphite, crayon, erasing and film. All images are float32, 0..1, RGB."""

import cv2, numpy as np
from functools import lru_cache
from . import BANK, HERE, kern as K
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)
W, H = 1920, 1080
PW, PH = W + 320, H + 320
PLATE = {}  # per-clip defaults for plate(), e.g. PLATE['her']=dict(gamma=.55,hi=80)
C = dict(
    orange=(0.93, 0.36, 0.10),
    yellow=(0.99, 0.76, 0.16),
    blue=(0.13, 0.31, 0.74),
    pink=(0.95, 0.48, 0.58),
    green=(0.32, 0.62, 0.27),
    red=(0.83, 0.13, 0.13),
    sky=(0.42, 0.70, 0.90),
    violet=(0.45, 0.30, 0.65),
    white=(0.97, 0.96, 0.92),
    black=(0.12, 0.11, 0.13),
)
C = {k: np.array(v, np.float32) for k, v in C.items()}
f32 = np.float32
BEAT = [0]  # texture is redrawn at half the rate of the movement


def slow(k=0):
    return np.random.default_rng((BEAT[0], k))


def sstep(a, b, x):
    if isinstance(x, np.ndarray) and x.ndim == 2:
        return K.sstep(a, b, x.astype(f32))
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def noise(rng, h, w, cell, oct=1):
    o = np.zeros((h, w), f32)
    amp = 1
    tot = 0
    for k in range(oct):
        c = max(1.01, cell / 2**k)
        n = rng.random((int(h / c) + 3, int(w / c) + 3), dtype=f32)
        o += amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= 0.55
    return o / tot


def uniform(n):
    """rank-equalise so that `n<L` covers exactly the fraction L"""
    s = np.sort(n[::4, ::4].ravel())
    return np.interp(n, s, np.linspace(0, 1, len(s))).astype(f32)


# ---------- textures -------------------------------------------------------
def build():
    (BANK / "tex").mkdir(parents=True, exist_ok=True)
    r = np.random.default_rng(7)
    p = 0.5 * noise(r, PH, PW, 3, 2) + 0.3 * noise(r, PH, PW, 9, 2) + 0.2 * noise(r, PH, PW, 60, 3)
    fib = np.zeros((PH, PW), f32)
    for _ in range(2600):
        x, y = r.integers(0, PW), r.integers(0, PH)
        a = r.random() * 6.28
        q = np.cumsum(np.c_[np.cos(a + np.cumsum(r.normal(0, 0.25, 9))), np.sin(a + np.cumsum(r.normal(0, 0.25, 9)))] * r.uniform(2, 7), 0) + [x, y]
        cv2.polylines(fib, [(q * 8).astype(np.int32)], False, float(r.uniform(-1, 1)), 1, cv2.LINE_AA, 3)
    np.save(BANK / "tex/paper", uniform(p + 0.05 * cv2.GaussianBlur(fib, (0, 0), 0.7)))

    # hatch and crayon order maps: pixel value is the darkness at which a stroke first covers it
    def strokes(ang, n, ln, th, wob, grain):
        o = np.ones((PH, PW), f32)
        a0 = np.deg2rad(ang)
        cx = r.random(n) * PW
        cy = r.random(n) * PH
        for k in range(n - 1, -1, -1):
            a = a0 + r.normal(0, wob)
            L = ln * r.uniform(0.5, 1.4)
            s = np.linspace(-0.5, 0.5, 7)
            b = r.normal(0, 0.06) * L
            x = cx[k] + np.cos(a) * L * s - np.sin(a) * b * (s * s * 4 - 1)
            y = cy[k] + np.sin(a) * L * s + np.cos(a) * b * (s * s * 4 - 1)
            cv2.polylines(o, [(np.c_[x, y] * 8).astype(np.int32)], False, k / n, max(1, int(round(th * r.uniform(0.6, 1.4)))), cv2.LINE_AA, 3)
        return o

    for i, a in enumerate((-48, -62, 28, 75)):
        np.save(f"{BANK}/tex/hatch{i}", uniform(strokes(a, 15000, 120, 2, 0.07, 0)).astype(np.float16))
    for i, a in enumerate((-40, -20, 35, 80)):
        # crayon: long zigzag passes laid down in order
        o = np.ones((PH, PW), f32)
        K = 1500
        seq = []
        for k in range(K):
            seq.append((r.random() * PW, r.random() * PH, np.deg2rad(a) + r.normal(0, 0.09), r.uniform(130, 420), r.uniform(9, 17)))
        for k in range(K - 1, -1, -1):
            x, y, an, L, th = seq[k]
            s = np.linspace(-0.5, 0.5, 8)
            w = np.cumsum(r.normal(0, 2.2, 8))
            q = np.c_[x + np.cos(an) * L * s - np.sin(an) * w, y + np.sin(an) * L * s + np.cos(an) * w]
            cv2.polylines(o, [(q * 8).astype(np.int32)], False, k / K, int(th), cv2.LINE_AA, 3)
        np.save(f"{BANK}/tex/wax{i}", o.astype(np.float16))
    np.save(BANK / "tex/hole", np.stack([uniform(noise(r, PH, PW, c, 6)) for c in (420, 300, 520, 240)]).astype(np.float16))
    g = r.normal(0, 1, (4, PH, PW)).astype(f32)
    np.save(BANK / "tex/grain", np.stack([cv2.GaussianBlur(x, (0, 0), 0.75) * 1.9 for x in g]).astype(np.float16))


@lru_cache(None)
def tex(n):
    return np.load(f"{BANK}/tex/{n}.npy", mmap_mode="r")


def crop(n, rng, idx=None):
    t = tex(n)
    if idx is not None:
        t = t[idx]
    y, x = rng.integers(0, PH - H), rng.integers(0, PW - W)
    return np.asarray(t[y : y + H, x : x + W], f32)


@lru_cache(None)
def fix(n, idx=None):
    t = tex(n)
    t = t[idx] if idx is not None else t
    return np.asarray(t[100 : 100 + H, 100 : 100 + W], f32)


_gx, _gy = np.meshgrid(np.arange(W, dtype=f32), np.arange(H, dtype=f32))


def wobble(im, rng, amp=2.4, cell=90, dx=0, dy=0, border=cv2.BORDER_REPLICATE):
    a = (noise(rng, H, W, cell) - 0.5) * 2 * amp
    b = (noise(rng, H, W, cell) - 0.5) * 2 * amp
    return cv2.remap(im, _gx + a + f32(dx), _gy + b + f32(dy), cv2.INTER_LINEAR, borderMode=border)


def blur(x, s):
    if s > 6:
        k = max(2, int(s / 3))
        y = cv2.resize(x, (x.shape[1] // k, x.shape[0] // k), interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(y, (0, 0), s / k), (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(x, (0, 0), s)


# ---------- media ----------------------------------------------------------
def page(night=False, tint=None):
    return _page(night, None if tint is None else tuple(float(v) for v in tint))


@lru_cache(16)
def _page(night, tint):
    p = fix("paper")[..., None]
    base = np.array((0.085, 0.09, 0.13) if night else (0.955, 0.945, 0.915), f32) if tint is None else np.array(tint, f32)
    return base + (p - 0.5) * (0.05 if night else 0.045)


def lines(g, s=1.5, eps=0.62, p=16, phi=9):
    g = g.astype(f32)
    return K.lines(blur(g, s), blur(g, s * 1.6), p, eps, phi)


def pencil(g, rng, alpha=None, tone=1.0, line=1.0, s=1.5, wob=2.2, gamma=1.25, eps=0.62):
    """grey plate -> graphite coverage"""
    if alpha is not None:
        g = g * alpha + (1 - alpha)
    g = wobble(g.astype(f32), rng, wob)
    L = lines(g, s, eps)
    h = slow(5)
    return K.pencil(blur(g, 1.2), L, crop("hatch0", h), crop("hatch2", h), crop("hatch3", h), fix("paper"), gamma, tone, line)


def lay(img, ink, col=(0.16, 0.155, 0.18), k=1.0):
    return K.lay(np.ascontiguousarray(img, f32), np.ascontiguousarray(ink, f32), np.asarray(col, f32), k)


def wax(img, mask, col, rng, prog=1.0, i=0, edge=9, k=0.93, boil=None):
    """scribble a colour inside mask. prog 0..1 draws the strokes on. The scribble holds still unless boil is given."""
    col = C[col] if isinstance(col, str) else np.asarray(col, f32)
    m = wobble(mask.astype(f32), slow(i), edge * 0.7, 46, border=cv2.BORDER_CONSTANT)
    r = boil if boil is not None else np.random.default_rng(91 + i)
    return K.wax(img.astype(f32), m, crop(f"wax{i % 4}", r), fix("paper"), col, float(prog), k)


def waxline(img, m, col, k=0.95):
    """thick crayon stroke from an antialiased stroke mask"""
    col = C[col] if isinstance(col, str) else np.asarray(col, f32)
    return K.waxline(img.astype(f32), np.ascontiguousarray(m, f32), fix("paper"), col, k)


def contour(g, rng, s=5, eps=0.60, amp=9, dx=0, dy=0):
    """a clumsy, fat redrawing of a plate's edges"""
    w = wobble(g.astype(f32), slow(9), amp, 130, dx, dy)
    return sstep(0.022, 0.06, blur(w, s * 1.7) - blur(w, s * 0.8))


def edge(m, s=1.6):
    """thin line round a mask"""
    return np.clip(4 * np.abs(blur(m.astype(f32), s) - m) * (m > 0.5), 0, 1)


def hole(L, t=0, i=0, bias=None, drift=30):
    """what the static has eaten so far: mask and the crumbling rim"""
    n = tex("hole")[i % 4]
    y, x = 100 + int(60 * np.sin(t * 0.31 + i)), 100 + int(drift * t) % 200
    n = np.asarray(n[y : y + H, x : x + W], f32)
    if bias is not None:
        n = np.clip(n - bias, 0, 1)
    return K.holes(n.astype(f32), fix("paper"), float(L))


def erase(drawn, blank, hm, rim, rng, snow=(0.2, 0.2, 0.23)):
    sp = rng.random((H // 3, W // 3), dtype=f32)
    sp = cv2.resize(sp, (W, H), interpolation=cv2.INTER_NEAREST)
    k = ((sp < rim * 0.20 + hm * 0.012) * 0.8).astype(f32)
    return K.erase(drawn.astype(f32), blank.astype(f32), hm.astype(f32), cv2.GaussianBlur(k, (0, 0), 0.6), np.asarray(snow, f32))


# ---------- plates ---------------------------------------------------------
@lru_cache(12)
def clip(i):
    return tuple(np.load(f"{HERE}/plates/{i}_{k}.npy", mmap_mode="r") for k in "ga")


def plate(i, t, zoom=1.0, cx=0.5, cy=0.5, flip=False, lo=2, hi=98, gamma=1.0, speed=1.0, ping=True):
    """returns grey, matte at full size; t in seconds of clip time"""
    d = PLATE.get(i, {})
    gamma = d.get("gamma", gamma)
    lo = d.get("lo", lo)
    hi = d.get("hi", hi)
    g, a = clip(i)
    n = len(g)
    k = int(round(t * 12 * speed))
    if ping:
        k = k % (2 * n - 2)
        k = k if k < n else 2 * n - 2 - k
    k = min(k, n - 1)
    s = 1.5 * zoom
    M = np.float32([[s, 0, W / 2 - cx * 1280 * s], [0, s, H / 2 - cy * 720 * s]])
    f = lambda x: cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(f32) / 255
    x = f(g[k])
    m = f(a[k]) if a.size else np.ones((H, W), f32)
    ref = g[k][a[k] > 128] if a.size and (a[k] > 128).sum() > 2000 else g[k]
    p, q = np.percentile(ref[::7], (lo, hi)) / 255 if ref.ndim == 1 else np.percentile(ref[::5, ::5], (lo, hi)) / 255
    x = np.clip((x - p) / (q - p + 1e-3), 0, 1) ** gamma
    if flip:
        x, m = x[:, ::-1].copy(), m[:, ::-1].copy()
    return x, m


# ---------- drawing by hand ------------------------------------------------
def canvas(v=1.0):
    return np.full((H, W), v, f32)


def poly(g, pts, fill=None, ln=0.0, th=3, closed=True):
    q = [(np.asarray(pts, np.float64) * 8).round().astype(np.int32)]
    if fill is not None:
        cv2.fillPoly(g, q, float(fill), cv2.LINE_AA, 3)
    if ln is not None:
        cv2.polylines(g, q, closed, float(ln), th, cv2.LINE_AA, 3)
    return g


@lru_cache(64)
def font(n, s):
    return ImageFont.truetype(f"{BANK}/fonts/{n}.ttf", s)


def text(s, x, y, size=120, fn="ReenieBeanie", rng=None, anchor="mm", jit=3, rot=0, bold=0):
    """ink mask of hand-lettered text; every letter sits a little differently"""
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    f = font(fn, size)
    w = d.textlength(s, font=f)
    x0 = x - (w / 2 if anchor[0] == "m" else 0)
    for i, c in enumerate(s):
        j = rng.normal(0, jit, 2) if rng is not None else (0, 0)
        d.text((x0 + d.textlength(s[:i], font=f) + j[0], y + j[1]), c, font=f, fill=255, anchor="lm", stroke_width=bold)
    a = np.asarray(im, f32) / 255
    if rot:
        a = cv2.warpAffine(a, cv2.getRotationMatrix2D((float(x), float(y)), float(rot), 1), (W, H))
    return a


def curve(pts, n=40):
    """smooth curve through points"""
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = p[i - 1 : i + 3]
        o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(o + [p[-2][None]])


def stroke(pts, th, rng=None, prog=1.0, amp=4, close=False):
    m = np.zeros((H, W), f32)
    p = np.asarray(pts, float)
    if close:
        p = np.vstack([p, p[:1]])
    p = p[: max(2, int(len(p) * prog))].copy()
    if rng is not None:
        k = max(3, len(p) // 12)
        p += np.stack([np.interp(np.arange(len(p)), np.linspace(0, len(p), k), rng.normal(0, amp, k)) for _ in (0, 1)], 1)
    if prog > 0:
        cv2.polylines(m, [(p * 8).astype(np.int32)], False, 1.0, int(th), cv2.LINE_AA, 3)
    return m


# ---------- film -----------------------------------------------------------
_v = None


def film(img, f, leak=0.0, warm=1.0, seed=3, flash=0.0):
    """nostalgic colour film, applied to the finished drawing at 24 fps. f = output frame number"""
    global _v
    r = np.random.default_rng((seed, f))
    t = f / 24
    wx = 1.7 * np.sin(t * 2.3) + 1.1 * np.sin(t * 5.9 + 1) + r.normal(0, 0.45)
    wy = 1.5 * np.sin(t * 1.9 + 2) + 1.0 * np.sin(t * 7.1) + r.normal(0, 0.55)
    M = np.float32([[1.012, 0.0007 * np.sin(t), -W * 0.006 + wx], [-0.0007 * np.sin(t), 1.012, -H * 0.006 + wy]])
    x = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    x = cv2.GaussianBlur(x, (0, 0), 0.75)
    sm = cv2.resize(x, (W // 6, H // 6), interpolation=cv2.INTER_AREA)
    hl = np.clip(np.clip(sm, 0, 1) ** 1.12 - 0.45, 0, 1)
    glow = cv2.resize(cv2.GaussianBlur(hl, (0, 0), 11), (W, H))
    red = cv2.resize(cv2.GaussianBlur(hl.mean(2), (0, 0), 4), (W, H))
    if _v is None:
        _v = np.exp(-(((_gx / W - 0.5) ** 2 * 1.15 + (_gy / H - 0.5) ** 2 * 1.5) * 1.55)).astype(f32)
    x = K.film(x, glow, red, _v, crop("grain", r, int(r.integers(4))), 1 + 0.022 * np.sin(t * 9.1) + r.normal(0, 0.008), float(leak), float(flash), t, float(warm))
    for _ in range(r.poisson(0.7)):  # dust
        a, b = r.integers(0, W), r.integers(0, H)
        q = np.cumsum(r.normal(0, 5, (6, 2)), 0) + [a, b]
        z = 0.9 if r.random() < 0.5 else 0.12
        cv2.polylines(x, [q.astype(np.int32)], False, (z, z * 0.95, z * 0.85), int(r.integers(1, 3)), cv2.LINE_AA)
    return np.clip(x, 0, 1)


def save(p, x):
    cv2.imwrite(p, (np.clip(x, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
