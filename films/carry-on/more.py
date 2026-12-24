"""The rest of what is in a suitcase: real shapes (fetch.py) with works put inside them, and the soft things everything is packed in."""
import numpy as np, math, os, xray, things as t
from things import at, held, rod, curve, arc, ring, lathe, plate, band, rrect, even, blocks, ball, put, M, STEEL, TAU
HERE = os.path.dirname(os.path.abspath(__file__)); _C = {}


def real(name, size, look, default=("org", 1., 1.5), only=None, up="z"):
    """A model from ref/models, its longest side made size metres, laid with up towards us. look: {part of a name: (kind, mu, mm)}; None leaves that part out"""
    d = _C.setdefault(name, dict(np.load(f"{HERE}/ref/models/{name}.npz"))); V, F, G, N = d["V"].astype(float), d["F"], d["G"], [str(n) for n in d["names"]]; keep = [i for i, n in enumerate(N) if only is None or any(o in n for o in only)]; use = np.unique(F[np.isin(G, keep)]); lo, hi = V[use].min(0), V[use].max(0); V = (V - (lo + hi) / 2) * size / (hi - lo).max()
    V = V[:, dict(z=[0, 1, 2], y=[0, 2, 1], x=[1, 2, 0])[up]] * dict(z=[1, 1, 1], y=[1, 1, -1], x=[1, 1, 1])[up]
    for i in keep:
        k = next((v for q, v in look.items() if q in N[i]), default)
        if k is None: continue
        f = F[G == i]; u, r = np.unique(f, return_inverse=True); put(V[u], r.reshape(-1, 3), M(k[0], k[1], k[2], *k[3:]))
    return V
MET, THIN, GLS, PLA, HIDE = ("met", 2.2, 1.), ("met", 2.2, .5), ("gls", .9, 2.), ("gls", .7, 1.6), ("org", .8, 1.6)
def helix(a, b, r, turns, w, m, n=None):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); p = np.cross(d, [0, 0, 1.]); p = p / np.linalg.norm(p); q = np.cross(d, p); s = np.linspace(0, 1, n or int(abs(turns) * 14)); rod(a + (b - a) * s[:, None] + r * (np.cos(s * turns * TAU)[:, None] * p + np.sin(s * turns * TAU)[:, None] * q), w, m, 6)
def battery(L=.030, r=.0043): lathe([(r, 0), (r, L)], M("met", 2.2, .7), 24); lathe([(0, .001), (r * .86, .001), (r * .86, L * .93), (0, L * .93)], M("met", .34), 24); rod([(0, L * .06, 0), (0, L * .9, 0)], r * .16, M("met", 2.), 8); lathe([(0, L), (r * .36, L), (r * .36, L + .0011), (0, L + .0012)], M("met", 3.), 16)


def camera():
    """With a film in it: the spools, the teeth that pull it, the glass in the lens"""
    real("Camera_01", .108, {"strap": HIDE, "lens_body": ("met", 2.2, .9), "lens": GLS, "body": ("met", 2.2, .42)}, only=["Camera_01/Camera_01_body", "Camera_01/Camera_01_lens"], up="y")
    for x in (-.036, .036): rod([(x, -.016, -.004), (x, .016, -.004)], .0062, M("org", .8), 24); rod([(x, -.019, -.004), (x, .019, -.004)], .0019, STEEL(), 12); [rod([(x, h, -.004), (x, h + .0012, -.004)], .0081, M("met", 2.2), 26) for h in (-.0165, .0155)]
    P, T = even(np.array([(-.030, .0125), (.030, .0125), (.030, .0122), (-.030, .0122)]), .0024); blocks(P, T, .0011, .0014, -.012, -.0112, M("org", 9.)); blocks(P - [0, .0248], T, .0011, .0014, -.012, -.0112, M("org", 9.)); plate([(-.034, -.0145), (.034, -.0145), (.034, .0145), (-.034, .0145)], -.0118, -.0114, M("org", 3.2))
    for x, y, r, n in ((-.022, .0195, .0050, 16), (-.013, .0205, .0036, 12), (.024, .0195, .0056, 18), (.014, .0205, .0032, 10)):
        with at(x, y, .001): t.gear(r, n, M("met", 2.4), -.0008, .0008, 4)
