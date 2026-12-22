"""Who plays. A guitar keeps up with her feet, a cello comes out of the boat's horn and says the hook before anybody sings it, a vibraphone repeats it to her, and the
low drums run. The electric guitars only play when she shouts. Nobody plays through the places where the wood runs out.

The bows, the vibraphone and the chiming guitar are written in D and sound a major third lower (K); everybody else is written where they sound."""
from soundings.players import ensemble as p
from .score import SCORE as s, STOPS

S, CAPO, K = s.S, 3, -4
SHAPE = {"Bb": "320003", "Bb/D": "x20003", "Ebmaj7": "x32000", "Eb": "x32010", "Gm7": "022030", "Fsus": "xx0233", "F": "xx0232", "Cm7": "x02010", "Ebm6": "x31213"}
LOW = {"Bb": "6", "Gm7": "6", "Fsus": "4", "F": "4"}
WIDE = {"Bb": [46, 53, 58, 62], "Bb/D": [50, 53, 58, 65], "Ebmaj7": [51, 58, 62, 67], "Eb": [51, 58, 63, 67], "Gm7": [43, 50, 58, 65], "Fsus": [41, 48, 53, 58], "F": [41, 48, 57, 60], "Cm7": [48, 55, 58, 63], "Ebm6": [51, 58, 60, 66]}
HOOKS, LATE = ("h1", "h2", "h3"), ("h2", "h3")
GONE = {bar for bar, _, _ in STOPS}


def where(bar):
    name, k = s.section(bar)
    return name, k, bar in GONE


def lower(rows):
    return [(bar, q, n + K, *rest) for bar, q, n, *rest in rows]


# close and wooden

def fingers():
    hard = dict(far=0, harbour=1.02, v1=1.0, pre1=1.08, h1=1.15, after1=1.08, v2=1.06, pre2=1.12, h2=1.2, bridge=.92, rise=1.08, alone=.96, h3=1.22, last=.9) | {"over the water": 1.1}

    def play(bar):
        name, k, gone = where(bar)
        if name == "far" or name == "last" and k > 3 or name == "v2" and k < 4:
            return
        if name == "last" and k == 3:
            return [(0, 32, "54321", 0)]
        f = hard[name] * ((1 + .03 * k) if name in ("harbour", "pre1", "pre2", "rise") else 1)
        l = LOW.get(s.bars[bar], "5")
        if name == "alone":  # hardly there
            return [(0, 30 * f, l, 0), (6, 22 * f, "3", 0), (8, 26 * f, "2", 0), (14, 20 * f, "3", 0)]
        way = [(0, 38, l), (2, 24, "2"), (3, 17, "3"), (4, 29, "1"), (6, 25, "3"), (8, 34, "4"), (10, 25, "2"), (11, 17, "3"), (12, 31, "1"), (14, 26, "2")]
        if k % 2:
            way[5], way[8] = (8, 33, l), (12, 29, "2")
        if k % 4 == 3:
            way[1], way[6], way[9] = (2, 27, "1"), (10, 29, "1"), (14, 30, "3")
        return [(a, v * f, x, 0) for a, v, x in way if not (gone and a >= 7)]
    return p.pick(s, SHAPE, play, CAPO, 4, "fingers")


