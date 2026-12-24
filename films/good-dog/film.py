"""The film: every layer's drawings stacked back into one ground, a camera going down through it, and the cuts.
./blend.sh film.py FROM TO [workers]  -> out/film/00000.jpg     ./blend.sh film.py peek OUT COLS f f f ..."""
import os, sys, cv2, math, functools, numpy as np, world as w
from puppet import key, snap, bounce
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080; FPS = 24
import act_garden, act_party, act_tea, act_romans, cave, act_dinos, middle, act_finale
ACTS = dict(garden=act_garden, party=act_party, tea=act_tea, romans=act_romans, cave=cave, dinos=act_dinos, middle=middle, finale=act_finale); ORDER = ("garden", "party", "tea", "romans", "cave", "dinos", "middle"); LEVEL = {n: i for i, n in enumerate(ORDER)}; LEVEL["finale"] = 0
SEGS = []; t = 0
for name, n in (("garden", 228), ("party", 228), ("tea", 210), ("romans", 180), ("cave", 156), ("dinos", 256), ("middle", 324), ("up", 72), ("finale", 309), ("dark", 39)): SEGS.append((name, t, t + n)); t += n
END = t
QUIET = dict(garden=226, party=96, tea=92, romans=80, cave=42, dinos=0, middle=0); GONE = dict(garden=206, party=226, tea=208, romans=178, cave=154, dinos=254, middle=322)  # above him: before he has come through, and after
ARRIVE = dict(party=100, tea=96, romans=82, cave=44, dinos=98, middle=74)


