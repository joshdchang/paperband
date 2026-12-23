"""Carry-On, the first moving test.   ./blend.sh film.py FROM TO [step] [wide px] [samples]   -> out/frames/0000.png, 24 a second
One belt. Each case comes in from the right, stops, and is carried off to the left; whatever lies loose in it slides when it does."""
import sys, os, math, time, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); X = .190; END = 792; WIDE = 1.52
ease = lambda a, b, f: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1., max(0., (f - a) / (b - a))))
# the belt: who comes when. (stops at, sets off at); 40 frames to come in, 44 to go
HIM, HER, TRUNK, SMALL, HALF = (44, 236), (106, 236), (300, 384), (424, 536), (578, 716); IN, OUT = 42, 46; FAR = 1.62
JOLT = dict(A=(44, 106, 238), B=(300, 386), C=(424, 538), D=(578, 718)); REACH = (128, 178)
def belt(f, stop, go):
    a = 1 - (lambda u: 1 - (1 - u) ** 1.7)(min(1., max(0., (f - stop + IN) / IN))); b = min(1., max(0., (f - go) / OUT)) ** 1.7; return FAR * (a - b)
def shake(f, hits, seed, loose):
    """A thing slides on, is stopped by its neighbours, and comes most of the way back"""
    g = np.random.default_rng(seed); d = np.zeros(3)
    for k, h in enumerate(hits):
        u = (f - h) / 24.; a, b, w = g.uniform(.6, 1.2), g.uniform(-.5, .5), g.uniform(17, 27)
        if u > 0: s = math.exp(-5.5 * u) * math.sin(w * u); d += loose * np.array([-.0062 * a * s, .0030 * b * s, .050 * b * s])
    return d


def main(lo, hi, step=1, w=1920, samples=8, still=None):
    import bpy, xray, things as t, pack, develop, cv2
    S = xray.start(w, w * 9 // 16, samples); xray.camera((0, 0, 3.4), wide=WIDE); gpu(S); G = {}; SH = {}; K = {}
    def group(n, fn): i, j = len(pack.LOOSE), len(t.TICK); fn(n); G[n].update(loose=pack.LOOSE[i:], tick=t.TICK[j:])
    def case(n, shell, *things):
        with t.held(n) as e:
            with t.held("shell", who="belt"): shell()
            for q in things: q()
        G.setdefault(n, {})["o"] = e
    group("him", lambda n: case(n, t.old_case, lambda: pack.his(keep=SH.setdefault(n, {})))); group("her", lambda n: case(n, t.new_case, lambda: pack.hers(keep=SH.setdefault(n, {}))))
    if hi > 236: group("trunk", lambda n: case(n, t.trunk, lambda: pack.his(-X), lambda: pack.hers(X, keep=SH.setdefault(n, {}))))
    if hi > 384: group("small", lambda n: case(n, t.trunk, lambda: pack.his(-X), lambda: pack.hers(X, keep=SH.setdefault(n, {})), pack.theirs))
    if hi > 536:
        def alone():
            with t.held("what is left", X, who="hers"): pack.item("hanger", lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.6); pack.item("hairpin", lambda: t.hairpins(1), .150, -.262, .05, 12, loose=1.7)
        group("half", lambda n: case(n, t.trunk, lambda: pack.his(-X), alone))
    move = np.load(HERE + "/out/cloth/reach.npz") if os.path.exists(HERE + "/out/cloth/reach.npz") else None; hits = dict(him=JOLT["A"], her=JOLT["A"][1:], trunk=JOLT["B"], small=JOLT["C"], half=JOLT["D"]); when = dict(him=HIM, her=HER, trunk=TRUNK, small=SMALL, half=HALF); os.makedirs(HERE + "/out/frames", exist_ok=True)
    for f in ([still] if still is not None else range(lo, hi, step)):
        out = f"{HERE}/out/frames/{f:04d}.png" if still is None else f"{HERE}/out/still_{f:04d}.png"
        if still is None and os.path.exists(out): continue
        t0 = time.time(); px = w / WIDE; at_ = {}
        for n, g in G.items():
            pos = lambda q: belt(q, *when[n]) + ((X if n == "her" else -X) if n in ("him", "her") else 0) - (.012 * ease(105, 112, q) if n == "him" else 0); x = pos(f); at_[n] = (x, pos(f + .25) - pos(f - .25)); o = g["o"]; o.location = (x, (.004 if n == "her" else -.004) if n in ("him", "her") else -.004, .13 if n == "her" else 0); s = shake(f, hits[n], len(n), .55); o.rotation_euler[2] = math.radians(dict(him=1.2, her=-2.2, trunk=-.5, small=.6, half=-.4)[n]) + s[2] * .35; show = abs(x) < 1.35
            for c in o.children_recursive: c.hide_render = not show
            if not show: continue
            for i, (e, p, r, k) in enumerate(g["loose"]): d = shake(f, hits[n], i + 7 * len(n), k); e.location = (p[0] + d[0], p[1] + d[1], p[2]); e.rotation_euler[2] = r + d[2]
            beat = f / 6.; sec = (math.floor(beat) + min(1., (beat % 1) * 5)) * math.tau / 60 * 1.5
            if n == "half": sec = min(sec, 640 / 6 * math.tau / 60 * 1.5)  # and there it stops
            for e, v in g["tick"]: e.rotation_euler[2] = e.get("was", e.rotation_euler[2]) if "was" in e else e.rotation_euler[2]; e["was"] = e.rotation_euler[2] if "was" not in e else e["was"]; e.rotation_euler[2] = e["was"] + v * sec
            q = SH.get(n, {})
            if "skirt" in q:
                A = q["K"].copy(); v = np.linspace(0, 1, A.shape[1])[None, :, None]; sway = sum(.030 * math.exp(-2.3 * u) * math.sin(8.5 * u) for u in [(f - h) / 24. for h in hits[n]] if u > 0) - (.010 * ease(REACH[0] + 10, REACH[1], f) * (1 - ease(REACH[1], REACH[1] + 40, f)) if n == "her" else 0); A[..., 0] -= sway * v ** 1.6 + sway * .25 * np.sin(9 * A[..., 0] / .2 + 5 * v) * v ** 2; q["skirt"].data.vertices.foreach_set("co", A.ravel().astype(np.float32)); q["skirt"].data.update()
            if n == "him" and move is not None:
                i = int(np.clip(f - REACH[0], 0, len(move["arm"]) - 1))
                for part in ("body", "arm", "arm2"): A = move[part][i]; q[part].data.vertices.foreach_set("co", A.ravel().astype(np.float32)); q[part].data.update()
                q["cuff"].location = np.array([0, 0, .03]) + t.on(move["arm"][i], 0, .45, .955)
        tmp = f"{HERE}/out/tmp_{os.getpid()}.exr"; xray.shoot(tmp); L = develop.read(tmp); os.remove(tmp); a, b = (at_["him"], at_["her"]) if f < 262 else max((at_[n] for n in at_ if n not in ("him", "her")), key=lambda q: -abs(q[0]), default=at_["him"]) and [max((at_[n] for n in at_ if n not in ("him", "her")), key=lambda q: -abs(q[0]))] * 2
        cv2.imwrite(out, develop.show(develop.develop(L, (a[0] * px, b[0] * px), k=f // 2, smear=(a[1] * px, b[1] * px)))); print(f"frame {f} {time.time() - t0:.1f}s", flush=True)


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
