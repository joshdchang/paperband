"""What else goes down the belt: other people's luggage at the beginning, and what the two of them pack as the years go. Metres, seen from above, like things.py."""
import numpy as np, math, bpy, xray, things as t, more as m, maps
from things import at, held, rod, curve, arc, ring, lathe, plate, band, rrect, even, blocks, ball, put, M, STEEL, TAU
from more import real, cord, helix
from pack import item
WOODY = ("org", .26, None, "wood")


def face(O, z, tex, mm, w, h, back=False):
    """A flat shape with its picture of how thick it is, front or back half"""
    from ghost import stuff
    O = np.asarray(O, float); u = (O[:, 0] / w + .5) / 2 + (.5 if back else 0); return put(np.c_[O, np.full(len(O), z)], [tuple(range(len(O)))], stuff(tex, mm), np.stack([u, O[:, 1] / h + .5], 1), tex, smooth=False)
def strip(P, w, z0, z1, m_):
    """A ribbon standing on its edge along a path"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1) * w / 2; return plate(np.r_[P + N, (P - N)[::-1]], z0, z1, m_, smooth=False)
def coil(r, n=6, w=.0006, turn=.3):
    """A spare string, in its loops"""
    g = np.random.default_rng(int(r * 1e5)); q = np.linspace(0, TAU * n, 60 * n); R = r * (1 + .012 * np.sin(q * 1.03 + 1) + .010 * np.sin(q * .37)); rod(np.stack([R * np.cos(q) + .0012 * np.sin(q * .21), R * np.sin(q) + .0012 * np.cos(q * .27), .0004 * q], 1), w, M("met", 4.), 5); a = np.linspace(0, TAU * 2.4, 50); rod(np.stack([r + .0022 * np.cos(a), a * .0022, .0022 * np.sin(a)], 1), w, M("met", 4.), 5)


# ---- other people
def cello():
    """A whole one, bridge up and strings on, with its spike pushed in"""
    O = maps.cello_outline(); w = M(*WOODY); eb = M("org", .55); z0, z1 = .02, .135
    face(O, z1 + .004, "cello", 3.6, .46, .78); face(O, z0 - .004, "cello", 3.4, .46, .78, True); band(O, .0019, z0, z1, w)
    I = O * [.982, .989]; band(I, .0055, z0, z0 + .012, w); band(I, .0055, z1 - .012, z1, w)
    plate(rrect(.050, .020, .003) + [0, -.362], z0, z1, w); plate(rrect(.058, .026, .004) + [0, .360], z0, z1, w)
    for s in (-1, 1):
        for P in ([(.176, -.046), (.150, -.026), (.143, -.044), (.172, -.068)], [(.155, .134), (.133, .118), (.136, .146), (.157, .160)]): plate(np.array(P) * [s, 1], z0, z1, w)
    plate([(-.034, .27), (-.027, .27), (-.034, -.27), (-.043, -.27)], z1 - .020, z1, w); rod([(.036, -.026, z0), (.036, -.026, z1)], .0056, w, 20)  # the bar, and the post that is called its soul
    rod([(0, -.385, .078), (0, .02, .078)], .0042, M("met", 2.0, 1.1), 16); rod([(0, -.40, .078), (0, -.372, .078)], [.013, .0105], eb, 24); rod([(0, -.392, .078), (0, -.392, .092)], .0036, STEEL(), 12); rod([(0, .02, .078), (0, .028, .078)], [.0042, .001], M("met", 2.4), 12)
    # neck, board, box, scroll
    rod(np.stack([0 * np.arange(20.), np.linspace(.352, .640, 20), np.r_[np.linspace(.098, .128, 4), np.full(16, .130)]], 1), np.r_[[.022, .019, .0165], np.full(14, .0145), [.0155, .017, .018]], w, 24); plate([(-.0315, .055), (.0315, .055), (.0155, .642), (-.0155, .642)], .150, .158, eb); band([(-.0315, .055), (.0315, .055), (.0155, .642), (-.0155, .642)], .0010, .157, .159, M("org", 4.)); plate(rrect(.030, .006, .001) + [0, .6455], .148, .163, M("org", 1.1))
    band(np.array([(-.0165, .650), (.0165, .650), (.0125, .775), (-.0125, .775)]), .0068, .108, .150, w); plate([(-.0165, .650), (.0165, .650), (.0125, .775), (-.0125, .775)], .100, .108, w)
    for i, (y, s) in enumerate(((.668, 1), (.694, -1), (.722, 1), (.748, -1))): rod([(-s * .024, y, .130), (s * .034, y, .130)], [.0044, .0062], eb, 16); ball(s * .052, y, .130, .0165, .0080, .0125, eb); rod([(s * .069, y, .130), (s * .0715, y, .130)], .0018, STEEL(), 10); rod(np.stack([np.linspace(-.010, .006, 60) * s, y + .0068 * np.sin(np.linspace(0, TAU * 6, 60)), .130 + .0068 * np.cos(np.linspace(0, TAU * 6, 60))], 1), .0006, M("met", 4.5), 5)
    for s in (-1, 1): q = np.linspace(0, TAU * 1.6, 90); r = .0235 * (1 - q / q[-1] * .72); rod(np.stack([s * (.010 + .013 * q / q[-1]), .800 + r * np.cos(q + 2.2), .118 + r * np.sin(q + 2.2)], 1), .0062, w, 12)
    rod([(0, .772, .112), (0, .792, .128), (0, .812, .122)], [.0115, .013, .012], w, 20)
    # bridge, strings, tailpiece
    plate([(-.044, -.012), (.044, -.012), (.044, -.0015), (-.044, -.0015)], z1 + .006, z1 + .024, w); plate([(-.020, -.0095), (.020, -.0095), (.020, -.0035), (-.020, -.0035)], z1 + .024, z1 + .060, w); plate([(-.036, -.0085), (.036, -.0085), (.036, -.0040), (-.036, -.0040)], z1 + .060, z1 + .090, w)
    tail = np.array([(-.030, -.105), (.030, -.105), (.024, -.200), (.013, -.325), (-.013, -.325), (-.024, -.200)]); plate(tail, z1 + .030, z1 + .038, eb); rod(curve([(-.008, -.318, .168), (-.010, -.372, .150), (0, -.394, .110), (.010, -.372, .150), (.008, -.318, .168)], 40), .0016, M("met", 1.4), 8)
    for i, r in enumerate((.0011, .0009, .00072, .00058)):
        x = -.0245 + .0163 * i; rod([(-.0095 + .0063 * i, .745 - .026 * i, .140), (-.0105 + .0070 * i, .6455, .1635), (x, -.006, z1 + .092), (x * .82, -.112, z1 + .040)], r, M("met", 4.6), 8); rod([(x * .82, -.112, z1 + .036), (x * .80, -.134, z1 + .036)], .0030, M("met", 1.8), 12); ring(x * .80, -.139, .0044, .0013, M("met", 2.6), z1 + .038, 20); rod([(-.0105 + .007 * i, .6455, .1642), (x, -.006, z1 + .0928)], r * .4, M("met", 2.), 5)
def bow(L=.70):
    q = np.linspace(0, 1, 60); y = q * L - L / 2; x = .012 - .014 * np.sin(np.pi * q) ** 1.2; rod(np.stack([x, y, 0 * q], 1), np.interp(q, [0, .1, 1], [.0046, .0044, .0029]), M("org", .42), 12); plate([(-.0095, -L / 2 + .020), (-.0045, -L / 2 + .020), (-.0070, L / 2 - .012), (-.0092, L / 2 - .012)], -.004, .004, M("org", .10)); [rod([(-.0090 + .0009 * i, -L / 2 + .02, .001 * (i % 3)), (-.0090 + .00036 * i, L / 2 - .012, .001 * (i % 3))], .00022, M("org", 2.6), 4) for i in range(6)]
    plate([(-.012, -L / 2 - .006), (.008, -L / 2 - .006), (.008, -L / 2 + .026), (.002, -L / 2 + .034), (-.012, -L / 2 + .022)], -.007, .007, M("org", .62)); band(rrect(.012, .009, .001) + [-.006, -L / 2 + .024], .0016, -.008, .008, STEEL()); ring(-.001, -L / 2 + .010, .0040, .0008, M("met", 2.), .008, 24); rod([(.012, -L / 2 - .024, 0), (.012, -L / 2 + .018, 0)], .0026, M("met", 1.6), 12); rod([(.012, -L / 2 - .026, 0), (.012, -L / 2 - .010, 0)], .0052, M("org", .5), 16)
    a = np.linspace(0, TAU * 34, 700); rod(np.stack([.010 + .0052 * np.cos(a) - .002 * a / a[-1], -L / 2 + .036 + .058 * a / a[-1], .0052 * np.sin(a)], 1), .00042, M("met", 3.6), 4); plate([(-.0095, L / 2 - .014), (.010, L / 2 - .018), (.0005, L / 2 + .010)], -.003, .003, M("org", 1.1))
def cello_case():
    """The shell it lives in, felt and foam, five catches"""
    H = np.array([(0, -.462), (.13, -.458), (.226, -.408), (.262, -.300), (.258, -.170), (.226, -.040), (.206, .050), (.206, .160), (.212, .250), (.192, .345), (.138, .425), (.098, .505), (.088, .600), (.086, .720), (.070, .806), (.032, .838), (0, .842)]); R = maps.round_(H, 160); O = np.concatenate([R, (R * [-1, 1])[::-1][1:-1]])
    band(O, .0042, -.02, .22, M("gls", .06)); band(O * [.984, .991], .0016, .06, .20, M("org", .10)); band(O * [1.006, 1.004], .0020, .092, .100, M("met", 1.1)); P, T = even(O * [.968, .982], .0066); blocks(P, T, .0040, .0010, .20, .202, M("org", 4.)); P, T = even(O * [.90, .945], .0066); blocks(P, T, .0040, .0010, .02, .022, M("org", 2.6))
    plate(O * [.98, .99], -.012, -.0085, M("org", .22, None, "cloth", 3.)); g = np.random.default_rng(8)
    for s in (-1, 1): plate(np.array([(.098, .452), (.056, .452), (.050, .620), (.080, .620)]) * [s, 1], -.01, .11, M("org", .035)); plate(np.array([(.246, -.30), (.226, -.30), (.216, -.15), (.236, -.15)]) * [s, 1], -.01, .13, M("org", .05))
    strip(curve([(-.090, .470), (-.03, .476), (.03, .468), (.090, .474)], 40), .020, .168, .170, M("org", 1.4)); [strip(curve([(-.090, .470 + o), (-.03, .476 + o), (.03, .468 + o), (.090, .474 + o)], 40), .0008, .170, .172, M("org", 6.)) for o in (-.008, .008)]
    for x, y, a in ((-.262, -.27, 88), (-.207, .10, 90), (-.090, .66, 88), (.207, .10, 90), (.262, -.27, 92), (.090, .66, 92)):
        with at(x, y, .10, a): band(rrect(.050, .022, .003), .0022, -.004, .006, M("met", 2.)); plate(rrect(.030, .012, .003) + [0, -.004], .006, .009, M("met", 1.6)); rod([(-.020, .006, .004), (.020, .006, .004)], .0017, STEEL(), 8); [rod([(x_, .008, -.004), (x_, .008, .008)], .0018, M("met", 2.6), 10) for x_ in (-.021, .021)]
    for s in (-1, 1):
        with at(s * .10, -.470, .02): rod([(-.012, 0, 0), (.012, 0, 0)], .027, M("gls", .16), 40); rod([(-.013, 0, 0), (.013, 0, 0)], .008, M("met", .8), 24); rod([(-.020, 0, 0), (.020, 0, 0)], .0024, STEEL(), 10)
    rod(curve([(.226, -.040, .10), (.250, -.032, .10), (.256, .022, .10), (.250, .078, .10), (.207, .090, .10)], 40), .0085, M("org", .7), 16); rod(curve([(.250, -.028, .10), (.256, .022, .10), (.250, .074, .10)], 30), .0016, STEEL(), 8)
def musician():
    """Lying along the belt, with what a cellist keeps in the corners"""
    with at(-.185, 0, 0, turn=-90):
        with held("shell", who="belt"): cello_case()
        with held("cello", who="his"):
            item(cello, 0, 0, .0, .4, loose=.10); item(bow, .176, .055, .175, 188, loose=.3); item(bow, -.182, .060, .182, 1, loose=.3)
            item(lambda: coil(.026), .158, -.405, .12, 20, loose=1.2); item(lambda: coil(.0225, 5), .150, -.398, .13, 160, loose=1.4); item(lambda: coil(.024, 4, .0008), -.140, -.408, .12, 60, loose=1.2)
            item(rosin, -.072, -.428, .12, 12, loose=1.3); item(fork, .066, .560, .13, 4, loose=1.0); item(dial, 0, .806, .19, loose=0)
def rosin(): lathe([(0, 0), (.0185, 0), (.0185, .012), (0, .012)], M("gls", 1.2), 40, "z"); band(rrect(.050, .048, .004), .0012, -.002, .016, M("met", .9)); g = np.random.default_rng(3); [rod([(x, -.016, .012), (x + g.normal(0, .001), .016, .012)], .0004, M("gls", 6.), 5) for x in g.uniform(-.009, .009, 12)]
def fork(): rod(curve([(-.0048, .058, 0), (-.0048, .010, 0), (-.0036, .001, 0), (0, -.002, 0), (.0036, .001, 0), (.0048, .010, 0), (.0048, .058, 0)], 60), .0026, M("met", 2.6), 10); rod([(0, -.002, 0), (0, -.034, 0)], .0023, M("met", 2.6), 10); ball(0, -.036, 0, .0036, .0036, .0036, M("met", 2.6), 16, 10)
def dial():
    """Tells how damp it is in there"""
    ring(0, 0, .021, .0022, STEEL(), 0, 50); plate(arc(0, 0, .021, 0, 352, 50)[:, :2], -.001, 0, M("met", .5)); [rod([(.016 * math.cos(a), .016 * math.sin(a), .001), (.0190 * math.cos(a), .0190 * math.sin(a), .001)], .0004, M("met", 5.), 5) for a in np.radians(np.linspace(-40, 220, 23))]; rod([(-.004, -.003, .002), (.0125, .0095, .002)], .0006, M("met", 6.), 6); q = np.linspace(0, TAU * 3.2, 120); rod(np.stack([(.002 + .0075 * q / q[-1]) * np.cos(q), (.002 + .0075 * q / q[-1]) * np.sin(q), 0 * q], 1), .0005, M("met", 3.), 5)


def duck_case():
    """Nothing in it but rubber ducks. Every one has its squeaker, and they all look the same way, but one"""
    with held("shell", who="belt2"): t.new_case()
    g = np.random.default_rng(17); P = []; one = None
    for layer, z in ((0, .035), (1, .085)):
        L = []
        for _ in range(6000):
            p = g.uniform((-.205, -.305), (.205, .305))
            if all(np.hypot(*(p - q)) > .069 for q in L): L.append(p)
        P += [(p, z) for p in L]
    with held("ducks", who="hers"):
        with held("the first") as e: m.duck()
        parts = list(e.children)
        k = int(np.argmin([np.hypot(*(p - [.02, .03])) + (z < .05) for p, z in P]))
        import pack
        for i, (p, z) in enumerate(P):
            with held("duck", *p, z, 0) as d: pass
            s = 1.62 * g.uniform(.96, 1.05); from mathutils import Matrix
            for c in parts: o = bpy.data.objects.new("duck", c.data); xray.COL["hers"].objects.link(o); o.parent = d; o.matrix_local = Matrix.Scale(s, 4) @ c.matrix_local
            r = g.normal(8, 13); d.rotation_euler = (g.normal(0, .16), g.normal(0, .16) + (math.pi if i == k else 0), math.radians(r)); pack.LOOSE.append((d, (*p, z), math.radians(r), 1.5))
        for c in parts: bpy.data.objects.remove(c)


# ---- the years
def flippers():
    for s in (-1, 1):
        with at(s * .058, .012 * s, .01 * (s > 0), s * -5): O = np.concatenate([curve([(-.030, -.105), (-.036, -.05), (-.040, 0), (-.056, .10), (-.060, .145)], 40)[:, :2], curve([(-.060, .145), (-.02, .158), (.02, .158), (.060, .145)], 20)[1:-1, :2], curve([(.060, .145), (.056, .10), (.040, 0), (.036, -.05), (.030, -.105)], 40)[:, :2], curve([(.030, -.105), (0, -.122), (-.030, -.105)], 14)[1:-1, :2]]); plate(O, 0, .0035, M("gls", 1.2)); [rod(curve([(x * .55, -.09, .004), (x * .8, 0, .004), (x, .150, .004)], 30), .0030, M("gls", 1.6), 8) for x in (-.054, .054, -.018, .018)]; band(O[8:-8] * [.88, .72] + [0, -.045], .0026, 0, .032, M("gls", .5)); rod(curve([(-.032, -.088, .012), (0, -.128, .014), (.032, -.088, .012)], 30), .0030, M("gls", 1.), 8); [band(rrect(.010, .012, .002) + [x, -.086], .0016, .008, .013, STEEL()) for x in (-.034, .034)]
def mask():
    """For looking at fish"""
    for s in (-1, 1): O = curve([(s * .010, .012), (s * .040, .028), (s * .070, .018), (s * .068, -.016), (s * .040, -.028), (s * .014, -.012)], 60, True)[:, :2]; plate(O, .010, .014, M("gls", 1.1)); band(O * [1.03, 1.10], .0036, 0, .018, M("gls", .8)); band(O * [1.09, 1.26], .0018, -.022, .004, M("gls", .5))
    rod(curve([(-.076, 0, 0), (-.090, .030, -.004), (-.030, .058, -.006), (.030, .058, -.006), (.090, .030, -.004), (.076, 0, 0)], 60), .0034, M("gls", 1.), 8); rod(curve([(.088, .060, 0), (.092, 0, 0), (.088, -.070, 0), (.066, -.104, 0), (.040, -.092, 0)], 60), .0095, M("gls", .9, 2.2), 20, cap=False)
def ukulele():
    real("Ukulele_01", .53, {"": ("org", 1., 2.0, "wood", 1.4)}, up="y") if False else real("Ukulele_01", .53, {"": ("org", 1., 2.2, "wood", 1.4)})
def lamp(): real("desk_lamp_arm_01", .40, {"light": GLB, "": ("met", 2.2, .55)}, up="y")
GLB = ("gls", .9, 1.2)
def kettle():
    real("vintage_electric_kettle", .245, {"glass": GLB, "": ("met", 2.2, .42)}, up="y"); q = np.linspace(0, TAU * 2.6, 160); rod(np.stack([.056 * np.cos(q) * (.6 + .4 * q / q[-1]), -.078 + .0036 * q / 2, .056 * np.sin(q) * (.6 + .4 * q / q[-1])], 1), .0036, M("met", 2.6), 10)
def teaset(): real("tea_set_01", .30, {"": ("gls", .8, 1.7)})
def pan(): real("brass_pan_01", .40, {"": ("met", 2.2, .50)})
def spoon(): real("wooden_spoon", .27, {"": ("org", .42, None, "wood")})
def mantel():
    real("mantel_clock_01", .235, {"glass": GLB, "": ("org", .8, 3.0, "wood")}, up="y")
    with at(0, 0, 0): m.works(.030, (0, .002), 5); [helix((s * .022, -.048, 0), (s * .022, -.020, 0), .009, 5, .0011, STEEL()) for s in (-1, 1)]; ring(0, .002, .036, .0016, STEEL(), .02, 50)
def cat(): real("concrete_cat_statue", .165, {"": ("gls", .8, 3.4)}, up="y")
def frame(w=.105, h=.140, who=None):
    """A photograph of somebody, behind glass"""
    band(rrect(w, h, .003), .010, -.005, .006, M("org", .5, None, "wood")); band(rrect(w * .86, h * .89, .002), .0010, .004, .007, M("org", 4.)); plate(rrect(w * .88, h * .90, .002), .001, .0032, M("gls", .55)); plate(rrect(w * .88, h * .90, .002), -.003, -.0018, M("org", .5, None, "card", 2.)); [rod([(x, y, -.004), (x + .006 * s, y, -.004)], .0012, STEEL(), 6) for x, y, s in ((-w * .42, 0, 1), (w * .42, 0, -1), (-w * .42, h * .3, 1), (w * .42, h * .3, -1))]
    with held("what is in it", 0, -h * .02, who=who), at(-.012, 0, 0, -8, size=h / .135): m.fern(.085)
def paper(r=.045, seed=1):
    """Newspaper, crumpled up to stop things knocking"""
    g = np.random.default_rng(seed); n = 34; V = g.normal(size=(n, 3)); V /= np.linalg.norm(V, axis=1, keepdims=True); from scipy.spatial import ConvexHull; h = ConvexHull(V); V = V * r * g.uniform(.62, 1.06, (n, 1)) * [1, 1, .6]; put(V, h.simplices, M("org", 1., .55, "card", 2.), smooth=False)
    W = V * g.uniform(.45, .75, (n, 1)); W = W[g.permutation(n)] * .5 + W * .5; put(W, h.simplices, M("org", 1., .45, "card", 2.), smooth=False)
def carton(w=.86, h=.66):
    """The day they moved: corrugated card, parcel tape, and FRAGILE not written anywhere"""
    n = 900; O = rrect(w, h, .004, 6); band(O, .0012, -.02, .21, M("org", .10)); band(O * .987, .0012, -.02, .21, M("org", .10)); P, T = even(rrect(w * .9935, h * .9935, .004, 6), .0022); N = np.stack([-T[:, 1], T[:, 0]], 1); s = np.where(np.arange(len(P)) % 2, 1, -1)[:, None]; Q = P + N * s * .0021; band(Q, .0006, -.02, .21, M("org", .10))
    for z in (-.018, .212): plate(rrect(w * .985, h * .985, .003, 6), z, z + .0008, M("org", .5, None, "card", 2.))
    for y in (-.004, .004): rod([(-w / 2 + .01, y, .214), (w / 2 - .01, y, .214)], .0010, M("org", 1.4), 6)
    plate(rrect(w * 1.004, .052, .001), .2145, .2150, M("gls", 2.2)); g = np.random.default_rng(2)
    for i in range(60): x = g.uniform(-w / 2, w / 2); rod([(x, -.026, .2152), (x + g.normal(0, .003), .026, .2152)], .0002, M("gls", 5.), 4)
    for x in np.linspace(-w * .485, w * .485, 230): plate(rrect(.0007, h * .97, .0002, 2) + [x, 0], .2092, .2098, M("org", .8))
X = .190
def always(x):
    """What he takes every time, in the same places"""
    item(lambda: t.hanger("wood", .213, .122, .0), z=.02, loose=.25); item(t.alarm_clock, -.112, .275, .05, 12, .88); item(m.razor, .172, -.205, .05, 5, loose=1.2); item(m.toothbrush, .199, -.185, .055, -4, loose=1.4)
def beach(keep=None):
    """The first time they only took one"""
    with held("his things", -X, who="his"):
        always(-X); item(m.book, .010, -.175, .014, -8, 1.05, loose=.3); item(m.fern, .002, -.225, .026, -14, loose=.3)
        with held("shirt"): t.shirt()
        item(m.glasses, .110, .290, .06, -14, 1.1); item(m.camera, -.160, -.225, .055, 8, 1.05, loose=.7); item(lambda: m.strap([(-.052, .012, 0), (-.060, .050, .002), (-.030, .072, .004), (.004, .050, .002), (.030, .066, 0), (.050, .040, 0), (.050, .012, 0)]), -.160, -.225, .058, 8, 1.05, loose=.9); item(m.toothpaste, .226, -.215, .05, 3, .92, loose=1.); item(m.belt, -.075, -.295, .04, 40, .95, loose=.8); item(m.watch, -.066, .092, .058, 14, loose=1.5); item(m.tag, -.060, .386, .07, 24, loose=2.6)
    with held("her things", X, who="hers"):
        item(m.hat, .135, .215, .010, 10, 1.02, loose=.3); item(lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.25)
        with held("dress"): t.dress(keep=keep)
        item(flippers, .148, -.165, .03, -3, .88, loose=.4); item(mask, -.050, -.262, .06, 4, .86, loose=.6); item(lambda: t.pearls(np.array([(-.045, .03), (-.015, .052), (.030, .040), (.052, .006), (.030, -.030), (-.006, -.022), (-.030, -.048), (-.055, -.020)])), -.140, .250, .05, loose=1.5)
        for x, y, a, k in ((.030, .300, 24, 1.), (-.040, .318, -30, .8), (-.150, -.322, 160, .9), (.235, .325, 80, .75), (.232, .055, 10, .85)): item(t.shell, x, y, .06, a, k, loose=1.6)
        item(m.toothbrush, -.146, -.165, .055, 7, loose=1.4); item(m.cards, -.005, -.235, .045, -8, .9, loose=.7)
    with held("the sand in everything", who="belt"): g = np.random.default_rng(12); P = np.c_[g.uniform(-.44, .44, 420), -.33 + g.exponential(.10, 420), g.uniform(.005, .02, 420)]; P = P[P[:, 1] < .33]; blocks(P[:, :2], np.tile([1., 0], (len(P), 1)), .0013, .0013, .004, .0055, M("gls", 5.))
def school(keep=None):
    """Somebody in this family is seven"""
    import pack
    pack.his(-X, shared=True); pack.hers(X, keep=keep, shared="child")
    with held("child's", who="ours"): item(ball_, .030, .200, .09, 20, 1.02, loose=1.2); item(boots, .012, -.225, .09, 4, .80, loose=.6); item(m.mittens, -.030, .325, .08, 12, 1.15, loose=1.4); item(t.bear, .335, -.225, .09, -14, 1.30, loose=.8); item(lambda: m.sock(), -.375, -.055, .08, 100, .75, loose=1.)
def house():
    with held("carton", who="belt"): carton()
    with held("his", who="his"):
        item(lamp, -.255, .085, .09, 14, loose=.3); item(m.book, -.335, -.180, .05, 86, 1.5, loose=.2); item(m.book, -.330, -.185, .08, 93, 1.35, loose=.2); item(lambda: m.book(.12, .18, .03), -.170, -.215, .05, 3, loose=.2); item(mantel, .150, -.185, .10, 4, loose=.3); item(t.alarm_clock, -.020, .235, .10, -12, .92, loose=.6); item(lambda: paper(.05, 1), -.060, -.090, .06, loose=.6); item(lambda: paper(.045, 2), .300, -.255, .06, loose=.6)
        item(lambda: real("lightbulb_01", .105, {"glass": GLB, "": ("met", 2.2, .4)}, up="y"), -.045, -.262, .12, 70, loose=1.2)
    with held("hers", who="hers"):
        item(teaset, .255, .150, .06, 18, 1.05, loose=.4); item(kettle, .315, -.070, .08, -8, .98, loose=.3); item(pan, .045, .030, .04, 128, .95, loose=.3); item(spoon, -.020, -.010, .12, 62, loose=.8); item(spoon, .000, .020, .13, 48, .9, loose=.8); item(cat, .075, .205, .10, 8, loose=.4); item(lambda: paper(.042, 3), .170, .030, .08, loose=.6); item(lambda: paper(.05, 4), .345, .275, .05, loose=.5); item(lambda: paper(.046, 6), -.395, .265, .05, loose=.5); item(frame, -.150, .235, .12, -7, 1.05, loose=.5)
        item(lambda: m.fern(.16), -.335, .015, .15, 26, loose=.4)
def ball_():
    """Leather, in its panels, with the bladder and its valve"""
    real("football", .175, {"": ("org", .8, 2.4)}, only=["inflated"]); V = np.array([(0, 1, 1.618), (0, -1, 1.618), (0, 1, -1.618), (0, -1, -1.618), (1, 1.618, 0), (-1, 1.618, 0), (1, -1.618, 0), (-1, -1.618, 0), (1.618, 0, 1), (-1.618, 0, 1), (1.618, 0, -1), (-1.618, 0, -1)]); r = .0868; seen = set()
    for i in range(12):
        for j in range(12):
            if i != j and np.linalg.norm(V[i] - V[j]) < 2.1:
                near = [k for k in range(12) if k not in (i, j) and np.linalg.norm(V[i] - V[k]) < 2.1 and np.linalg.norm(V[j] - V[k]) < 2.1]
                for k in near:
                    a = V[i] * 2 / 3 + V[j] / 3; b = V[i] * 2 / 3 + V[k] / 3; key = tuple(np.round(np.sort([a.sum(), b.sum()]), 4)) + (i,)
                    if key in seen and False: continue
                    P = np.linspace(a, b, 9); P *= r / np.linalg.norm(P, axis=1, keepdims=True); j < k and rod(P, .0010, M("org", 3.4), 5)
                if i < j: a, b = V[i] * 2 / 3 + V[j] / 3, V[i] / 3 + V[j] * 2 / 3; P = np.linspace(a, b, 9); P *= r / np.linalg.norm(P, axis=1, keepdims=True); rod(P, .0010, M("org", 3.4), 5)
    ball(0, 0, 0, .074, .074, .074, M("gls", 1., .7)); rod([(.012, .010, .070), (.014, .012, .082)], .0032, M("met", 1.8), 12)
def boots(): real("rubber_boots", .30, {"": ("org", 1., 2.4, "glass")}, only=["boots_l", "boots_r"], up="y")
def pad():
    real("gamepad", .165, {"": ("gls", .8, 1.6)}, only=["gamepad"]) if False else None; O = curve([(-.030, .030), (0, .026), (.030, .030), (.058, .030), (.074, .008), (.082, -.034), (.070, -.050), (.056, -.040), (.034, -.014), (0, -.012), (-.034, -.014), (-.056, -.040), (-.070, -.050), (-.082, -.034), (-.074, .008), (-.058, .030)], 160, True)[:, :2]; band(O, .0024, -.012, .012, M("gls", .5)); plate(O, .012, .014, M("gls", 1.1)); plate(O, -.014, -.012, M("gls", 1.1))
    with at(0, .006, 0): m.board(.074, .030, 3)
    for x, y in ((-.022, -.006), (.022, -.006)): ring(x, y, .0115, .0016, STEEL(), .013, 36); lathe([(0, .012), (.0085, .013), (.0098, .020), (0, .021)], M("gls", 1.1), 30, "z").__setattr__("location", (x, y, 0)); rod([(x, y, 0), (x, y, .016)], .0024, STEEL(), 12)
    for x, y in ((.050, .020), (.060, .010), (.040, .010), (.050, 0)): lathe([(0, .010), (.0040, .011), (.0040, .017), (0, .018)], M("gls", 1.8), 20, "z").__setattr__("location", (x, y, 0))
    plate(np.array([(-.057, .014), (-.053, .014), (-.053, .012), (-.046, .012), (-.046, .008), (-.053, .008), (-.053, .001), (-.057, .001), (-.057, .008), (-.064, .008), (-.064, .012), (-.057, .012)]) + [.004, .003], .012, .017, M("gls", 1.8))
    for s in (-1, 1): [rod([(s * .066, -.030, 0), (s * .066, -.018, 0)], .0068, M("met", .9), 20) for _ in (0,)]; q = np.linspace(-.6, 2.4, 40); plate(np.r_[np.stack([s * .066 + .0095 * np.cos(q), -.035 + .0095 * np.sin(q)], 1), [[s * .066, -.035]]], -.004, .004, M("met", 1.8))
    cord([(0, .028), (.004, .060), (-.040, .075), (-.075, .060), (-.060, .085), (.010, .095), (.060, .080), (.085, .095)], .0014)
def laptop():
    """Shut, seen through the lid"""
    band(rrect(.300, .205, .010), .0016, 0, .017, M("met", .7)); plate(rrect(.300, .205, .010), .016, .017, M("met", .16)); plate(rrect(.270, .165, .003), .013, .0145, M("gls", .7))
    for i in range(5):
        for j in range(14): plate(rrect(.0135, .0125, .002) + [(j - 6.5) * .0178 + .003 * (i % 2), .055 - i * .0165], .008, .010, M("gls", 1.1))
    plate(rrect(.085, .0125, .002) + [-.01, -.0275], .008, .010, M("gls", 1.1)); band(rrect(.095, .052, .004) + [0, -.066], .0010, .009, .010, M("met", 2.))
    for x in (-.085, 0, .085): plate(rrect(.076, .058, .005) + [x, -.060], .001, .007, M("met", .50)); band(rrect(.076, .058, .005) + [x, -.060], .0010, .001, .008, M("met", 1.4))
    with at(.02, .045, .002): m.board(.190, .080, 9)
    for x, y in ((-.115, .055), (.120, .050)): ring(x, y, .0165, .0016, M("met", 1.8), .005, 40); [rod([(x + .005 * math.cos(a), y + .005 * math.sin(a), .005), (x + .0155 * math.cos(a + .5), y + .0155 * math.sin(a + .5), .005)], .0009, M("gls", 3.), 5) for a in np.arange(17) * TAU / 17]
    [rod([(x - .014, .101, .012), (x + .014, .101, .012)], .0042, M("met", 2.), 14) for x in (-.10, .10)]; [rod([(x, y, .001), (x, y, .006)], .0018, STEEL(), 8) for x in (-.142, 0, .142) for y in (-.094, .094)]
def child_case(w=.46, h=.62):
    """The child's own, on its own wheels"""
    O = rrect(w, h, .052, 26); band(O, .0032, -.02, .16, M("org", .075)); band(rrect(w - .012, h - .012, .048, 26), .0018, .02, .12, M("org", .08)); P, T = even(rrect(w - .016, h - .016, .046, 26), .0062)
    for k in (0, 1): blocks(P[k::2], T[k::2], .0036, .0064, .072, .0755, M("met", 1.9), .0022 * (1 if k else -1))
    for x in np.linspace(-w * .36, w * .36, 6): plate(rrect(.0050, h * .80, .0024) + [x, 0], .1602, .1622, M("org", .42))
    for q in ((-1, 1), (1, 1), (-1, -1), (1, -1)): plate(np.array(rrect(.060, .060, .022, 12)) + [q[0] * (w / 2 - .034), q[1] * (h / 2 - .034)], .160, .1625, M("org", .5))
    for s in (-1, 1):
        with at(s * (w / 2 - .06), -h / 2 - .014, .03): rod([(-.0105, 0, 0), (.0105, 0, 0)], .0215, M("gls", .16), 40); rod([(-.0110, 0, 0), (.0110, 0, 0)], .0060, M("met", .7), 24); rod([(-.018, 0, 0), (.018, 0, 0)], .0019, STEEL(), 10)
        rod([(s * .066, h / 2 - .22, .01), (s * .066, h / 2 + .012, .01)], .0040, M("met", 2.2, 1.), 14, cap=False)
    rod(curve([(-.066, h / 2 + .010, .01), (-.060, h / 2 + .024, .01), (0, h / 2 + .028, .01), (.060, h / 2 + .024, .01), (.066, h / 2 + .010, .01)], 50), .0078, M("org", .62), 16)
