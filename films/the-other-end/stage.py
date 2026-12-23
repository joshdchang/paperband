"""How a shot is drawn: who is on the cloth in it, what the red thread is doing, and what is kept. film.py says which shots there are."""
import os, subprocess, sys, zlib, cv2, numpy as np
import cast, ground, lens, turn
from cast import CAST, ORDER, corner, figure, hole
from cloth import *
from lens import Eye, Sheet, between, look

BAR, ZERO, FPS, END, RING = 4 * 60 / 126, .085, 24, 175.75, 3.4  # RING: the last note dies away over black
at = lambda bar, beat=0.: ZERO + (bar - 1) * BAR + beat * BAR / 4  # seconds
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
out = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
SHOTS = []; CORD = lin("#c9ad7c")


def shot(bar, beat, name, a, b=None, **k): SHOTS.append(dict(t=at(bar, beat), name=name, a=a, b=b, **k))


# ---- what the thread does: t, seconds into the shot -> (its length over the way between its ends, how hard it drags, how much it shivers)
idle = lambda t: (1.10 + .02 * np.sin(t * 2.1), .10, 0.)
slack = lambda t: (1.34, 0., 0.)
def tug(when=0., hard=1., hold=.7, before=1.13):
    def f(t):
        if t < when: return before, .12, 0.
        q = t - when; return 1.0 + .10 * out((q - hold) / .7), hard * (np.exp(-max(0, q - hold) * 1.6) * (1 + .5 * np.exp(-q * 7))), 13 * hard * np.exp(-q * 4.2)
    return f
def tighten(when, take=1.): return lambda t: (1.15 - .15 * smooth((t - when) / take), .1 + .8 * smooth((t - when) / take), 3.5 * (t > when + take))
def many(times, hard=1.): return lambda t: tug(max([w for w in times if w <= t], default=99), hard, .16)(t)


# ---- the thread that comes in from outside: it is the first thing sewn, and the last we see
LEAD = ground.curve((-6, 3120), (210, 3040), (430, 3105), (640, 3075), n=200)
def lead():
    p = LEAD; h = hole("fisher"); p = np.vstack([p[:-1], ground.curve(tuple(p[-1]), tuple((p[-1] + h) / 2 + [70, -4]), tuple(h + [12, 14]), n=60)]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.arange(4, d[-1] - 14, 31.); q = lambda u: np.c_[np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])]; return q(s), q(s + 20)


class Threads:
    """Everybody's end of it on the front, moved on one drawing at a time."""

    def __init__(self): self.lines = {}

    def step(self, name, hand, how, t):
        h = hole(name); s, f, hum = how(t); s = 1 + (s - 1) * CAST[name].get("give", 1.)
        if name not in self.lines: self.lines[name] = Line(h, hand, s, 40, .7, seed=zlib.crc32(name.encode()) % 99, bend=1.2); [self.lines[name].step(h, hand, s) for _ in range(6)]
        p = self.lines[name].step(h, hand, s, hum=hum); return np.vstack([p, p[-1:] + (p[-1:] - p[-2:-1]) * .3]), [(h[0], h[1], hand[0], hand[1], f), (hand[0], hand[1], h[0], h[1], .55 * f)] if f > .02 else []


fat = lambda wide: max(1., (wide / 2100) ** .6)  # from far off the red thread is drawn heavier, or nobody would follow it


def thick(p, dive=(True, True)):
    """Where a thread goes into the cloth it goes down."""
    z = np.zeros(len(p)); n = len(p)
    if dive[0]: z[0], z[1] = -5, -1.5
    if dive[1]: z[-1], z[-2] = -5, -1.5
    return np.c_[p[:, :2], z]


def spot(name, what, k=0):
    if what == "hand" and not cast.here(name): what = "patch"
    if isinstance(what, tuple): return corner(name) + np.array(what, float)
    if what == "hole": return hole(name)
    if what == "hand": return cast.sewn(name)["hand"][int(k) % len(cast.sewn(name)["hand"])] + corner(name)
    if what == "patch": return corner(name) + [PW / 2, PH / 2]
    return corner(name) + np.array(CAST[name][what], float)


def eye(name, what="patch", wide=2010, dx=0, dy=0, k=0, **q): p = spot(name, what, k); return dict(dict(at=(p[0] + dx, p[1] + dy), wide=wide, tilt=12, turn=0, roll=0, sharp=0, open_=.25), **q)


def lamp(e, amount=1., where=(-.18, -.10), size=.30, floor=.13):
    x0, y0, w = e.at[0] + where[0] * e.wide, e.at[1] + where[1] * e.wide, e.wide; return lambda X, Y: amount * (1.32 * np.exp(-(((X - x0) / w) ** 2 + ((Y - y0) / w) ** 2) / size) + floor)


def length(i): return (SHOTS[i + 1]["t"] if i + 1 < len(SHOTS) else END) - SHOTS[i]["t"]
def drawings(i): a, b = round(SHOTS[i]["t"] * FPS), round((SHOTS[i]["t"] + length(i)) * FPS); return (b - a + 1) // 2, b - a


