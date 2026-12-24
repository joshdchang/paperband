"""Behind them and under them: the sky, the sea, the wet sand, and the film it is all on."""
import numpy as np, cv2, math, functools
from numba import njit, prange


@functools.lru_cache(4)
def streaks(w, H):
    """long soft bands, the way a sky is laid in with the side of a chalk"""
    g = np.random.default_rng(3); a = np.zeros((H, w * 2), np.float32)
    for sx, sy, k in ((220, 14, 1.), (90, 5, .7), (30, 1.6, .55), (14, .8, .5)): n = cv2.GaussianBlur(g.normal(size=(H, w * 2)).astype(np.float32), (0, 0), sigmaX=sx * w / 1280, sigmaY=sy * w / 1280); a += k * n / n.std()
    return a / a.std()
@functools.lru_cache(4)
def stars(w, H): g = np.random.default_rng(8); n = 1500; return g.uniform(0, w, n), g.uniform(0, H * .62, n), g.pareto(2.3, n), g.uniform(0, 6.28, n), g.normal(0, 1, n)


@njit(cache=True)
def hsh(a, b, c):
    v = math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return v - math.floor(v)


@njit(parallel=True, cache=True)
def water(I, cx, D, hc, foc, hy, w, H, s, t, near, sx, sk, sun, low, mid, high, seed):
    """the sea in short level strokes, each fixed to its own place on the water, light when that bit of water tips towards the light"""
    rows = H; y0 = int(hy) + 1; bands = 210
    for b in prange(24):
        lo = int(hy) + (H - int(hy)) * b // 24; hi = int(hy) + (H - int(hy)) * (b + 1) // 24
        for k in range(bands):
            Y = near * s * 1.036 ** k * (1.0 + .02 * hsh(k, 1, seed)); d = Y + D; yy = hy + foc * hc / d
            if yy < lo - 6 or yy > hi + 6: continue
            cell = d * .020; c0 = int(math.floor((cx - w / 2 / foc * d) / cell)) - 3; c1 = int(math.ceil((cx + w / 2 / foc * d) / cell)) + 3
            for c in range(c0, c1):
                r = hsh(c % 9973, k, 2 + seed); x = (c + r) * cell; q = 1 / d; ph = hsh(c % 9973, k, 5) * 6.283
                slope = math.sin(x * q * 21 + Y * q * 60 + t * (.9 + .5 * hsh(k, 3, 3)) + ph * .6) * .5 + math.sin(x * q * 7 - t * .7 + k * .55) * .5 + math.sin(t * 1.3 + ph) * .45
                X = w / 2 + foc * (x - cx) / d; far = (yy - hy) / (H * .25); g = sk[0] * math.exp(-((X - sx[0]) / (w * (.035 + .13 * far))) ** 2) + sk[1] * math.exp(-((X - sx[1]) / (w * (.035 + .13 * far))) ** 2); a = slope + 1.9 * g - .55 + .3 * (hsh(c % 9973, k, 9) - .5)
                if a < .1: continue
                a = min(a, 1.6); L = (.010 + .017 * hsh(c % 9973, k, 11)) * d * foc / d * (1.2 - .5 * min(far, 1.)); th = min(max(.55 + 2.3 * far, .5), 3.2) * w / 1280; m = min(a * .8, 1.) * (.25 + .75 * g + .18)
                for y in range(max(int(yy - th - 1), lo), min(int(yy + th + 2), hi)):
                    e = min(max(th * .5 + .5 - abs(y - yy), 0.), 1.)
                    if e <= 0: continue
                    for xx in range(max(int(X - L), 0), min(int(X + L) + 1, w)):
                        f = 1 - abs(xx - X) / L
                        if f <= 0: continue
                        o = e * min(f * 2, 1.) * m
                        for j in range(3): I[y, xx, j] = I[y, xx, j] * (1 - o * .7) + o * (sun[j] * (1.7 * g * g + .10 * g) + low[j] * .30 + mid[j] * .32)


