"""Tea, moving. China can't bend: everybody rocks, rattles, tips over and breaks. The only things that move freely are the ones painted on the wall."""
import bpy, numpy as np, math, cv2, world as w, puppet as p_, china, wear
from sculpt import Lump, turn, noise
from puppet import key, snap, pop, bounce, pose, dig
from act_party import tennis, tball
WIDE = (1.0, 9.2, 8.28, 12.8925); EV = 0.
SHOTS = [(0, 96, 2, WIDE, 2100), (96, 126, 2, WIDE, 2100), (126, 162, 2, (2.6, 7.6, 9.35, 12.1625), 2100), (162, 182, 2, (3.9, 7.9, 9.55, 11.80), 2100), (182, 210, 2, WIDE, 2100)]
BALL = [(32, 6.28, 13.3), (36, 6.16, 12.12), (48, 3.42, 11.62), (62, 4.75, 9.88), (76, 6.02, 9.88), (84, 6.05, 8.0)]; CUP = [(48, 3.12, 11.50), (66, 5.05, 9.66), (74, 5.32, 9.66), (79, 5.40, 9.66)]; CAT = np.array((3.72, .35, china.Z0 + .57))
def ball(f): return bounce(f, *BALL, g=.009 if f < 48 else .03)  # it does not hang about up there
def dog(f):
    if f < 96: return None
    d = float(key(f, (96, 0.), (118, 1.))); X = 6.15; b = .05 * math.sin(f * math.pi / 12) * (118 < f < 140); yaw = float(snap(f, (0, -24.), (128, -154.), (164, -88.), n=5)); hx = float(snap(f, (0, X + .02), (118, X + .5), (128, X - .62), (136, X - .98), (144, X - .80), (164, X - .1), n=5)); hz = 12.45 - 1.62 * d + b; roll = float(snap(f, (0, 88.), (116, -4.), (136, 6.), (144, -10.), (164, 8.), n=5)); neck = 12.55 - 1.5 * d + b
    if f >= 186: roll = float(key(f, (186, 8.), (192, 92.))); yaw = float(key(f, (186, -88.), (192, -40.))); hx = float(key(f, (186, X - .1), (196, 6.05))); hz = float(key(f, (186, 10.85), (192, 10.95), (199, 9.9), (210, 7.9))); neck = max(8.6, hz + .55)
    sad = 164 <= f < 188; paws = dig(f, (X - .05, 11.7 - .45 * d), y=-.70) if f < 118 else (tuple(snap(f, (0, (5.55, -.78, 9.98)), (172, (5.42, -.72, 9.98)), n=4)), (6.85, -.75, 9.96)) if f < 188 else dig(f, (6.05, 9.75), y=-.72)
    return pose(top=13.3, neck=neck, head=(hx, -.48 if f >= 116 else -.2, hz), yaw=yaw, roll=roll, s=.88, y=.26, jaw=4 if sad or f < 118 or f >= 186 else 13, tongue=0. if sad or f < 120 or f > 184 else .7, ears=(180, 200) if f < 116 or f >= 192 else (float(snap(f, (0, 180), (117, 0), (144, 26), (164, -6))), float(snap(f, (0, 200), (117, 6), (144, 34), (164, 6)))), paws=paws, eyes="sad" if sad else "R" if f < 128 or f >= 188 else "L", brow=.05 if sad else 0.)


def solid(L, h, M, group=None, bake=None):
    out = []
    for n, (V, F) in L.solid(h).items(): out.append(w.mesh("dog_" + n, V, F, M[n], uv2=bake(V) if bake else np.zeros((len(V), 3))))
    return out