def baseball():
    """Cork, a mile of wool, and a hundred and eight stitches"""
    ball(0, 0, 0, .036, .036, .036, M("org", 1., 1.6)); g = np.random.default_rng(4); ball(0, 0, 0, .0105, .0105, .0105, M("org", .8))
    for k in range(9): a = g.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, [.3, .5, .8]); b /= np.linalg.norm(b); c = np.cross(a, b); q = np.arange(60) * TAU / 60; r_ = g.uniform(.016, .031); rod(r_ * (np.cos(q)[:, None] * b + np.sin(q)[:, None] * c), .0005, M("org", 2.2), 5, close=True)
    q = np.arange(108) * TAU / 108; e = .44; x, y, z = np.cos(q) * (1 - e * .5) + np.cos(3 * q) * e * .5, np.sin(q) * (1 - e * .5) - np.sin(3 * q) * e * .5, 2 * math.sqrt(e * (1 - e) * .5) * np.sin(2 * q) * 1.2; P = np.stack([x, y, z], 1); P *= .0364 / np.linalg.norm(P, axis=1, keepdims=True); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(P / .0364, T); [rod([p - n * .0030 + t_ * .0014, p, p + n * .0030 + t_ * .0014], .00045, M("org", 7.), 5) for p, n, t_ in zip(P, N, T)]
