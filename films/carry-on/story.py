"""Carry-On, the whole of it.   ./blend.sh story.py FROM TO [step] [wide px] [samples]   -> out/frames/0000.png, 24 a second      ./blend.sh story.py still F [wide px] [samples]   -> out/still_F.png
One belt, seen from above, and nobody. Everything is one colour until his sleeve finds her; what is pink is where something of his and something of hers are in the same place."""
import sys, os, math, time, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); X = .190; WIDE = 1.52; FAR = 1.62; TO = os.environ.get("TO", "frames")
ease = lambda a, b, f: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1., max(0., (f - a) / (b - a))))
go = lambda a, b, f: (lambda u: u * u / (u * u + (1 - u) ** 1.45))(min(1., max(0., (f - a) / (b - a))))
# ---- when things happen, in pictures
RISE, ROUND, CLOSE, ABOVE, HOME, YEARS = 440, 640, 820, 910, 1010, 1104; END = 2304
FIRST = ((-34, 40), (104, 142), (186, 226)); THEN = ((1104, 1130), (1158, 1184), (1214, 1240), (1272, 1304), (1416, 1462), (1534, 1596), (1700, 1764)); GO = (1968, 2300)
HER = (246, 288); REACH = 308; TOUCH = REACH + 36; PART = (1344, 1392); STOP = 1640; DROP = 1652; LAST = 1790; AGAIN = LAST + 36; WAKE = 1862
#        what       place on its belt, and when it is knocked
CASES = dict(cello=(1, 0), ducks=(2, 0), him=(3, -X), her=(3, X), beach=(0, 0), house=(1, 0), small=(2, 0), school=(3, 0), pair=(4, -.262), child=(4, .492), old=(5, 0), alone=(6, 0), last=(7, 0)); EARLY = ("cello", "ducks", "him", "her"); TILT = dict(cello=.4, ducks=-1.4, him=1.2, her=-2.2, house=.5, small=.6, school=-.5, pair=.4, child=-1.6, old=-.3, alone=.4, last=-.3)
def where(n, f):
    """How far along (x) and how far up (y) a case is"""
    k, x = CASES[n]; y = 0.
    if n == "her": x += FAR * (1 - go(*HER, f)) + (3 - 3) * FAR
    elif n in EARLY: x += FAR * (k - sum(go(a, b, f) for a, b in FIRST)) - (.012 * ease(HER[1] - 1, HER[1] + 5, f) if n == "him" else 0)
    else: x += FAR * (k - sum(go(a, b, f) for a, b in THEN))
    if n == "child": u = max(0., f - PART[0]) / 24; y = .42 * u ** 2.2
    if n == "last": u = max(0., f - GO[0]) / 24; y = .36 * u ** 1.8
    return x, y
def hits(n):
    """When it is knocked: where the belt sets off and where it stops with this on it"""
    k = CASES[n][0]
    if n == "her": return (HER[1],)
    R = FIRST if n in EARLY else THEN; k = k - 1; L = [R[k][1]] if 0 <= k < len(R) else []; L += [R[k + 1][0] + 2] if k + 1 < len(R) else []; return tuple(L + ([HER[1]] if n == "him" else []))
def shot(f): return "belt" if f < RISE else "rise" if f < ROUND else "round" if f < CLOSE else "close" if f < ABOVE else "above" if f < HOME else "home" if f < YEARS else "belt" if f < WAKE else "away"
def seen(n, f): return shot(f) in (("belt", "rise") if n in EARLY else ("belt", "home", "away")) and (f < HOME) == (n in EARLY) and abs(where(n, f)[0]) < 1.42 and where(n, f)[1] < (60 if n == "last" else .95)
def drawn(f):
    """Everything that moves is drawn 24 times a second, everything that waits 12"""
    s = shot(f)
    if f % 2 == 0 or s not in ("belt",): return True
    R = (*FIRST, *THEN, HER); return any(a - 1 <= f <= b + 22 for a, b in R) or REACH <= f <= REACH + 110 or f >= LAST or PART[0] <= f <= PART[1] + 12 or DROP <= f <= DROP + 74
