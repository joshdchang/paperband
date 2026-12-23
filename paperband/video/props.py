"""Things drawn in code: a tiny 3-D camera, a car whose door really opens, winter trees, a road, a walker, a hand, a footprint.
Examples of how to draw a prop. Draw the props this song needs; don't reuse these because they are here."""

from .engine import *
from .engine import _gx, _gy


class Cam:
    def __init__(s, eye, at, f=1500):
        s.e = np.array(eye, float)
        d = np.array(at, float) - s.e
        d /= np.linalg.norm(d)
        r = np.cross(d, (0, 1, 0))
        r /= np.linalg.norm(r)
        s.R = np.stack([r, -np.cross(r, d), d])
        s.f = f

    def __call__(s, p):
        q = (np.atleast_2d(p) - s.e) @ s.R.T
        z = np.maximum(q[:, 2], 0.05)
        return np.c_[W / 2 + s.f * q[:, 0] / z, H / 2 + s.f * q[:, 1] / z], q[:, 2]


PROF = [(-2.25, 0.32), (-2.25, 0.9), (-1.55, 0.98), (-1.05, 1.45), (0.45, 1.45), (1.1, 0.98), (2.1, 0.88), (2.25, 0.34)]
SEAT = [(-0.24, 0.44), (0.30, 0.44), (0.33, 0.60), (-0.02, 0.64), (-0.12, 1.12), (-0.24, 1.12)]


def doorway(cam, pos=(0, 0, 0), yaw=0, door=1.0):
    """mask of the open doorway that the swung door doesn't cover"""
    c, s = np.cos(yaw), np.sin(yaw)
    T = lambda P: np.array([(x * c + z * s + pos[0], y + pos[1], -x * s + z * c + pos[2]) for x, y, z in P])
    w = 0.86
    P = [(0.9, 0.42), (0.9, 0.97), (0.42, 1.38), (-0.27, 1.38), (-0.27, 0.42)]
    m = np.zeros((H, W), f32)
    poly(m, cam(T([(x, y, -w - 0.02) for x, y in P]))[0], 1, 1, 1)
    poly(m, cam(T([(x, y, -w - 0.03) for x, y in SEAT]))[0], 0, 0, 1)
    poly(m, cam(T([(0.9 + (x - 0.9) * np.cos(door), y, -w + (x - 0.9) * np.sin(door)) for x, y in P]))[0], 0, 0, 2)
    return m