class Dog:
    """stiff pieces: a head, a jaw, two ears, two paws, and as many beads as his neck needs"""
    def __init__(D, M, seg=.36, n=13, h=.0085):
        D.M = M = {"coat": M["coat"], "coat2": china.glaze("ear", colour="#16298c"), "tan": M["white"], "nose": M["ink"], "white": M["white"], "black": M["ink"], "mouth": M["ink"], "pink": M["blush"], "gold": M["gold"]}; D.seg = seg; fur = lambda V: np.c_[np.arctan2(V[:, 1], V[:, 2]) / (2 * math.pi) * .8 + .75, V[:, 0] * .30, V[:, 0] * 0]
        def lump(name, fn): L = Lump(); fn(L); w.GROUP[0] = name; solid(L, h, M, bake=fur); w.GROUP[0] = None; return w.handle(name)
        D.skull = lump("d_skull", lambda L: p_.skull(L)); D.eyes = {}
        for k, (lk, lid, br, mir) in dict(R=((.93, -.52, .10), 0., 0., False), L=((.93, -.52, .02), 0., 0., True), sad=((.95, -.10, .34), .42, .10, False)).items():
            def fn(L, lk=lk, lid=lid, br=br, mir=mir):
                p_.eyes(L, lk, lid, br, mir)
                for y, r, x in p_.EYE: y = -y if mir else y; L.ring("black", (x, y, .33), (.75, -.6 if not mir else .6, .15), r * .93, .017, k=0)
            D.eyes[k] = lump("d_eyes" + k, fn)
        D.jaw = [lump("d_jaw0", lambda L: p_.chin(L, 0.)), lump("d_jaw1", lambda L: p_.chin(L, .7))]; D.ears = [lump("d_ear0", lambda L: p_.flap(L, -1)), lump("d_ear1", lambda L: p_.flap(L, 1))]; D.feet = [lump(f"d_foot{i}", lambda L: p_.foot(L)) for i in (0, 1)]; D.beads = []; D.limbs = []
        def bead(name, r, l, k, rim=.012):
            w.GROUP[0] = name; o = china.pot([(.001, 0), (r * .62, .005), (r * .90, .03), (r * .985, l * .22), (r, l * .5), (r * .985, l * .78), (r * .90, l - .03), (r * .62, l - .005), (.001, l)], M["coat"], (0, 0, 0), 84); a = o.data.attributes["uv2"].data; q = np.zeros(len(a) * 3, np.float32); a.foreach_get("vector", q); q = q.reshape(-1, 3); q[:, 1] = q[:, 1] * l * .55 + k * l * .55; a.foreach_set("vector", q.ravel()); [china.hoop(r * .93, z, (0, 0, 0), rim, M["gold"]) for z in (.035, l - .035)]; w.GROUP[0] = None; return w.handle(name)
        for i in range(n): D.beads.append(bead(f"d_bead{i}", float(np.interp(i, [0, 1, 2, 3], [.47, .53, .575, .595])), seg * 1.10, i, .014))
        for i in (0, 1): D.limbs.append([bead(f"d_up{i}", .235, .56, i + .3, .010), bead(f"d_low{i}", .175, .56, i + .7, .010)])
    def show(D, p):
        no = lambda o, v: [setattr(c, "hide_render", not v) for c in o.children]
        all_ = [D.skull, *D.eyes.values(), *D.jaw, *D.ears, *D.feet, *D.beads, *D.limbs[0], *D.limbs[1]]
        if p is None: [no(o, False) for o in all_]; return
        [no(o, True) for o in all_]; R = p_.frame(p); s = p["s"]; H = np.asarray(p["head"], float); wear.put(D.skull, H, R, s); left = abs(((p["yaw"] + 180) % 360) - 180) > 90; [no(o, k == p.get("eyes", "R")) for k, o in D.eyes.items()]; [wear.put(o, H, R, s) for o in D.eyes.values()]; j = R @ np.array((.38, 0, -.24)) * s + H; t = p["tongue"] > .3; no(D.jaw[0], not t); no(D.jaw[1], t); [wear.put(o, j, R @ turn(roll=p["jaw"]), s) for o in D.jaw]
        for i, y in enumerate((-.40, .40)): sg = -1 if left else 1; q = 0 if y * sg < 0 else 1; wear.put(D.ears[q], H + R @ np.array((-.10, y * sg, .30)) * s, turn(yaw=p["yaw"]) @ turn(roll=p["ears"][i]), s)
        P, r = p_.spine(p, 160); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda d: np.array([np.interp(d, g, P[:, i]) for i in range(3)])
        for i, o in enumerate(D.beads):
            e = g[-1] - .02 - i * D.seg; a = e - D.seg * 1.10
            if a < -.3: no(o, False); continue
            A, B = at(max(a, 0)) + (0, 0, max(0, -a)), at(e); wear.put(o, A, p_.aim(B - A)[:, [1, 2, 0]] @ np.eye(3))
        for i in (0, 1):
            if p["paws"][i] is None: [no(o, False) for o in (*D.limbs[i], D.feet[i])]; continue
            a, e, c, d = p_.arm(p, i, P); u, v = np.linalg.norm(e - a), np.linalg.norm(c - e); Q = p_.aim(e - a)[:, [1, 2, 0]]; wear.put(D.limbs[i][0], a, Q @ np.diag((1, 1, u / .56))); Q = p_.aim(c - e)[:, [1, 2, 0]]; wear.put(D.limbs[i][1], e, Q @ np.diag((1, 1, v / .56))); wear.put(D.feet[i], c + d * .10, p_.aim(d + np.array((0, -.35, -.15))))