def leaving():
    """Everything a person of eighteen thinks they need, and the bear, underneath"""
    with held("child's", who="ours"):
        child_case(); item(lambda: m.soft("jeans", .20, .27, .55, 21), -.105, -.085, .010, 2, loose=.2); item(lambda: m.soft("knit", .20, .24, .45, 22), .105, .150, .012, -3, loose=.2); item(laptop, .035, -.170, .03, 3, .92, loose=.3); item(pad, -.110, .125, .06, 12, .98, loose=.8); item(lambda: m.headphones(), .125, .060, .07, -20, 1.75, loose=.8); item(t.bear, .035, .150, .10, -9, 1.75, loose=.7); item(m.player, -.150, -.020, .06, 82, 1., loose=.8); item(m.book, .155, -.030, .03, 4, .85, loose=.3); item(m.sock, -.170, .235, .05, 30, loose=.6); item(m.sock, -.140, .245, .06, 50, loose=.6); item(m.toothbrush, .195, .215, .06, 6, loose=1.2); item(t.keys, .015, .265, .06, -20, loose=1.5); item(m.camera, .140, .265, .05, 5, .85, loose=.7); item(baseball, -.020, .040, .05, 25, loose=2.)
    with held("tag", who="ours"): item(m.tag, .05, .330, .07, -20, loose=2.6)