def colour(f):
    """Where the colour is: nowhere, then everywhere from her waist out; at the end it goes back in to the empty hanger, and comes back the same way"""
    grow = lambda a: .07 * ease(a, a + 9, f) + 1.5 * ease(a + 4, a + 78, f) ** 1.5; w = (.235, .012)
    if f < RISE: return (*w, grow(TOUCH)) if f < TOUCH + 80 else None
    if DROP - 8 <= f < THEN[-1][0]: return (.222, -.20, 1.5 * (1 - ease(DROP - 8, DROP + 62, f)) ** 1.6)
    if THEN[-1][0] <= f < AGAIN + 80: return (*w, grow(AGAIN))
    return None
# ---- the dance: which moments of it, and how fast (first picture, how fast), straight through, leaving out where he goes down on one knee under her skirt (205 to 310). They begin apart, as far as the two cases are, and walk up to each other
DANCE = dict(rise=(50, 1.), round=(316, .8), close=(484, .58), above=(570, .8), home=(650, .4), away=(46, .36)); SMALL = .40


def shake(f, at, seed, loose):
    """A thing slides on, is stopped by its neighbours, and comes most of the way back"""
    g = np.random.default_rng(seed); d = np.zeros(3)
    for h in at:
        u = (f - h) / 24.; a, b, w = g.uniform(.6, 1.2), g.uniform(-.5, .5), g.uniform(17, 27)
        if 0 < u < 1.4: s = math.exp(-5.5 * u) * math.sin(w * u); d += loose * np.array([-.0062 * a * s, .0030 * b * s, .050 * b * s])
    return d