def strap(P, w=.0052): C = curve(np.array(P, float), 160); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.stack([-T[:, 1], T[:, 0], T[:, 0] * 0], 1) * w / 2; put(np.r_[C + O, C - O], [(i, i + 1, len(C) + i + 1, len(C) + i) for i in range(len(C) - 1)], M("org", 1., 2.6)); [blocks((C + O * k)[::2, :2], T[::2, :2], .0012, .0004, .001, .0018, M("org", 9.)) for k in (.78, -.78)]
def player():
    """A tape in it, a belt drive, a board with its parts, two batteries, and the headphones"""
    V = real("portable_cassette_player", .104, {"glass": ("gls", .7, .8), "casette": ("gls", .9, .9), "": ("gls", .8, .8)}, only=["portable_cassette_player/", "casette"], up="y"); w, h = .046, .032
    for s in (-1, 1): ring(s * .0128, .003, .0056, .0012, M("gls", 2.4), 0, 40); [rod([(s * .0128 + .0052 * math.cos(a), .003 + .0052 * math.sin(a), 0), (s * .0128 + .0033 * math.cos(a), .003 + .0033 * math.sin(a), 0)], .0006, M("gls", 4.), 6) for a in np.arange(6) * TAU / 6]
    for r in np.linspace(.0062, .0135, 9): ring(-.0128, .003, r, .00024, M("met", 1.5), .001, 60)
    for r in np.linspace(.0062, .0085, 4): ring(.0128, .003, r, .00024, M("met", 1.5), .001, 50)
    rod(curve([(-.024, .003, .001), (-.026, -.014, .001), (0, -.0165, .001), (.026, -.014, .001), (.021, .003, .001)], 60), .0003, M("met", 1.6), 5)
    with at(.036, .010, -.006): rod([(0, 0, -.004), (0, 0, .004)], .0078, M("met", .8), 30); ring(0, 0, .0078, .0008, STEEL(), .004); [ring(0, 0, r, .0005, M("met", 3.), 0, 30) for r in (.0032, .0046, .006)]
    for x in (-.034, -.024):
        with at(x, -.031, -.008): battery(.026, .0042)
    with at(.014, -.018, -.009): board(.046, .024, 5)
def board(w, h, seed=1):
    """A circuit: tracks, legs, cans and coils"""
    g = np.random.default_rng(seed); plate(rrect(w, h, .001), -.0006, .0006, M("gls", .9)); m = M("met", 5.)
    for i in range(int(w * h * 26000)):
        x, y = g.uniform(-w / 2, w / 2) * .9, g.uniform(-h / 2, h / 2) * .9; P = [(x, y, .0008)]
        for _ in range(int(g.integers(2, 5))): a = g.integers(0, 8) * TAU / 8; l = g.uniform(.0015, .007); x, y = np.clip(x + l * math.cos(a), -w * .47, w * .47), np.clip(y + l * math.sin(a), -h * .47, h * .47); P.append((x, y, .0008))
        rod(P, .00022, m, 5, cap=False); ring(*P[-1][:2], .0006, .0002, m, .0008, 12)
    for i in range(3):
        x, y, n = g.uniform(-w * .33, w * .33), g.uniform(-h * .28, h * .28), int(g.integers(4, 8)); plate(rrect(n * .00127, .0032, .0002) + [x, y], .001, .0022, M("gls", 2.)); plate(rrect(.0016, .0016, .0001) + [x, y], .0012, .0018, M("met", 5.)); blocks(np.array([(x + (j - n / 2 + .5) * .00127, y + s * .0022) for j in range(n) for s in (-1, 1)]), np.tile([[1., 0]], (2 * n, 1)), .0005, .0015, .001, .0016, m); [rod([(x + (j - n / 2 + .5) * .00127, y + s * .0015, .0016), (x + (j - n / 2 + .5) * .0003, y + s * .0007, .0016)], .00012, m, 4) for j in range(n) for s in (-1, 1)]
    for i in range(7): x, y, r = g.uniform(-w * .42, w * .42), g.uniform(-h * .4, h * .4), g.uniform(.0010, .0022); rod([(x, y, .001), (x, y, .006)], r, M("met", .8), 16); ring(x, y, r, .0002, STEEL(), .005, 20)
    for i in range(9): x, y, a = g.uniform(-w * .42, w * .42), g.uniform(-h * .4, h * .4), g.integers(0, 2); d = np.array([1., 0]) if a else np.array([0, 1.]); q = np.array([x, y]); rod([(*(q - d * .0032), .0014), (*(q + d * .0032), .0014)], .00022, m, 5); rod([(*(q - d * .0013), .0014), (*(q + d * .0013), .0014)], .0007, M("gls", 5.), 8)
