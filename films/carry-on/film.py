"""Carry-On, the first moving test.   ./blend.sh film.py FROM TO [step] [wide px] [samples]   -> out/frames/0000.png, 24 a second
One belt. Each case comes in from the right, stops, and is carried off to the left; whatever lies loose in it slides when it does."""
import sys, os, math, time, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); X = .190; END = 792; WIDE = 1.52
ease = lambda a, b, f: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1., max(0., (f - a) / (b - a))))
# the belt: it sets off at the first of these and stops at the second, and everything on it goes the same way. He comes in from 0 to 44; she is pushed on behind him, and there is nowhere left to stop
RUNS = ((236, 298), (384, 426), (536, 580), (716, 764)); FAR = 1.62; PLACE = dict(him=0, her=0, trunk=1, small=2, half=3); REACH = 128
JOLT = dict(him=(44, 106, 239), her=(106, 239), trunk=(298, 387), small=(426, 539), half=(580, 719))
def gone(f): return FAR * sum((lambda u: u * u / (u * u + (1 - u) ** 1.45))(min(1., max(0., (f - a) / (b - a)))) for a, b in RUNS)
def where(n, f):
    late = dict(him=(0, 44), her=(62, 106)).get(n); x = FAR * PLACE[n] - gone(f)
    if late: x += (X if n == "her" else -X) + FAR * (1 - min(1., max(0., (f - late[0]) / (late[1] - late[0])))) ** 1.6
    return x - (.012 * ease(105, 111, f) if n == "him" else 0)
def shake(f, hits, seed, loose):
    """A thing slides on, is stopped by its neighbours, and comes most of the way back"""
    g = np.random.default_rng(seed); d = np.zeros(3)
    for k, h in enumerate(hits):
        u = (f - h) / 24.; a, b, w = g.uniform(.6, 1.2), g.uniform(-.5, .5), g.uniform(17, 27)
        if u > 0: s = math.exp(-5.5 * u) * math.sin(w * u); d += loose * np.array([-.0062 * a * s, .0030 * b * s, .050 * b * s])
    return d


def drawn(f):
    """Everything that moves is drawn 24 times a second, everything that waits 12"""
    return f % 2 == 0 or f < 66 or any(a - 2 <= f <= b + 22 for a, b in RUNS) or 62 <= f <= 200