def car(g, cam, pos=(0, 0, 0), yaw=0, door=0.0, night=False, lw=3):
    """painter-sorted boxy sedan; nose points to +x"""
    c, s = np.cos(yaw), np.sin(yaw)
    T = lambda P: np.array([(x * c + z * s + pos[0], y + pos[1], -x * s + z * c + pos[2]) for x, y, z in P])
    w = 0.86
    F = []
    for sg in (-1, 1):
        z = sg * w
        F.append(([(x, y, z) for x, y in PROF], 0.93, 0))
        e = sg * 0.012
        F.append(([(-1.35, 0.99, z + e), (-0.98, 1.38, z + e), (-0.35, 1.38, z + e), (-0.35, 0.99, z + e)], 0.45, -0.02))
        F.append(([(-0.27, 0.99, z + e), (-0.27, 1.38, z + e), (0.40, 1.38, z + e), (0.93, 0.99, z + e)], 0.45, -0.02))
        for wx in (-1.4, 1.4):
            a = np.linspace(0, 6.28, 22)
            F.append(([(wx + 0.36 * np.cos(k), 0.33 + 0.36 * np.sin(k), z + 2 * e) for k in a], 0.18, -0.04))
            F.append(([(wx + 0.17 * np.cos(k), 0.33 + 0.17 * np.sin(k), z + 3 * e) for k in a], 0.8, -0.05))
        F.append(([(-0.31, 0.42, z + e), (-0.31, 0.97, z + e)], None, -0.03))
        F.append(([(0.82, 0.42, z + e), (0.97, 0.97, z + e)], None, -0.03))
        F.append(([(-0.2, 0.86, z + 2 * e), (-0.02, 0.86, z + 2 * e)], None, -0.04))
    for i in range(len(PROF) - 1):
        (a, b), (d, e2) = PROF[i], PROF[i + 1]
        F.append(([(a, b, -w), (d, e2, -w), (d, e2, w), (a, b, w)], {2: 0.5, 4: 0.5}.get(i, 0.97), 0))
    a = np.linspace(0, 6.28, 18)
    for sg in (-1, 1):
        F.append(([(2.27, 0.66 + 0.12 * np.sin(k), sg * 0.58 + 0.15 * np.cos(k)) for k in a], 1.0, -0.06))
        F.append(([(-2.27, 0.7 + 0.09 * np.sin(k), sg * 0.62 + 0.14 * np.cos(k)) for k in a], 0.4, -0.06))
    F.append(([(2.27, 0.5, -0.36), (2.27, 0.8, -0.36), (2.27, 0.8, 0.36), (2.27, 0.5, 0.36)], 0.5, -0.05))
    if door:
        d = door
        o = (0.9, 0, -w)
        P = [(0.9, 0.42), (0.9, 0.97), (0.42, 1.38), (-0.27, 1.38), (-0.27, 0.42)]
        sw = lambda Q, e=0: [(o[0] + (x - 0.9) * np.cos(d) + e * np.sin(d), y, o[2] + (x - 0.9) * np.sin(d) - e * np.cos(d)) for x, y in Q]
        F.append(([(x, y, -w - 0.02) for x, y in P], 0.10, -0.06))
        F.append(([(x, y, -w - 0.03) for x, y in SEAT], 0.34, -0.07))  # the way in, and the seat
        F.append((sw(P), 0.93, -0.3))
        F.append((sw([(0.82, 0.99), (0.40, 1.32), (-0.19, 1.32), (-0.19, 0.99)], 0.01), 0.45, -0.32))
        F.append((sw([(-0.2, 0.86), (-0.02, 0.86)], 0.01), None, -0.33))
    P = []
    for pts, fill, b in F:
        q, z = cam(T(pts))
        P.append((z.mean() + b, q, fill))
    for z, q, fill in sorted(P, key=lambda k: -k[0]):
        poly(g, q, fill, 0.05, lw, closed=fill is not None)
    return [cam(T([(2.3, 0.66, sg * 0.58)]))[0][0] for sg in (-1, 1)]


@lru_cache(None)
def tree(seed):
    r = np.random.default_rng(seed)
    S = []

    def go(x, y, a, L, w, d):
        x2, y2 = x + np.cos(a) * L, y + np.sin(a) * L
        S.append((x, y, x2, y2, w))
        if d:
            for _ in range(r.integers(2, 4)):
                go(x2, y2, a + r.normal(0, 0.42), L * r.uniform(0.62, 0.86), w * 0.62, d - 1)

    go(0, 0, -np.pi / 2, 0.24, 0.022, 5)
    return np.array(S)


def put_tree(g, x, y, h, seed, col=0.2):
    if h < 14:
        return
    for a, b, c, d, w in tree(seed):
        cv2.line(g, (int(x + a * h), int(y + b * h)), (int(x + c * h), int(y + d * h)), float(col), max(1, int(w * h)), cv2.LINE_AA)