def strum():
    def play(bar):
        name, k, gone = where(bar)
        run = [(0, .95, "D", 1), (4, .5, "d", 1), (6, .66, "u", 1), (8, .85, "D", 1), (12, .6, "d", 1), (14, .58, "u", 1)]
        if name == "h3" and k in (12, 13):  # her name: one stroke, and hold
            return [(0, .95, "D", 1)]
        if name == "h3" and k == 11:
            return run[:4]
        if name in HOOKS:
            if k % 4 == 3:
                run = run[:4] + [(10, .6, "u", 1), (12, .74, "D", 1), (14, .66, "u", 1), (15, .5, "u", 1)]
            return run
        if name in ("pre1", "pre2"):
            return [(a, .38 + .04 * k + .012 * a, "d" if a % 4 == 0 else "u", 1) for a in range(0, 8 if gone else 16, 2)]
        if name == "v2" and k >= 6 or name == "after1" or name == "v1" and k >= 6:
            return [(a, v * (.72 if name != "after1" else .85), w, r) for a, v, w, r in run]
        if name == "rise" and k >= 4:
            return [(a, .4 + .07 * (k - 4) + .012 * a, "d" if a % 4 == 0 else "u", 1) for a in range(0, 16 if k < 7 else 12, 2)]
        if name == "last" and k == 0:
            return [(0, .9, "D", 1)]
    return p.strum(s, SHAPE, play, CAPO)


def ring():
    def hits(bar, which):
        name, k, gone = where(bar)
        if name in HOOKS:
            if name == "h3" and k in (12, 13):
                return ((0, .95, 3.9),)
            return ((0, .9, 1.4), (1.5, .7, 2.4)) if which == 0 else ((0, .85, 2.4), (2.5, .7, 1.4))
        if name == "over the water":
            return ((0, .8, 3.9),) if which == k % 2 else None
        if name in ("pre1", "pre2") and not gone and (name == "pre2" or k == 2):
            return ((0, .62 + .06 * k, 3.9),)
        if name == "rise" and k >= 2:
            return ((0, .5 + .06 * k, 3.9 if k < 7 else 2.9),) if which == k % 2 or k >= 4 else None
        if name == "last" and k == 0:
            return ((0, .8, 7.8),)
        if name == "after1" and k == 0:
            return ((0, .7, 7.6),)
    return p.ring(s, WIDE, hits, 10)


ARP = {"Ebmaj7": (74, 69, 78, 69, 76, 69, 74, 71), "Bb": (76, 69, 78, 69, 74, 69, 78, 69), "Gm7": (74, 69, 78, 71, 76, 69, 74, 69), "F": (76, 69, 73, 69, 76, 69, 81, 69), "Ebm6": (74, 70, 79, 70, 76, 70, 74, 70)}


def chime():
    """Sun on water: it answers her in the second verse and stays from then on."""
    out = []
    for bar in range(s.total):
        name, k, _ = where(bar)
        if name == "h2" or name == "h3" and 8 <= k < 12:
            out += [(s.at(bar, e / 2), n + K, s.long(bar, 0, .5 if "Ebm6" in s.bars[bar:bar + 2] else 1.4), (.62, .46, .58, .46)[e % 4]) for e, n in enumerate(ARP[s.bars[bar]])]
    a, v = S("after1"), S("v2")
    say = ((3.5, 78, 1), (4.5, 76, .5), (5, 74, .5), (5.5, 81, 2.5))
    row = [(a - 1, q, n, d, .6) for q, n, d in say[1:]]
    row += [(v + 1, q, n, d, .52) for q, n, d in ((2.5, 74, 1.5), (3, 78, 1.5), (3.5, 81, 2))] + [(v + 3, q, n, d, .55) for q, n, d in ((2.5, 73, 1), (3, 74, 1), (3.5, 78, 1.5))]
    row += [(v + 5, 3, n, d, .5) for n, d in ((74, 2),)] + [(v + 7, 2.5, 76, 1.5, .5), (v + 7, 3, 73, 1, .5)]
    out += [(s.at(b, q), n, s.long(b, 0, d), f) for b, q, n, d, f in lower(row)]
    return p.chime(s, sorted(out), 5, .5)


# low

