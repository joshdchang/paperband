"""Two ways to put pictures in time. Cuts: a list of shots. Fall: one unbroken move through pictures inside pictures.
Both give draw(f) -> picture and glide(f) -> how the camera moves from frame f to f+1 (None: hold the drawing for two frames)."""

from .engine import *
from .engine import _gx, _gy
from .song import env, ease, lerp, b, BAR, END
from .crayon import CHALK, Tex, crayon, render

ONE = np.ones((H, W), f32)
C0 = complex(W / 2, H / 2)


def Z():
    return np.zeros((H, W), f32)


def full(p):
    return poly(Z(), p, 1, 1, 1)


def disc(x, y, r, s=2.0):
    return np.clip((r - np.hypot(_gx - x, _gy - y)) / s + 0.5, 0, 1).astype(f32)


def ring(x, y, r, w):
    return np.clip(w / 2 - np.abs(np.hypot(_gx - x, _gy - y) - r) + 0.5, 0, 1).astype(f32)


def glow(x, y, r):
    return np.exp(-((_gx - x) ** 2 + (_gy - y) ** 2) / r**2).astype(f32)


def halo(a, s=13):
    return 1 - np.clip(blur(a, s) * 2.2, 0, 1)  # leaves a breath of paper round a figure


def line(p, th, r=None, prog=1.0, amp=3):
    return stroke(p, th, r, prog, amp)


def solid(c, k=13):
    return cv2.morphologyEx((c < 0.999).astype(f32), cv2.MORPH_CLOSE, np.ones((k, k)))  # the shape a line drawing fills


def snowfall(t, n, sz=(2, 6), wind=20, seed=5):
    """n flakes, sz[0] to sz[1] across, drifting sideways at wind pixels a second"""
    q = np.random.default_rng(seed)
    m = Z()
    X, Y, V, S = q.random(n) * W, q.random(n) * H, q.uniform(60, 190, n), q.integers(sz[0], sz[1] + 1, n)
    for x, y, v, s in zip(X, Y, V, S):
        cv2.circle(m, (int((x + wind * t + 18 * np.sin(t * 1.2 + x)) % W), int((y + v * t) % H)), int(s), 1.0, -1, cv2.LINE_AA)
    return m


def eat(a, L, t, i=0):
    return a * hole(L, t * 0.5, i)[0]  # the share L of a, in drifting patches