@njit(parallel=True, cache=True)
def chalk(I, C, hy, w, H, shift, seed, k0):
    """the sky again, in strokes of chalk: long and level, each in one colour picked up a little above or below where it is laid"""
    for b in prange(24):
        lo = int(hy) * b // 24; hi = int(hy) * (b + 1) // 24
        for r in range(int(230)):
            yy = hy * (1 - (r + hsh(r, 1, seed)) / 230.) - 1
            if yy < lo - 8 or yy > hi + 8: continue
            up = 1 - yy / hy; Ln = w * (.030 + .10 * up); n = int(2.6 * w / Ln) + 2; per = n * Ln * .8; par = shift * (.15 + .9 * up)
            for c in range(n):
                x = (hsh(r, c, seed + 2) * per + par) % per - Ln; l = Ln * (.35 + 1.1 * hsh(r, c, seed + 3)); th = (.8 + 3.6 * hsh(r, c, seed + 4) * (.35 + up)) * k0; sy = min(max(int(yy + (hsh(r, c, seed + 5) - .5) * hy * .16), 0), int(hy) - 1); br = .72 + .56 * hsh(r, c, seed + 6); a0 = .25 + .6 * hsh(r, c, seed + 7) ** 2; tilt = (hsh(r, c, seed + 8) - .5) * .010
                for xx in range(max(int(x), 0), min(int(x + l) + 1, w)):
                    f = (xx - x) / l; yc = yy + (xx - x) * tilt; e0 = min(min(f, 1 - f) * 5, 1.); g = .55 + .45 * hsh(int(xx / (2.2 * k0)), r * 31 + c, seed + 9)
                    for y in range(max(int(yc - th - 1), lo), min(int(yc + th + 2), hi)):
                        e = min(max(th * .5 + .5 - abs(y - yc), 0.), 1.) * e0 * g * a0
                        if e <= 0: continue
                        for j in range(3): I[y, xx, j] = I[y, xx, j] * (1 - e) + C[sy, xx, j] * br * e


def behind(V, L):
    w, H, hy = V["w"], V["H"], V["hy"]; yy, xx = np.mgrid[0:H, 0:w].astype(np.float32); I = np.zeros((H, w, 3), np.float32); tex = streaks(w, H)[:, int(V["cx"] / V["s"] * 2 + V["t"] * 1.5) % w:][:, :w]; e = np.clip((hy - yy) / (hy + 1e-6), 0, 1); e2 = np.clip(e + tex * .020 * (1 + e), 0, 1)[..., None]
    a = np.clip(e2 / .30, 0, 1) ** .8; b = np.clip((e2 - .22) / .70, 0, 1) ** .7; sky = (L["low"] * (1 - a) + L["mid"] * a) * (1 - b) + L["high"] * b; sky = sky * (1 + .13 * tex[..., None])
    sky = sky.astype(np.float32); chalk(sky, sky.copy(), hy, w, H, -(V["cx"] / V["s"] * 6 + V["t"] * 5) * w / 1280, 21, w / 1280.)
    for x, up, R, col, disc, k in ((.66 * w, L["sunup"], .038, L["sun"] * .55 + .45, 2.6, (1 - L["moon"]) * L["power"] * .95), (L["moonx"] * w, L["moonup"], .026, np.array([.93, .97, 1.]), 1.35, L["moon"] * .30)):
        r = np.hypot(xx - x, yy - (hy - up * H)) / H; halo = np.exp(-r / .10) * .55 + np.exp(-r / .33) * .28; sky += halo[..., None] * L["sun"] * k
        if up > -.06 and k > .01: q = np.clip((R - r) * H / 1.6 + .5, 0, 1)[..., None]; sky = sky * (1 - q) + q * col * disc * (1 - .06 * tex[..., None])
    if L["stars"] > .01:
        X, Y, m, ph, c = stars(w, H)
        for x, y, m, ph, c in zip(X, Y, m, ph, c):
            v = min(.10 + .22 * m, 1.6) * L["stars"] * (1 + .25 * math.sin(V["t"] * 2.2 + ph)); iy, ix = int(y), int(x); q = np.array([1 + .12 * c, 1, 1 - .12 * c]) * v
            if iy < hy - 3 and ix < w - 1: sky[iy, ix] += q; sky[iy + 1, ix] += q * .45; sky[iy, ix + 1] += q * .45
    I[:] = sky; g = yy > hy; f = np.clip((yy - hy) / (H - hy), 0, 1)[..., None]; I = np.where(g[..., None], (L["mid"] * .30 + L["low"] * .16) * (1 - f) ** 2 + L["high"] * (.35 + .4 * f), I).astype(np.float32); V["sky"] = sky
    water(I, V["cx"], V["D"], V["hc"], V["foc"], hy, w, H, V["s"], V["t"], .75, np.array([.66 * w, L["moonx"] * w]), np.array([(1 - L["moon"]) * min(1., max(0., (L["sunup"] + .14) / .12)), L["moon"] * min(1., max(0., (L["moonup"] + .06) / .12))]), L["sun"] * L["power"], L["low"], L["mid"], L["high"], 1); return ground(I, V, L)