def main(lo, hi, step=1, w=1920, samples=8, still=None):
    import bpy, xray, things as t, pack, develop, cloth, cv2
    cv2.setNumThreads(3)
    S = xray.start(w, w * 9 // 16, samples); xray.camera((0, 0, 3.4), wide=WIDE); gpu(S); G = {}; SH = {}; K = {}
    def group(n, fn): i, j = len(pack.LOOSE), len(t.TICK); fn(n); G[n].update(loose=pack.LOOSE[i:], tick=t.TICK[j:])
    def case(n, shell, *things):
        with t.held(n) as e:
            with t.held("shell", who="belt2" if n == "her" else "belt"): shell()
            for q in things: q()
        G.setdefault(n, {})["o"] = e
    group("him", lambda n: case(n, t.old_case, lambda: pack.his(keep=SH.setdefault(n, {})))); group("her", lambda n: case(n, t.new_case, lambda: pack.hers(keep=SH.setdefault(n, {}))))
    if hi > 236: group("trunk", lambda n: case(n, t.trunk, lambda: pack.his(-X, shared=True), lambda: pack.hers(X, keep=SH.setdefault(n, {}), shared=True)))
    if hi > 384: group("small", lambda n: case(n, t.trunk, lambda: pack.his(-X, shared=True), lambda: pack.hers(X, keep=SH.setdefault(n, {}), shared="child"), pack.theirs))
    if hi > 536:
        def alone():
            with t.held("what is left", X, who="hers"): pack.item(lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.6); pack.item(lambda: t.hairpins(1), .150, -.262, .05, 12, loose=1.7)
        group("half", lambda n: case(n, t.trunk, lambda: pack.his(-X, shared=True), alone))
    arm = cloth.Arm(); hits = JOLT; os.makedirs(HERE + "/out/frames", exist_ok=True)
    was = L = None
    for f in ([still] if still is not None else range(lo, hi, step)):
        out = f"{HERE}/out/frames/{f:04d}.png" if still is None else f"{HERE}/out/still_{f:04d}.png"
        if still is None and (os.path.exists(out) or not drawn(f)): continue
        t0 = time.time(); px = w / WIDE; at_ = {}; now = []
        for n, g in G.items():
            x = where(n, f); at_[n] = (x, where(n, f + .22) - where(n, f - .22)); o = g["o"]; o.location = (x, (.004 if n == "her" else -.004) if n in ("him", "her") else -.004, .13 if n == "her" else 0); s = shake(f, hits[n], len(n), .55); o.rotation_euler[2] = math.radians(dict(him=1.2, her=-2.2, trunk=-.5, small=.6, half=-.4)[n]) + s[2] * .35; show = abs(x) < 1.35
            for c in o.children_recursive: c.hide_render = not show
            if not show: continue
            now += [n, *o.location, o.rotation_euler[2]]
            for i, (e, p, r, k) in enumerate(g["loose"]): d = shake(f, hits[n], i + 7 * len(n), k); e.location = (p[0] + d[0], p[1] + d[1], p[2]); e.rotation_euler[2] = r + d[2]; now += [*d]
            beat = f / 6.; sec = (math.floor(beat) + min(1., (beat % 1) * 5)) * math.tau / 60 * 1.5
            if n == "half": sec = min(sec, 640 / 6 * math.tau / 60 * 1.5)  # and there it stops
            now += [sec]
            for e, v in g["tick"]: e.rotation_euler[2] = e.get("was", e.rotation_euler[2]) if "was" in e else e.rotation_euler[2]; e["was"] = e.rotation_euler[2] if "was" not in e else e["was"]; e.rotation_euler[2] = e["was"] + v * sec
            q = SH.get(n, {})
            if "skirt" in q:
                A = q["K"].copy(); v = np.linspace(0, 1, A.shape[1])[None, :, None]; sway = sum(.030 * math.exp(-2.3 * u) * math.sin(8.5 * u) for u in [(f - h) / 24. for h in hits[n]] if u > 0) - (.010 * ease(REACH + 20, REACH + 50, f) * (1 - ease(REACH + 55, REACH + 90, f)) if n == "her" else 0); now += [sway]; A[..., 0] -= sway * v ** 1.6 + sway * .25 * np.sin(9 * A[..., 0] / .2 + 5 * v) * v ** 2; q["skirt"].data.vertices.foreach_set("co", A.ravel().astype(np.float32)); q["skirt"].data.update()
            if n == "him": now += [min(max(f, REACH), REACH + 90), *(math.exp(-3 * u) * math.sin(11 * u) for u in [(f - h) / 24. for h in hits[n][:2]] if u > 0)]; A = arm.at(f - REACH + 1.8 * sum(math.exp(-4 * u) * math.sin(15 * u) for u in [(f - h) / 24. for h in hits[n][:2]] if u > 0) if f >= REACH else 7 * max(0, sum(math.exp(-3 * u) * math.sin(11 * u) for u in [(f - h) / 24. for h in hits[n][:2]] if u > 0))); q["arm"].data.vertices.foreach_set("co", A.ravel()); q["arm"].data.update(); q["cuff"].location = np.array([0, 0, .03]) + t.on(A, 0, .45, .955)
        tmp = f"{HERE}/out/tmp_{os.getpid()}.exr"; now = [q if isinstance(q, str) else round(float(q), 5) for q in now]
        if now != was: xray.shoot(tmp); L = develop.read(tmp); os.remove(tmp)  # when nothing has moved only the grain is new
        was, held = now, now == was; a, b = at_["him"], at_["her"]
        cv2.imwrite(out, develop.show(develop.develop(L, (a[0] * px, b[0] * px), k=f // 2, smear=(a[1] * px, b[1] * px)))); print(f"frame {f} {time.time() - t0:.1f}s{' same' if held else ''}", flush=True)


def gpu(S):
    """The Mac's graphics chip if there is one"""
    import bpy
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
    if a[0] == "still": main(0, 10 ** 6 if int(a[1]) > 236 else 1, still=int(a[1]), w=int(a[2]) if len(a) > 2 else 1920, samples=int(a[3]) if len(a) > 3 else 8)
    else: main(int(a[0]), int(a[1]), *(int(q) for q in a[2:]))