def bass():
    def play(bar):
        name, k, gone = where(bar)
        r = s.chord(bar)[0]
        up = s.chord(min(bar + 1, s.total - 1))[0]
        if name == "harbour" and k >= 4:
            return [(0, r, 3.7, .62)] if k < 7 else [(0, r, 1.4, .7), (1.5, r, 1.4, .66), (3, r + 7 if r < 34 else r, .9, .7)]
        if name == "v1":
            return [(0, r, 1.4, .72), (1.5, r, 1.9, .58)] + ([(3.5, r, .45, .6)] if k % 2 else [])
        if name == "v2" and k < 4:
            return
        if name in ("v2", "after1"):
            return [(0, r, 1.4, .84), (1.5, r, .9, .66), (2.5, r, .9, .6), (3.5, r + 12 if r < 33 else r + 7, .45, .66)]
        if name in ("pre1", "pre2"):
            return [(e / 2, r, .46, .56 + .05 * k + .02 * e) for e in range(3 if gone else 8)]
        if name in HOOKS:
            if name == "h3" and k in (12, 13):
                return [(0, r, 3.9, .92)]
            way = [(0, r, 1.4, .95), (1.5, r, .9, .7), (2.5, r, .45, .66), (3, r, .45, .8), (3.5, r + (12 if k % 2 and r < 36 else 0), .45, .72)]
            if k % 4 == 3 and s.bars[bar][0] == "E":  # down the steps to the next one
                way[2:] = [(2.5, 31, .45, .74), (3, 29, .45, .8), (3.5, 33 if up == 34 else 26, .45, .8)]
            return way
        if name == "over the water":
            return [(0, r, 1.45, .9), (1.5, r, 1.45, .76), (3, r, .9, .82)]
        if name == "bridge":
            return [(0, r, 3.9, .66)] if k % 2 == 0 else [(0, r, 3.9, .6)]
        if name == "rise":
            return [(e / 2, r, .46, .5 + .04 * k + .012 * e) for e in range(8 if k < 7 else 6)]
        if name == "last" and k in (0, 2):
            return [(0, r, 7.8, .78 if k == 0 else .55)]
    return p.bass(s, play)


# what a person might be singing

def say(bar, top, d=4.4, low=0, g=-27):
    """The hook, with its pickup in the bar before."""
    return [(bar - 1, 3.5, 54 + low, 1.1, g - 2), (bar, .5, 52 + low, .6, g - 2), (bar, 1, 50 + low, .6, g - 2), (bar, 1.5, top + low, d, g)]


def cello():
    o, v, w, h1, h2, h3 = S("harbour"), S("v1"), S("v2"), S("h1"), S("h2"), S("h3")
    row = [(S("far"), 1.0, 57, 10.6, -26), (o, .5, 59, 6.9, -30)] + say(o + 2, 57, 4.4) + say(o + 4, 59, 4.6)
    row += say(o + 6, 62, 2.3, 0, -27) + [(o + 7, 0, 57, 3.9, -28)]
    for b in (v,):
        row += [(b + 1, 2.5, 57, 1.1, -30), (b + 1, 3.5, 59, 3.4, -29), (b + 2, 3, 57, 1, -30), (b + 3, 0, 59, 3.8, -29), (b + 4, 0, 59, 7.6, -30), (b + 6, 0, 57, 3.9, -29), (b + 7, 0, 59, 1.0, -29), (b + 7, 1, 57, 1.4, -29), (b + 7, 2.5, 61, 1.4, -29)]
    b = S("pre1")
    row += [(b, 0, 59, 4, -29), (b + 1, 0, 62, 4, -28), (b + 2, 0, 64, 4, -27), (b + 3, 0, 61, 1.6, -26)]
    b = S("pre2")
    row += [(b, 0, 59, 4, -29), (b + 1, 0, 62, 4, -27), (b + 2, 0, 61, 2, -26), (b + 2, 2, 64, 2, -25)]
    line = ((0, 59, 8), (2, 57, 8), (4, 54, 4), (5, 57, 4), (6, 59, 4), (7, 62, 4))
    for b in (h1, h2):
        row += [(b + k, 0, n, d, -27) for k, n, d in line]
    row += [(h3, 0, 54, 4, -27), (h3 + 1, 0, 57, 4, -27), (h3 + 2, 0, 59, 8, -27)]
    row += [(h3 + 4 + k, 0, n, d, -27) for k, n, d in ((0, 59, 8), (2, 57, 8))]
    row += [(h3 + 8, 0, 59, 4, -27), (h3 + 9, 0, 57, 4, -27), (h3 + 10, 0, 59, 4, -27), (h3 + 11, 0, 61, 4, -27), (h3 + 12, 0, 62, 4, -25), (h3 + 13, 0, 58, 4, -25), (h3 + 14, 0, 57, 8, -26)]
    a = S("after1")
    row += say(a, 62, 5.6)[1:]
    m, r, z, q = S("bridge"), S("rise"), S("last"), S("over the water")
    row += [(q + k, 0, n, 4, -28) for k, n in enumerate((59, 57, 54, 57, 59, 62, 62, 61))]
    row += [(m, 0, 52, 7.8, -27), (m + 2, 0, 57, 7.8, -27), (m + 4, 0, 59, 7.8, -26), (m + 6, 0, 58, 7.8, -25)]
    row += [(r, 0, 55, 7.8, -28), (r + 2, 0, 59, 7.8, -27), (r + 4, 0, 62, 7.8, -26), (r + 6, 0, 62, 4, -25), (r + 7, 0, 61, 2.8, -25)]
    row += [(z, 0, 59, 3.6, -27)] + say(z + 3, 57, 8, 0, -28)
    return p.bowed(s, lower(row))


