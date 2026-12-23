"""Another look: pastel strokes that flow round the forms, a handful of inks per picture (tone in, colour out).
strokes() then paint(). Rich, but bright and busy: he preferred crayon for a sad, wintry song."""

from .engine import *
from .engine import _gx, _gy
from numba import njit

J = njit(fastmath=True, cache=True)


@J
def lic(n, vx, vy, L):
    """smear noise along the flow: every pixel averages the noise on its own streamline"""
    H, W = n.shape
    o = np.empty((H, W), np.float32)
    for i in range(H):
        for j in range(W):
            s = n[i, j]
            c = 1.0
            for d in (-1.0, 1.0):
                x = float(j)
                y = float(i)
                px = 0.0
                py = 0.0
                for k in range(L):
                    a = int(y)
                    b = int(x)
                    if a < 0 or b < 0 or a >= H or b >= W:
                        break
                    u = vx[a, b]
                    v = vy[a, b]
                    if px * u + py * v < 0:
                        u = -u
                        v = -v
                    elif k == 0:
                        u *= d
                        v *= d
                    px = u
                    py = v
                    x += u * 1.4
                    y += v * 1.4
                    a = int(y)
                    b = int(x)
                    if a < 0 or b < 0 or a >= H or b >= W:
                        break
                    w = 1.0 - k / (L + 1.0)
                    s += n[a, b] * w
                    c += w
            o[i, j] = s / c
    return o


def flow(g, swirl, cell=26.0, follow=1.0):
    """stroke direction: round the forms where there are any, along the swirl elsewhere (half size)"""
    q = cv2.resize(g.astype(f32), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    q = cv2.GaussianBlur(q, (0, 0), 1.6)
    gx = cv2.Sobel(q, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(q, cv2.CV_32F, 0, 1, ksize=3)
    a, b, c = [cv2.GaussianBlur(x, (0, 0), cell / 4) for x in (gx * gx, gx * gy, gy * gy)]
    e = np.sqrt((a - c) ** 2 + 4 * b * b)
    th = 0.5 * np.arctan2(2 * b, a - c) + np.pi / 2  # tangent of the structure tensor
    s = cv2.resize(swirl.astype(f32), (W // 4, H // 4))
    w = np.clip(e * 60 * follow, 0, 1)
    x = w * np.cos(2 * th) + (1 - w) * 0.6 * np.cos(2 * s)
    y = w * np.sin(2 * th) + (1 - w) * 0.6 * np.sin(2 * s)
    t = 0.5 * np.arctan2(cv2.GaussianBlur(y, (0, 0), 2), cv2.GaussianBlur(x, (0, 0), 2))
    c2 = cv2.resize(np.cos(2 * t), (W // 2, H // 2))
    s2 = cv2.resize(np.sin(2 * t), (W // 2, H // 2))
    t = 0.5 * np.arctan2(s2, c2)
    return np.cos(t), np.sin(t)


_N = None


def znoise(zoom, ang=0.0, q=(W / 4, H / 4)):
    """stroke seed that grows with the camera's zoom, so paint moves with the picture; two octaves cross-fade"""
    global _N
    if _N is None:
        r = np.random.default_rng(3)
        _N = [cv2.GaussianBlur(r.random((1600, 2200), dtype=f32), (0, 0), 0.95) for _ in range(2)]
        _N = [(x - x.mean()) / x.std() for x in _N]
    z = np.log2(max(zoom, 1e-9))
    k = int(np.floor(z))
    f = z - k
    o = 0
    for j, w in ((0, np.cos(f * np.pi / 2)), (1, np.sin(f * np.pi / 2))):
        s = 2 ** (f - j)
        M = cv2.getRotationMatrix2D((1100, 800), 0, 1)
        c, n = np.cos(ang) * s, np.sin(ang) * s
        M = np.float32([[c, -n, q[0] - c * 1100 + n * 800], [n, c, q[1] - n * 1100 - c * 800]])
        o = o + w * cv2.warpAffine(_N[(k + j) % 2], M, (W // 2, H // 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return o.astype(f32)


def strokes(g, swirl, zoom=1.0, L=15, ang=0.0, q=(W / 4, H / 4), follow=1.0):
    vx, vy = flow(g, swirl, follow=follow)
    s = lic(znoise(zoom, ang, q), vx.astype(f32), vy.astype(f32), L)
    s /= s.std() + 1e-6
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC)
    return s


def ramp(h):
    return np.array([[int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)] for c in h.split()], f32)


@J
def inks(t, s, R, amp, soft, pp):
    """quantise tone + stroke into a handful of inks; ridges catch light, paper tooth shows through"""
    H, W = t.shape
    n = len(R)
    o = np.empty((H, W, 3), np.float32)
    for i in range(H):
        for j in range(W):
            x = (t[i, j] + s[i, j] * amp) * (n - 1)
            x = 0.0 if x < 0 else (n - 1.001 if x > n - 1.001 else x)
            k = int(x)
            f = (x - k - 0.5) / soft + 0.5
            f = 0.0 if f < 0 else (1.0 if f > 1 else f)
            h = 1 + 0.055 * s[i, j] + 0.10 * (pp[i, j] - 0.5)
            for c in range(3):
                o[i, j, c] = (R[k, c] * (1 - f) + R[k + 1, c] * f) * h
    return o


def paint(t, s, R, amp=0.085, soft=0.22):
    return K_clip(inks(t.astype(f32), s.astype(f32), R, amp, soft, fix("paper")))


def K_clip(x):
    return np.clip(x, 0, 1)


R = dict(
    dusk=ramp("0b0d1f 17204a 2d3f86 5a78bd 9fb9dd e9e4d6"),
    ember=ramp("140a1c 43123a 95233a e2502a f7a13c fdeab8"),
    snow=ramp("1a1b38 3f4a86 8397cc c3cfe6 ece9e2 fbf6ea"),
    rose=ramp("1d0f2e 57215a b23a68 ee7a78 f9b9a0 fdeedd"),
    gold=ramp("1b0f1c 5b2a1c b5611c f0a322 fcd45c fff3c4"),
    night=ramp("07081a 0d1230 182052 2b3a80 5b72b8 dfe3ea"),
    moss=ramp("0b1420 123a40 2a6b58 6da667 c3cd84 f6f0cf"),
)


def swirl(t, seed=1, cell=520):
    r = np.random.default_rng(seed)
    n = noise(r, H // 4 + 40, W // 4 + 80, cell / 4, 2)
    d = int(t * 2) % 40
    return cv2.resize(n[d : d + H // 4, d : d + W // 4], (W, H)) * 9
