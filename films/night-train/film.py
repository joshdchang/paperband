"""The Night Train, shot by shot.   film.py at SECONDS ... -> out/peek.jpg     film.py draw [workers] [from to] -> out/frames     film.py join -> the film with its sound"""
import sys, os, math, cv2, numpy as np, press as p, glass as G, tunnel
from pathlib import Path
from press import f32, W, H, ss, blur, hexa
HERE = Path(__file__).parent; FPS = 24; F = 960 / math.tan(math.radians(29)); GUM = hexa("#ff5f7e"); GUMS = [("#a8264c", .04, .22, 2, 1.), ("#ff5f7e", .16, .46, 1, 1.), ("#ffc3cd", .74, 1., 3, 1.)]
lerp = lambda a, b, u: a + (b - a) * u; ez = lambda a, b, x: float(ss(a, b, np.float32(x))); wob = lambda t, s=0: math.sin(t * 5.1 + s) * .5 + math.sin(t * 8.7 + 2 * s + 1) * .3 + math.sin(t * 2.3 + s) * .6
JOINT = 1.5  # seconds between rail joints: a pair of wheels, then another
bump = lambda t: sum(math.exp(-((t % JOINT) - a) * 16) * ((t % JOINT) >= a) * math.sin(((t % JOINT) - a) * 60) for a in (0., .17))
raw = lambda place, l: p.read(HERE / f"out/raw/{place}/{int(round(l * FPS)):05d}.npy")


def glazed(im, light, pale, t, lit, beat, frame=False, **k):
    """the outside jolts with the rails, the glass hardly does; then what the glass gives back"""
    d = 2.2 * wob(t) + 3.2 * bump(t); M = np.array([[1, 0, 1.3 * wob(t, 4)], [0, 1, d]], f32); w = lambda a: cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im, light, pale = w(im), w(light), w(pale)
    if frame: f = G._P.setdefault("frame", G.old(HERE / "out/raw/inside_frame.exr")); hole = (f["z"] > 100).astype(f32); im = np.where(hole[..., None] > 0, im, p.hexa("#0b0810")); light, pale = light * hole, pale * hole; lit = np.where(hole > 0, lit, np.clip(1 - np.exp(-(f["lum"] * 6.2) ** 1.8), 0, .9) * k.pop("wood", 1.))
    k.pop("wood", 0); return p.wax(im, light, pale, lit, beat, **k)
def over(c, *who):  # people in front of the carriage
    for l, a in who: c = l + c * (1 - a)
    return c
def bubble(k):
    """where the gum is on the plate, in the drawings where she blows it"""
    K = np.array([162, 164, 166, 168, 170, 172, 174, 176, 178, 180.]); q = np.array([(312, 165, 6), (315, 165, 13), (322, 165, 24), (326, 168, 31), (326, 175, 31), (325, 172, 36), (325, 168, 41), (320, 165, 45), (322, 164, 51), (305, 166, 54)]) / 1.2; x, y, r = (np.interp(k, K, q[:, i]) for i in range(3)); return 562 + x, 330 + y, r * 1.07 * (k >= 162)
def gum(im, light, pale, c, r, beat, keep=1., k=1.):
    if r < 3: return im
    d = np.hypot(p._x - c[0], p._y - c[1]) / r; v = np.where(d < 1, .52 + .16 * (1 - d * d) - .30 * ss(.72, 1., d) + .75 * np.exp(-(((p._x - c[0]) / r + .38) ** 2 + ((p._y - c[1]) / r + .42) ** 2) / .022), 0) * np.clip((1 - d) * r, 0, 1); return p.wax(im, light, pale, v.astype(f32), beat, inks=GUMS, seed=7, cut=0., keep=keep, k=k, sharp=.16)
def burst(im, c, r, n, col=GUM):
    """a bubble that has just gone: n = 0, 1, 2 drawings after"""
    q = np.random.default_rng(5); im = im.copy()
    for i in range(26):
        a = i / 26 * 6.283 + q.normal(0, .1); L = r * q.uniform(.25, .7) * (1 - .22 * n); r0 = r * (1.0 + .34 * n) * q.uniform(.85, 1.15); w = r * q.uniform(.05, .13) * (1 - .25 * n); d, e = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); P = np.array([c + d * r0 - e * w * .4, c + d * (r0 + L * .5) - e * w, c + d * (r0 + L), c + d * (r0 + L * .5) + e * w * .8, c + d * r0 + e * w * .4]); cv2.fillPoly(im, [(P * 16).round().astype(np.int32)], tuple(map(float, col)), cv2.LINE_AA, 4)
    return im