def violin():
    """Only when it is too far to shout."""
    h2, h3, r, m = S("h2"), S("h3"), S("rise"), S("bridge")
    row = [(S("far"), 2, 74, 9.4, -32)]
    row += [(h3 + 4, 3.5, 74, 4, -30), (h3 + 6, 3.5, 76, 4, -30)]
    for b in (h2,):
        row += [(b, 3.5, 74, 4, -30), (b + 3, -.5, 74, .9, -27), (b + 3, .5, 78, .9, -26), (b + 3, 1.5, 81, 4.4, -25), (b + 4, 2, 78, 5.8, -29), (b + 6, 0, 74, 4, -29), (b + 7, 0, 78, 4, -29)]
    row += [(h3, 1.5, 78, 2.4, -29), (h3 + 1, 0, 76, 4, -29), (h3 + 2, 0, 74, 7.8, -29), (h3 + 8, 0, 74, 4, -29), (h3 + 9, 0, 78, 4, -29), (h3 + 10, 0, 78, 4, -28), (h3 + 11, 0, 76, 4, -28), (h3 + 12, 0, 79, 4, -26), (h3 + 13, 0, 79, 4, -26), (h3 + 14, 0, 78, 8, -27)]
    row += [(m + 4, 0, 71, 7.8, -31), (m + 6, 0, 70, 7.8, -29), (r + 2, 0, 74, 7.8, -30), (r + 4, 0, 74, 7.8, -29), (r + 6, 0, 76, 4, -28), (r + 7, 0, 76, 2.8, -27)]
    return p.bowed(s, lower(row), "vn", 180, 6000, .9)