def kal(im, n, rot, cx, cy, rad=1.0):
    """fold a picture into n mirrored petals round the middle of the frame"""
    r = np.hypot(_gx - W / 2, _gy - H / 2) * rad
    a = np.modf((np.arctan2(_gy - H / 2, _gx - W / 2) + rot) / (2 * np.pi) * n + 100)[0]
    a = np.abs(a - 0.5) * 2 * np.pi / n
    return cv2.remap(im, (cx + r * np.sin(a)).astype(f32), (cy - r * np.cos(a)).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class World:
    """One picture. night: black paper and chalk (g = how much chalk). day: cream paper and graphite (g = grey, 1 is bare paper).
    bg: [(ink, mask, how full)] under the drawing. wx: the same, over it. ln: [(ink, mask)] fat lines. sn: snow or dust.
    For the look in wax.py: chalk draws g as rubbed chalk instead of pencil, who is a traced person's chalk, laid last."""

    def __init__(s, night, g, door=None, bg=(), wx=(), ln=(), sn=None, chalk=False, who=None):
        s.night, s.g, s.door, s.bg, s.wx, s.ln, s.sn, s.chalk, s.who = night, g, door, bg, wx, ln, sn, chalk, who


class Door:
    """Where the next picture sits in this one: centre, width of its frame, tilt, and the shape you see it through.
    With no shape it is a circle that fits inside the next frame. With a shape, w must be wide enough that w*9/16 covers it."""

    def __init__(s, x, y, w, ang=0.0, mask=None):
        s.x, s.y, s.w, s.ang = x, y, w, ang
        s.mask = disc(x, y, w * 0.275, 3) if mask is None else mask.astype(f32)


def warp(x, A, bv=None):
    a, c = A
    return cv2.warpAffine(
        np.asarray(x, f32),
        np.float32([[a.real, -a.imag, c.real], [a.imag, a.real, c.imag]]),
        (W, H),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT if bv is None else cv2.BORDER_CONSTANT,
        borderValue=bv or 0,
    )


def ez(u, m=0.30):
    return m * u + (1 - m) * (u * u * u * (u * (6 * u - 15) + 10))  # never quite stops


def seen(w, A, look=render):
    """One world through the camera A (x -> a x + c), drawn by a look."""
    a, c = A
    still = abs(a - 1) < 1e-6 and abs(c) < 1e-3
    return look(w, lambda x: np.clip(np.asarray(x, f32) if still else warp(x, A), 0, 1), Tex(a, c))


def cam(z, x=W / 2, y=H / 2, rot=0.0):
    """zoom z on the point x,y of the picture; never shows past its edge"""
    if not rot:
        x = np.clip(x, W / 2 / z, W - W / 2 / z)
        y = np.clip(y, H / 2 / z, H - H / 2 / z)
    a = z * np.exp(1j * rot)
    return a, C0 - a * complex(x, y)


def pic(w, z=(1.0, 1.04), at=(960, 540), to=None, L=(0, 0), rot=0.0, keep=None, off=0.0, sp=1.0, look=render):
    """A shot for Cuts from a world w(t,l): the zoom drifts from z[0] to z[1] and from the point at to the point to, while the static takes
    the share L[0] to L[1]. keep=(x,y,r) is a place it leaves alone. off starts the world that many seconds in, sp is its speed."""
    to = to or at

    def f(t, u, l):
        k = ease(u) * 0.5 + u * 0.5
        A = cam(lerp(z[0], z[1], k), lerp(at[0], to[0], k), lerp(at[1], to[1], k), rot)
        q = w(t, l * sp + off)
        im = seen(q, A, look)
        e = lerp(L[0], L[1], u**1.5)
        if e > 0.01:
            n = bool(q.night)
            hm, rim = hole(e, t * 0.6, 1, bias=None if keep is None else -0.6 * glow(*keep))
            im = erase(im, page(n), hm, rim, np.random.default_rng((5, BEAT[0], int(t * 12))), CHALK if n else (0.2, 0.18, 0.22))
        return im

    return f


def halves(A, B, x=960, tilt=0.06, gap=16):
    """two shots held apart by a torn black seam"""

    def f(t, u, l):
        a, c = A(t, u, l), B(t, u, l)
        d = (_gx - x) + (_gy - 540) * tilt
        d = d + (noise(np.random.default_rng(3), H, W, 26, 2) - 0.5) * 26
        m = sstep(-2, 2, d)[..., None]
        o = a * (1 - m) + c * m
        s = sstep(gap + 2, gap - 2, np.abs(d))[..., None]
        return o * (1 - s) + page(True) * s

    return f


def who(i, t0, z=1.0, cx=0.5, cy=0.5, bg=None, wx=(), night=1, L=0.25, sp=1.0, k=0, flip=False, gm=1.0, ln=None, tone=0.88, push="mix"):
    """A world with a traced person: chalk on black or pencil on cream, a flat colour bg behind, crayon where the static has been.
    wx: (colour, x0, x1, y0, y1). push: the player that spreads the crayon."""

    def w(t, l):
        g, a = plate(i, t0 + l * sp, z, cx, cy, flip, gamma=gm)
        e = eat(a, L + 0.22 * env(push, t), t, k)
        W_ = []
        for c, x0, x1, y0, y1 in wx:
            W_.append((c, e * (_gx >= x0) * (_gx < x1) * sstep(y0 - 30, y0 + 30, _gy) * sstep(y1 + 30, y1 - 30, _gy), 0.95))
        return World(
            night,
            g * a * tone if night else g * a + 1 - a,
            None,
            bg=[(bg, halo(a, 8), 0.94)] if bg else (),
            wx=W_,
            ln=[(ln, contour(g * a + 1 - a, None, 5, dx=12) * e)] if ln else (),
        )

    return w


class Cuts:
    """shots: [(start s, fn)], fn(t, u, l) -> RGB picture; u runs 0..1 through the shot, l is seconds since it began.
    on: film frames a drawing lasts, 2 or 1. With 1 every frame is asked for, so a film can count its drawings from each cut."""

    def __init__(s, shots, on=2):
        s.shots, s.on = shots, on

    def draw(s, f):
        t = f / 24
        i = max(k for k, x in enumerate(s.shots) if x[0] <= t + 1e-6)
        a = s.shots[i][0]
        e = s.shots[i + 1][0] if i + 1 < len(s.shots) else END
        return s.shots[i][1](t, (t - a) / (e - a), t - a)

    def glide(s, f):
        return None


class Fall:
    """chain: [(arrival s, world fn)], fn(t, l) -> World with a door. The camera falls through each door and arrives on time.
    hold: {fn: s} waits in that picture until s, then rushes. out: [fn...] from the innermost to the outermost picture,
    pulled back through one per hop seconds from t_out. erase: [(s, share)] how much the static has eaten.
    look: render(world, fm, T). signal: the ink of the line round every way in (None for none)."""

    def __init__(s, chain, look, hold={}, out=(), t_out=None, hop=None, erase=((0, 0),), signal="orange"):
        s.IN, s.look, s.hold, s.OUT, s.t_out, s.hop, s.er, s.signal = chain, look, hold, list(out), t_out if out else 1e9, hop or BAR / 2, erase, signal
        s.IT = [x[0] for x in chain]
        s.t_end = s.t_out + (len(s.OUT) - 1) * s.hop

    def state(s, t):
        if t < s.t_out:
            k = max(i for i, x in enumerate(s.IT) if x <= t + 1e-6)
            g = lambda i: s.IN[i] if i < len(s.IN) else None
            e = s.IT[k + 1] if k + 1 < len(s.IN) else None
            if e is None:
                return s.IN[k], None, None, 0.0, k
            h = s.hold.get(s.IN[k][1])
            if h:
                u = np.clip((t - h) / (e - h), 0, 1)
                p = 0.035 * ease((t - s.IT[k]) / (h - s.IT[k])) + 0.965 * ez(u, 0.12)
            else:
                p = ez((t - s.IT[k]) / (e - s.IT[k]))
            return s.IN[k], g(k + 1), g(k + 2), p, k
        n = (t - s.t_out) / s.hop
        m = len(s.OUT) - 1
        f = lambda j: None if j < 0 else (s.t_out + j * s.hop if j else s.IT[-1], s.OUT[j])
        if n < m:
            i = int(n)
            return f(i + 1), f(i), f(i - 1), 1 - ez(n - i, 0.55), -i - 1
        return f(m), None, None, 0.0, -m - 1

    def cam(s, t):
        o, c, g, p, k = s.state(t)
        w = o[1](t, t - o[0])
        D = w.door
        if c is None or D is None:
            return o, c, g, k, w, (1 + 0j, 0j), C0
        r = D.w / W * np.exp(1j * D.ang)
        q = (complex(D.x, D.y) - r * C0) / (1 - r)
        a = np.exp(-p * np.log(r))
        return o, c, g, k, w, (a, q - a * q), q

    def world(s, sc, t, A, kids, w=None):
        w = w or sc[1](t, t - sc[0])
        D = w.door
        a, c = A
        big = min(8.0, max(1.0, abs(a)))
        kid = None
        if kids and kids[0] and D is not None:
            r = D.w / W * np.exp(1j * D.ang)
            ca = a * r
            cb = a * (complex(D.x, D.y) - r * C0) + c
            vis = ease((abs(ca) * W - 26) / 50)
            if vis > 0:
                m = np.clip(((D.mask if abs(a - 1) < 1e-6 and abs(c) < 1e-3 else warp(D.mask, A, 0.0)) - 0.5) * big + 0.5, 0, 1)
                grow = ease((abs(ca) - 0.50) / 0.42)
                e = ca * C0 + cb  # the opening widens like an iris as you arrive
                if grow > 0:
                    m = np.maximum(m, disc(e.real, e.imag, abs(ca) * W * 0.64 * grow, 4))
                m = wobble(m, slow(8), 2.5, 60)
                m = sstep(0.30, 0.62, m + (fix("paper") - 0.5) * 0.25 * (m < 0.99)) * vis
                kid = (ca, cb, m, grow, vis)
                if m.min() > 0.995:
                    return s.world(kids[0], t, (ca, cb), kids[1:])
        im = seen(w, A, s.look)
        if kid:
            ca, cb, m, grow, vis = kid
            im = K.mix(im, s.world(kids[0], t, (ca, cb), kids[1:]), m.astype(f32))
            k = vis * (1 - grow) * 0.95
            e = blur(m, 9)
            if k > 0.02 and s.signal:
                im = crayon(im, sstep(0.13, 0.20, wobble(e, slow(4), 5, 120)) * sstep(0.40, 0.33, e) * k, s.signal)
        return im

    def draw(s, f):
        t = f / 24 + 0.01
        o, c, g, k, w, A, _ = s.cam(t)
        im = s.world(o, t, A, [c, g], w)
        L = float(np.interp(t, [x[0] for x in s.er], [x[1] for x in s.er]))
        if L > 0:
            n = bool(w.night) and t < s.t_out
            hm, rim = hole(
                L, t * 0.6, 1, bias=None if t >= s.t_end + 1 or L > 0.9 else -0.6 * glow(W / 2, H / 2, 470) * (1 - ease((L - 0.75) / 0.15))
            )  # the middle stays clear until nearly all is gone
            im = erase(im, page(n), hm, rim, np.random.default_rng((5, f // 2)), (0.8, 0.79, 0.76) if n else (0.2, 0.18, 0.22))
        return im.astype(f32)

    def glide(s, f):
        o, _, _, k, _, A, q = s.cam(f / 24 + 0.01)
        o1, _, _, k1, _, A1, _ = s.cam((f + 1) / 24 + 0.01)
        if k != k1:
            return None
        a = A1[0] / A[0]
        return a, q - a * q

    def jumps(s):
        """largest step of the camera in one frame, in doublings; anything over about .5 will read as a cut"""
        z = [abs(np.log2(abs(g[0]))) for g in map(s.glide, range(0, int(END * 24) - 2, 3)) if g]
        return max(z or [0])