# ---- the shots. t: film time, l: seconds since the cut, B: which drawing of the wax
def opening(t, l, B):
    on = 0. if l < 1.0 else .75 if l < 1.09 else 0. if l < 1.25 else .9 if l < 1.33 else .25 if l < 1.42 else 1.; m = ez(3.0, 6.2, l); im, li, pa = p.woodcut(raw("fields", l), t, expo=.02 + .98 * m, sky_light=.03 + .97 * m, up=ez(3.6, 4.6, l), beat=B)
    c, _ = G.carriage("wide", .75); h = G.her(20 + l * 9, (690, 610), .98); return glazed(im, li, pa, t, over(c, h) * on, B, frame=True, wood=on)
def fields(t, l, B): im, li, pa = p.woodcut(raw("fields", 10 + l), t + 9, beat=B); c, _ = G.carriage("near", .8); return glazed(im, li, pa, t, over(c, G.her(18 + l * 17, (770, 640), 1.38)), B)
def wires(t, l, B):
    """as close as it gets: her eye, and the moon is in it"""
    s_, k, mx, my, mr = 5.6, 108 + l * 9, 905, 372, 19; e = np.array(EYE(k)); at = (mx - (e[0] - 640) * s_, my - (e[1] - 360) * s_); im, li, pa = p.woodcut(raw("fields", 17.5 + l), t + 40, moon=(mx, my, mr), sky_light=.62, beat=B)
    d = np.hypot((p._x - mx) / 36, (p._y - my - 4) / 47); v = G.her(k, at, s_)[0] * 1.04 * (1 - .8 * np.exp(-(np.maximum(d - 1, 0) / .16) ** 2)); return glazed(im, li, pa, t, (v * ss(.97, 1.03, d)).astype(f32), B, cut=.8)
def EYE(k): K = (100, 108, 116, 124, 132, 140); return np.interp(k, K, EX), np.interp(k, K, EY)
EX, EY = (726, 728, 719, 727, 736, 742), (349, 351, 341, 335, 334, 346)  # read off the plate
WOODS = dict(moon=(1180, 300, 96), mist=.62, haze=26., sky_light=.8)
def woods(t, l, B): im, li, pa = p.woodcut(raw("woods", l), t, beat=B, **WOODS); c, _ = G.carriage("near", .45); return glazed(im, li, pa, t, over(c, G.her(188 + l * 12, (720, 620), 1.45)), B)
def stems(t, l, B): im, li, pa = p.woodcut(raw("woods", 8 + l), t, beat=B, **WOODS | dict(moon=(430, 250, 96))); return glazed(im, li, pa, t, G.her(104 + l * 11, (1215, 690), 2.35)[0] * 1.06, B)
def river(t, l, B): im, li, pa = p.woodcut(raw("river", l), t, moon=(1330, 200, 72), level=540, beat=B); return glazed(im, li, pa, t, G.her(62 + l * 9, (545, 905), 1.95)[0], B)
def kitchen(t, l, B):
    """she is in the chair, not on the glass: what is nearer than the chair covers her and she covers the rest"""
    g = ROAD["house"]; r = raw("house", l); out = (r["what"] == p.STONE) | (r["what"] == p.LEAF) | (r["what"] == p.EARTH); r["lum"] = np.where(out, r["lum"] * 2.3, r["lum"]); near = r["z"] < 3.18; q, a = G.sitter("man", min(max(0, (l - 3.2) * 24 * .85), 100), 1., .10, .80); at = (1262 - (g(l) - g(5.)) * F / 3.25, 566); r = p.stand(r, G.put(q, at, .62, True) * .92, G.put(a, at, .62, True), 3.2); im, li, pa = p.woodcut(r, t, beat=B)
    here = ez(1.2, 2.9, l) * (1 - ez(7.6, 8.6, l)); c, _ = G.carriage("wide", lerp(.55, .05, here)); v, a = G.her(38 + l * 10.5, (716, 512), .62, foot=True); block = (near & ~out & (r["what"] != p.WOOD)).astype(f32) * here; v, a = v * (1 - block), a * (1 - block); return glazed(im, li, pa, t, over(c, (v * 1.12, a)), B, cut=.35, keep=.92 * here * ss(.5, .9, a) * (v > .04))