# ---- old
def cane():
    q = np.radians(np.linspace(180, 0, 40)); P = np.r_[np.stack([.040 + .040 * np.cos(q), .36 + .040 * np.sin(q)], 1)[::1], np.stack([np.full(40, .080), np.linspace(.355, -.36, 40)], 1)] - [.080, 0]; rod(P, np.r_[np.full(40, .0088), np.linspace(.0088, .0072, 40)], M("org", .42, None, "wood"), 18); rod([(0, -.352, 0), (0, -.374, 0)], .0098, M("gls", 1.0), 18); band(rrect(.021, .010, .002) + [0, .30], .0016, -.010, .010, M("met", 2.))
def bottle():
    """For cold feet"""
    O = np.concatenate([curve([(-.018, .118), (-.022, .100), (-.066, .086), (-.082, .040), (-.084, -.060), (-.070, -.108), (0, -.116), (.070, -.108), (.084, -.060), (.082, .040), (.066, .086), (.022, .100), (.018, .118)], 160)[:, :2]]); plate(O, 0, .024, M("gls", .16)); band(O, .0040, 0, .024, M("gls", .7)); [plate(rrect(.0030, .150, .001) + [x, -.012], .0246, .0266, M("gls", 1.6)) for x in np.linspace(-.062, .062, 11)]; rod([(0, .112, .012), (0, .134, .012)], .0125, M("met", 1.2), 24); rod([(0, .118, .012), (0, .146, .012)], [.0095, .0070], M("gls", 1.), 18)