def road(dist, curve=0.0, hor=450, snow=1.0, rng=None, lift=0.0):
    """driver's view of a snowy road with bare trees and wires"""
    g = canvas()
    f = 900
    cx = W / 2
    P = lambda X, Z, Y=0: (cx + (X + curve * Z * Z * 0.0011) * f / Z, hor + (1.35 - Y + lift * Z * 0.01) * f / Z)
    z = np.geomspace(2.2, 160, 40)
    for X in (-3.3, 3.3):
        cv2.polylines(g, [np.int32([P(X, k) for k in z])], False, 0.1, 4, cv2.LINE_AA)
    for X in (-4.6, 4.9):
        cv2.polylines(g, [np.int32([P(X + 0.25 * np.sin(k * 0.7 + dist * 0.7), k, 0.25) for k in z])], False, 0.55, 2, cv2.LINE_AA)
    for k in range(40):
        Z = k * 4.5 - dist % 4.5 + 2.3
        if Z > 2.3:
            poly(g, [P(-0.09, Z), P(0.09, Z), P(0.09, Z + 1.9), P(-0.09, Z + 1.9)], 0.35, 0.2, 1)
    cv2.line(g, (0, hor + 8), (W, hor + 8), 0.6, 2, cv2.LINE_AA)
    k0 = int(dist // 6)
    wires = []
    for k in range(26, -1, -1):
        Z = (k + 1) * 6 - dist % 6
        i = k + k0
        q = np.random.default_rng(i)
        if Z < 3:
            continue
        for sd in (-1, 1):
            x, y = P(sd * q.uniform(6.5, 17), Z)
            put_tree(g, x, y, q.uniform(6, 10) * f / Z * 0.95, int(q.integers(9)), min(0.75, 0.08 + Z / 150))
        if i % 4 == 0:
            x, y = P(5.8, Z)
            x2, y2 = P(5.8, Z, 6.4)
            cv2.line(g, (int(x), int(y)), (int(x2), int(y2)), 0.12, max(2, int(170 / Z)), cv2.LINE_AA)
            a = P(5.1, Z, 6)
            b = P(6.5, Z, 6)
            cv2.line(g, tuple(np.int32(a)), tuple(np.int32(b)), 0.12, max(2, int(110 / Z)), cv2.LINE_AA)
            wires.append((a, b))
    for (a, b), (c, d) in zip(wires, wires[1:]):
        for p, q in ((a, c), (b, d)):
            s = np.linspace(0, 1, 12)[:, None]
            m = (1 - s) * p + s * np.array(q)
            m[:, 1] += (4 * s * (1 - s))[:, 0] * abs(q[1] - p[1]) * 0.22
            cv2.polylines(g, [np.int32(m)], False, 0.3, 2, cv2.LINE_AA)
    if rng is not None and snow > 0:
        for _ in range(int(230 * snow)):
            a = rng.uniform(0, 6.28)
            q = rng.uniform(0.05, 1) ** 0.7 * 1150
            L = q * 0.06 * (0.4 + snow)
            x, y = cx + np.cos(a) * q, hor + np.sin(a) * q * 0.8
            cv2.line(g, (int(x), int(y)), (int(x + np.cos(a) * L), int(y + np.sin(a) * L * 0.8)), 0.45, 1 + int(q > 600), cv2.LINE_AA)
    return g


def fivehand(cx, cy, s):
    P = [
        (-150, 430),
        (-170, 150),
        (-290, 30),
        (-335, -45),
        (-292, -85),
        (-205, -15),
        (-150, 5),
        (-175, -215),
        (-150, -275),
        (-104, -250),
        (-70, -50),
        (-58, -320),
        (-18, -372),
        (18, -318),
        (18, -50),
        (62, -300),
        (104, -338),
        (136, -285),
        (104, -20),
        (188, -190),
        (232, -212),
        (248, -165),
        (150, 60),
        (150, 430),
    ]
    return curve(np.array(P) * s + [cx, cy], 14)


def fig(g, x, y, h, ph, col=0.12):
    """small walking person"""
    J = lambda a, b, w: cv2.line(g, (int(x + a[0] * h), int(y + a[1] * h)), (int(x + b[0] * h), int(y + b[1] * h)), float(col), max(2, int(w * h)), cv2.LINE_AA)
    s = np.sin(ph)
    J((0, -0.45), (0.13 * s, -0.02), 0.085)
    J((0, -0.45), (-0.13 * s, -0.02), 0.085)
    J((0, -0.78), (0, -0.45), 0.19)
    J((0, -0.76), (-0.12 * s, -0.48), 0.07)
    J((0, -0.76), (0.12 * s, -0.48), 0.07)
    cv2.circle(g, (int(x), int(y - 0.9 * h)), max(2, int(0.085 * h)), float(col), -1, cv2.LINE_AA)


def thin(g, *boxes):
    """median filter removes printed characters and keeps the shapes around them"""
    m = np.zeros((H, W), f32)
    for x0, y0, x1, y1 in boxes:
        m[y0:y1, x0:x1] = 1
    m = blur(m, 8)
    u = (cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA).clip(0, 1) * 255).astype(np.uint8)
    u = cv2.resize(cv2.medianBlur(u, 27), (W, H)).astype(f32) / 255
    return g * (1 - m) + u * m


SOLE = curve(
    [(0, -150), (48, -128), (62, -70), (50, -10), (36, 40), (42, 95), (30, 140), (0, 152), (-30, 140), (-38, 95), (-34, 40), (-52, -10), (-56, -70), (-40, -128), (0, -150)], 8
)