def _dark(t, l): return p.woodcut(tunnel.wall(l), t, beat=int(l * 8))
def tunnel_in(t, l, B): im, li, pa = _dark(t, l); c, _ = G.carriage("near", 2.1); q, a = G.sitter("man", 400 + l * 10, 1., .06, 1.); fade = (1 - ss(690, 830, G._cy)); m = (G.put(q * a * fade * .80, (1530, 600), .60, True), G.put(a * fade, (1530, 600), .60, True)); return glazed(im, li, pa, t, over(c, m, G.her(92 + l * 12, (770, 640), 1.38)), B)
POP = 4.15
def tunnel_gum(t, l, B):
    im, li, pa = _dark(t, l + 3); s, at = 2.2, (700, 560); k = 126 + min(l / POP, 1) * 54.5; hl, _ = G.her(k if l < POP else 183 + (l - POP) * 12, at, s); im = glazed(im, li, pa, t, hl, B); x, y, r = bubble(k); c = np.array([at[0] + (x - 640) * s, at[1] + (y - 360) * s])
    return gum(im, li, pa, c, r * s, B) if l < POP else burst(im, c, 54 / 1.2 * s, int((l - POP) * FPS / 2)) if l < POP + .25 else im
def beside(t, l, B):
    g = ROAD["other"]; x = lambda wx, z: 960 + (wx - g(l)) * F / z; r = raw("other", l); r["lum"] = np.where(r["what"] == p.STONE, r["lum"] * 6, r["lum"]); q, a = G.plate("other", 100 + l * 15); at = (x(.555, 2.9), 652); r = p.stand(r, G.place(G.grey(q, 3.3), at, 1.2), G.place(a, at, 1.2), 2.9, -.5, bend=5.)
    for n, k in ((2, 400), (-2, 230)): q, a = G.sitter("man", k + l * 6, .8, .10, .85, crown=330); at = (x(n * 2.35 + .35, 2.9), 700); r = p.stand(r, G.put(q, at, .95, n < 0) * .9, G.put(a, at, .95, n < 0), 2.85) if -700 < at[0] < W + 700 else r
    im, li, pa = p.woodcut(r, t, expo=.9, beat=B); c, _ = G.carriage("near", .3); return glazed(im, li, pa, t, over(c * .8, G.her(96 + l * 5.4, (500, 655), 1.22)), B, cut=.35)
def paling(t, l, B): u = l / 4.5; im, li, pa = p.woodcut(raw("dawn", l), t, moon=(1068, 1500, 10), level=790, mist=lerp(.28, .62, u), sky_light=.8, expo=lerp(.12, .3, u), morning=lerp(.0, .30, u), beat=B); c, _ = G.carriage("wide", .75); h = G.her(188 + l * 14, (690, 610), .98); return glazed(im, li, pa, t, over(c, h), B, frame=True, keep=lerp(.86, .74, u) * ss(.05, .22, h[0]))
SUN, SUNR = np.array([1068., 690.]), 160.
def sunrise(t, l, B, alone=False):
    """she blows, and what she blows is the sun"""
    if alone: l = l + 10.5
    s, at = 1.6, np.array([700., 517.]); k = 138 + 42 * min(1, l / 4.6) if l < 4.6 else 178.6 + 1.4 * math.cos((l - 4.6) * 2.2); x, y, r = bubble(min(k, 180)); c = at + (np.array([x, y]) - (640, 360)) * s; r *= s; u = ez(3.9, 7.2, l); r1 = lerp(r, SUNR, u); c = np.array([lerp(c[0] - r, SUN[0] - SUNR, u) + r1, lerp(c[1], SUN[1], u)]); m = lerp(.30, 1., ez(3.6, 10., l)); up = ez(3.6, 5.6, l); swell = 1 + .10 * ez(13.6, 14.5, l)
    im, li, pa = p.woodcut(raw("dawn", 6 + l), t, moon=(c[0], c[1], max(1., (r1 - 3) * swell)), rays=ez(4.6, 9.6, l), level=790, mist=lerp(.58, .5, up), sky_light=lerp(.8, 1.05, up), expo=lerp(.3, .85, ez(3.5, 9., l)), morning=m, disc=GUM, up=up, beat=B)
    if alone: return im
    lit = G.her(k, at, s)[0]; c2, _ = G.carriage("near", .7); a = 1 - ez(5.6, 9.6, l); li2 = np.clip(li + .75 * ez(5., 9.4, l), 0, 1.3); im = glazed(im, li2, pa, t, np.maximum(lit, c2 * (lit < .02)), B, keep=.8 * (1 - ez(5.2, 8.4, l)) * ss(.03, .2, lit)); return gum(im, li, pa, c, r1, B, keep=a, k=1.) if a > .02 else im