def vibes():
    """She says it, and it comes back smaller."""
    o, v, w = S("harbour"), S("v1"), S("v2")
    row = [(o + 2, 1.5, 81, .5), (o + 2, 3, 78, .4), (o + 3, .5, 76, .4), (o + 3, 2, 74, .42), (o + 4, 1.5, 83, .5), (o + 4, 3, 81, .4), (o + 5, .5, 78, .38), (o + 6, 1.5, 81, .52), (o + 6, 3, 78, .42), (o + 7, .5, 76, .42)]
    for b in (v, w):
        row += [(b + 1, 3, 78, .42), (b + 1, 3.5, 81, .46), (b + 3, 3, 76, .4), (b + 3, 3.5, 74, .42), (b + 5, 3, 78, .4), (b + 7, 3, 76, .4)]
    echo = lambda b, top: [(b, 3, 78, .44), (b, 3.5, 76, .4), (b + 1, 0, 74, .42), (b + 1, .5, top, .55)]
    for h in ("h1", "h2"):
        row += echo(S(h), 81) + echo(S(h) + 2, 81) + [(S(h) + 7, q, n, .5) for q, n in ((2, 78), (2.5, 81), (3, 83))]
    row += echo(S("h3") + 4, 81) + echo(S("h3") + 6, 83) + echo(S("h3") + 8, 83)
    row += [(S("h3") + 12, 2.5, 86, .55), (S("h3") + 13, 0, 82, .5), (S("h3") + 14, 0, 81, .55), (S("h3") + 14, 1.5, 78, .45), (S("h3") + 14, 3, 74, .45)]
    m = S("bridge")
    row += [(m + b, q, n, f) for b, q, n, f in ((0, 2, 78, .4), (1, 1, 83, .42), (2, 0, 78, .36), (3, 2, 81, .42), (3, 3.5, 78, .36), (6, 1.5, 82, .44), (6, 3, 79, .38), (7, 0, 76, .4))]
    z = S("last")
    row += [(z + 3, 1.5, 81, .42), (z + 3, 3, 78, .34), (z + 4, .5, 76, .3), (z + 4, 2, 74, .3)]
    return p.vibes(s, lower(row), high=6000)


def piano():
    """One low hand under the big ones."""
    row = []
    for bar in range(s.total):
        name, k, _ = where(bar)
        low, mid = s.chord(bar)
        if name in LATE:
            row += [(bar, 0, low + 12, 3.6, .66), (bar, 0, mid[1], 1.4, .55), (bar, 0, mid[2], 1.4, .55), (bar, 1.5, mid[1], 2.3, .46), (bar, 1.5, mid[2], 2.3, .48)]
        elif name == "v2" and k < 4:  # the first time anybody hears it: one chord a bar and her
            row += [(bar, .02 * j, n, 3.9, .5 - .04 * j) for j, n in enumerate((low + 12, *mid[:3]))] + [(bar, 2.5, mid[0] + 12 if k % 2 else mid[2], 1.4, .34)]
        elif name in ("bridge", "last") and k % 2 == 0 and not (name == "last" and k > 2):
            row += [(bar, .02 * j, n, 7.4, .4) for j, n in enumerate((low + 12, *mid[:3]))]
    return p.piano(s, row)


# feet