class Act:
    def __init__(A, S):
        M = A.M = china.build(S, film=True); A.base = china.TILES.a.copy(); n0 = china.Z0; H = w.handle; A.lady = H("lady", (2.55, .55, n0)); A.gent = H("gent", (8.75, .55, n0)); A.cat = H("cat", (.78, .35, n0 + .57)); A.stand = H("stand", (.78, .35, n0)); A.cup = H("cup", (0, 0, 0)); A.stand.location.x = CAT[0]; A.dog = Dog(M); A.felt = tennis(); A.old = []; A.shoe = wear.cup(); A.lids = {k: w.GROUPS[k] for k in ("lidtop", "lidfloor")}; [setattr(o, "hide_render", True) for o in w.GROUPS["table"]]
        lit = bpy.data.collections.new("daylight"); bpy.context.scene.collection.children.link(lit); [lit.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("wall")]; A.lit = lit; w.sun((.42, .72, -.62), 2.3, 9, (1, .95, .87)).light_linking.receiver_collection = lit
        key_ = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA" and o.data.energy == 100); key_.light_linking.receiver_collection = lit; wall = bpy.data.collections.new("wall"); [wall.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("wall")]; k2 = w.lamp((6.2, -3.8, 12.0), (6., 1., 10.4), 100, 1.5, (1, .98, .95)); k2.visible_glossy = False; k2.light_linking.receiver_collection = wall  # or the wall has a white hole in it
        rng = np.random.default_rng(12); A.bits = []; X = 6.2
        def burst(f0, c, n, spread, v, mats, size=(.05, .17), up=0.):
            for i in range(n):
                s = rng.uniform(*size); k = int(rng.integers(3, 6)); a = np.sort(rng.uniform(0, 6.28, k)); p = np.c_[np.cos(a), np.sin(a)] * s; V = np.r_[np.c_[p, np.full(k, .016)], np.c_[p, np.full(k, -.016)]]; o = w.mesh("shard", V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(j, k + j, k + (j + 1) % k, (j + 1) % k) for j in range(k)], mats[i % len(mats)], smooth=False, uv2=np.c_[V[:, 0] * .7 + i * .17, V[:, 1] * .7 + i * .31, V[:, 2] * 0]); lit.objects.link(o); A.bits.append((o, f0 + int(rng.integers(0, 3)), np.asarray(c, float) + rng.normal(0, 1, 3) * spread, np.r_[rng.normal(0, v), rng.normal(-.004, .008), rng.uniform(-.02, v * 1.6) + up], rng.uniform(0, 360, 3), rng.normal(0, 16, 3), s))
        wh, pt, ink = M["white"], M["pot"], M["ink"]; burst(36, (X, .3, 11.95), 40, (.32, .35, .04), .030, (wh, pt)); burst(76, (6.05, .2, 9.6), 26, (.32, .3, .04), .030, (wh, pt), up=.03)
        for k in range(4): burst(98 + 6 * k, (X + .4 * (-1) ** k, .2, 12.0), 12, (.2, .3, .05), .03, (wh, pt))
        burst(158, (3.05, .1, 9.78), 44, (.16, .16, .10), .036, (wh, wh, ink), (.03, .11), .03); burst(200, (6.05, .1, 9.6), 22, (.3, .3, .04), .03, (wh, pt), up=.03)
    def tiles(A, f):
        b = china.TILES; b.a = A.base.copy(); t = f * math.pi / 24
        for i, h in enumerate(china.MILLS):
            x, y = int(h[0]), int(h[1]); b.a[max(0, y - 42):y + 44, max(0, x - 42):x + 42] = 1.; g = h + (0, 40); b.stroke([g + q for q in ((-9, 0), (-6, -40), (6, -40), (9, 0))], 1.4, .15); b.stroke([g + (-38, 0), g + (38, 0)], 1.2, .3)
            for a in np.arange(4) * math.pi / 2 + .5 + t * (1 if i % 2 else 1.3): d = np.array((math.cos(a), math.sin(a))); n = np.array((-d[1], d[0])); b.stroke([h, h + 37 * d], 1.5, .15); b.stroke([h + 10 * d + 4 * n, h + 36 * d + 5 * n], 3.2, .35)
        for i, c in enumerate(china.BOATS):
            x, y = int(c[0]), int(c[1]); b.a[max(0, y - 34):y + 60, max(0, x - 46):x + 47] = 1.; r = .16 * math.sin(t * 2 + i); R = np.array(((math.cos(r), -math.sin(r)), (math.sin(r), math.cos(r)))); g = c + (0, 26 + 3 * math.sin(t * 2 + i + 1)); q = lambda *P: [g + R @ np.array(p) for p in P]; b.stroke(q((-44, 0), (44, 0)), 1.6, .3); b.stroke(q((-36, 0), (-22, 12), (24, 12), (38, 0)), 2, .15); b.stroke(q((0, 0), (0, -56)), 1.4, .15); b.leaf(q((3, -52))[0], 1.25 + r, 46, 13, .4); b.leaf(q((-4, -48))[0], 1.9 + r, 40, 9, .5); [b.stroke(np.c_[c[0] + np.linspace(-40, 40, 20), np.full(20, c[1] + 46 + 7 * e) + 2.5 * np.sin(np.linspace(0, 14, 20) + t * 4 + e)], .7, .4) for e in range(2)]
        a = np.clip(cv2.GaussianBlur(b.a, (0, 0), .8), 0, 1)[..., None]; lo, mid, hi = (np.array(w.rgb(v)) for v in ("#0a1c6e", "#3f6fd0", "#f8f8f4")); c = np.where(a < .5, lo + (mid - lo) * a * 2, mid + (hi - mid) * (a * 2 - 1)); im = bpy.data.images["tiles"]; im.pixels.foreach_set(np.concatenate([c[::-1], np.ones((b.H, b.W, 1))], -1).astype(np.float32).ravel()); im.update()
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); R = math.radians; A.tiles(f // 2 * 2); p = dog(f); up = f * math.pi / 24
        # who is rocking and who is only rattling
        calm = f < 36; jolt = sum(a * math.exp(-(f - t) / d) * math.sin((f - t) * 1.05) for t, a, d in ((48, 11, 12), (76, 4, 8), (102, 5, 9), (108, 5, 9), (114, 5, 9), (120, 4, 9), (158, 6, 10), (196, 7, 12)) if f >= t); buzz = (.9 if 96 <= f < 124 or f > 186 else 0.) * math.sin(f * 2.9)
        A.lady.location = (2.42, .55, china.Z0); A.lady.rotation_euler = (0, R(5.0 * math.sin(up) * calm + jolt + buzz - 5 * float(snap(f, (0, 0), (118, 1), (164, 2)))), R(10 * math.sin(up * .5) * calm)); g = float(snap(f, (0, 0.), (50, .3), (118, .8), (160, 1.8))); A.gent.location = (8.22, .55, china.Z0 + .10 * abs(math.sin(up * 2)) * (f > 160)); A.gent.rotation_euler = (0, R(-4.5 * math.sin(up) * calm + .7 * jolt - buzz + 4 * g), 0)
        # her cup, once round the room
        if f < 48: a = R(5 * math.sin(up) * calm); A.cup.location = (3.12 + 1.9 * math.sin(a), .08, 11.50 - .03 * abs(math.sin(a))); A.cup.rotation_euler = (0, a, 0)
        elif f < 79: x, z, _ = bounce(f, *CUP); t = (f - 48) / 18.; A.cup.location = (x, .08 - .62 * min(1, t), z + (.12 if f < 66 else 0)); A.cup.rotation_euler = (0, R(360 * 2 * min(1, t) + (16 * math.sin((f - 66) * 1.3) if f >= 66 else 0)), 0)
        else: q = 13 * math.exp(-(f - 79) / 9.); A.cup.location = (5.40, -.54, 9.66); A.cup.rotation_euler = (R(q * math.sin(f * 1.6)), R(q * math.cos(f * 1.6)), 0)
        # the cat, who never did anybody any harm
        t = np.clip((f - 142) / 9., 0, 1); fall = max(0, f - 151); A.cat.location = (CAT[0] - .24 * (f >= 151) - .05 * fall, CAT[1] - .03 * fall, CAT[2] - .016 * fall ** 2); A.cat.rotation_euler = (0, R(-88 * t ** 2.2 - 9 * fall + (2.5 * math.sin(f * 2.4) if 132 <= f < 142 else 0) + jolt * .5 * (f < 130)), 0); [setattr(o, "hide_render", f >= 158) for o in w.GROUPS["cat"]]
        [setattr(o, "hide_render", f >= 36) for o in A.lids["lidtop"]]; [setattr(o, "hide_render", f >= 76) for o in A.lids["lidfloor"]]
        for o, t0, c, v, a0, sp, s in A.bits:
            t = f - t0; o.hide_render = bool(t < 0)
            if t < 0: continue
            z = c[2] + v[2] * t - .0048 * t * t; x = c[0] + v[0] * t; fl = china.Z0 + s * .3; land = z < fl and (abs(x - 6.05) > .62 or f < 76)
            if land: T = (v[2] + math.sqrt(max(0, v[2] ** 2 + 4 * .0048 * (c[2] - fl)))) / (2 * .0048) if c[2] > fl else 0; x = c[0] + v[0] * T; z = china.Z0 + .02; t = T; o.rotation_euler = (R(a0[0] % 14), R(a0[1] % 14), R(a0[2] + sp[2] * T)); o.location = (x, c[1] + v[1] * T, z)
            else: o.location = (x, c[1] + v[1] * t, z); o.rotation_euler = [R(a0[i] + sp[i] * t) for i in range(3)]; o.hide_render = bool(z < 8.0)
        A.dog.show(p); on = f >= 176; [setattr(o, "hide_render", not on) for o in A.shoe.children]; [setattr(o, "hide_render", on) for o in w.GROUPS["cup"]]
        if p:
            wear.scarf(p, f, (0, 0, .9) if f < 116 or f >= 190 else (0, 0, 0), .8)
            if on: wear.shod(A.shoe, p, 0)
        if 34 <= f < 84: x, z, sq = ball(f); tball(A.felt, (x, -.62, z), f, sq)
        A.old = [o for o in bpy.data.objects if o not in before]; [A.lit.objects.link(o) for o in A.old if o.type in ("MESH", "CURVES")]
