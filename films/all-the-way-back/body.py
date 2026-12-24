"""One body for everybody. The same bones in the same order for a girl, an ape, a thing the size of a mouse, a wolf and a dog; only the lengths change, and `at(u)` gives the lengths of the one who stands at u along the line
(0 the girl, .5 the one they all come from, 1 the dog).

Lengths are in trunks (hip to shoulder), and U is the trunk in metres. x right along the line, y out to sea, z up; everybody faces the sea."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../good-dog")); from sculpt import Lump, one, curve, noise
NAMES = "U hip lean arch cw cd ww hw sh nk na nr hr sl sr st sp face er eh flop ua fa ar br th sk ft lr kr fx fy hold jz gap tl tr fur tfur hair hem flare cloth tone".split()
# u     U    hip  lean arch | cw   cd   ww   hw   sh | nk  na  nr  | hr   sl   sr   st   sp face| er   eh  flop| ua   fa   ar   br | th   sk   ft   lr   kr | fx   fy |hold jz   gap | tl   tr | fur  tfur hair | hem  flare cloth tone
KEYS = """
0  .37  1.70  0  -.03  0.22  .19  0.185  .29  0.255  0.2  6  .095  .235  .25  .13  .04  8  1.  0.028  0  0  .54  .50  0.054  .046  .82  .80  .30  .13  .075  .15  0  1  1.55  1.45  .0  .02  .0  .0  1.1  .72  .52  1.  .30
.035  .50  1.74  0  -.03  0.225  0.17  0.165  0.295  0.285  0.24  7  .10  .178  .19  .11  .03  8  1.  0.028  0  0  .56  .50  0.054  .050  .85  .82  .30  .15  .085  .15  0  1  1.42  1.50  .0  .02  .0  .0  1.0  .80  0.58  1.  .30
.09  .49  1.72  2  -.01  0.235  0.18  0.18  0.3  0.295  0.23  8  .105  .180  .19  .11  .03  8  1.  0.028  0  0  .57  .51  0.058  .055  .84  .81  .30  .16  .090  .16  0  1  1.42  1.50  .0  .02  .0  .0  1.5  .12  0.62  1.  .28
.135  .49  1.68  5  .02  0.265  .22  0.225  .33  0.32  0.19  14  .12  .182  .20  .12  .04  8  .85  0.028  0  0  .57  .52  0.072  .060  .82  .79  .30  .17  .100  .18  0  1  1.36  1.52  .0  .02  0.055  .02  1.3  0.6  0.43  0.6  .26
.18  .48  1.62  7  .05  .31  .23  .29  .32  0.36  0.15  16  .13  .172  .22  .13  .06  8  .55  0.036  0  0  .58  .54  .094  .064  .78  .75  .30  .17  .105  .20  0  1  1.26  1.50  .0  .02  0.08  .05  0.55  1.25  0.33  0.05  .24
.225  .43  1.36  13  .09  .32  .25  .33  .33  0.37  0.13  20  .14  .165  .27  .14  .08  8  .22  .055  0  0  .60  .57  .098  .068  .69  .65  .30  .17  .105  .23  0  1  .92  1.46  .0  .02  0.11  .08  0.18  1.3  .33  .0  .22
.265  .43  .86  24  0.11  0.3  .26  0.3  .34  .38  0.14  24  .14  .165  0.27  .14  .09  10  .06  .065  0  0  .62  .60  .100  .070  .62  .58  .30  .17  .105  .28  .10  1  .42  1.42  .0  .03  .14  .10  .05  1.0  .33  .0  .22
.305  .40  .32  16  .16  0.29  .26  0.3  0.335  .37  0.15  26  .13  .172  0.29  .13  .09  12  0  .075  0  0  .60  .58  .092  .064  .60  .56  .32  .17  .100  .34  .42  1  .10  1.30  .12  .04  .15  .12  0  .5  .33  .0  .24
.35  .27  .24  20  0.14  0.265  .24  0.265  0.315  .30  .13  30  .12  .205  0.33  .12  .075  14  0  .085  0  0  .54  .52  .078  .052  .60  .58  .36  .15  .085  .32  .42  .8  .07  1.14  1.2  .055  .15  .16  0  .4  .3  .0  0.26
.40  .150  .22  26  0.13  0.26  .22  0.28  .34  .25  .14  40  .12  .240  0.38  .11  .055  16  0  0.095  .15  0  .50  .48  .068  .044  .60  .60  .42  .14  .070  .30  .40  .25  .06  1.02  1.7  .060  .15  .26  0  .4  .3  .0  .36
.45  .090  .22  32  0.12  0.25  .21  0.28  .33  .20  .14  46  .13  .255  0.4  0.095  0.028  18  0  0.115  .08  0  0.5  0.52  .060  .038  .52  .52  .42  .13  .060  .28  .36  .0  .05  .98  1.6  .042  .14  .09  0  .4  .3  .0  0.3
.50  .066  .22  36  0.12  0.25  .21  0.28  .33  .18  .14  48  .14  .265  0.42  0.095  0.022  20  0  0.12  0  0  0.5  0.52  .058  .036  .48  .48  .42  .13  .056  .26  .34  .0  .05  .96  1.5  .036  .14  .05  0  .4  .3  .0  .30
.56  .096  .22  36  0.12  0.235  .21  0.26  .31  .17  .17  44  .13  .230  0.4  0.09  0.028  18  0  0.105  .08  0  0.49  0.52  .058  .038  .50  .50  .42  .13  .058  .25  .34  .0  .05  .95  1.6  .045  .13  .08  0  .4  .3  .0  .28
.625  .170  .21  37  0.1  0.215  .22  0.23  0.27  .16  .24  38  0.125  0.182  0.36  0.09  0.034  16  0  0.08  0.25  0  0.47  0.51  .058  .038  .54  .54  .42  .13  .058  0.21  .34  .0  .05  .95  1.6  .055  0.05  .13  0  .4  .3  .0  .30
.70  .250  .20  38  .09  0.19  .23  0.19  0.245  .15  .30  32  0.125  0.165  0.345  0.085  0.036  15  0  0.088  0.55  0  0.47  0.54  .056  .038  .56  .56  .42  .13  .056  0.19  .33  .0  .05  .95  1.3  .060  0.055  .18  0  .4  .3  .0  .34
.77  .340  .20  38  .08  0.18  .235  0.185  0.235  .15  .33  28  0.13  0.152  0.325  0.08  0.034  15  0  0.098  0.85  0  .47  .56  .056  .038  .57  .57  .42  .13  .056  0.18  .33  .0  .05  .95  1.1  .070  0.06  .20  0  .4  .3  .0  .40
.84  .460  .20  39  .07  .175  .245  .19  0.235  .15  .35  26  0.14  0.143  0.31  0.08  0.036  14  0  0.09  0.85  0  .47  .58  .056  .040  .57  .57  .42  .13  .056  0.18  .32  .0  .05  .95  .95  .070  0.058  .17  0  .4  .3  .0  0.32
.92  .590  .20  39  .06  0.195  .255  .20  0.24  .16  .36  26  0.15  0.14  0.305  0.084  0.04  14  0  0.082  0.85  0  .47  .58  .060  .044  .57  .57  .42  .14  .060  0.18  .32  .0  .05  .95  .85  .070  0.058  .16  0  .4  .3  .0  .30
1.  .460  .20  37  .06  0.2  .250  .20  0.245  .17  .34  22  0.135  0.156  0.305  0.088  0.044  14  0  0.135  0.6  1  .47  .56  .062  .046  .57  .57  .42  .14  .060  0.19  .32  .0  .05  1.0  .75  .055  0.045  .13  0  .4  .3  .0  .44
"""
T = np.array([[float(v) for v in r.split()] for r in KEYS.strip().splitlines()]); assert T.shape[1] == len(NAMES) + 1, T.shape
class Par(dict): __getattr__ = dict.__getitem__


def at(u, seed=None):
    """the lengths at u; with a seed, somebody in particular (nobody is exactly the average)"""
    from scipy.interpolate import PchipInterpolator
    q = {n: PchipInterpolator(T[:, 0], np.log(T[:, i + 1]) if n == "U" else T[:, i + 1])(np.clip(u, 0, 1)) for i, n in enumerate(NAMES)}; q["U"] = np.exp(q["U"]); q = Par({k: float(v) for k, v in q.items()})
    if seed is not None:
        g = np.random.default_rng(int(seed) + 991); f = lambda s: float(np.exp(np.clip(g.normal(), -1.8, 1.8) * s)); q["U"] *= f(.022)
        for n, s in dict(hip=.012, cw=.04, ww=.06, hw=.04, sh=.03, nk=.06, hr=.02, sl=.03, er=.05, ua=.015, fa=.015, tl=.05, fur=.08, hem=.10, hair=.35, flare=.12).items(): q[n] *= f(s)
        q["hair"] *= float(1 - .55 * q["cloth"] * g.uniform() ** 1.5 * (u > .04)); q["lean"] += g.normal() * 1.2; q["tone"] = float(np.clip(q["tone"] + g.normal() * .05, .1, .8)); q["bun"] = float(q["cloth"] * g.uniform() * (.0 if u < .04 else 1)); q["seed"] = int(seed)
    else: q["bun"] = 0.; q["seed"] = 0
    return q


def ear_way(e, eh, flop, z):
    """which way the ear goes at z of its length. A pricked ear does not swing down sideways, it folds: the tip tips over forwards first, and the rest follows it"""
    n = lambda v: v / np.linalg.norm(v); w = np.clip(flop * 1.8 - .8 * (1 - z), 0, 1); w = w * w * (3 - 2 * w); a, b = np.radians(np.interp(eh, [0, 1], [38, 62])), 0; b = a - np.radians(122); y = .10 - .22 * eh; o = np.array([e * .85, .75, -.1])
    up = n((1 - w) ** 2 * n(np.array([e * np.cos(a), y, np.sin(a)])) + 2 * w * (1 - w) * np.array([e * .45, 1.1, .35]) + w * w * n(np.array([e * np.cos(b), y, np.sin(b)]))); out = (1 - w) ** 2 * o + 2 * w * (1 - w) * np.array([e * .2, .1, -1.]) - w * w * o; out = n(out - up * (out @ up)); return np.stack([np.cross(out, up), out, up], 1), up
def bend(a, b, l1, l2, pole):
    """where the elbow or knee is"""
    a, b, pole = (np.asarray(v, float) for v in (a, b, pole)); d = b - a; L = np.linalg.norm(d); e = d / L; L = np.clip(L, abs(l1 - l2) + 1e-6, (l1 + l2) * .9995); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = pole - e * (pole @ e); p /= np.linalg.norm(p) + 1e-9
    return a + e * x + p * h, a + e * L


class Body:
    """`shape` is the lumps; beside each one: which way its hair lies, how long, and what it moves with"""
    def __init__(B, q, left=None, right=None):
        """left, right: where its two hands are held, in metres from its own feet"""
        B.q = q; U = q.U; B.L = Lump(s=1.); B.flow = []; B.fur = []; B.part = []; c, s = np.cos(np.radians(q.lean)), np.sin(np.radians(q.lean)); d = np.array([0, s, c]); back = np.array([0, -c, s])
        H = np.array([0, 0, q.hip]) - (0, s * .42, 0); S = H + d; M = (H + S) / 2 + back * q.arch; na = np.radians(q.na); nd = np.array([0, np.sin(na), np.cos(na)]); N = S + nd * q.nk; C = N + nd * q.hr * .75; B.neck = (S + nd * q.nk * .55) * U; B.head = C * U; B.S = S * U; B.H = H * U
        R = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); k = .10; F = q.fur
        def add(kind, stuff, *a, flow=(0, 0, -1), fur=None, part=0, **kw):
            n = len(B.L.rows); kw["k"] = kw.get("k", k) * U; f = lambda v: np.asarray(v, float) * U
            if kind == "egg": B.L.egg(stuff, f(a[0]), f(a[1]), a[2] if len(a) > 2 else None, **kw)
            else: B.L.limb(stuff, f(a[0]), f(a[1]), **kw)
            for i in range(n, len(B.L.rows)): B.flow.append(np.asarray(flow, float)); B.fur.append((F if fur is None else fur) * U); B.part.append(part)
        down = -d * .8 + (0, 0, -.25)
        add("egg", "skin", H + d * .06 + back * .02, (q.hw * .92, q.cd * .95, .26), R, flow=down, k=.16)
        add("limb", "skin", [H + d * .1, M, S - d * .22], [q.ww * .88, q.ww * .97, q.cw * .95], flow=down, k=.18)
        add("egg", "skin", S - d * .30 - back * q.cd * .12, (q.cw, q.cd, .38), R, flow=down, k=.20)
        add("egg", "skin", S - d * .09 + back * .02, (q.sh * .84, q.cd * .66, .15), R, flow=down, k=.20)
        add("limb", "skin", [S - nd * .05, N], [q.nr * 1.25, q.nr], flow=-nd + (0, 0, -.3), k=.16, fur=F * 1.15, part=1)
        # ---- the head: cranium, muzzle, and a face that comes forward out of it or goes back in
        h = q.hr; sp = np.radians(q.sp); f = np.array([0, np.cos(sp), -np.sin(sp)]); ap = 1 - q.face; hf = F * .55
        add("egg", "skin", C, (h * .84, h * 1.06, h * .98), flow=(0, -1, -.25), part=2, k=.03, fur=hf)
        if ap > .02:
            m = (.35 + .65 * ap); tip = C + f * q.sl - (0, 0, h * .20); add("limb", "skin", [C + f * h * .50 - (0, 0, h * .16), C + f * (h * .6 + (q.sl - h * .6) * .5) - (0, 0, h * .20), tip], np.array([q.sr * 1.05, q.sr * .42 + q.st * .52, q.st]) * m, flow=(0, -1, 0), part=2, k=.05, fur=hf * .4)
            add("limb", "skin", [C + f * h * .35 - (0, 0, h * .52), C + f * (q.sl - q.st * 1.6) - (0, 0, h * .20 + q.st * 1.25)], np.array([q.sr * .62, q.st * .62]) * m, flow=(0, -1, 0), part=2, k=.018, fur=hf * .5); add("egg", "skin", tip + f * q.st * .75 + (0, 0, q.st * .35), np.array([.62, .5, .5]) * q.st * m, part=2, k=.01, fur=0)
        if q.face > .02:
            w = q.face; add("egg", "skin", C + (0, h * .42, -h * .52), (h * .56, h * .56, h * .50), flow=(0, -1, -.3), part=2, k=.05, fur=0); add("limb", "skin", [C + (0, h * .95, h * .02), C + (0, h * 1.20, -h * .26)], [h * .07, h * .115], part=2, k=.03, fur=0)
            add("egg", "skin", C + (0, h * .97, -h * .52), (h * .24, h * .13, h * .13), part=2, k=.03, fur=0); add("egg", "skin", C + (0, h * .86, -h * .88), (h * .22, h * .17, h * .14), part=2, k=.05, fur=0)
        brow = float(np.interp(q.face, [0, .3, .8, 1], [0, .5, .5, 0]))
        if brow > .05: add("egg", "skin", C + (0, h * .92, h * .22), (h * .55, h * .16 * brow, h * .13), part=2, k=.04, fur=hf)
        for i, e in enumerate((-1, 1)):
            r = q.er; el = np.radians(np.interp(q.eh, [0, .3, 1], [30, 44, 58]) * (1 - .85 * q.face) - 6 * q.flop); base = C + np.array([e * np.cos(el) * .80, -.10 - .06 * q.eh, np.sin(el) * .94]) * h; way = [ear_way(e, q.eh, q.flop, z) for z in np.linspace(0, 1, 11)]; rz = r * (1.0 + .30 * q.eh + .1 * q.flop)
            at_ = base - way[0][1] * rz * .20
            for z, (Q, up) in zip(np.linspace(0, 1, 11), way): at_ = at_ + (up * rz * .165 if z > 0 else 0); wd = (1 - q.eh) * np.sqrt(max(1 - (z * 1.7 - .7) ** 2, .10)) + q.eh * (.86 * (1 - z ** 1.5) ** .9 + .09 + .10 * q.flop * (1 - z)); add("egg", "skin", at_, (r * wd, r * (.24 - .08 * z + .24 * (1 - q.eh)), rz * .27), Q, flow=up, part=3 + i, k=.015, fur=F * .30)
        # ---- arms: held out to the ones on both sides, or down in front as legs
        B.hands = []
        for e, J in ((-1, left), (1, right)):
            a = S + np.array([e * q.sh, 0, 0]) - d * .06; J = np.array([e * q.gap / 2, .02, q.jz]) if J is None else np.asarray(J, float) / U; G = np.array([e * q.sh * .62, S[1] + .02 + .10 * (1 - q.hold), q.br]); t = J * q.hold + G * (1 - q.hold); lift = q.hold * (1 - q.hold) * .3; t = t + (0, .1 * lift, lift)
            el, w = bend(a, t, q.ua, q.fa + .07 * q.hold, (e * .35, -1, -.2) if q.hold > .5 else (e * .15, -1, -.1)); B.hands.append(w * U)
            add("egg", "skin", a - (e * .02, 0, 0), (q.ar * 1.35, q.ar * 1.5, q.ar * 1.6), flow=el - a, k=.10); add("limb", "skin", [a, el, w], [q.ar * 1.15, q.ar * .82, q.br], flow=w - a, k=.05, fur=F * .8); fl = w - el; fl /= np.linalg.norm(fl); tip = fl * .05 * q.hold + np.array([0, .10, 0]) * (1 - q.hold); add("limb", "skin", [w, w + tip * (1 - .3 * q.hold)], [q.br * 1.15, q.br * 1.1], flow=fl, k=.03, fur=F * .25)
            if q.hold > .5:  # fingers, closed round the hand next to them
                sz = q.br / .05; ac = np.array([0, 1., 0]); ac -= fl * (fl @ ac); ac /= np.linalg.norm(ac); inn = np.cross(fl, ac) * -e; mine = 1 if e < 0 else -1; pm = w + fl * .045 * sz
                for j in range(4): o = pm + ac * (j - 1.5) * .023 * sz; L_ = (.9, 1., .95, .78)[j]; add("limb", "skin", [o, o + (fl * .038 + inn * .016 * mine) * sz * L_, o + (fl * .052 + inn * .052 * mine) * sz * L_, o + (fl * .030 + inn * .072 * mine) * sz * L_], [.0125 * sz, .0120 * sz, .0112 * sz, .0095 * sz], flow=fl, k=.006, fur=0)
                add("limb", "skin", [w + fl * .01 * sz - ac * .03 * sz, w + (fl * .045 - ac * .047 + inn * .020 * mine) * sz, w + (fl * .065 - ac * .034 + inn * .048 * mine) * sz], [.017 * sz, .0135 * sz, .0105 * sz], flow=fl, k=.008, fur=0)
        # ---- legs
        for e in (-1, 1):
            a = H + np.array([e * q.hw * .50, .02, 0]); an = np.array([e * q.fx, q.fy - s * .42 * (q.hip < .5), q.kr * 1.05]); an[1] = q.fy + (H[1] if q.hip < .5 else H[1] * .6); kn, an = bend(a, an, q.th, q.sk, (e * .45, 1, .5)); add("limb", "skin", [a, (a + kn) / 2 + (e * .02, 0, 0), kn], [q.lr * 1.05, q.lr * .98, q.kr * 1.15], flow=kn - a + (0, -.2, -.5), k=.09, fur=F * .62); add("limb", "skin", [kn, (kn * .62 + an * .38) - (0, q.kr * .35, 0), an], [q.kr * 1.05, q.kr * 1.08, q.kr * .66], flow=an - kn, k=.04, fur=F * .8)
            add("limb", "skin", [an - (0, q.kr * .4, q.kr * .35), an + (e * .02, q.ft * .75, -q.kr * .45)], [q.kr * .66, q.kr * .62], flow=(0, 1, 0), k=.03, fur=F * .25)
        # ---- the tail, down on the sand and over to the next one's
        B.tail = None
        if q.tl > .06:
            b = H - d * .16 + back * q.cd * .80; g = max(q.tr * 1.0, .02); Q = np.array([b, b + (.06, -.16, -.10), (b[0] + .22, b[1] - .30, g), (b[0] + .48 * min(1, q.tl), b[1] - .33, g), (b[0] + .78 * min(q.tl, 1.3), b[1] - .22, g), (b[0] + 1.05 * min(q.tl, 1.35), b[1] - .10, g)]); Q[1, 2] = max(Q[1, 2], g + .05); n = 12
            P = curve(Q, 60); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = np.stack([np.interp(np.linspace(0, min(q.tl, L[-1]), n), L, P[:, i]) for i in range(3)], 1); w = np.linspace(0, 1, n); rr = q.tr * (1.0 - .45 * w ** 2); full = np.interp(w, [0, .25, .7, 1], [.5, 1, 1.05, .8])
            for i in range(n - 1): add("limb", "skin", [P[i], P[i + 1]], [rr[i], rr[i + 1]], flow=P[i + 1] - P[i], k=.03, fur=q.tfur * .5 * full[i], part=10 + i / (n - 1.))
        # ---- hair and clothes, for as long as there are any
        if q.hair > .04:
            v = min(q.hair, 1.); b = q.bun; top = C + (0, -h * .16, h * .14); add("egg", "hair", top, (h * (.90 + .12 * v), h * (1.02 + .06 * v), h * (.98 + .06 * v)), flow=(0, -.7, -.7), k=.03, fur=.10, part=2)
            if b > .70: add("egg", "hair", C + (0, -h * 1.12, h * (.05 + .9 * (b - .7))), (h * .46, h * .42, h * .42), flow=(.8, 0, -.6), k=.03, fur=.05, part=2)
            else:
                l = q.hair * (.35 + .75 * v); gr = float(np.clip((q.hair - .22) / .55, 0, 1)); top = C + (0, -h * .5, -h * .15); P = [C + (0, -h * .45, -h * .1), C + (0, -h * .72 - .02, -h * 1.1), S + (0, -q.cd * 1.02 - .02, -.02 - .30 * l), S + (0, -q.cd * 1.16 - .02, -.10 - .62 * l)]; add("limb", "hair", [top + (np.asarray(z) - top) * (.12 + .88 * gr) for z in P], [h * .80, h * (.62 + .2 * v), h * (.50 + .28 * v), h * .30], flow=(0, 0, -1), k=.05, fur=.13, part=1)
        if q.cloth > .10:
            cl = np.clip(q.cloth, 0, 1); hem = max(q.hem, .1); w = H + (0, 0, .30); g = np.random.default_rng(q.seed + 5)
            ph = g.uniform(0, 6.28, 3); thin = float(np.clip((cl - .10) / .45, 0, 1)); cf = .03 * thin + (F * 1.1 + .02) * (1 - thin); dn = (0, 0, -1); g1 = lambda a: 1 + (a - 1) * thin - .012 * (1 - thin)
            add("egg", "cloth", H + d * .06 + back * .02, (q.hw * g1(1.06), q.cd * g1(1.14), .30), R, k=.08, fur=cf, flow=dn); add("limb", "cloth", [H + d * .1, M, S - d * .22], [q.ww * g1(1.09), q.ww * g1(1.13), q.cw * g1(1.09)], k=.14, fur=cf, flow=dn); add("egg", "cloth", S - d * .30 - back * q.cd * .12, (q.cw * g1(1.13), q.cd * g1(1.18), .38), R, k=.14, fur=cf, flow=dn); add("egg", "cloth", S - d * .10 + back * .02, (q.sh * .92, q.cd * .76, .15), R, k=.16, fur=cf, flow=dn)
            if hem < q.hip - .15: add("limb", "cloth", [w - (0, 0, .05), H * (1, 1, 0) + (0, 0, (hem + q.hip) / 2), H * (1, 1, 0) + (0, 0, hem)], [q.ww * 1.1, (q.hw * 1.15 + q.flare) / 2, q.flare], k=.08, fur=cf * 1.2, flow=(0, 0, -1), part=6)
            for e in (-1, 1): a = S + np.array([e * q.sh, 0, 0]) - d * .06; t = B.hands[(e + 1) // 2] / U; el, w2 = bend(a, t, q.ua, q.fa + .07, (e * .35, -1, -.2)); z = (.80 + .16 * g.uniform()) * thin; arm = 1 + .35 * thin; add("limb", "cloth", [a, el, el * (1 - z) + w2 * z], [q.ar * 1.2 * arm, q.ar * .93 * arm, q.br * 1.07 * arm], k=.09, fur=cf, flow=w2 - a)
            B.folds = (ph, hem * U, q.flare * U, (q.hip + .2) * U)

    def solid(B, h=None):
        h = h or max((B.head[2] + B.q.hr * B.q.U) / 150, B.q.U / 90); out = B.L.solid(h)
        if "cloth" in out:  # the skirt is a bell: open under the hem, and it hangs in folds
            V, F = out["cloth"]; ph, hem, fl, top = B.folds; a = np.arctan2(V[:, 1] - B.H[1], V[:, 0]); w = np.clip((top - V[:, 2]) / (top - hem + 1e-6), 0, 1) ** 1.4; r = 1 + w * (.055 * np.sin(9 * a + ph[0]) + .040 * np.sin(14 * a + ph[1]) + .03 * np.sin(5 * a + ph[2])); V[:, 0] *= r; V[:, 1] = B.H[1] + (V[:, 1] - B.H[1]) * r; low = V[:, 2] < hem; V[low, 2] = hem + (V[low, 2] - hem) * .12
        return out
