"""A guitar that was already running when the song started, a boat's whistle that has the last note of the hook, and a cello that asks for it."""
from soundings.players import ensemble as p
from .score import SCORE as s
S = s.S
SHAPE = {"G": "1x3213", "D": "x32030", "Bm": "x02010", "A": "320033"}
LOW = {"G": "6", "D": "5", "Bm": "5", "A": "6"}


def fingers():
    def play(bar):
        name, k = s.section(bar)
        f = {"open": 1.0 + .05 * k, "verse": 1.08, "hook": 1.2, "end": 1.0}[name]
        l = LOW[s.bars[bar]]
        if name == "end":
            return [(0, 34, "65432", 0)]
        way = [(0, 38, l), (2, 24, "2"), (3, 17, "3"), (4, 29, "1"), (6, 25, "3"), (8, 34, "4"), (10, 25, "2"), (11, 17, "3"), (12, 31, "1"), (14, 26, "2")]
        if k % 2:
            way[5], way[8] = (8, 33, l), (12, 29, "2")
        return [(a, v * f, x, 0) for a, v, x in way]
    return p.pick(s, SHAPE, play, 2, 4, "fingers")


def strum():
    def play(bar):
        name, k = s.section(bar)
        if name == "hook":
            return [(0, .95, "D", 1), (3, .5, "u", 1), (4, .55, "d", 1), (6, .62, "u", 1), (8, .85, "D", 1), (10, .5, "u", 1), (12, .66, "d", 1), (14, .58, "u", 1)]
        if name == "verse" and k == 3:
            return [(8, .5, "d", 1), (10, .45, "u", 1), (12, .66, "D", 1), (14, .6, "u", 1)]
        if name == "end":
            return [(0, .9, "D", 1)]
    return p.strum(s, SHAPE, play, 2)


def ring():
    V = {"G": [43, 50, 57, 62], "D": [50, 57, 62, 66], "Bm": [47, 54, 59, 66], "A": [45, 52, 57, 64]}

    def hits(bar, side):
        name, k = s.section(bar)
        if name == "hook":
            return ((0, .9, 1.4), (1.5, .7, 2.4)) if side == 0 else ((0, .85, 2.4), (2.5, .7, 1.4))
        if name == "end":
            return ((0, .8, 3.8),)
    return p.ring(s, V, hits, 10)


def chime():
    out = []
    for bar in range(S("hook"), S("end")):
        k = bar - S("hook")
        row = [74, 69, 78, 69, 76, 69, 74, 69] if k % 2 == 0 else [76, 69, 78, 71, 74, 69, 76, 69]
        out += [(s.at(bar, e / 2), n, s.long(bar, 0, 1.4), (.62, .46, .58, .46)[e % 4]) for e, n in enumerate(row)]
    for bar, q, n in ((1, 0, 74), (1, 1.5, 73), (1, 2, 69), (3, 0, 78), (3, 1.5, 76), (3, 2, 74)):
        out.append((s.at(bar, q), n, s.long(bar, 0, 2), .6))
    return p.chime(s, sorted(out), 5, .5)


def bass():
    def play(bar):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        if name == "verse" and k >= 2:
            return [(0, r, 3.8, .6)]
        if name == "hook":
            return [(0, r, 1.4, .95), (1.5, r, .9, .7), (2.5, r, .45, .66), (3, r, .45, .8), (3.5, r + (12 if k % 2 else 0), .45, .72)]
        if name == "end":
            return [(0, r, 3.8, .8)]
    return p.bass(s, play)


def cello():
    # F sharp, E, D and up to A: "say it again", before anybody has said it
    row = [(0, 3.5, 54, 1.1, -29), (1, .5, 52, .6, -30), (1, 1, 50, .6, -30), (1, 1.5, 57, 4.2, -27), (2, 3.5, 54, 1.1, -28), (3, .5, 52, .6, -29), (3, 1, 50, .6, -29), (3, 1.5, 59, 2.6, -26)]
    h = S("hook")
    row += [(h + k, 0, n, d, -27) for k, n, d in ((0, 59, 8), (2, 57, 8), (4, 54, 4), (5, 57, 4), (6, 59, 4), (7, 62, 4), (8, 59, 4))]
    return p.bowed(s, row)


def boat():
    return p.whistle(s, [(0, -.2, 57, 7, 0, .35), (S("hook", 6), 2, 57, 6, 2, -.5)])


def drums():
    def play(bar, H, X):
        name, k = s.section(bar)
        if name == "open" and k >= 2:
            [H(e / 2, "floor", (.18 + .05 * (e % 4 == 0)) * (1 + .3 * (k - 2))) for e in range(8)]
        elif name == "verse":
            for q, v in ((0, .75), (1.5, .5), (2, .62), (3.5, .45)):
                H(q, "kick", v)
            [X(e / 2, "shaker", .5 if e % 2 else .34) for e in range(8)]
            if k == 3:
                [H(2 + j / 2, n, .55 + .09 * j) for j, n in enumerate(("tom2", "tom2", "floor", "floor"))]
            else:
                X(2, "clap_dry", .5)
        elif name == "hook":
            for q, v in ((0, .95), (1.5, .7), (2.5, .62), (3, .8)):
                H(q, "kick", v)
            H(2, "snare", .92), X(2.005, "clap_group", .6)
            [H(q, "floor", .5) for q in (.5, 1, 3.5)]
            [H(q, "hat_loose", .5 if q % 1 == 0 else .36) for q in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)]
            if k in (0, 4):
                H(0, "crash", .8)
            if k == 3:
                H(3, "tom2", .7), H(3.5, "floor", .8)
        elif name == "end":
            H(0, "kick", .9), H(0, "crash", .7)
    return p.drums(s, play)


PLAYERS = dict(fingers=fingers, strum=strum, ring=ring, chime=chime, bass=bass, cello=cello, boat=boat, drums=drums)