def slippers():
    for s in (-1, 1):
        with at(s * .048, 0, 0, s * -4): O = curve([(-.026, -.115), (-.034, -.04), (-.042, .05), (-.026, .112), (.004, .124), (.032, .100), (.038, .04), (.030, -.04), (.024, -.115), (0, -.130)], 120, True)[:, :2]; plate(O, 0, .008, M("org", .34, None, "cloth", 3.)); P, T = even(O * .95, .0060); blocks(P, T, .0038, .0011, .008, .010, M("org", 4.)); top = O[(O[:, 1] > -.005)]; top = top[np.argsort(np.arctan2(top[:, 1] - .03, top[:, 0]))]; put(np.c_[top * .985, np.full(len(top), .040)], [tuple(range(len(top)))], M("org", 1., 3.0, "cloth", 2.)); strip(curve([(-.040, -.004), (-.018, .014), (.016, .014), (.036, -.004)], 40), .0050, .034, .044, M("org", .9)); [ball(x, .030 + .012 * (i % 2), .046, .0075, .0075, .006, M("org", .5, None, "cloth", 4.), 12, 8) for i, x in enumerate((-.012, 0, .012))]
def old_age(keep=None):
    """As full as ever, of other things. One small shoe has never been unpacked"""
    with held("his", -X, who="his"):
        item(m.jumper, -.006, -.040, .008, 2, loose=.2); item(m.jeans, -.030, -.252, .010, -2, loose=.2); item(lambda: t.hanger("wood", .213, .122, .0), z=.02, loose=.25)
        with held("shirt"): t.shirt()
        item(cane, -.222, -.005, .06, 1.5, loose=.3); item(slippers, -.105, -.215, .05, 6, .96, loose=.5); item(t.alarm_clock, -.112, .275, .05, 12, .88); item(m.glasses, .110, .285, .06, -14); item(m.pills, -.040, .285, .06, 84, .95, loose=1.3); item(m.pills, .030, .300, .06, 70, .95, loose=1.3); item(m.pills, .150, .215, .06, 10, .9, loose=1.3); item(m.watch, -.066, .092, .058, 14, loose=1.5); item(m.razor, .185, -.205, .05, 5, loose=1.2); item(m.toothbrush, .160, -.200, .055, -4, loose=1.4); item(m.belt, .060, -.265, .04, 40, .95, loose=.8); item(t.comb, .060, -.310, .05, -5); item(m.elephant, .060, -.080, .06, 10, .95, loose=1.)
    with held("hers", X, who="hers"):
        item(m.cardigan, .005, -.175, .010, 3, loose=.2); item(lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.25)
        with held("dress"): t.dress(keep=keep)
        item(bottle, .150, .160, .05, 8, .92, loose=.4); item(slippers, -.112, -.225, .05, -7, .88, loose=.5); item(m.glasses, -.120, .285, .06, 8, .95); item(lambda: frame(.105, .140, "ours"), .150, -.215, .06, -6, 1.08, loose=.5); item(m.pills, .080, .290, .06, 86, .95, loose=1.3); item(m.hairbrush, .010, .285, .05, 88, .74); item(m.toothbrush, -.200, -.120, .055, 7, loose=1.4); item(lambda: t.pearls(np.array([(-.045, .03), (-.015, .052), (.030, .040), (.052, .006), (.030, -.030), (-.006, -.022), (-.030, -.048), (-.055, -.020)])), -.140, .205, .05, loose=1.5); item(m.cards, .060, -.300, .045, 78, .9, loose=.7); item(t.perfume, .205, .300, .05, 7, .9)
    with held("one of them", who="ours"): item(t.tiny_shoe, -.052, -.066, .08, 8, 1.25, loose=.9)


