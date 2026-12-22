"""No snare to speak of: the drummer is on the low drums the whole way, three and three and two. The cello has the tune first."""
from soundings.players import ensemble as p
from .score import SCORE as s
S = s.S
SHAPE = {"E": "022100", "A": "x02200", "C#m": "x46600", "B": "x24400"}
LOW = {"E": "6", "A": "5", "C#m": "5", "B": "5"}


def fingers():
    def play(bar):
        name, k = s.section(bar)
        if name == "end":
            return [(0, 34, "54321", 0)]
        l, f = LOW[s.bars[bar]], {"open": .95 + .06 * k, "verse": 1.05, "hook": 1.15}[name]
        way = [(0, 36, l), (2, 24, "3"), (4, 27, "1"), (6, 33, "4"), (8, 24, "2"), (10, 27, "1"), (12, 33, "4"), (14, 25, "2")]
        if k % 2:
            way[1], way[4] = (2, 25, "2"), (8, 25, "3")
        return [(a, v * f, x, 0) for a, v, x in way]
    return p.pick(s, SHAPE, play, 0, 6, "fingers")


def strum():
    def play(bar):
        name, k = s.section(bar)
        if name == "hook":
            return [(0, .95, "D", 1), (2, .45, "u", 1), (4, .5, "d", 1), (6, .8, "D", 1), (8, .45, "u", 1), (10, .5, "d", 1), (12, .85, "D", 1), (14, .55, "u", 1)]
        if name == "verse" and k == 3:
            return [(a, .4 + .035 * a, "d" if a % 4 == 0 else "u", 1) for a in range(0, 16, 2)]
        if name == "end":
            return [(0, .9, "D", 1)]
    return p.strum(s, SHAPE, play, 0, 31)


def ring():
    V = {"E": [40, 47, 52, 59, 64], "A": [45, 52, 57, 59, 64], "C#m": [49, 56, 59, 64], "B": [47, 54, 59, 64]}

    def hits(bar, side):
        name, k = s.section(bar)
        if name == "hook":
            return ((0, .9, 1.4), (1.5, .75, 1.4), (3, .8, .9)) if side == 0 else ((0, .85, 3.9),)
        if name == "end":
            return ((0, .85, 3.8),)
    return p.ring(s, V, hits, 11, seed=63)


def bass():
    def play(bar):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        if name == "hook":
            return [(0, r, 1.45, .95), (1.5, r, 1.45, .8), (3, r, .45, .8), (3.5, r + 12 if r < 34 else r, .45, .7)]
        if name in ("verse", "end"):
            return [(0, r, 3.8, .62 if name == "verse" else .8)] if name == "end" or k >= 2 else None
    return p.bass(s, play)


def cello():
    t = [(-1, 52, .55), (-.5, 52, .55), (0, 54, .55), (.5, 56, 1.1), (1.5, 54, .6), (2, 52, 1.1)]
    row = [(1, q - 0, n, d, -26) for q, n, d in t] + [(1, 3, 49, 3.4, -26)]
    row += [(3, q, n, d, -25) for q, n, d in t] + [(3, 3, 57, 1.8, -24)]
    row = [(0, 0, 45, 3, -30)] + row
    h = S("hook")
    row += [(h + k, 0, n, 4, -26) for k, n in enumerate((56, 57, 59, 61, 61, 59, 57, 61))] + [(h + 8, 0, 57, 4, -27)]
    return p.bowed(s, row)


def violin():
    h = S("hook")
    row = [(h, 3.5, 76, 3.3, -30), (h + 2, 3.5, 78, 3.3, -30), (h + 4, 2, 80, 3.6, -29), (h + 6, 0, 76, 4, -29), (h + 7, 0, 73, 4, -30)]
    return p.bowed(s, row, "vn", 180, 7000, .9)


def vibes():
    o, h = S("open"), S("hook")
    row = [(o, 0, 76, .5), (o, 1.5, 73, .42), (o, 3, 71, .42), (o + 2, 0, 80, .5), (o + 2, 1.5, 76, .42), (o + 2, 3, 71, .42)]
    row += [(h + k, q, n, .55) for k in range(8) for q, n in ((0, 76), (1.5, 71), (3, 78 if k % 2 else 80))]
    return p.vibes(s, row, high=7000)


def drums():
    def play(bar, H, X):
        name, k = s.section(bar)
        acc = lambda q: q in (0, 1.5, 3)
        if name == "open":
            [H(e / 2, "floor", (.34 if acc(e / 2) else .16) + .04 * k) for e in range(8)]
        elif name == "verse":
            [H(e / 2, "floor", (.6 if acc(e / 2) else .32) + .06 * k) for e in range(8)]
            [H(q, "kick", .66 + .05 * k) for q in (0, 1.5, 3)]
            if k == 3:
                [H(e / 2, "tom2", .3 + .08 * e) for e in range(8)]
        elif name == "hook":
            [H(e / 2, "floor", .85 if acc(e / 2) else .55) for e in range(8)]
            [H(q, "tom2", .8) for q in (0, 1.5, 3)]
            [H(q, "kick", v) for q, v in ((0, .98), (1.5, .85), (3, .9))]
            [X(e / 2, "tambourine", .62 if e % 2 == 0 else .4) for e in range(8)]
            if k % 2:
                H(2, "snare", .8), X(2.005, "clap_group", .7)
            if k in (0, 4):
                H(0, "crash", .85)
            if k in (2, 6):
                H(0, "crash2", .6)
        elif name == "end":
            H(0, "kick", .9), H(0, "floor", .9), H(0, "crash", .7)
    return p.drums(s, play)


PLAYERS = dict(fingers=fingers, strum=strum, ring=ring, bass=bass, cello=cello, violin=violin, vibes=vibes, drums=drums)