class Case:
    """One case and everything in it"""
    def __init__(s, n):
        import things as t, pack, years as y, cloth
        s.n, s.keep, i, j = n, {}, len(pack.LOOSE), len(t.TICK); shared = lambda x: None
        with t.held(n) as s.o:
            if n == "cello": y.musician()
            elif n == "ducks": y.duck_case()
            elif n == "child": y.leaving()
            elif n == "house": y.house()
            else:
                with t.held("shell", who="belt2" if n == "her" else "belt"): (t.old_case if n == "him" else t.new_case if n == "her" else t.trunk)()
                if n == "him": pack.his(keep=s.keep)
                elif n == "her": pack.hers(keep=s.keep)
                elif n == "beach": y.beach(s.keep)
                elif n == "small": pack.his(-X, shared=True); pack.hers(X, keep=s.keep, shared="child"); pack.theirs()
                elif n == "school": y.school(s.keep)
                elif n == "pair": pack.his(-X, shared=True); pack.hers(X, keep=s.keep, shared=True)
                elif n == "old": y.old_age(s.keep)
                elif n == "alone": pack.his(-X, keep=s.keep, shared=True); y.nothing_of_hers()
                elif n == "last": y.last(s.keep)
        s.loose, s.tick, s.arm, s.a = pack.LOOSE[i:], t.TICK[j:], cloth.Arm() if "arm" in s.keep and n in ("him", "alone", "last") else None, {}; every = s.o.children_recursive; s.all = [c for c in every if c.type == "MESH"]
        s.cloth = {k: next(c for c in every if c.name.split(".")[0] == k) for k in ("shirt", "dress") if any(c.name.split(".")[0] == k for c in every)}; own = {c for e in s.cloth.values() for c in e.children_recursive} | {c for e, *_ in s.loose for c in e.children_recursive}; s.rest = [c for c in s.all if c not in own]; s.was = {k: e.location.copy() for k, e in s.cloth.items()}; s.wasloose = {}
    def there(s, what, a):
        """How much of something there is, 0 to 1"""
        key = id(what)
        if s.a.get(key) == a: return
        s.a[key] = a
        for c in what if isinstance(what, list) else what.children_recursive:
            if c.type == "MESH": c.color = (1, 1, 1, float(a)); c.hide_render = bool(a < .004)
    def at(s, f, now):
        n = s.n; x, y = where(n, f); h = hits(n); s.o.location = (x, y + (.004 if n == "her" else -.004), .13 if n == "her" else 0); d = shake(f, h, len(n), .55); s.o.rotation_euler[2] = math.radians(TILT.get(n, 0)) + d[2] * .35; now += [n, x, y, d[2]]
        for i, (e, p, r, k) in enumerate(s.loose): d = shake(f, h, i + 7 * len(n), k); e.location = (p[0] + d[0], p[1] + d[1], p[2]); e.rotation_euler[2] = r + d[2]; now += [*d]
        beat = f / 6.; sec = (math.floor(beat) + min(1., (beat % 1) * 5)) * math.tau / 60 * 1.5; end = STOP / 6 * math.tau / 60 * 1.5; sec = min(sec, end) if n == "alone" else end + max(0, math.floor((f - AGAIN) / 6) * math.tau / 40) if n == "last" else sec; now += [sec]
        for e, v in s.tick:
            if "was" not in e: e["was"] = e.rotation_euler[2]
            e.rotation_euler[2] = e["was"] + v * sec
        T = [(f - q) / 24. for q in h if f > q]; reach = dict(him=REACH, last=LAST).get(n)
        if "skirt" in s.keep:
            A = s.keep["K"].copy(); v = np.linspace(0, 1, A.shape[1])[None, :, None]; r = dict(her=REACH, last=LAST).get(n); sway = sum(.030 * math.exp(-2.3 * u) * math.sin(8.5 * u) for u in T) - (.010 * ease(r + 20, r + 50, f) * (1 - ease(r + 55, r + 90, f)) if r else 0); now += [sway]; A[..., 0] -= sway * v ** 1.6 + sway * .25 * np.sin(9 * A[..., 0] / .2 + 5 * v) * v ** 2; me = s.keep["skirt"].data; me.vertices.foreach_set("co", A.ravel().astype(np.float32)); me.update()
        if s.arm:
            j = sum(math.exp(-4 * u) * math.sin(15 * u) for u in T); k = 72 - 1.9 * max(0, f - DROP) if n == "alone" else f - reach; k = max(k, 0) + (1.8 * j if k > 0 else 7 * max(0, sum(math.exp(-3 * u) * math.sin(11 * u) for u in T))); now += [min(k, 150)]; A = s.arm.at(k); me = s.keep["arm"].data; me.vertices.foreach_set("co", A.ravel()); me.update(); import things as t; s.keep["cuff"].location = np.array([0, 0, .03]) + t.on(A, 0, .45, .955)
    def empty(s, u, about):
        """u 0: packed. u 1: all of it has lifted, drifted off and gone, nearest first; only the two of them are left"""
        s.there(s.rest, 1 - ease(.05, .75, u))
        for e, p, r, k in s.loose:
            q = np.array([p[0] + (e.parent.location.x if e.parent else 0), p[1]]) - about; d = np.hypot(*q); w = ease(.30 * min(1, d / .5), .30 * min(1, d / .5) + .62, u); q = q / (d + .05); e.location.x += .16 * w * q[0]; e.location.y += .16 * w * q[1] + .02 * w; e.rotation_euler[2] += .5 * w * math.sin(7 * p[0] + 11 * p[1]); s.there(e, 1 - w)
    def two(s, u):
        """u 0: the shirt and the dress as they were packed. u 1: they have moved together and are not there any more"""
        for k, e in s.cloth.items(): e.location = s.was[k]; e.location.x += (.03 if k == "shirt" else -.03) * ease(0, 1, u); s.there(e, 1 - ease(.35, 1, u))


class Dancers:
    def __init__(s):
        import ghost
        s.g = ghost.Pair(os.environ.get("TAKE", "01")); s.o = s.g.o; s.all = [c for c in s.o.children_recursive if c.type == "MESH"]; s.a = 1.; P = [s.g.h["P"], s.g.w["P"]]; from scipy.ndimage import gaussian_filter1d as gf; s.C = gf((P[0][:, 0] + P[1][:, 0]) / 2, 16, axis=0); s.floor = float(np.percentile(np.minimum(P[0][..., 1].min(1), P[1][..., 1].min(1)), 5)) - .05; s.P = P; s.J = s.g.J
    def there(s, a):
        if a != s.a:
            s.a = a
            for c in s.all: c.color = (1, 1, 1, float(a)); c.hide_render = bool(a < .004)
    def pose(s, k): k = float(np.clip(k, 0, len(s.C) - 1.01)); s.g.at(k); i = int(k); s.c = s.C[i] * (1 - k + i) + s.C[i + 1] * (k - i); return s.c
    def joint(s, who, j, k, soft=10):
        from scipy.ndimage import gaussian_filter1d as gf; q = s.__dict__.setdefault("Q", {}).setdefault((who, j), gf(s.P[who == "hers"][:, s.J[who].index(j)], soft, axis=0)); i = int(np.clip(k, 0, len(q) - 2)); return q[i] * (1 - k + i) + q[i + 1] * (k - i)
