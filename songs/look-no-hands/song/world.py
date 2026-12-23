"""One street, one evening. Nearly everything here is from the USC optical sound library: noises made for old films, CC0.

They are where they are because they already agree with the song. The sprinkler ticks eighths at 168 on its own. 
The train whistles F over F. Each thing is in the street first and in the band later."""
import numpy as np
from paperband.world.field import found
from paperband import SR
from paperband.sound import band, both, put, room, silence, trim
from . import bike
from .score import SCORE as s, TUNE

N, SEC = s.N, s.N / SR
A = s.at


def curve(*pts):
    """A fader: (seconds, dB) points, straight lines in between."""
    t = np.arange(0, N + 480, 480) / SR
    g = 10 ** (np.interp(t, [p[0] for p in pts], [p[1] for p in pts]) / 20)
    return np.interp(np.arange(N), t * SR, g).astype("f")[:, None]


def looped(name, begin, long, seconds, fade=1.5):
    x = found(name, begin, long)
    m = round(fade * SR)
    out = np.zeros((round(seconds * SR) + m, 2), "f")
    w = np.sqrt(np.linspace(0, 1, m, dtype="f"))[:, None]
    y = x.copy()
    y[:m] *= w
    y[-m:] *= w[::-1]
    for a in range(0, len(out), len(y) - m):
        k = min(len(y), len(out) - a)
        out[a: a + k] += y[:k]
    return out[: round(seconds * SR)]


def far(y, hz=2600, much=1.0, long=1.8):
    y = band(y, 180, hz)
    return .35 * y + much * room(y, long, 1.1, hz)


def street():
    """Swallows, and children a few gardens away. Loud at the start, on the hill and at the end; only air in between."""
    out = silence(N)
    a = looped("3572", 4, 20, SEC)
    a = band(a, 700, 9000)
    a *= .1 / a.std()
    k = far(looped("kids", 6, 40, SEC), 2400, 1.0, 2.2)
    k *= .1 / k.std()
    h, c, r, e = A(s.S("hill")), A(s.S("coast")), A(s.S("roll")), A(s.S("end"))
    v = A(s.S("verse"))
    out += a * curve((0, -40), (.5, -13), (v - 1.5, -13), (v + 1, -27), (A(s.S("pre")), -30), (A(s.S("chorus")), -60), (A(s.S("verse2")), -34), (c, -60), (c + 5, -26), (h + 10, -30), (r, -40), (r + 9, -70), (e, -50), (e + 2, -13), (SEC, -17))
    out += k * curve((0, -40), (.8, -21), (v - 1, -20), (v + 3, -40), (c, -60), (c + 3, -26), (c + 8, -22), (h + 5, -34), (h + 9, -70), (e, -70), (e + 3, -22), (SEC, -24))
    return out


CHK = [.046, .216, .382, .552, .732, .916, 1.104, 1.29, 1.452, 1.658, 1.84, 2.02, 2.202]


def sprinkler():
    """Twelve strokes and a return: two bars. The strokes walk across the lawn and the return runs back, always into a first beat."""
    x = found("rainbird").mean(1)
    x = x / np.abs(x).max()
    cut = lambda a, long, f=.03: trim(both(x[round((a - .004) * SR): round((a - .004 + long) * SR)].copy()), .001, f)
    strokes = [cut(q, .15) for q in CHK]
    back = cut(2.366, .72, .08)
    out, soft = silence(N), silence(N)
    rng = np.random.default_rng(8)
    busy = [(r[0][0] - .06, r[-1][0] + r[-1][2]) for _, r in TUNE]
    on = {"open": 1, "verse": .8, "pre": .75, "verse2": .85, "pre2": .75}
    for name, g in on.items():
        b, k = s.form[name]
        for i in range(k):
            if name.startswith("pre") and i >= 4:
                continue
            for e in range(8):
                j = (i % 2) * 8 + e
                if name.startswith("pre") and i == 3 and e > 3 or j > 12:
                    continue
                pan = -.8 + 1.5 * j / 12
                t = A(b + i, e / 2)
                under = any(p <= t < q for p, q in busy)  # it waits while she sings and speaks up when she stops
                if name == "verse2" and under:
                    continue
                if j == 12:
                    for w in range(6):  # the run back, cut into the five places it passes on the way
                        put(out, trim(back[round(w * .115 * SR): round((w + 1.25) * .115 * SR)].copy(), .004, .02), t + w * .115, 20 * np.log10(g) - 3, .7 - 1.5 * w / 5)
                else:
                    put(soft if under else out, strokes[int(rng.integers(13))], t - .003, 20 * np.log10(g * (1 if e % 2 == 0 else .72)) + rng.normal(0, .5), pan)
    # and before the first bar, on its own
    for e in range(-6, 0):
        put(out, strokes[e + 7], A(0, e / 2) - .003, -3 + e * .4, .1 + .1 * e)
    return band(out, 350, 9000) * .5 + band(soft, 300, 3000) * .3


def bark(name, a, long, semis=0.0):
    y = trim(found(name, a, long, semis), .004, .06)
    return y / np.abs(y).max()


def slam():
    """A wooden screen door. It claps, and after that everybody does."""
    y = trim(band(found("shack", 29.10, .75), 60, 12000), .004, .3)
    return y / np.abs(y).max()