@njit(cache=True, parallel=True)
def noise2(X, Y, seed, octs):
    out = np.zeros(X.shape, np.float32)
    for i in prange(X.shape[0]):
        for j in range(X.shape[1]):
            f = 1.; a = 1.; s = 0.
            for o in range(octs):
                x = X[i, j] * f; y = Y[i, j] * f; a0 = math.floor(x); b0 = math.floor(y); u = x - a0; v = y - b0; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); p = a0 % 4093; q = b0 % 4093; p1 = (a0 + 1) % 4093; q1 = (b0 + 1) % 4093
                s += a * ((hsh(p, q, seed + o) * (1 - u) + hsh(p1, q, seed + o) * u) * (1 - v) + (hsh(p, q1, seed + o) * (1 - u) + hsh(p1, q1, seed + o) * u) * v - .5); f *= 2.03; a *= .55
            out[i, j] = s
    return out


def ground(I, V, L):
    """the wet sand: a dark mirror with ripples in it, and the last of the wave, which comes and goes"""
    w, H, hy, s = V["w"], V["H"], V["hy"], V["s"]; y0 = int(hy + V["foc"] * V["hc"] / (V["D"] + 2.6 * s)); yy, xx = np.mgrid[y0:H, 0:w].astype(np.float32); d = V["foc"] * V["hc"] / (yy - hy); X = V["cx"] + (xx - w / 2) * d / V["foc"]; Y = d - V["D"]; t = V["t"]
    n1 = noise2(X / s * 1.1, Y / s * 1.6 + 50, 1, 4); n2 = noise2(X / s * 5., Y / s * 16. + 50, 9, 4); edge = 1.02 + .20 * n1 + .11 * math.sin(t * .55) + .05 * np.sin(X / s * 1.3 + t * .3); on = np.clip((edge - Y / s) / .015, 0, 1); V["gy"], V["sand"], V["rip"] = y0, on, n2; V["Yg"] = Y / s
    sand = (L["mid"] * .10 + L["high"] * .30 + L["low"] * .02) * (1 + .5 * n2[..., None]); I[y0:] = I[y0:] * (1 - on[..., None]) + sand * on[..., None]; lace = np.exp(-((edge - Y / s - .012) / .010) ** 2) * np.clip(.65 + 1.6 * n2, 0, 1.3); old = 0
    for k, o in ((.10, .5), (.23, .33), (.42, .2)): old = old + o * np.exp(-((edge - Y / s - k - .05 * n1 - .02 * math.sin(t * .4 + k * 9)) / .006) ** 2) * np.clip(.25 + 2.2 * n2, 0, 1)
    foam = (lace * .9 + old)[..., None]; V["foam"] = foam; I[y0:] += foam * (L["sun"] * L["power"] * .55 + L["low"] * .25 + L["mid"] * .3); return I