def alone(t, l, B):
    if l < 4.10: return sunrise(t, l, B, True)
    n = int((l - 4.10) * FPS / 2); return np.zeros((H, W, 3), f32) + hexa("#07080d") if n > 2 else burst(np.zeros((H, W, 3), f32) + hexa("#07080d"), SUN, SUNR * 1.1, n)


FILM = [(0, opening), (7.5, fields), (13.5, wires), (16.5, woods), (22.5, stems), (25.5, river), (33, kitchen), (42, tunnel_in), (45, tunnel_gum), (49.5, beside), (58.5, paling), (63, sunrise), (73.5, alone)]; END = 79.5
def _roads():
    src = (HERE / "world.py").read_text(); out = {}  # how the train moves past the two places where it nearly stops, read from where it is written
    for n in ("house", "other"): a = src.index(f"def {n}():"); a = src.index("    def go(t):", a); b = src.index("    return go", a); d = {}; exec("\n".join(x[4:] for x in src[a:b].splitlines()), d); out[n] = d["go"]
    return out
ROAD = _roads()
def draw(n):
    t = n / FPS; i = max(k for k, (a, _) in enumerate(FILM) if a <= t + 1e-6); a, f = FILM[i]; im = f(t, t - a, n // 3); return np.clip(im, 0, 1)
def job(n):
    o = HERE / f"out/frames/{n:05d}.jpg"
    if not o.exists(): cv2.imwrite(str(o) + ".part.jpg", (draw(n) * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97]); os.replace(str(o) + ".part.jpg", o)
    return n


if __name__ == "__main__":
    cv2.setNumThreads(2); c, *a = sys.argv[1:]
    if c == "at":
        from multiprocessing import get_context; Pool = get_context("spawn").Pool
        with Pool(min(6, len(a))) as q: R = q.map(draw, [int(float(x) * FPS) for x in a])
        [cv2.imwrite(str(HERE / f"out/at_{x}.png"), (r * 255).astype(np.uint8)) for x, r in zip(a, R)]; R = [cv2.resize(r, (960, 540), interpolation=cv2.INTER_AREA) for r in R]; R += [R[0] * 0] * (len(R) % 2); cv2.imwrite(str(HERE / "out/peek.jpg"), (np.vstack([np.hstack(R[i:i + 2]) for i in range(0, len(R), 2)]) * 255).astype(np.uint8), [1, 93])
    if c == "draw":
        from multiprocessing import get_context; Pool = get_context("spawn").Pool
        w, *r = map(float, a or [8]); lo, hi = r or (0, END); (HERE / "out/frames").mkdir(exist_ok=True)
        with Pool(int(w), maxtasksperchild=60) as q: [print("AT", n, flush=True) for n in q.imap(job, range(int(lo * FPS), int(hi * FPS))) if n % 96 == 0]
        print("DRAWN", flush=True)
    if c == "join":
        import subprocess as sp; n = int(END * FPS); gone = [i for i in range(n) if not (HERE / f"out/frames/{i:05d}.jpg").exists()]; assert not gone, ("missing", len(gone), gone[:9]); o = Path.home() / "Downloads/The-Night-Train"; o.mkdir(exist_ok=True); src = ["-framerate", str(FPS), "-i", str(HERE / "out/frames/%05d.jpg"), "-i", str(HERE / "out/sound.wav")]; col = "in_range=full:out_range=tv:out_color_matrix=bt709"; tag = ["-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-shortest"]
        J = [sp.Popen(["nice", "ffmpeg", "-y", "-v", "error", *src, "-vf", f"fillborders=left=4:top=3:mode=smear,scale={w}:{h}:flags=lanczos:{col},format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-threads", "6", "-crf", q, *tag, str(o / name)], cwd=HERE) for w, h, q, name in ((1920, 1080, "17", "The Night Train.mp4"), (1280, 720, "21", "The Night Train (small, for phones).mp4"))]; print([j.wait() for j in J], o)