def headphones():
    for s in (-1, 1):
        with at(s * .030, -.004, 0, tip=0): lathe([(0, .003), (.0135, .0025), (.0145, 0), (.0135, -.002), (0, -.0025)], M("gls", .9, 1.2), 36, "z"); ring(0, 0, .0135, .0022, M("org", 1.4), .002, 40); rod([(0, 0, -.002), (0, 0, .0015)], .0050, M("met", 2.), 24); [ring(0, 0, r, .00028, M("met", 4.), .001, 40) for r in (.0062, .0068, .0074)]; [rod([(.0135 * math.cos(a), .0135 * math.sin(a), 0), (.0085 * math.cos(a), .0085 * math.sin(a), 0)], .0003, M("gls", 4.), 5) for a in np.arange(16) * TAU / 16]
    for o in (0, .0022): rod(curve([(-.031, .008, 0), (-.029, .028 + o, 0), (-.014, .046 + o, 0), (0, .050 + o, 0), (.014, .046 + o, 0), (.029, .028 + o, 0), (.031, .008, 0)], 60), .0006, STEEL(), 6)
    for s in (-1, 1): rod(curve([(s * .030, -.018, 0), (s * .026, -.034, .001), (s * .006, -.046, .002), (.001 * s, -.058, 0)], 40), .0007, M("met", 1.8), 6)
def cord(P, w=.0011): C = curve(np.c_[np.array(P, float), np.linspace(0, .006, len(P))], 60 * len(P)); rod(C, w, M("gls", 1.6), 7); rod(C, w * .45, M("met", 3.), 6)
def watch(): real("vintage_pocket_watch", .062, {"glass": ("gls", .7, .8), "hands": ("met", 2.6, 1.), "": ("met", 2.2, .32)}, up="y"); works(.0165, (0, -.0075))
def works(r, c=(0, 0), seed=3):
    g = np.random.default_rng(seed)
    for x, y, q, n in ((-.18, .14, .50, 48), (.42, .24, .28, 28), (.18, -.48, .33, 32), (-.50, -.40, .24, 24), (.58, -.20, .17, 16), (-.12, .66, .15, 14)):
        with held("gear", c[0] + x * r, c[1] + y * r, g.uniform(-.002, .002)) as e: t.gear(q * r, n, M("met", 2.8), -.0004, .0004, int(g.integers(3, 6)))
        t.TICK.append((e, (1 if x < 0 else -1) * 26 / n))
    q = np.linspace(0, TAU * 6, 260); R = r * (.05 + .24 * q / q[-1]); rod(np.stack([c[0] - .5 * r + R * np.cos(q), c[1] - .4 * r + R * np.sin(q), 0 * q + .0016], 1), .00016, STEEL(), 4); [rod([(c[0] + a * r, c[1] + b * r, -.002), (c[0] + a * r, c[1] + b * r, .002)], .0006, M("met", 4.), 10) for a, b in ((-.75, .3), (.7, .5), (.1, .85), (.75, -.5), (-.2, -.85))]
def chain(P, gap=.0030):
    C = curve(np.array(P, float), 400)[:, :2]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = int(s[-1] / gap)
    for i in range(n):
        x = [np.interp((i + k) * gap, s, C[:, j]) for k in (.0, .5) for j in (0, 1)]; a = math.degrees(math.atan2(x[3] - x[1], x[2] - x[0]))
        with at(x[0], x[1], .001 * (i % 2), turn=a, tip=65 * (i % 2)): q = np.linspace(0, TAU, 14, endpoint=False); rod(np.stack([.0021 * np.cos(q), .0012 * np.sin(q), 0 * q], 1), .00050, M("met", 5.), 5, close=True)
def glasses(): real("round_spectacles", .092, {"glass": ("gls", 1.2, 1.5), "": ("met", 2.4, .55)}, up="y")
def lighter(): real("vintage_lighter", .046, {"": ("met", 2.2, .5)}, up="y"); [rod([(x, -.012, 0), (x + .001, .004, 0)], .0030, M("org", .9), 10) for x in (-.012, -.005, .002)]
def book(w=.096, h=.142, th=.022):
    """Pages, a sewn spine, boards, a ribbon, something pressed in it"""
    plate(rrect(w * .955, h * .955, .0006) + [w * .012, 0], -th / 2, th / 2, M("org", .040, None, "card", 1.6)); [plate(rrect(w, h, .0016), z, z + .0017, M("org", .40)) for z in (-th / 2 - .0021, th / 2 + .0004)]; [plate(rrect(.0013, h, .0004) + [-w / 2 + x, 0], -th / 2, th / 2, M("org", .7)) for x in (.0008, .0062)]; [rod([(-w / 2 + .0035, y, -th / 2), (-w / 2 + .0035, y, th / 2)], .0011, M("org", 1.8), 6) for y in np.linspace(-h * .4, h * .4, 6)]
    rod(curve([(-w * .1, h * .5, 0), (-w * .06, 0, 0), (-w * .12, -h * .46, 0), (-w * .04, -h * .57, 0)], 40), .0012, M("org", 1.8), 6); band(rrect(w * .86, h * .90, .002), .0007, th / 2 + .0022, th / 2 + .0030, M("org", 4.))