def play(i, part=0, of=1, only=None, small=1.):
    """Draw a shot. Everything that moves is moved for every drawing, so it can be shared out."""
    s = SHOTS[i]; name = s["name"]; n, _ = drawings(i); T = length(i); where = f"out/look" if only is not None else f"out/frames/{name}"; os.makedirs(where, exist_ok=True)
    ease = s.get("ease", smooth); a, b = s["a"], s["b"] or s["a"]; eyes = [Eye(**between(a, b, ease(k / max(1, n - 1)))) for k in range(n)] if not callable(a) else [Eye(**a(k * 2 / FPS, T)) for k in range(n)]
    if s.get("draw"): return s["draw"](s, eyes, n, T, part, of, only, where, small)
    bx = np.array([e.box() for e in eyes]); m = .03 * eyes[0].wide + 40 * bool(s.get("tug")); box = np.r_[bx[:, :2].min(0) - m, bx[:, 2:].max(0) + m]; q0 = (-400, -400, 6160, 3640); box = np.r_[np.maximum(box[:2], q0[:2]), np.minimum(box[2:], q0[2:])]; k0 = lens.W / min(e.wide for e in eyes) * (s.get("fine") or float(np.interp(min(e.wide for e in eyes), [250, 700, 1200, 2000], [1.15, 1.25, 1.5, 1.75]))) * small; k0 *= min(1, np.sqrt(26e6 / ((box[2] - box[0]) * (box[3] - box[1]) * k0 * k0)))
    seen = lambda c: c[0] * PW < box[2] and (c[0] + 1) * PW > box[0] and c[1] * PH < box[3] and (c[1] + 1) * PH > box[1]
    back = s.get("back", False); still = [(turn.on if back else ground.on)(box)] if s.get("ground", True) else []
    if back: A, B = lead(); still.append(turn.under(rows19(np.c_[A, B], RED, RR * fat(eyes[n // 2].wide), .5, seed=5)))
    elif s.get("lead", True) and box[0] < 1920 and box[3] > 2160: A, B = lead(); still.append(rows19(np.c_[A, B], RED, RR * fat(eyes[n // 2].wide), .5, seed=5))
    sheet = None; th = Threads(); who = [w for w in CAST if not back and cast.here(w) and seen(CAST[w]["cell"]) and w not in s.get("without", ())]; gone, tugs, start = s.get("gone", {}), s.get("tug", {}), s.get("who", {}); memory = {}
    for k in range(n):
        t = k * 2 / FPS; e = eyes[k]; figs, ropes, holes, pulls = [], [], [], []
        for w in who:
            k1 = start.get(w, CAST[w].get("start", 0)); k1 = k1(t) if callable(k1) else k1 + k * s.get("rate", {}).get(w, 1.); g = gone.get(w, gone.get("all", 0.) if w != "man" else 0.); g = g(t) if callable(g) else g; f, hand, h = figure(w, k1, g)
            if g < 1: figs.append(f)
            if h is not None: holes.append(h)
            if w in ORDER and w != "cat" and CAST[w].get("hole"): p, u = th.step(w, hand, tugs.get(w, tugs.get("all", idle)), t); ropes.append((thick(p), RR, RED)); pulls += u
            if "cords" in CAST[w]: ropes += [(p, RR, RED) if red else (p, RR * .95, CORD) for p, red in cast.cords(w, k1, g)]
            memory[w] = hand
        more = s["more"](t, k, e, memory, th) if s.get("more") else {}; figs += more.get("figs", []); ropes += more.get("ropes", []); holes += more.get("holes", []); pulls += more.get("pulls", [])
        if k % of != part or (only is not None and k not in only): continue
        if sheet is None: sheet = Sheet(box, k0, np.concatenate(still + s.get("still", [])) if still or s.get("still") else None, turn.linen if back else cast.linen)
        ropes = [(np.c_[p[:, :2] + np.maximum(p[:, 2:], 0) * e.lean, p[:, 2]] if p.shape[1] == 3 else p, r * fat(e.wide), *q) for p, r, *q in ropes]; im = sheet.draw(eyes[n // 2].V, figs, ropes, np.concatenate(holes) if holes else None)
        lit = more.get("light") or lamp(e, *s.get("lamp", ())); im = look(sheet, im, e, [p for p in pulls if box[0] - 200 < p[0] < box[2] + 200 and box[1] - 200 < p[1] < box[3] + 200], more.get("swell"), 1.5 if small == 1 else 1., lit); keep(im * more.get("bright", 1.), where, name, k, only, s.get("gain", 2.1))


def keep(im, where, name, k, only=None, gain=2.1):
    im = (develop(im, zlib.crc32(name.encode()) % 9999 + k, gain)[..., ::-1] * 255 + .5).astype(np.uint8); cv2.imwrite(f"{where}/{name}_{k:03d}.jpg" if only is not None else f"{where}/{k:04d}.jpg", cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA) if only is not None else im, [1, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])


def join(to="out/film.mp4", first=None, last=None, song=None):
    """The film, or from one shot to another of it, with the song under it."""
    song = song or os.path.expanduser("~/Downloads/While-It-Catches/While It Catches, the whole song.mp3"); names = [s["name"] for s in SHOTS]; a, b = names.index(first) if first else 0, names.index(last) if last else len(SHOTS) - 1; t0 = SHOTS[a]["t"] if first else 0.; t1 = SHOTS[b]["t"] + length(b) + (0 if last else RING)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-ss", str(t0), "-i", song, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-tune", "grain", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-af", f"afade=t=out:st={t1 - t0 - 1.2 if not last else t1 - t0 - .05}:d={1.2 if not last else .05}", "-c:a", "aac", "-b:a", "320k", "-t", str(t1 - t0), "-movflags", "+faststart", to], stdin=subprocess.PIPE); miss = []; black = np.zeros((1080, 1920, 3), np.uint8)
    if not first: p.stdin.write(black.tobytes() * round(SHOTS[0]["t"] * FPS))
    for i in range(a, b + 1):
        n, f = drawings(i)
        for k in range(n):
            im = cv2.imread(f"out/frames/{SHOTS[i]['name']}/{k:04d}.jpg")
            if im is None: miss.append((SHOTS[i]["name"], k)); im = black
            p.stdin.write(im.tobytes() * min(2, f - 2 * k))
    if not last: p.stdin.write(black.tobytes() * round(RING * FPS))
    p.stdin.close(); p.wait(); print("missing", len(miss), miss[:8])