@njit(parallel=True, cache=True)
def smear(I, L, big):
    """what a shutter does while we walk past: near things run together a little, far ones don't"""
    H, W, _ = I.shape; O = np.empty_like(I)
    for y in prange(H):
        for x in range(W):
            r = big[y, x] * .5; s0 = s1 = s2 = 0.; n = 0.; k = int(math.ceil(r))
            for q in range(-k, k + 1):
                xx = min(max(x + q, 0), W - 1); a = min(max(max(L[y, xx], L[y, x] if L[y, x] < L[y, xx] + 1e-3 else 0.) * .5 - abs(q) + 1, 0.), 1.) / max(L[y, xx], 1.) if q else 1. / max(L[y, x], 1.); s0 += I[y, xx, 0] * a; s1 += I[y, xx, 1] * a; s2 += I[y, xx, 2] * a; n += a
            O[y, x, 0] = s0 / n; O[y, x, 1] = s1 / n; O[y, x, 2] = s2 / n
    return O


def finish(I, Z, M, MZ, V, L):
    w, H, hy, y0 = V["w"], V["H"], V["hy"], V["gy"]; on = V["sand"]; free = (Z[y0:] > 1e8).astype(np.float32); free = cv2.GaussianBlur(free, (0, 0), .7 * w / 1280)
    # what the wet sand shows: the sky upside down, and them
    sky = V["sky"]; yy, xx = np.mgrid[y0:H, 0:w].astype(np.float32); rip = V["rip"]; ry = yy + rip * 26 * w / 1280; rx = xx + rip * 5 * w / 1280; back = cv2.remap(cv2.GaussianBlur(sky, (0, 0), sigmaX=2.5 * w / 1280, sigmaY=9 * w / 1280), rx, 2 * hy - ry, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.GaussianBlur((MZ < 1e8).astype(np.float32), (0, 0), sigmaX=.9 * w / 1280, sigmaY=2.4 * w / 1280); Mi = cv2.GaussianBlur(M, (0, 0), sigmaX=.9 * w / 1280, sigmaY=2.4 * w / 1280); a = cv2.remap(m, rx / 2, ry / 2, cv2.INTER_LINEAR)[..., None]; b = cv2.remap(Mi, rx / 2, ry / 2, cv2.INTER_LINEAR); mir = back * (1 - a) + b; wet = np.clip(.62 + .5 * V["rip"] - .10 * np.clip(-V["Yg"], 0, 3), .12, .85) * on * free; I[y0:] = I[y0:] * (1 - wet[..., None] * .80) + mir * wet[..., None] * .80 + V["foam"] * 0
    if abs(V["pan"]) > .3:  # pan: how many pixels somebody in the line moves while the shutter is open
        dist = np.where(Z < 1e8, Z, 1e9); dist[int(hy) + 1:] = np.minimum(dist[int(hy) + 1:], (V["foc"] * V["hc"] / (np.arange(int(hy) + 1, H) - hy))[:, None]); Ln = (abs(V["pan"]) * V["D"] / dist).astype(np.float32); big = cv2.dilate(Ln, np.ones((1, 2 * int(abs(V["pan"]) * .7) + 1), np.uint8)); I = smear(I.astype(np.float32), Ln, big)
    k = w / 1280; g1 = cv2.GaussianBlur(np.maximum(I - .55, 0), (0, 0), 5 * k); g2 = cv2.GaussianBlur(cv2.resize(np.maximum(I - .45, 0), (w // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9 * k); I = I + g1 * .30 + cv2.resize(g2, (w, H)) * np.array([.34, .20, .13], np.float32)
    yy, xx = np.mgrid[0:H, 0:w].astype(np.float32); I = I * (1 - .42 * np.clip(np.hypot((xx - w / 2) / w * 1.25, (yy - H * .47) / H * 1.1) - .32, 0, 1) ** 1.3)[..., None]; I = 1 - np.exp(-np.maximum(I, 0) * 1.55); I = np.clip(I, 0, 1) ** (1 / 1.75); gr = np.random.default_rng(V["f"] + 1).normal(size=(H, w)).astype(np.float32); gr = cv2.GaussianBlur(gr, (0, 0), .65 * k); gr /= gr.std(); I = I + (gr * .009 * (.4 + 1.2 * (1 - I.mean(2)) * np.sqrt(I.mean(2)) * 1.6))[..., None]; return (np.clip(I, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
