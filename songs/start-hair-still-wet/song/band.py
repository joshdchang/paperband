"""Everything here is ringing: two clean electrics passing notes to each other like light on water, a high capo, and a slide coming up from underneath."""
from soundings.players import ensemble as p
from .score import SCORE as s
S = s.S
SHAPE = {"F": "x32010", "Bb": "1x3210", "Dm": "x02010", "C": "3x0033"}
LOW = {"F": "5", "Bb": "6", "Dm": "5", "C": "6"}
ROW = {"Bb": (74, 81, 77, 86, 81, 77, 84, 81), "F": (72, 81, 77, 84, 81, 77, 88, 84), "Dm": (74, 81, 77, 86, 81, 77, 84, 81), "C": (72, 79, 76, 84, 79, 76, 86, 79)}


def chime():
    out = []
    for bar in range(s.total - 1):
        name, k = s.section(bar)
        if name == "verse" and k < 2:
            continue
        f = {"open": .62 + .05 * k, "verse": .55, "hook": .66}[name]
        out += [(s.at(bar, e / 2), n, s.long(bar, 0, 2.2), f * (1, .72, .86, .78)[e % 4]) for e, n in enumerate(ROW[s.bars[bar]]) if name != "open" or k > 0 or e % 2 == 0]
    out.append((s.at(s.total - 1), 77, 2.5, .6))
    return p.chime(s, out, 11, .55, late=1.5)


def glide():
    h = S("hook")
    return p.glide(s, [(0, 2, [(0, 65), (1.5, 69), (4, 69)], -.4, 0), (2, 0, [(0, 69), (1.5, 72), (3, 77), (6, 77)], .3, 1), (h + 3, 1, [(0, 72), (1.5, 77), (3, 77)], -.5, 0), (h + 6, 2, [(0, 77), (1.5, 81), (5, 81)], .5, 1)])


def fingers():
    def play(bar):
        name, k = s.section(bar)
        if name == "end":
            return [(0, 34, "54321", 0)]
        l, f = LOW[s.bars[bar]], {"open": .9 + .06 * k, "verse": 1.08, "hook": 1.15}[name]
        way = [(0, 37, l), (2, 24, "3"), (3, 20, "2"), (6, 32, "1"), (8, 30, "4"), (10, 24, "3"), (11, 20, "2"), (14, 32, "1")]
        return [(a, v * f, x, 0) for a, v, x in way]
    return p.pick(s, SHAPE, play, 5, 12, "fingers")


def strum():
    def play(bar):
        name, k = s.section(bar)
        if name == "hook":
            return [(0, .9, "D", 1), (3, .45, "u", 1), (4, .75, "d", 1), (6, .6, "u", 1), (10, .62, "u", 1), (12, .78, "d", 1), (14, .55, "u", 1)]
        if name == "verse" and k == 3:
            return [(8, .5, "d", 1), (10, .5, "u", 1), (12, .7, "d", 1), (14, .66, "u", 1)]
        if name == "end":
            return [(0, .85, "D", 1)]
    return p.strum(s, SHAPE, play, 5, 51)


def ring():
    V = {"Bb": [46, 53, 57, 62], "F": [48, 53, 57, 65], "Dm": [50, 57, 60, 65], "C": [48, 55, 62, 64]}

    def hits(bar, side):
        name, k = s.section(bar)
        if name == "hook":
            return ((0, .85, 1.4), (1.5, .75, 2.4)) if side == 0 else ((0, .8, 2.9), (3, .7, .9))
        if name == "end":
            return ((0, .8, 3.8),)
    return p.ring(s, V, hits, 8, seed=91)


def bass():
    def play(bar):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        r = r + 12 if r < 30 else r
        if name == "verse" and k >= 2:
            return [(0, r, 3.7, .65)]
        if name == "hook":
            return [(0, r, 1.4, .95), (1.5, r, .45, .7), (2, r, .9, .8), (3, r + 12 if r < 38 else r, .45, .7), (3.5, r, .45, .74)]
        if name == "end":
            return [(0, r, 3.8, .85)]
    return p.bass(s, play)


def cello():
    h = S("hook")
    row = [(2, 0, 53, 8, -28)] + [(h + k, 0, n, 4, -26) for k, n in enumerate((58, 57, 58, 60, 57, 55, 58, 62))] + [(h + 8, 0, 60, 4, -27)]
    return p.bowed(s, row)


def drums():
    def play(bar, H, X):
        name, k = s.section(bar)
        if name == "open":
            if k >= 1:
                [X(e / 2, "shaker", .5 if e % 2 else .32) for e in range(8)]
            if k >= 2:
                [H(q, "kick", .5) for q in (0, 1.5)]
        elif name == "verse":
            [H(q, "kick", v) for q, v in ((0, .8), (1.5, .6), (2, .5))]
            [X(q, "snap", .6) for q in (1, 3)] if k < 3 else None
            [X(e / 2, "shaker", .52 if e % 2 else .34) for e in range(8)]
            if k == 3:
                [H(2 + j / 2, "snare", .45 + .1 * j) for j in range(4)]
        elif name == "hook":
            [H(q, "kick", v) for q, v in ((0, .95), (1.5, .75), (2, .7), (3.5, .62))]
            [H(q, "snare", .84) for q in (1, 3)]
            [X(q + .004, "clap", .6) for q in (1, 3)]
            [H(e / 2, "hat_loose", .46 if e % 2 == 0 else .38) for e in range(8)]
            [X(e / 2, "tambourine", .5 if e % 2 else .3) for e in range(8)]
            if k in (0, 4):
                H(0, "crash", .75)
        elif name == "end":
            H(0, "kick", .9), H(0, "crash", .6)
    return p.drums(s, play)


PLAYERS = dict(chime=chime, glide=glide, fingers=fingers, strum=strum, ring=ring, bass=bass, cello=cello, drums=drums)