def fern(L=.085):
    """What is pressed in it"""
    s = np.linspace(0, 1, 40); C = np.stack([.010 * s ** 2 * 1.2, L * s, 0 * s], 1); rod(C, np.linspace(.0007, .0002, 40), M("org", 6.), 5)
    for i in range(3, 38):
        l = .020 * math.sin(min(1, (1 - s[i]) * 1.25 + .06) * math.pi * .5) * (.4 + .6 * min(1, s[i] * 4))
        for k in (-1, 1): a = 1.05 * k; d = np.array([math.sin(a), math.cos(a), 0]); u = np.linspace(0, 1, 9)[:, None]; P = C[i] + d * l * u + np.array([0, .004, 0]) * u ** 2; w = .0011 * np.sin(np.pi * np.linspace(.12, .96, 9)); O = np.stack([d[1] * w, -d[0] * w, 0 * w], 1); put(np.r_[P + O, P - O], [(j, j + 1, 9 + j + 1, 9 + j) for j in range(8)], M("org", 4., 1.)); rod(P, .00014, M("org", 9.), 4)
def toothbrush(): rod(curve([(0, -.052, 0), (.0006, -.02, 0), (0, .02, 0), (0, .046, 0), (0, .060, 0)], 40), np.interp(np.linspace(0, 1, 40), [0, .1, .4, .72, .8, 1], [.0022, .0032, .0028, .0017, .0032, .0030]), M("gls", .9), 12); [rod([(x + g_ * .0004, y, .002), (x * 1.3 + g_ * .0008, y + g_ * .0003, .011)], .00026, M("gls", 5.), 4) for y in np.arange(.043, .0605, .0019) for x in (-.0021, 0, .0021) for g_ in (-1, 0, 1)]; [rod([(x, y, .0004), (x, y, .0024)], .0006, M("met", 3.), 6) for y in np.arange(.043, .0605, .0019) for x in (-.0021, 0, .0021)]
def toothpaste():
    n, k = 40, 30; s = np.linspace(0, 1, n); a = np.arange(k) * TAU / k; g = np.random.default_rng(2); W = .0135 + 0 * s; H = np.interp(s, [0, .1, .5, 1], [.0004, .0012, .006, .0105]); Y = -.045 + .078 * s; bump = np.cumsum(g.normal(0, .0022, (n, k)), 0) * .25; put([(W[i] * math.cos(q), Y[i], (H[i] + bump[i, j]) * math.sin(q)) for i in range(n) for j, q in enumerate(a)], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)], M("met", 2.2, .34, "cast", 2.)); [plate([(-.0137, -.045 - h), (.0137, -.045 - h), (.0137, -.0436 - h), (-.0137, -.0436 - h)], -.0006, .0006 + h / 9, M("met", 3.)) for h in (0, .0016, .0032)]; lathe([(.0125, .033), (.0060, .0385), (.0052, .0385), (.0052, .046)], M("met", 2.2, .8), 26); lathe([(.0066, .0385), (.0074, .040), (.0068, .0505), (0, .0508)], M("gls", 1.2, 1.4), 26); helix((0, .0390, 0), (0, .0460, 0), .0054, 4, .0004, STEEL())