def shot(name, f): return next((s for s in ACTS[name].SHOTS if s[0] <= f < s[1]), ACTS[name].SHOTS[-1])
@functools.lru_cache(40)
def drawing(name, f, wide=False):
    """one drawing, and which part of the world it is of"""
    d = f"{HERE}/out/draw"
    gone = f == "gone"; f = GONE.get(name, 0) if gone else f
    m = ACTS[name]; s = shot(name, f); g = s[0] + (f - s[0]) // s[2] * s[2]; rect = m.WIDE if gone else s[3]
    if wide and not gone and s[3] != m.WIDE: g = {"garden": 226}.get(name, min((q for a, b, e, r, _ in m.SHOTS if r == m.WIDE for q in range(a, b, e)), key=lambda q: abs(q - f))); rect = m.WIDE
    p = f"{d}/garden-wide/{(200 if f < 214 else 226):04d}.png" if name == "garden" and wide else f"{d}/{name}/{g:04d}.png"; p = f"{d}/{name}-gone/{g:04d}.png" if gone and name in ("party", "tea", "romans", "dinos") else p; a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if name == "garden" and wide: rect = m.WIDE
    if LEVEL[name] == 0: rect = (*rect[:3], min(rect[3], TOP))  # the sky stops there
    if a is None: a = np.zeros((90, 160, 4), np.uint8); a[..., 2] = 160; a[..., 3] = 60; print("missing", p, flush=True)
    a = a.astype(np.float32) / 255; a = a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2], np.float32)])
    if name in ("cave", "middle") and not gone and not (wide and name == "cave" and f == QUIET["cave"]):  # (his ball has already gone on down)  what he wears down there is real
        b = cv2.imread(f"{d}/{'caveprops' if name == 'cave' else 'midprops'}/{g:04d}.png", cv2.IMREAD_UNCHANGED)
        if b is not None: b = cv2.resize(b.astype(np.float32) / 255, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA); al = b[..., 3:]; sh = cv2.GaussianBlur(np.roll(np.roll(b[..., 3], 16, 0), 11, 1), (0, 0), 10)[..., None] * .42; a[..., :3] = a[..., :3] * (1 - sh * (1 - al)) * (1 - al) + b[..., :3] * al; a[..., 3:] = np.maximum(a[..., 3:], al * (1. if name == "middle" else (np.arange(a.shape[0]) < a.shape[0] * 2)[:, None, None]))
    if LEVEL[name] == 0:  # under the lawn it is dark: no hills and no sky down there
        Z_ = rect[3] - (np.arange(a.shape[0]) + .5) / a.shape[0] * (rect[3] - rect[2]); g = cv2.GaussianBlur(a[..., :3], (0, 0), 1.2); m = (g[..., 1] > g[..., 2] * 1.12) & (g[..., 1] > g[..., 0] * 1.22) | (g[..., 0] > g[..., 2] * 1.25) & (g[..., 0] > g[..., 1] * 1.18);  # but not the teal in his scarf
        m = cv2.GaussianBlur((m & (Z_ < 14.90)[:, None]).astype(np.float32), (0, 0), 1.5)[..., None]; a[..., :3] = a[..., :3] * (1 - m) + m * np.float32((.045, .062, .095)) * (.7 + 1.2 * g.mean(-1, keepdims=True))
    if wide == 2 and name in PLAIN:  # the dinosaurs are seen from wider: past the end of this one there is only more wall
        b = cv2.imread(f"{d}/{name}/{QUIET[name]:04d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA) if b.shape[:2] != a.shape[:2] else b; b = b if b.shape[2] == 4 else np.dstack([b, np.ones(b.shape[:2], np.float32)])
        q = a.shape[1] / (rect[1] - rect[0]); l, r, keep_ = PLAIN[name]; n = int((11.15 - rect[1]) * q); base = b[:, int((l - rect[0]) * q):int((r - rect[0]) * q)]; more = np.concatenate([base[:, ::-1], base], 1)[:, :n]; more = np.pad(more, ((0, 0), (0, n - more.shape[1]), (0, 0)), "symmetric") if more.shape[1] < n else more
        dn = int((float(np.mean(w.edge(LEVEL[name] + 1, np.linspace(l, r, 9)))) - float(np.mean(w.edge(LEVEL[name] + 1, np.linspace(rect[1], 11.1, 9)))) + (.12 if name == "cave" else 0)) * q); more = np.pad(more, ((max(dn, 0), max(-dn, 0)), (0, 0), (0, 0)), "edge")[max(-dn, 0):][:a.shape[0]]  # its floor runs on level with this one
        if name == "cave": r0 = int(np.percentile(np.argmax((more[..., 3] > .95) & (more[..., :3].max(-1) > .25), 0), 99)) + 4; more[:r0] = more[r0:2 * r0][::-1]
        m = np.clip((np.arange(n) / q - keep_) / .22, 0, 1)[None, :, None]; a = np.concatenate([a, a[:, ::-1][:, :n] * (1 - m) + more * m], 1); rect = (rect[0], rect[1] + n / q, *rect[2:])
    if name == "dinos" and f >= 232 and rect == m.WIDE:  # the cut face of their floor is in front of all of him
        b, face = clayface(); face = cv2.resize(face, (a.shape[1], a.shape[0]))[..., None]; b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA); a = a * (1 - face) + b * face
    a[..., :3] *= a[..., 3:]; x0, x1, z0, z1 = rect; h_, w_ = a.shape[:2]; X = x0 + (np.arange(w_) + .5) / w_ * (x1 - x0); Z = z1 - (np.arange(h_) + .5) / h_ * (z1 - z0); i = LEVEL[name]; k = np.ones((h_, w_), np.float32); soft = lambda v: np.clip(v / .012 + .5, 0, 1).astype(np.float32)
    if i < 6:  # nothing hangs down into the next layer further than it should
        him = {0: act_garden.GX, 1: 6.6, 2: 5.95, 3: 4.85, 4: 4.7, 5: 6.2}[i]; low = w.edge(i + 1, X) - {0: .015, 1: .40, 2: .30, 3: .30, 4: .30, 5: .55}[i]
        if i == 5: low = np.maximum(low, underside(X) - .01)  # out of the clay he comes out in pencil, so no clay head below it
        if i == 0: low = np.where(np.abs(X - him - .05) < .80, low - .10, low)
        k *= soft(Z[:, None] - low[None])
    if i == 5: k *= soft(w.edge(5, X)[None] + .16 - Z[:, None])
    return a * k[..., None], rect
@functools.lru_cache(1)
def clayfloor():
    a = cv2.imread(f"{HERE}/out/draw/dinos/{QUIET['dinos']:04d}.png", -1)[..., 3] > 128; x0, x1, z0, z1 = act_dinos.WIDE; n = a.shape[0] - 1 - np.argmax(a[::-1], 0); return x0 + (np.arange(a.shape[1]) + .5) / a.shape[1] * (x1 - x0), z1 - (n + 1) / a.shape[0] * (z1 - z0)