def moment(name, f, start):
    k, v = DANCE[name]; return k + v * (f - start)


def rollers():
    """What it all runs on, only seen when we look along it, and only as far as there is light"""
    from things import rod, M, held
    with held("rollers", who="belt2") as o:
        L = lambda y, m: m.__setitem__("y", float(y))
        for y in np.arange(-5.2, 44, .17): L(y, rod([(-.66, y, -.055), (.66, y, -.055)], .0085, M("met", .16, .35), 10, cap=False)); L(y, rod([(-.70, y, -.055), (.70, y, -.055)], .0020, M("met", .42), 6)); [L(y, rod([(x, y - .085, -.055), (x, y + .085, -.055)], .0075, M("met", .34, .8), 10, cap=False)) for x in (-.70, .70)]
    return o


def main(lo, hi, step=1, w=1920, samples=3, still=None):
    import bpy, xray, things as t, develop, cv2
    from mathutils import Matrix, Vector
    cv2.setNumThreads(3); S = xray.start(w, w * 9 // 16, samples); eye = xray.camera((0, 0, 3.4), wide=WIDE); long_ = eye.data.lens; gpu(S); F = [still] if still is not None else [f for f in range(lo, hi, step) if (drawn(f) or step > 1) and not os.path.exists(f"{HERE}/out/{TO}/{f:04d}.png")]; os.makedirs(f"{HERE}/out/{TO}", exist_ok=True)
    if not F: return
    if still is None and step == 1 and shot(lo) != "belt": F = [f for j, k in ((0, 8), (4, 8), (2, 4), (1, 2)) for f in F if f % k == j]  # every eighth first, then what lies between, so it can be looked at early
    C = {n: Case(n) for n in CASES if any(seen(n, f) for f in F)}; D = Dancers() if any(shot(f) != "belt" for f in F) else None; R = rollers() if any(shot(f) == "away" for f in F) else None; was = L = None
    for f in F:
        out = f"{HERE}/out/{TO}/{f:04d}.png" if still is None else f"{HERE}/out/still_{f:04d}.png"; t0 = time.time(); s = shot(f); now = [s]; roll = smear = (0., 0.); px = w / WIDE
        for n, c in C.items():
            on = seen(n, f)
            if on != getattr(c, "on", None): c.on = on; c.o.hide_render = not on; [setattr(m, "hide_render", not on or m.color[3] < .004) for m in c.all]
            if on: c.at(f, now)
        if s == "belt":
            xs = [(where(n, f)[0], where(n, f + .22)[0] - where(n, f - .22)[0]) for n in (("him", "her") if f < RISE else ("beach", "beach"))]; roll = tuple(a * px for a, _ in xs); smear = tuple(b * px for _, b in xs); D and D.there(0)
        else:
            if s == "rise": q = f - RISE - 44; k = DANCE[s][0] + (0 if q < 0 else q * q / 48 if q < 24 else q - 12)
            elif s == "away": q = f - WAKE - 8; k = DANCE[s][0] + DANCE[s][1] * (0 if q < 0 else q * q / 96 if q < 48 else q - 24)
            else: k = moment(s, f, dict(close=CLOSE, above=ABOVE, round=ROUND, home=HOME)[s])
            c = D.pose(k); now += [k, f]
        if s in ("rise", "home", "away"):
            u = f - dict(rise=RISE, home=HOME, away=WAKE)[s]; q = C.get("her" if s == "rise" else "beach" if s == "home" else "last"); lie = Matrix.Translation((0, 0, .10)) @ Matrix.Scale(SMALL, 4) @ Matrix.Translation((-c[0], -D.floor - .95, -c[2])); D.o.matrix_local = lie
            if s == "rise": v = u / 70; [e.empty(v, np.array([.05, 0])) for e in C.values() if e.on]; [e.two((u - 34) / 40) for e in C.values() if e.on]; D.there(ease(44, 78, u)); [now.append(v)]
            if s == "home": v = 1 - (u - 26) / 60; [e.empty(v, np.array([.05, 0])) for e in C.values() if e.on]; [e.two(1 - (u - 14) / 40) for e in C.values() if e.on]; D.there(1 - ease(16, 48, u))
            if s == "away":
                q.two(ease(0, 44, u)); D.there(ease(6, 44, u)); v = ease(30, 200, u); a = math.radians(77) * v; y = where("last", f)[1]
                for m in R.children: near = float(v * math.exp(-max(0, m["y"]) / 9)); m.color = (1, 1, 1, near); m.hide_render = near < .004
                D.o.matrix_local = Matrix.Translation((0, y - .95 * SMALL * (1 - v) - .02 * v, .10 * (1 - v) + .02 * v)) @ Matrix.Rotation(math.radians(90) * v, 4, "X") @ Matrix.Scale(SMALL, 4) @ Matrix.Translation((-c[0], -D.floor, -c[2])); r = 3.4 + 1.0 * v; at = Vector((0, .05 * v - r * math.sin(a), .36 * v + r * math.cos(a))); z = (at - Vector((0, .05 * v + y, .36 * v))).normalized(); across = Vector((1, 0, 0)); eye.location = at; eye.rotation_euler = Matrix((across, z.cross(across), z)).transposed().to_euler(); eye.data.lens = long_  # we stay where we are and watch them go
            else: xray.aim(eye, (0, 0, 3.4), (0, 0, 0)); eye.data.lens = long_
        elif s != "belt":
            D.there(1.); D.o.matrix_local = Matrix.Translation((-c[0], -D.floor, -c[2])); off = np.array([c[0], D.floor, c[2]]); wide, at, look, tilt = view(s, f, D, k, off); d = np.linalg.norm(np.subtract(at, look)); xray.aim(eye, at, look, tilt); eye.data.lens = 36 * d / wide
        else: xray.aim(eye, (0, 0, 3.4), (0, 0, 0)); eye.data.lens = long_
        tmp = f"{HERE}/out/tmp_{os.getpid()}.exr"; now = [q if isinstance(q, str) else round(float(q), 5) for q in now]
        if now != was: xray.shoot(tmp); L = develop.read(tmp); os.remove(tmp)  # when nothing has moved only the grain is new
        held, was = now == was, now; o = develop.develop(L, roll, k=f // 2, smear=smear, colour=colour(f)); o = o * (1 - ease(END - 44, END - 4, f)) * ease(-14, 8, f); cv2.imwrite(out, develop.show(o)); print(f"frame {f} {s} {time.time() - t0:.1f}s{' same' if held else ''}", flush=True)
def view(s, f, D, k, off):
    """Where we look at the dance from: (how many metres across, from, at, tilt)"""
    if s == "close": u = (f - CLOSE) / (ABOVE - CLOSE); p = D.joint("his", "RightHand", k, 14) - off; a = math.radians(-24 + 30 * u); return 1.25 - .15 * u, (p[0] + 3 * math.sin(a), p[1] + .25, p[2] + 3 * math.cos(a)), tuple(p + [0, .02, 0]), 0
    if s == "above": u = (f - ABOVE) / (HOME - ABOVE); return 2.9 - .3 * u, (0, 5.2, 0), (0, 1., 0), -18 + 36 * u
    u = ease(-50, CLOSE - ROUND + 8, f - ROUND); a = math.radians(-88 + 86 * u); return 4.15 - .65 * u, (5.5 * math.sin(a), 1.35 - .4 * u, 5.5 * math.cos(a)), (0, .93, 0), 0


def gpu(S):
    """The Mac's graphics chip if there is one, and only a little of its memory"""
    import bpy; os.environ.setdefault("CYCLES_CONCURRENT_STATES_FACTOR", "0.12")
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA"):
            try: p.compute_device_type = kind
            except TypeError: continue
            p.get_devices(); d = [q for q in p.devices if q.type == kind]
            if d: [setattr(q, "use", q.type == kind) for q in p.devices]; S.cycles.device = "GPU"; print("on", d[0].name, flush=True); return
    except Exception as e: print("no graphics chip:", e)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "still": main(0, 0, still=int(a[1]), w=int(a[2]) if len(a) > 2 else 1920, samples=int(a[3]) if len(a) > 3 else 3)
    else: main(int(a[0]), int(a[1]), *(int(q) for q in a[2:]))
