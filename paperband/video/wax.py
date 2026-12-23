"""Another look: crayon and chalk that behave like the stuff. Pigment sits on the high points of the paper, more of it where the hand
pressed harder, in streaks along the stroke. Every drawing is coloured in afresh, so the colour boils with the line instead of lying
still behind it. Use render as the look: pic(world, look=wax.render)."""

from functools import lru_cache

import cv2
import numpy as np

from . import BANK, kern as K
from .crayon import CHALK, INK, LEAD, crayon
from .engine import BEAT, _gx, _gy, blur, f32, fix, lay, lines, page, pencil, slow, sstep, tex, wobble

SW, SH = 2240, 1400  # the sheets repeat without a seam


def sheet(i):
    """How thick the wax lies at every point of a rubbed sheet: stroke over stroke, each stroke a bundle of streaks."""
    P = 420
    a0 = np.deg2rad((-42, -28, 38, 74)[i])
    r = np.random.default_rng(100 + i)
    D = np.zeros((SH + 2 * P, SW + 2 * P), f32)
    for _ in range(2300):
        an, L, w = a0 + r.normal(0, 0.075), r.uniform(150, 400), r.uniform(15, 27)
        s = np.linspace(-0.5, 0.5, 9)
        bow, wob = r.normal(0, 0.05) * L, np.cumsum(r.normal(0, 1.3, 9))
        c = np.array([r.uniform(0, SW) + P, r.uniform(0, SH) + P])
        d = np.array([np.cos(an), np.sin(an)])
        n = np.array([-d[1], d[0]])
        press = r.uniform(0.45, 1.0)
        q = c + np.outer(L * s, d) + np.outer(bow * (4 * s * s - 1) + wob, n)
        x0, y0 = np.maximum(0, np.floor(q.min(0) - 20).astype(int))
        x1, y1 = np.minimum((D.shape[1], D.shape[0]), np.ceil(q.max(0) + 20).astype(int))
        m = np.zeros((y1 - y0, x1 - x0), f32)
        k = int(w / 2.2)
        for j in range(k):
            f = (j + 0.5) / k * 2 - 1
            v = press * (1 - abs(f) ** 3 * 0.75) * r.uniform(0.25, 1.0) ** 0.8
            e0, e1 = sorted(r.uniform(0, 1, 2) ** 3 * 0.5)
            e = slice(int(e0 * 4), 9 - int(e1 * 4))
            o = q[e] + n * (f * w / 2) + r.normal(0, 0.35, (len(q[e]), 2))
            t = np.zeros_like(m)
            cv2.polylines(t, [((o - [x0, y0]) * 8).round().astype(np.int32)], False, float(v), int(r.integers(2, 5)), cv2.LINE_AA, 3)
            m = np.maximum(m, t)
        D[y0:y1, x0:x1] = 1 - (1 - D[y0:y1, x0:x1]) * (1 - 0.62 * m)
    D = 1 - D  # what hangs over one side is laid on the other
    D[P : 2 * P] *= D[SH + P :]
    D[SH : SH + P] *= D[:P]
    D = D[P : SH + P]
    D[:, P : 2 * P] *= D[:, SW + P :]
    D[:, SW : SW + P] *= D[:, :P]
    D = 1 - D[:, P : SW + P]
    s = np.sort(D[::4, ::4].ravel())
    D = np.interp(D, s, np.linspace(0, 1, len(s))).astype(f32) * 0.6 + D * 0.4
    np.save(f"{BANK}/tex/crayon{i}", D.astype(np.float16))


def build():
    from multiprocessing import Pool

    with Pool(4) as crew:
        crew.map(sheet, range(4))


@lru_cache(4)
def _sheet(i):
    return np.asarray(tex(f"crayon{i}"), f32)


def patch(T, i, seed):
    """a fresh patch of strokes for each drawing, carried by the camera while that drawing lasts"""
    s = _sheet(i % 4)
    r = np.random.default_rng((BEAT[0], i, seed))
    c = 2 ** int(np.floor(T.l + 0.5)) / T.a
    x = _gx - f32(T.b.real)
    y = _gy - f32(T.b.imag)
    u = c.real * x - c.imag * y + r.random() * SW
    v = c.imag * x + c.real * y + r.random() * SH
    return cv2.remap(s, np.mod(u, SW).astype(f32), np.mod(v, SH).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def scribble(im, m, col, T, i=0, prog=0.96, k=0.96, seed=0, edge=8):
    if m.max() < 0.02:
        return im
    m = wobble(m, slow(i), edge * 0.45, 46, border=cv2.BORDER_CONSTANT)
    return K.rub(im, np.ascontiguousarray(m, f32), patch(T, i, seed), fix("paper"), INK[col], k * min(1.0, float(prog) + 0.04))


def chalk(im, g, T, i=1):
    """the flat side for the tones, a sharp corner for the edges"""
    g = wobble(g, slow(11), 1.4, 60)
    g = np.clip((g - 0.07) / 0.93, 0, 1)
    g = np.clip(g + 1.5 * (blur(g, 1.0) - blur(g, 6)), 0, 1)
    ln = np.clip(lines(1 - g, 1.3), 0, 1)
    c = np.asarray(CHALK, f32)
    im = K.chalk(np.ascontiguousarray(im, f32), np.ascontiguousarray(g, f32), patch(T, i, 9), fix("paper"), c)
    return K.waxline(im, np.ascontiguousarray(ln * sstep(0.16, 0.42, g), f32), fix("paper"), c, 0.8)


def render(w, fm, T):
    """w: World. With w.chalk its drawing is rubbed chalk; without, pencil. w.who is a traced person, who keeps the finer pencil."""
    im = page(True) if w.night else page()
    for j, (c, m, p) in enumerate(w.bg):
        im = scribble(im, fm(m), c, T, j * 2, p, seed=1)
    g = fm(w.g)
    s = slow(11)
    if w.chalk:
        im = chalk(im, g, T)
    else:
        im = lay(im, pencil(1 - g, s, tone=1.05, s=1.7), CHALK) if w.night else lay(im, pencil(g, s, tone=1.08, s=1.7), LEAD)
    for j, (c, m, p) in enumerate(w.wx):
        im = scribble(im, fm(m), c, T, j + 1, p, seed=2)
    for c, m in w.ln:
        im = crayon(im, fm(m), c)
    if w.who is not None:
        im = lay(im, pencil(1 - fm(w.who), s, tone=1.05, s=1.7), CHALK)
    return im if w.sn is None else lay(im, fm(w.sn), CHALK, 0.9)