def nothing_of_hers():
    """Her side"""
    with held("what is left", .190, who="hers"): item(lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.6); item(lambda: t.hairpins(1), .150, -.262, .05, 12, loose=1.7)

def last(keep=None):
    """The shirt, the clock that stopped, and her dress, on her own hanger. He has packed for both of them"""
    with held("his", -X, who="his"):
        item(lambda: t.hanger("wood", .213, .122, .0), z=.02, loose=.25); item(t.alarm_clock, -.112, .275, .05, 12, .88); item(m.glasses, .110, .285, .06, -14)
        with held("shirt"): t.shirt(keep=keep)
    with held("hers", X, who="hers"):
        item(lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.25); item(lambda: frame(.105, .140, "ours"), .160, -.215, .06, -6, 1.08, loose=.5)
        with held("dress"): t.dress(keep=keep)


if __name__ == "__main__":  # a look at any of them:  ./blend.sh years.py musician 1.52 960
    import sys, develop, cv2
    n, wide, w = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); xray.start(w, w * 9 // 16, 4); xray.camera((0, 0, 3.4), wide=wide)
    if n == "trunk": t.held("shell", who="belt").__enter__(); t.trunk()
    elif n in ("old_age", "beach", "school"):
        with held("shell", who="belt"): t.trunk()
        globals()[n]()
    else: globals()[n]()
    xray.shoot(f"out/look_{n}.exr"); cv2.imwrite(f"out/look_{n}.png", develop.show(develop.develop(develop.read(f"out/look_{n}.exr"))))