def pills():
    """A strip with three gone"""
    plate(rrect(.036, .060, .003), 0, .0002, M("met", 4.)); band(rrect(.0355, .0595, .003), .0006, 0, .0004, M("met", 8.)); g = np.random.default_rng(3)
    for i in range(10): x, y = (-.0088 if i % 2 else .0088), -.022 + .011 * (i // 2); ring(x, y, .0047, .0003, M("gls", 5.), .0015, 26); (i in (3, 8, 9)) or ball(x, y, .002, .0037, .0037, .0016, M("gls", 2.6), 20, 10); i in (3, 8, 9) and rod(curve([(x - .003, y - .002, 0), (x, y + .002, .001), (x + .003, y - .001, 0)], 12), .0004, M("met", 5.), 5)
def razor():
    """Knurled handle, a comb edge, and the slots in the blade that everybody knows"""
    lathe([(0, -.040), (.0040, -.040), (.0048, -.038), (.0048, -.034), (.0042, -.033)] + [(.0044 + .0004 * (i % 2), -.032 + i * .0009) for i in range(58)] + [(.0040, .021), (.0052, .023), (.0052, .026), (.0032, .028), (.0030, .034)], M("met", 2.2, 1.1), 28); [helix((0, -.032, 0), (0, .020, 0), .0046, s * 9, .00026, M("met", 4.)) for s in (1, -1)]; helix((0, .004, 0), (0, .036, 0), .0014, 15, .0003, STEEL()); w, h = .0215, .0058
    for x0, x1, y0, y1 in ((-w, w, .0034, h), (-w, w, -h, -.0034), (-w, -.0176, -.0034, .0034), (.0176, w, -.0034, .0034), (-.0142, -.0096, -.0034, .0034), (.0096, .0142, -.0034, .0034), (-.0060, -.0034, -.0034, .0034), (.0034, .0060, -.0034, .0034)): plate([(x0, .038 + y0), (x1, .038 + y0), (x1, .038 + y1), (x0, .038 + y1)], .0002 + x0 * .001, .0005 + x0 * .001, M("met", 11.))
    [rod([(x, .038 + s * .0052, -.001), (x, .038 + s * .0088, -.0004)], .0005, STEEL(), 6) for x in np.linspace(-.020, .020, 21) for s in (-1, 1)]; put([(x, .038 + .0082 * math.sin(a), .0018 + .0030 * math.cos(a)) for x in (-.0212, .0212) for a in np.linspace(-1.35, 1.35, 14)], [(i, i + 1, 14 + i + 1, 14 + i) for i in range(13)], M("met", 2.2, .7)); [rod([(x, .038, -.002), (x, .038, .003)], .0013, STEEL(), 10) for x in (-.0078, .0078)]
def belt(r=.030): t.belt_coil(r); q = np.linspace(TAU * 1.1, TAU * 5.4, 260); R = r * q / q[-1]; P = np.stack([R * np.cos(q), R * np.sin(q)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); [blocks(P[::3], T[::3], .0011, .0006, z, z + .0006, M("org", 9.)) for z in (.0325, .0332)]
def dryer():
    """Hers: the element, the fan, the motor, and a mile of cord"""
    lathe([(.0150, -.052), (.0158, -.050), (.0172, -.018), (.0205, .004), (.0215, .020), (.0190, .034), (.0120, .040)], M("gls", .8, 1.5), 48); lathe([(.0140, -.050), (.0155, -.018), (.0165, .000)], M("met", 2.2, .3), 40)
    for a in np.arange(6) * TAU / 6: c, s = math.cos(a) * .0112, math.sin(a) * .0112; helix((c, -.047, s), (c, -.006, s), .0016, 26, .00030, M("met", 4.2))
    for a in (0, TAU / 4): c, s = math.cos(a) * .0135, math.sin(a) * .0135; put([(-c, -.048, -s), (c, -.048, s), (c, -.004, s), (-c, -.004, -s)], [(0, 1, 2, 3)], M("gls", 1., 1.6))
    rod([(0, .006, 0), (0, .024, 0)], .0085, M("met", .7), 28); helix((0, .008, 0), (0, .022, 0), .0066, 16, .0005, M("met", 3.)); rod([(0, -.004, 0), (0, .034, 0)], .0009, STEEL(), 8)
    for a in np.arange(7) * TAU / 7: c, s = math.cos(a), math.sin(a); put([(c * .003 - s * .002, .026, s * .003 + c * .002), (c * .0165 - s * .006, .027, s * .0165 + c * .006), (c * .0165 + s * .001, .034, s * .0165 - c * .001), (c * .003, .032, s * .003)], [(0, 1, 2, 3)], M("gls", 1., 1.8))
    [rod([(x, .040, -math.sqrt(max(0, .012 ** 2 - x * x))), (x, .040, math.sqrt(max(0, .012 ** 2 - x * x)))], .0006, M("gls", 3.), 6) for x in np.linspace(-.011, .011, 9)]
    H = curve([(.014, .012, 0), (.034, .006, 0), (.058, -.004, 0), (.074, -.012, 0)], 40); rod(H, np.interp(np.linspace(0, 1, 40), [0, .5, 1], [.0098, .0088, .0098]), M("gls", .8, 1.5), 28); rod(H[4:36] + [0, .003, 0], .0006, M("met", 3.), 6); rod(H[4:36] - [0, .003, 0], .0006, M("met", 3.), 6); plate(rrect(.014, .006, .001) + [.044, .0015], .004, .008, M("met", .9)); [rod([(.040 + .004 * i, .0015, -.002), (.040 + .004 * i, .0015, .006)], .0007, STEEL(), 8) for i in range(3)]; [rod([(x, y, -.008), (x, y, .008)], .0010, STEEL(), 8) for x, y in ((.030, .0135), (.066, -.0145), (-.012, .028), (.012, -.030))]
def plug(): plate(rrect(.017, .021, .003), -.004, .004, M("gls", .9)); [plate(rrect(.0021, .015, .0003) + [x, .0175], -.0022, .0022, M("met", 2.4)) for x in (-.0042, .0042)]; [rod([(x, .005, -.001), (x, .012, .001)], .0013, STEEL(), 8) for x in (-.0042, .0042)]; [rod([(x, .004, -.003), (x, .004, .003)], .0017, STEEL(), 10) for x in (-.0042, .0042)]
def hairbrush(): t.hairbrush(); rod(curve([(-.0175, .018, .001), (-.0195, .045, .001), (-.012, .068, .001), (0, .074, .001), (.012, .068, .001), (.0195, .045, .001), (.0175, .018, .001), (0, .004, .001)], 80, True), .0007, M("org", 4.), 6, close=True); [ring(0, h, .0032, .0004, M("org", 6.), .003, 20) for h in (-.072,)]
def compact(): lathe([(.0205, -.003), (.0212, 0), (.0205, .003)], M("met", 2.2, .8), 60, "z"); ring(0, 0, .0206, .0007, STEEL()); plate(arc(0, 0, .0182, 0, 355, 70)[:, :2], .0008, .0015, M("gls", 5.)); plate(arc(0, -.0006, .0160, 0, 355, 60)[:, :2], -.0022, -.0006, M("org", 1.1)); q = np.linspace(0, TAU, 240, endpoint=False); [rod(np.stack([(r + .0012 * np.cos(8 * q + o)) * np.cos(q), (r + .0012 * np.cos(8 * q + o)) * np.sin(q), 0 * q + .003], 1), .00026, M("met", 5.), 5, close=True) for r, o in ((.0165, 0), (.0145, 3.1), (.0100, 0), (.0060, 3.1))]; [rod([(-.004, -.0212, 0), (.004, -.0212, 0)], .0013, STEEL(), 8), rod([(-.006, .0214, 0), (.006, .0214, 0)], .0015, STEEL(), 8)]
def cup(): real("tea_set_01", .062, {"": ("gls", .8, 1.1)}, only=["cup_small_01"])
def hat(size=.20):
    """Straw: one long plait, sewn to itself round and round"""
    real("fishermans_hat", size, {"": ("org", 1., .30, "cloth", 2.)}); n = 4200; q = np.linspace(0, TAU * 24, n); R = size * (.030 + .455 * q / q[-1]); wob = 1 + .045 * np.cos(2 * q + .7) + .012 * np.cos(3 * q); C = np.stack([R * wob * np.cos(q), R * wob * np.sin(q), 0 * q], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.stack([-T[:, 1], T[:, 0], 0 * q], 1)
    for ph in (0, TAU / 3, 2 * TAU / 3): rod(C + O * (.0011 * np.sin(R * q * 620 / R.mean() * .5 + ph))[:, None], .00042, M("org", 1.5), 4)
def straw_hat(size=.20):
    """The same hat, to be worn: the plait goes over the crown and out along the brim"""
    from scipy.spatial import cKDTree
    real("fishermans_hat", size, {"": ("org", 1., .30, "cloth", 2.)}); d = _C["fishermans_hat"]; V = d["V"].astype(float); lo, hi = V.min(0), V.max(0); V = (V - (lo + hi) / 2) * size / (hi - lo).max(); n = 6400; q = np.linspace(0, TAU * 26, n); R = size * (.012 + .478 * q / q[-1]); C = np.stack([R * np.cos(q), R * np.sin(q)], 1); d_, i_ = cKDTree(V[:, :2]).query(C, k=12); z = V[i_, 2].max(1); z = np.convolve(np.pad(z, 12, "edge"), np.hanning(25) / np.hanning(25).sum(), "valid"); k = d_[:, 0] < .012 * size / .2; C, z = C[k], z[k]; R = R[k]; q = q[k]; O = C / np.linalg.norm(C, axis=1, keepdims=True)
    for ph in (0, TAU / 3, 2 * TAU / 3): w = .0010 * np.sin(np.arange(len(C)) * 1.1 + ph); rod(np.c_[C + O * w[:, None], z + .0006 + .0005 * np.cos(np.arange(len(C)) * 1.1 + ph)], .00040, M("org", 1.4), 4)
def elephant(): real("carved_wooden_elephant", .050, {"": ("org", .8, 3.0, "wood", 1.6)}, up="y")
def duck(): real("rubber_duck_toy", .046, {"": ("org", 1., 2.4, "glass", .6)}, up="x"); lathe([(0, -.0205), (.0042, -.0205), (.0042, -.0165), (.0018, -.0160), (0, -.0160)], M("met", 2.), 18)
def opera(): real("vintage_binocular", .092, {"lens": ("met", 2.2, .5), "prism": ("met", 2.2, .4), "middle": STL, "": ("met", 2.2, .5)}); [ball(x, y, 0, .0085, .0016, .0085, M("gls", 1.6), 26, 10) for x in (-.021, .021) for y in (.030, .024, -.026)]
STL = ("met", 2.4, .8)
def cards():
    """Postcards, tied with string"""
    g = np.random.default_rng(9)
    for i in range(7):
        with at(g.normal(0, .0013), g.normal(0, .0013), .0009 * i, turn=g.normal(0, 1.7)): plate(rrect(.052, .074, .0008), 0, .0005, M("org", .9, None, "card")); band(rrect(.052, .074, .0008), .0005, 0, .0006, M("org", 1.6)); i % 2 and plate(rrect(.0085, .0105, .0003) + [.018, .029], .0006, .0009, M("org", 3.))
    for P in ([(-.027, .004), (0, .002), (.027, .005)], [(-.002, -.038), (.001, 0), (-.003, .038)]): [rod(curve(np.c_[np.array(P) + o, [.008] * 3], 50) + np.stack([.0002 * np.sin(np.arange(50) * 1.7), .0002 * np.cos(np.arange(50) * 1.7), 0 * np.arange(50)], 1), .0004, M("org", 7.), 5) for o in (0, .0009)]
    for s in (-1, 1): rod(curve([(0, .003, .009), (s * .010, .012, .010), (s * .015, .004, .010), (s * .005, .001, .009), (0, .003, .009)], 40), .0004, M("org", 7.), 5); rod(curve([(0, .003, .009), (s * .006, -.008, .010), (s * .012, -.019, .009)], 20), .0004, M("org", 7.), 5)


# ---- soft things: knitted, folded, rolled
def soft(tex, w, h, mm=1., seed=1, wave=.004, bend=0.):
    """A folded piece: a flat tube with its own edges, never straight"""
    import cloth as c
    nv, nu = 46, 40; y = np.linspace(-h / 2, h / 2, nv); g = np.random.default_rng(seed); n = np.convolve(g.normal(0, 1, nv + 12), np.hanning(13) / 6, "valid"); half = w / 2 + wave * n * .5; mid = wave * np.convolve(g.normal(0, 1, nv + 12), np.hanning(13) / 6, "valid") * .5; X, u = c.tube(np.stack([mid + bend * (y / h) ** 2, y], 1), np.tile([[1., 0]], (nv, 1)), half, nu, .009, c.folds(seed, lambda v: .0022 + 0 * v, (2.1, 3.7, 5.3)), seed=seed); X[..., 1] += .7 * wave * np.sin(u * 3 + seed)[None, None] * np.abs(y / h * 2)[None, :, None] ** 3; return t.cloth(X, tex, mm)
def jumper(k=1.): soft("knit", .285, .330, .60 * k, 3); [sleeve_(a) for a in ([(-.15, .10), (-.02, .06), (.09, -.03), (.11, -.12)], [(.15, .10), (.02, .05), (-.08, -.04), (-.11, -.13)])]
def sleeve_(P, w=.040, tex="knit_arm", mm=.42):
    import cloth as c
    C, d, L = c.smooth_path(P, 60); X, u = c.tube(C, np.stack([-d[:, 1], d[:, 0]], 1), np.linspace(w, w * .72, 60), 24, .008, seed=len(P)); return t.cloth(X, tex, mm)
def sock(P=((0, .07), (.002, .02), (.004, -.012), (.022, -.034), (.052, -.040)), w=.0165, mm=.95): return sleeve_(P, w, "sock", mm)
def socks():
    """Rolled into each other"""
    q = np.linspace(.6, TAU * 2.55, 200); R = .0045 + .0195 * q / q[-1]; P = np.stack([R * np.cos(q), R * np.sin(q) * .86], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); g = np.random.default_rng(7); w = .0017 * (1 + .25 * np.sin(q * 9)); plate(np.r_[P + N * w[:, None], (P - N * w[:, None])[::-1]], -.014, .014, M("org", .24, None, "cloth", 3.)); [rod(np.c_[P + N * o, 0 * q + z], .00028, M("org", 5.), 4) for o in (-.0012, .0012) for z in np.linspace(-.012, .012, 5)]
def jeans(): soft("jeans", .270, .190, .95, 8, .003); [rod([(x, y, .010), (x, y, .013)], .0021, M("met", 2.6), 12) or ring(x, y, .0021, .0005, STEEL(), .012, 14) for x, y in ((-.112, .062), (-.062, .066), (.112, .062), (.062, .066), (-.108, .020), (.108, .020))]; ring(0, .078, .0052, .0011, STEEL(), .012, 26); plate(arc(0, .078, .0042, 0, 350, 24)[:, :2], .0115, .0125, M("met", 3.)); P = np.stack([0 * np.arange(26) + .004, .066 - .0023 * np.arange(26)], 1); T = np.tile([[0, 1.]], (26, 1)); [blocks(P[s::2], T[s::2], .0014, .0030, .011, .0125, M("met", 3.4), .001 * (1 if s else -1)) for s in (0, 1)]
def cardigan(): soft("lace", .330, .250, .62, 12); [t.button((.004, y, .012), .0044) for y in np.linspace(-.105, .105, 7)]
def mittens():
    """On a string, so neither gets lost"""
    for s in (-1, 1):
        with at(s * .024, 0, 0, turn=s * 9):
            import cloth as c
            C, d, L = c.smooth_path([(0, -.024), (0, 0), (0, .021)], 40); q = np.linspace(0, 1, 40); X, u = c.tube(C, np.stack([-d[:, 1], d[:, 0]], 1), np.interp(q, [0, .25, .35, .75, .92, 1], [.0088, .0088, .0125, .0125, .0085, .001]), 22, .006, seed=4); t.cloth(X, "sock", .95); C, d, L = c.smooth_path([(-s * .009, -.004), (-s * .016, .003), (-s * .019, .011)], 24); q = np.linspace(0, 1, 24); X, u = c.tube(C, np.stack([-d[:, 1], d[:, 0]], 1), np.interp(q, [0, .7, 1], [.0052, .0050, .0006]), 14, .004, seed=5); t.cloth(X, "sock", .95)
    P = curve([(-.027, -.024, 0), (-.022, -.040, 0), (-.004, -.034, 0), (.006, -.044, 0), (.020, -.041, 0), (.027, -.024, 0)], 90); [rod(P + np.stack([.0006 * np.cos(np.arange(90) * .8 + o), .0006 * np.sin(np.arange(90) * .8 + o), 0 * np.arange(90)], 1), .00042, M("org", 6.), 5) for o in (0, 2.1, 4.2)]
def brick(letter):
    """A wooden block with a letter let into it"""
    s = .0118; plate(rrect(2 * s, 2 * s, .0014), -s, s, M("org", .30)); band(rrect(1.72 * s, 1.72 * s, .001), .0009, s, s + .0006, M("org", 5.)); S = dict(A=[[(-.5, -.6), (0, .65), (.5, -.6)], [(-.3, -.12), (.3, -.12)]], B=[[(-.4, -.6), (-.4, .6), (.15, .6), (.36, .32), (.12, .04), (-.4, .04)], [(.12, .04), (.44, -.27), (.15, -.6), (-.4, -.6)]])[letter]; [rod(np.c_[np.array(p) * s, [s] * len(p)], .0011, M("org", 7.), 6) for p in S]
def tag():
    """The label on the handle"""
    plate(np.concatenate([[(-.011, -.022), (.011, -.022), (.011, .014), (.006, .021), (-.006, .021), (-.011, .014)]]), 0, .0011, M("org", 1.6)); band(rrect(.0165, .026, .001) + [0, -.005], .0006, .0012, .0018, M("met", 4.)); ring(0, .0155, .0022, .0006, STEEL(), .001, 18); rod(curve([(0, .0155, 0), (.004, .028, .002), (.001, .040, 0), (-.004, .028, -.002), (0, .0155, 0)], 40), .0008, M("org", 5.), 6); [rod([(-.0065, y, .0015), (g, y, .0015)], .0003, M("met", 2.6), 4) for y, g in ((-.001, .006), (-.005, .003), (-.009, .0055))]