def things():
    out, wet = silence(N), silence(N)

    def at(y, t, dB, pan=0.0, w=-8):
        put(out, y, t, dB, pan)
        put(wet, y, t, dB + w, -pan * .5)
    v, v2, p, p2 = s.S("verse"), s.S("verse2"), s.S("pre"), s.S("pre2")
    # a bell on the handlebar, a real one: it rings D
    ring = trim(band(found("bell", .30, 1.75, .4), 900, 12000), .002, .4)
    ring = ring / np.abs(ring).max()
    at(ring, A(s.S("open", 1), 0) - .015, -13, -.15, -4)
    at(ring, A(s.S("open", 5), 2) - .015, -16, .2, -4)
    # the screen door, where the word is
    creak = trim(found("shack", 28.35, .72), .1, .02)
    creak = creak / (np.abs(creak).max() + 1e-9)
    at(creak, A(v + 5, 2) - .73, -19, .45, -8)
    at(slam(), A(v + 5, 2) - .042, -14, .3, 0)
    at(slam(), A(v + 5, 3) - .042, -20, .35, 0)
    # the gate says careful
    g = trim(band(found("1126", .80, .6), 120, 9000), .003, .3)
    g = g / np.abs(g).max()
    for q0, base in ((p, -9), (p2, -9)):
        at(g, A(q0 + 1, 2) - .01, base, -.6, -4)
        at(g, A(q0 + 1, 2.5) - .01, base - 5, -.6, -4)
    # the swallows, right over her head, in the hole she leaves for them
    y = trim(band(found("3572", 73.8, 2.3), 1200, 10000), .05, .5)
    m, pan = y.mean(1, keepdims=True) / np.abs(y.mean(1)).max(), np.linspace(-.9, .9, len(y))[:, None]
    m = (m * np.concatenate([np.sqrt(1 - pan), np.sqrt(1 + pan)], 1)).astype("f")
    put(out, m, A(v2 + 4, 3.4), -15)
    put(wet, m, A(v2 + 4, 3.4), -19)
    # and there go her hands: one bird to the left, one to the right
    wing = {}
    for k, (n, a, long) in dict(l=("wings", 5.93, 1.25), r=("wings", 8.43, 1.1), l2=("wings", 18.75, 1.0)).items():
        y = trim(band(found(n, a, long), 600, 11000), .02, .45)
        wing[k] = y / np.abs(y).max()
    roll = s.S("roll")
    for left, right, base in ((A(p + 4, 1.5), A(p + 5, 1.5), -17), (A(p2 + 4, 1.5), A(p2 + 5, 1.5), -16), (A(roll + 12, 1.5), A(roll + 14, 1.5), -12)):
        for t, w, side in ((left, "l", -1), (right, "r", 1)):
            y = wing[w]
            n = len(y)
            pan = np.linspace(.35, 1, n)[:, None]
            m = y.mean(1, keepdims=True)
            both_ = np.concatenate([m * np.sqrt(1 - pan) if side > 0 else m * np.sqrt(1 + pan), m * np.sqrt(1 + pan) if side > 0 else m * np.sqrt(1 - pan)], 1).astype("f")
            put(out, both_, t, base)
            put(wet, both_, t, base - 1)
    # where a band would hit a cymbal: something takes off out of the hedge, all at once
    for bar, g in ((s.S("chorus"), -15), (s.S("chorus2"), -14), (s.S("chorus3"), -13), (s.S("last"), -15)):
        for k, late, side in (("l", 0, -.8), ("r", .03, .8), ("l2", .07, 0)):
            y = wing[k][: round(.95 * SR)] * np.linspace(1, .3, len(wing[k][: round(.95 * SR)]))[:, None]
            at(y.astype("f"), A(bar) - .03 + late, g, side, -3)
    # what you can hear from up there: a church in G, a train in F
    h = s.S("hill")
    big = {}
    for note, semis in ((67, -2.2), (62, -7.2)):  # G over E minor, D over D
        y = band(trim(found("church", 2.30, 4.2, semis), .01, 1.5), 150, 3000)
        big[note] = y / np.abs(y).max()
    for bar, q, dB, note in ((2, 0, -19, 67), (3, 0, -22, 67), (6, 0, -22, 62)):
        b = big[note]
        put(out, b, A(h + bar, q) - .02, dB, -.45)
        put(wet, b, A(h + bar, q) - .02, dB + 2, .3)
    tr = trim(found("train", 11.7, 5.7, -.35), .3, 1.5)
    tr = band(tr, 300, 2400)
    tr /= np.abs(tr).max()
    put(out, tr, A(h + 4, 0), -31, .6)
    put(wet, tr, A(h + 4, 0), -22, .4)
    # the last time round: the screen door claps along, and the bell goes by once
    la = s.S("last")
    for i in (2, 3, 6, 7):
        for q in (1, 3):
            at(slam(), A(la + i, q) - .042, -15, .55 if q == 1 else -.55, -10)
    at(ring[: round(.9 * SR)], A(la, 0) - .015, -19, .3, -8)
    # the end: a door
    e = A(s.S("end", 4), 0)
    at(slam(), e, -5, .25, -4)
    return out + room(wet, 1.9, 1.0, 5200) * 1.1


PLAYERS = dict(street=street, sprinkler=sprinkler, things=things, **bike.PLAYERS)