@functools.lru_cache(1)
def clayface():
    b = cv2.imread(f"{HERE}/out/draw/dinos/{QUIET['dinos']:04d}.png", -1).astype(np.float32) / 255; up = b[::-1]; seen = np.maximum.accumulate(up[..., 3] > .5, 0); green = np.maximum.accumulate(seen & (cv2.GaussianBlur(up[..., 1], (0, 0), 3) > cv2.GaussianBlur(up[..., 2], (0, 0), 3) * 1.05), 0); f = seen & ~green; n = cv2.GaussianBlur(f.sum(0).astype(np.float32)[None], (0, 0), 6)[0]; y = np.arange(b.shape[0])[:, None]; lo = b.shape[0] - np.argmax(seen, 0); return b, cv2.GaussianBlur(((y > lo - n - 4) & (y <= lo)).astype(np.float32), (0, 0), 2)
def underside(X): x, z = clayfloor(); return np.interp(X, x, z)
PLAIN = dict(romans=(4.2, 6.2, .12), cave=(3.2, 5.2, .05))  # where there is nobody
IN = dict(party=54, tea=33, romans=22, cave=25, dinos=10)
def just_ball(name, f, x, z):
    m = ACTS[name]; s = shot(name, f); g = s[0] + (f - s[0]) // s[2] * s[2]; a = cv2.imread(f"{HERE}/out/draw/{'caveprops' if name == 'cave' else name}/{g:04d}.png", -1); rect = s[3]
    if a is None: return np.zeros((9, 16, 4), np.float32), rect
    a = a.astype(np.float32) / 255; h_, w_ = a.shape[:2]; X = rect[0] + (np.arange(w_) + .5) / w_ * (rect[1] - rect[0]); Z = rect[3] - (np.arange(h_) + .5) / h_ * (rect[3] - rect[2]); d = np.hypot(X[None] - x, Z[:, None] - z); hot = ((d < .34) & (a[..., 3] > .5) & (np.minimum(a[..., 1], a[..., 2]) > a[..., 0] * 1.35) & (a[..., 1] > a[..., 2] * .95) & (a[..., 1] > .25)).astype(np.uint8)  # its own yellow-green,
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(hot, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))); k = np.zeros((h_, w_), np.float32); keep = [q for q in range(1, n) if st[q, 4] > .12 * st[1:, 4].max()] if n > 1 else []
    if keep: cv2.fillConvexPoly(k, cv2.convexHull(cv2.findNonZero(np.isin(lab, keep).astype(np.uint8))), 1.); k = np.clip(cv2.GaussianBlur(k, (0, 0), 1.2) * 2 - .8, 0, 1)  # and all that is inside its outline
    k = k * np.clip((Z[:, None] - w.edge(LEVEL[name], X)[None] + .62) / .3, 0, 1); a[..., 3] *= k; a[..., :3] *= a[..., 3:]; return a, rect
