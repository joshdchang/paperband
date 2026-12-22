"""A road at night: one low note in eighths that never lets up, and lights going past overhead, which are a piano and a vibraphone."""
from soundings.players import ensemble as p
from .score import SCORE as s
S = s.S


def mutes():
    top = {"Eb": (58, 65), "Bb/D": (58, 65), "Cm": (55, 63), "Ebm": (58, 66), "F": (57, 65)}

    def play(bar):
        name, k = s.section(bar)
        if name == "end":
            return None
        a, b = top[s.bars[bar]]
        loose = {"open": .75, "verse": .6, "hook": .35}[name]
        return [(e / 2, b if e in (3, 6) else a, (.8, .55, .62, .72, .6, .55, .74, .58)[e], loose) for e in range(8)]
    return p.mutes(s, play)


def ring():
    V = {"Eb": [51, 58, 62, 65], "Bb/D": [50, 58, 62, 65], "Cm": [48, 55, 58, 63], "Ebm": [51, 58, 61, 66], "F": [53, 57, 60, 65]}

    def hits(bar, side):
        name, k = s.section(bar)
        if name == "hook":
            return ((0, .9, 3.9),) if (k + side) % 2 == 0 else ((0, .8, 1.9), (2, .85, 1.9))
        if name == "verse" and k == 3:
            return ((0, .6, 3.6),)
        if name == "end":
            return ((0, .8, 3.8),)
    return p.ring(s, V, hits, 11, seed=71)


def chime():
    out, h = [], S("hook")
    rows = {"Eb": (77, 70, 74, 70), "Bb/D": (77, 70, 74, 70), "Cm": (75, 70, 72, 67), "Ebm": (75, 70, 78, 70)}
    for bar in range(h, h + 8):
        out += [(s.at(bar, e / 2), rows[s.bars[bar]][e % 4] + (12 if e == 4 and bar % 2 else 0), s.long(bar, 0, 1.5), (.62, .45, .56, .45)[e % 4]) for e in range(8)]
    return p.chime(s, out, 7, .5)


def bass():
    def play(bar):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        if name == "end":
            return [(0, r, 3.8, .85)]
        f = {"open": .5 + .03 * k, "verse": .7, "hook": .92}[name]
        return [(e / 2, r + (12 if name == "hook" and e == 7 and k % 2 else 0), .44, f * (1, .72, .86, .74)[e % 4]) for e in range(8)]
    return p.bass(s, play, dirt=.36)


def piano():
    row = [(0, 0, 82, 4, .5), (0, 0, 70, 4, .42), (0, 3, 77, 2, .42), (1, 1.5, 74, 4, .46), (1, 3.5, 79, 2, .36), (2, 0, 82, 4, .52), (2, 0, 70, 4, .42), (2, 3, 77, 2, .42), (3, 1.5, 74, 2.5, .46), (3, 2.5, 72, 2, .4)]
    v, h = S("verse"), S("hook")
    row += [(v + 1, 1, 77, 3, .42), (v + 1, 2.5, 82, 2, .38), (v + 3, 1.5, 81, 2.5, .44)]
    for k in range(8):
        c = s.chord(h + k)
        lo = c[0] + 12
        row += [(h + k, 0, lo, 3.8, .66), (h + k, 0, c[1][0], 1.9, .56), (h + k, 0, c[1][2], 1.9, .56), (h + k, 2, c[1][0], 1.8, .5), (h + k, 2, c[1][2] + (12 if k % 2 else 0), 1.8, .52)]
    return p.piano(s, row, name="piano_upright")


def vibes():
    h = S("hook")
    return p.vibes(s, [(0, 2, 86, .42), (1, 0, 84, .4), (2, 2, 86, .44), (3, 0, 89, .44)] + [(h + k, 2.5, n, .5) for k, n in ((1, 86), (3, 89), (5, 87), (7, 90))], high=7000)


def cello():
    h = S("hook")
    row = [(1, 0, 50, 4, -29), (2, 0, 53, 4, -27), (3, 0, 58, 4, -25)] + [(h + k, 0, n, 4, -26) for k, n in enumerate((55, 55, 53, 50, 51, 55, 54, 58))] + [(h + 8, 0, 53, 4, -27)]
    return p.bowed(s, row)


def drums():
    def play(bar, H, X):
        name, k = s.section(bar)
        if name == "open" and k >= 2:
            [H(q, "kick", .5 + .1 * (k - 2)) for q in range(4)]
        elif name == "verse":
            [H(q, "kick", .72) for q in range(4)]
            [H(e / 2, "hat", .5 if e % 2 else .3) for e in range(8)]
            if k == 3:
                [H(2 + j / 4, "snare", .3 + .07 * j) for j in range(8)]
        elif name == "hook":
            [H(q, "kick", v) for q, v in ((0, .95), (1, .7), (2, .9), (2.5, .66), (3, .7))]
            [H(q, "snare", .86) for q in (1, 3)]
            [H(e / 2, "hat_loose", .48 if e % 2 == 0 else .36) for e in range(8)]
            if k in (0, 4):
                H(0, "crash", .8)
            if k == 3:
                H(3.5, "floor", .8)
        elif name == "end":
            H(0, "kick", .9), H(0, "crash", .7)
    return p.drums(s, play)


PLAYERS = dict(mutes=mutes, ring=ring, chime=chime, bass=bass, piano=piano, vibes=vibes, cello=cello, drums=drums)