def drums():
    three = (0, 1.5, 3)

    def play(bar, H, X):
        name, k, gone = where(bar)
        if name == "harbour":
            if k >= 4:
                [H(e / 2, "floor", (.16 + .1 * (e / 2 in three)) * (1 + .13 * k)) for e in range(8)]
                [H(q, "kick", .5 + .06 * (k - 4)) for q in three]
            if k == 7:
                [H(2 + j / 2, n, .56 + .09 * j) for j, n in enumerate(("tom2", "tom2", "floor", "floor"))]
        elif name in ("v1", "v2", "after1"):
            two = name != "v1"
            for q, v in ((0, .8), (1.5, .55), (2.5, .5), (3.5, .45)):
                H(q, "kick", v)
            if name != "v2" or k >= 4:
                [X(e / 2, "shaker", .54 if e % 2 else .36) for e in range(8)]
            else:  # she is alone with the drum
                [H(e / 2, "floor", .42 if e / 2 in three else .24) for e in range(8)]
                X(2, "clap_dry", .4)
            if two and (name != "v2" or k >= 4):
                X(2, "snare_low", .62)
                [H(e / 2, "hat", .34 if e % 2 == 0 else .24) for e in range(8)]
            elif name == "v1" and k >= 4:
                X(2, "clap_dry", .5)
            if k == 7:
                [H(2 + j / 2, n, .5 + .09 * j) for j, n in enumerate(("tom2", "tom2", "floor", "floor"))]
            if name == "after1" and k == 0:
                H(0, "crash", .7)
        elif name in ("pre1", "pre2"):
            n = 3 if gone else 8
            [H(e / 2, "floor", .34 + .1 * k + .02 * e) for e in range(n)]
            [H(q, "kick", .66 + .06 * k) for q in range(1 if gone else 4)]
            if name == "pre2" or k >= 2:
                [H(e / 2, "snare", .2 + .07 * k + .02 * e) for e in range(n)]
            if name == "pre2" and k == 2:  # no gap this time: it runs straight off the end
                [H(2 + e / 4, "snare", .5 + .05 * e) for e in range(8)]
            if gone:
                H(1.5, "kick", .95), H(1.5, "snare", .9)
        elif name in HOOKS:
            fast = name == "h3" and 4 <= k < 8  # once in the whole song the snare comes twice as often
            top = k - 4 if name == "h3" else k
            if name == "h3" and k in (12, 13):  # her name: everybody holds still for it
                H(0, "kick", .95), H(0, "crash" if k == 12 else "crash2", .8), H(2, "snare", .85), X(2.005, "clap_group", .6)
                if k == 13:
                    [H(2 + j / 2, n, .6 + .1 * j) for j, n in enumerate(("tom2", "tom2", "floor", "floor"))]
                return
            for q, v in ((0, .95), (1.5, .7), (2.5, .66), (3.5 if fast else 3, .7)):
                H(q, "kick", v)
            for q in ((1, 3) if fast else (2,)):
                H(q, "snare", .92), X(q + .005, "clap_group", .55)
            [H(q, "floor", .5) for q in ((.5, 2) if fast else (.5, 1, 3.5))]
            [H(e / 2, "hat", .46 if e % 2 == 0 else .3) for e in range(8)]
            if name == "h3" and k >= 8:
                [X(e / 2, "tambourine", .4 if e % 2 else .24) for e in range(8)]
            if top % 8 == 0 or name == "h3" and k == 0:
                H(0, "crash", .85)
            elif top % 8 == 4:
                H(0, "crash2", .65)
            if top % 8 in (3, 7):
                H(3, "tom2", .72), H(3.5, "floor", .82)
        elif name == "over the water":  # no snare: she has stopped, her heart has not
            [H(e / 2, "floor", .84 if e / 2 in three else .5) for e in range(8)]
            [H(q, "tom2", .74) for q in three]
            [H(q, "kick", v) for q, v in ((0, .95), (1.5, .8), (3, .86))]
            if k >= 4:
                [X(e / 2, "tambourine", .56 if e % 2 == 0 else .36) for e in range(8)]
                H(2, "snare", .7)
            if k in (0, 4):
                H(0, "crash", .8)
        elif name == "bridge":
            [H(q, "floor", .34 if q else .44) for q in three]
            H(0, "kick", .56), H(1.5, "kick", .36)
        elif name == "rise":
            [H(e / 2, "floor", (.3 + .075 * k) * (1.2 if e / 2 in three else .8)) for e in range(8 if k < 7 else 6)]
            [H(q, "kick", .5 + .06 * k) for q in (three if k < 4 else range(4 if k < 7 else 3))]
            if k >= 4:
                [H(e / 4, "snare", .14 + .13 * (k - 4) + .012 * e) for e in range(0, 16 if k < 7 else 12, 2 if k < 6 else 1)]
        elif name == "alone":
            [H(q, "kick", .4 + .06 * k) for q in three if not (k == 3 and q == 3)]
        elif name == "last" and k == 0:
            H(0, "kick", .9), H(0, "floor", .8), H(0, "crash", .7)
    return p.drums(s, play)


PLAYERS = dict(fingers=fingers, strum=strum, ring=ring, chime=chime, bass=bass, cello=cello, violin=violin, vibes=vibes, piano=piano, drums=drums)