def lay(out, name, f, cam, wide=False, shade=.45, disc=None):
    """put it where it belongs, with its shadow on what is behind"""
    a, (x0, x1, z0, z1) = drawing(name, f, wide) if disc is None else just_ball(name, f, *disc); cx, cz, cw = cam; s = W / cw; h_, w_ = a.shape[:2]; sx, sz = (x1 - x0) / w_ * s, (z1 - z0) / h_ * s; ox, oy = (x0 - cx) * s + W / 2, (cz - z1) * s + H / 2
    if oy > H + 60 or oy + (z1 - z0) * s < -60: return out
    M = np.float32([[sx, 0, ox + .5 * sx - .5], [0, sz, oy + .5 * sz - .5]]); src = a if sx > .72 else cv2.GaussianBlur(a, (0, 0), .45 / sx * .7); b = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if sx > .72 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101 if wide or name in ("cave", "middle") else cv2.BORDER_CONSTANT); y = (np.arange(H) + .5 - oy) / s; b[(y < 0) | (y > z1 - z0)] = 0
    al = np.clip(b[..., 3:], 0, 1)
    if shade and al.min() < .99: q = cv2.resize(al[..., 0], (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = np.roll(cv2.GaussianBlur(q, (0, 0), .06 * s / 4), int(.09 * s / 4), 0); q[:int(.09 * s / 4)] = q[int(.09 * s / 4)]; out = out * (1 - shade * cv2.resize(q, (W, H))[..., None])
    return out * (1 - al) + np.clip(b[..., :3], 0, 1)
def ground(cam, state, main=None):
    """state: which drawing each layer is on; the lower ones first, since each stands a little in front of the one below"""
    out = np.zeros((H, W, 3), np.float32) + np.float32((.10, .07, .06)); top, bot = cam[1] + cam[2] * .30, cam[1] - cam[2] * .30
    for name in reversed([n for n in state]):
        i = LEVEL[name]; lo, hi = w.EDGE[i + 1] - .8 if i < 6 else -9, w.EDGE[i] + .4 if i else 99
        if hi < bot or lo > top: continue
        out = lay(out, name, state[name], cam, wide=(name != main) * (2 if main == "dinos" else 1))
    if main in IN and state[main] >= IN[main]:  # once it is in the room his ball is in front of everything, ceilings too
        x, z = np.array(ACTS[main].ball(state[main] // 2 * 2), float)[:2]
        if w.edge(LEVEL[main], x) - .8 < z < w.edge(LEVEL[main], x) + 1.6: out = lay(out, main, state[main], cam, shade=.3, disc=(x, z))
    return out


def rectcam(r, tight=1.): x0, x1, z0, z1 = r; return np.array(((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) * tight))
def shake(f, *hits): return sum(np.array((r[0], r[1])) * a * math.exp(-(f - t0) / 4.) for t0, a in hits if f >= t0 for r in [np.random.default_rng(int(f)).normal(0, 1, 2)])
KNOCK = dict(garden=((14, .008), (26, .006), (38, .006), (54, .012), (204, .02)), party=((49, .02), (60, .01), (72, .01), (84, .01), (102, .045), (206, .03)), tea=((36, .02), (48, .012), (76, .02), (97, .04), (158, .02), (192, .03)), romans=((24, .02), (36, .012), (52, .012), (68, .02), (84, .045), (166, .03)), cave=((30, .015), (42, .02), (48, .045), (138, .03)), dinos=((10, .02), (58, .012), (99, .045), (218, .02), (238, .035)), middle=((76, .03), (120, .035), (188, .02), (216, .02), (228, .02), (240, .02)), finale=((14, .03), (20, .02), (126, .03), (192, .008), (204, .006), (216, .006), (246, .01)))
def camera(name, f):
    """where it stands in each shot: always moving a little towards what matters"""
    s = shot(name, int(f)); u = (f - s[0]) / (s[1] - s[0]); c = rectcam(s[3]); wide = s[3] == ACTS[name].WIDE; at = {"garden": (GX_, .4), "party": (.1, .1), "finale": (-.4, .35)}.get(name, (0, 0))
    x0, x1 = (1.0, 9.15) if name in ("party", "tea", "romans", "cave", "garden", "finale") else (1.36, 11.04) if name == "dinos" else (-.38, 9.18)
    if not wide: x0, x1 = max(x0, s[3][0]), min(x1, s[3][1]); c[2] = min(c[2], x1 - x0)  # never past the end of what was drawn
    c[2] *= (.985 if wide else .97) - (.045 if wide else .06) * u
    if name == "garden" and wide: c[0] += .25 * u * 0; c[1] += -.02
    if s[0] == 0 and name not in ("garden", "finale"): q = 1 - float(key(f, (0, 0.), (14, 1.))); c[1] += 2.3 * q ** 1.6 if name != "middle" else 2.6 * q ** 1.6; z_ = q ** .45 if name == "middle" else 0; c[0] += .82 * z_; c[2] *= 1 - .19 * z_  # it comes down through the floor and stops
    half = c[2] / 2; c[0] = min(max(c[0], x0 + half), x1 - half) if 2 * half < x1 - x0 else (x0 + x1) / 2; c[2] = min(c[2], x1 - x0)
    if LEVEL[name] == 0: c[1] = min(c[1], TOP - .09 - c[2] * H / W / 2)
    c[:2] += shake(f, *KNOCK.get(name, ())); return c
GX_ = 0; TOP = w.BOTTOM + w.H
def around(name, f):
    """what is on above and below while this is happening"""
    i = LEVEL[name]; st = {}
    for j, n in enumerate(ORDER):
        if j == i: st[name] = f
        elif j == i - 1: st[n] = QUIET[n] if f < ARRIVE.get(name, 0) else "gone"
        elif j == i - 2 and f < 16: st[n] = QUIET[n]  # it is still coming down past them
        elif j == i + 1: st[n] = {"party": (f // 2 * 2) % 48, "tea": f // 2 * 2 % 24, "romans": f // 2 * 2 % 20, "cave": 0, "dinos": 0, "middle": 60}[n]
    return st
UPS = [("middle", 322, -.7), ("dinos", 0, 3.5), ("cave", 0, 6.05), ("romans", 0, 8.2), ("tea", 0, 10.6), ("party", 0, 13.2), ("finale", 0, 16.05)]
def held(f):
    """the end, held: they look at him for longer than is comfortable, and he looks at us; (which drawing, where the camera is in its move)"""
    if f < 262: return f, f if f < 258 else 258 + (f - 258) * 3.9 / 14
    if f < 272: return 258 + (f - 262) % 4, 258 + (f - 258) * 3.9 / 14
    if f < 296: return (262, 264, 266, 268, 270, 264, 262, 270, 264, 262, 270, 264)[int(f - 272) // 2], 262 + (f - 272) * 9.9 / 24
    return f - 24, f - 24
def frame(T):
    name, a, b = next(s for s in SEGS if s[1] <= T < s[2]); f = T - a
    if name == "dark": return np.zeros((H, W, 3), np.float32)
    if name == "up":  # all the way back, past everybody
        n = b - a; out = 0; K = 10; st = {}; e = camera("finale", 0)  # it stops exactly where the end begins
        go = lambda u: float(np.interp(u, np.linspace(0, 1, 60), np.cumsum(np.r_[0, (np.sin(np.linspace(0, math.pi, 59)) ** .55)]) / np.sum(np.sin(np.linspace(0, math.pi, 59)) ** .55)))
        for j, nm in enumerate(ORDER[1:6]): L0 = {"party": 226, "tea": 208, "romans": 178, "cave": 154, "dinos": 254}[nm]; zz = dict((q[0], q[2]) for q in UPS)[nm]; u0 = np.interp(zz, [-.7 + (e[1] + .7) * go(v) for v in np.linspace(0, 1, 60)], np.linspace(0, 1, 60)); st[nm] = int(np.clip(L0 - 2 * round((f - (u0 * n - 6)) * .8), L0 - 22, L0)) // 2 * 2
        st = {"finale": 0, "party": "gone", **{n_: st[n_] for n_ in ORDER[2:6]}, "middle": 322}
        for k in range(K): u = (f + k / K * .8) / n; g = go(min(1, u)); cam = np.array((np.interp(g, [0, .25, .5, 1], [4.4, 5.6, e[0], e[0]]), -.7 + (e[1] + .7) * g, np.interp(g, [0, .2, .8, 1], [9.4, 8.1, 8.1, e[2]]))); out = out + ground(cam, st, None) / K
        return out
    if name == "finale": f, u0 = held(f); u1 = held(T - a + .5)[1]; u1 = u1 if shot(name, int(u0)) == shot(name, int(u1)) else u0
    else: u0 = f; u1 = f + .5 if shot(name, f) == shot(name, min(f + 1, b - a - 1)) else f
    st = around(name, f) if name != "finale" else {"finale": f, "party": "gone"}; c0, c1 = camera(name, u0), camera(name, u1); d = abs(c1 - c0)[:2].max() / c0[2] * W; K = int(np.clip(d / 5, 1, 10)); return sum(ground(c0 + (c1 - c0) * k / K, st, name) for k in range(K)) / K
def grade(c, T):
    """very little: the same light on all of it"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = 1 - .16 * np.clip(np.hypot((x - W / 2) / (W * .62), (y - H / 2) / (H * .70)) - .35, 0, 1) ** 1.6; return np.clip(c * v[..., None], 0, 1)
def work(a):
    lo, hi, out = a
    for T in range(lo, hi): cv2.imwrite(f"{out}/{T:05d}.jpg", (grade(frame(T), T) * 255 + np.random.default_rng(T).uniform(-.5, .5, (H, W, 1))).clip(0, 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
    return hi - lo
if __name__ == "__main__":
    cv2.setNumThreads(2)
    if sys.argv[1] == "peek":
        o = [];
        for v in sys.argv[4:]: T = int(v) if ":" not in v else (lambda n, f: next(s[1] for s in SEGS if s[0] == n) + int(f))(*v.split(":")); c = (cv2.resize(grade(frame(T), T), (640, 360), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8).copy(); cv2.putText(c, v, (6, 18), 0, .5, (255, 255, 255), 3); cv2.putText(c, v, (6, 18), 0, .5, (0, 0, 0), 1); o.append(c)
        n = int(sys.argv[3]); o += [o[0] * 0] * (-len(o) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(o[i:i + n]) for i in range(0, len(o), n)]))
    else:
        from multiprocessing import Pool
        a, b = int(sys.argv[1]), min(END, int(sys.argv[2])); k = int(sys.argv[3]) if len(sys.argv) > 3 else 4; out = f"{HERE}/out/film"; os.makedirs(out, exist_ok=True); J = [(i, min(b, i + 12), out) for i in range(a, b, 12)]
        with Pool(k) as p:
            for i, _ in enumerate(p.imap(work, J)): print("done", J[i][1], flush=True)
