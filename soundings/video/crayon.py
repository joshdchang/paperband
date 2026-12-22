"""One look: wax crayon, chalk and graphite that stay glued to the drawing while the camera moves.
A look is just render(world, fm, T, C) -> picture. Write a new one in film/ for a new song."""

from .engine import *
from .engine import _gx, _gy

CHALK = (0.80, 0.79, 0.76)
LEAD = (0.13, 0.115, 0.14)
INK = dict(
    red=(0.84, 0.12, 0.09),
    ox=(0.52, 0.07, 0.10),
    orange=(0.95, 0.38, 0.09),
    yellow=(0.99, 0.74, 0.15),
    blue=(0.12, 0.27, 0.62),
    deep=(0.09, 0.17, 0.38),
    pink=(0.92, 0.43, 0.52),
    white=(0.95, 0.93, 0.87),
    black=(0.10, 0.09, 0.11),
)
INK = {k: np.array(v, f32) for k, v in INK.items()}


class Tex:
    """scribble order maps carried along by one world's transform; redrawn at a new size each octave"""

    def __init__(s, a, b):
        s.a, s.b = a, b
        s.l = np.log2(max(abs(a), 1e-6))
        s.uv = {}

    def at(s, n, i, seed):
        if n not in s.uv:
            q = s.a / 2**n
            c = 1 / q
            x = _gx - f32(s.b.real)
            y = _gy - f32(s.b.imag)
            s.uv[n] = (c.real * x - c.imag * y, c.imag * x + c.real * y)
        u, v = s.uv[n]
        t = tex(f"wax{i % 4}")
        k = seed * 377.0 + i * 211
        return cv2.remap(_w(i % 4), np.mod(u + k, PW - SEAM).astype(f32), np.mod(v + k * 0.7, PH - SEAM).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

    def wax(s, i, seed=0):
        n = int(np.floor(s.l + 0.5))
        f = s.l - n
        o = s.at(n, i, seed)
        if f > 0.3:
            o = np.where(fix("paper") < (f - 0.3) / 0.2, s.at(n + 1, i, seed), o)
        return o


SEAM = 260


@lru_cache(4)
def _w(i):
    """a scribble sheet that repeats without a seam: the overlap is dissolved stroke by stroke"""
    o = np.asarray(tex(f"wax{i}"), f32)
    n = np.asarray(tex(f"wax{(i + 1) % 4}"), f32)
    for ax in (0, 1):
        o = np.moveaxis(o, ax, 0)
        q = np.moveaxis(n, ax, 0)[:, : o.shape[1]]
        L = o.shape[0] - SEAM
        h = o[L:]
        r = np.linspace(0, 1, SEAM, dtype=f32)[:, None]
        o = o[:L].copy()
        o[:SEAM] = np.where(q[:SEAM] < r, o[:SEAM], h)
        o = np.moveaxis(o, 0, ax)
    return np.ascontiguousarray(o)


def scribble(im, m, col, T, i=0, prog=0.96, k=0.94, seed=0, edge=8):
    if m.max() < 0.01:
        return im
    m = wobble(m, slow(i), edge * 0.6, 46, border=cv2.BORDER_CONSTANT)
    return K.wax(im, np.ascontiguousarray(m, f32), T.wax(i, seed), fix("paper"), INK[col], float(prog), k)


def crayon(im, m, col, k=0.95):
    return K.waxline(im, np.ascontiguousarray(wobble(m, slow(3), 2, 60, border=cv2.BORDER_CONSTANT), f32), fix("paper"), INK[col], k)


def render(w, fm, T):
    """w: World. fm(mask) carries a mask through the camera, T holds the scribble textures in place"""
    im = page(True) if w.night else page()
    for j, (c, m, p) in enumerate(w.bg):
        im = scribble(im, fm(m), c, T, j * 2, p, 0.92, seed=1)
    g = fm(w.g)
    s = slow(11)
    im = lay(im, pencil(1 - g, s, tone=1.05, s=1.7), CHALK) if w.night else lay(im, pencil(g, s, tone=1.08, s=1.7), LEAD)
    for j, (c, m, p) in enumerate(w.wx):
        im = scribble(im, fm(m), c, T, j + 1, p, seed=2)
    for c, m in w.ln:
        im = crayon(im, fm(m), c)
    return im if w.sn is None else lay(im, fm(w.sn), CHALK, 0.9)
