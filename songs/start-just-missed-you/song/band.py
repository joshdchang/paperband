"""She comes in with a guitar being hit as fast as it will go and nothing else. The door opens and everybody is there."""
from soundings.players import ensemble as p
from .score import SCORE as s
S = s.S
SHAPE = {"Em": "022033", "C": "x32033", "G": "320033", "D": "xx0233"}


def strum():
    def play(bar):
        name, k = s.section(bar)
        if name == "end":
            return [(0, .9, "D", 1)] if k == 0 else [(0, .5, "D", 1)]
        f = {"open": .82 + .06 * k, "bare": .84 + .04 * k, "hook": 1.05}[name]
        way = [(0, .9, "D", 1), (2, .4, "d", 1), (3, .32, "u", 1), (4, .62, "d", 1), (6, .55, "u", 1), (8, .8, "D", 1), (10, .42, "d", 1), (11, .32, "u", 1), (12, .68, "d", 1), (14, .55, "u", 1)]
        return [(a, v * f, x, r) for a, v, x, r in way]
    return p.strum(s, SHAPE, play, 0, 41)


def fingers():
    """High and quick on the other side: only from the hook."""
    up = {"Em": "xx9987", "C": "xx10988", "G": "xx5433", "D": "xx7775"}
    up = {"Em": "xx5453", "C": "xx5553", "G": "xx5433", "D": "xx0233"}

    def play(bar):
        name, k = s.section(bar)
        if name == "hook":
            return [(a, v * 1.1, x, 0) for a, v, x in ((0, 28, "1"), (2, 24, "2"), (4, 27, "3"), (6, 26, "1"), (8, 24, "2"), (10, 27, "1"), (12, 24, "3"), (14, 27, "2"))]
    return p.pick(s, up, play, 0, 8, "fingers")


def ring():
    V = {"Em": [40, 47, 52, 55, 62], "C": [48, 55, 62, 67], "G": [43, 50, 55, 62, 67], "D": [50, 57, 62, 67]}

    def hits(bar, side):
        name, k = s.section(bar)
        if name == "hook":
            return ((0, .95, 1.9), (2, .8, 1.9)) if side == 0 else ((0, .9, 1.4), (1.5, .72, .9), (2.5, .8, 1.4))
        if name == "end" and k == 0:
            return ((0, .9, 6.5),)
    return p.ring(s, V, hits, 13, "brit", seed=81)


def bass():
    def play(bar):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        if name == "hook":
            return [(q, r, d, v) for q, d, v in ((0, .9, .95), (1, .45, .7), (1.5, .45, .74), (2, .9, .86), (3, .45, .74), (3.5, .45, .8))]
        if name == "end" and k == 0:
            return [(0, r, 6.5, .85)]
    return p.bass(s, play, dirt=.4)


def piano():
    h, row = S("hook"), []
    for k in range(8):
        lo, mid = s.chord(h + k)
        top = (79, 79, 74, 74, 79, 78 if False else 74, 76, 79)[k]
        row += [(h + k, q, n, d, v) for q, d, v in ((0, 1.4, .68), (1.5, .9, .52), (2.5, 1.4, .58)) for n in (top, top - 12, mid[0])]
    row += [(S("end"), 0, n, 7, .5) for n in (48, 55, 67, 71)]
    row += [(S("bare", 2), 0, 74, 6, .4), (S("bare", 3), 2, 69, 3, .4)]
    return p.piano(s, row, name="piano_upright")


def cello():
    b, h = S("bare"), S("hook")
    row = [(b + 2, 0, 50, 4, -30), (b + 3, 0, 57, 4, -27)] + [(h + k, 0, n, 4, -26) for k, n in enumerate((55, 55, 59, 57, 59, 57, 55, 60))] + [(h + 8, 0, 55, 8, -27)]
    return p.bowed(s, row)


def drums():
    def play(bar, H, X):
        name, k = s.section(bar)
        if name == "bare":
            [H(q, "kick", .5 + .08 * k) for q in ((0, 2) if k < 2 else range(4))]
            if k == 3:
                [H(2 + j / 2, n, .6 + .09 * j) for j, n in enumerate(("tom1", "tom2", "floor", "floor"))]
        elif name == "hook":
            [H(q, "kick", v) for q, v in ((0, .98), (1, .72), (2, .7), (3, .8), (3.5, .6))]
            H(2, "crack", .9), X(2.005, "clap_group", .6)
            [H(e / 2, "hat_loose", .52 if e % 2 == 0 else .4) for e in range(8)]
            [H(q, "floor", .5) for q in (1.5, 2.5)]
            if k in (0, 4, 6):
                H(0, "crash", .85)
            if k == 5:
                [H(2.5 + j / 2, "floor", .7 + .1 * j) for j in range(3)]
        elif name == "end" and k == 0:
            H(0, "kick", .95), H(0, "crash", .8)
    return p.drums(s, play)


PLAYERS = dict(strum=strum, fingers=fingers, ring=ring, bass=bass, piano=piano, cello=cello, drums=drums)
