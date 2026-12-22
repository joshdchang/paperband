"""The singer and the people behind her. Nobody has any words; the phrasing is for this tune."""
from dataclasses import replace

import numpy as np

from soundings.sound import band, comp, fx, put
from soundings.voice import wordless
from soundings.voice.wordless import longer, performance, sing
from .score import BARS, LINES, RIFF, RIFF4, SCORE, SLAM, STACK, below

at, S, N, U = SCORE.at, SCORE.S, SCORE.N, SCORE.U
# section: octave below, mouth, edge, level
HOW = dict(v1=(.19, .66, .12, -25.5), p1=(.17, .72, .17, -24.4), c1=(.15, .76, .2, -23), v2=(.24, .62, .1, -25.6), p2=(.18, .74, .18, -24.2), c2=(.17, .78, .23, -22.7),
           bridge=(.26, .7, .15, -24.4), c3=(.16, .8, .26, -22.3), c4=(.2, .82, .24, -22.3))


def lead():
    return wordless.lead(N, LINES, HOW)


def phrase(notes, weight, begin, seconds, seed, *, size=1.0, mouth=.5, edge=.06, late=0.0, octave=0):
    """notes: [(seconds, midi, length)], sung on one breath each time there is a gap."""
    rows, row = [], []
    for a, p, d in notes:
        if row and a > row[-1][0] + row[-1][2] + .05:
            rows.append(row)
            row = []
        row.append((a, p, d, "ah" if not row else ""))
    rows.append(row)
    flow = performance(rows, [[weight * 100] * len(r) for r in rows], [mouth] * len(rows), begin, seconds, seed, late)
    return sing(replace(flow, weight=flow.weight ** .7), seed, size=size, octave=octave, opening=mouth, edge=edge)


def stack(kind):
    """Four people, two takes each. In the choruses they hold the chord for a bar, then answer the hook in the space it leaves."""
    out = np.zeros((N, 2), "f")
    if kind == "choir":
        spans = [("c1", 8, .62), ("c2", 8, .7), ("c3", 8, .8), ("c4", 8, .9)]
    else:
        spans = [("post", 4, .75), ("c4", 6, .85)]
    for name, bars, force in spans:
        a = at(S(name)) - .4
        length = at(S(name, bars)) - a + 1.2
        lines = []
        if kind == "choir":
            for v in range(3 if name == "c1" else 4):
                notes = []
                for k in range(bars):
                    bar = S(name, k)
                    p = STACK[BARS[bar]][v] if v < 3 else STACK[BARS[bar]][0] + 12
                    if v == 3 and name == "c3" and k < 4:
                        continue
                    if name == "c4" and k >= 6:
                        if k == 6:
                            notes.append((at(bar), p, 3.0 * U))
                        continue
                    if k % 2 == 0 or k == 7:
                        notes.append((at(bar), p, 3.9 * U))
                    else:  # the answer: hold, breathe, "leave it on"
                        q = STACK[BARS[bar]]
                        notes.append((at(bar), p, 1.3 * U))
                        up = q[min(v + 1, 2)] if v < 2 else p + (2 if (p + 2) % 12 in (0, 2, 3, 5, 7, 8, 10) and name in ("c1", "c2") else 0)
                        notes += [(at(bar, 1.75), p, .5 * U), (at(bar, 2.25), p, .25 * U), (at(bar, 2.5), up, 1.42 * U)]
                lines.append((notes, .55 * force, (-.7, .7, .4, -.45)[v], (1.1, 1.0, .92, .86)[v]))
        else:
            riff = [(at(S(name, k), b), p, d * U) for k, row in enumerate((RIFF if name == "post" else RIFF4)[:bars]) for b, p, d in row]
            lines = [(riff, .62 * force, -.35, .92), ([(t, p - 12, d) for t, p, d in riff], .7 * force, .3, 1.08)]
            third = {75: 70, 74: 70, 72: 68, 71: 65, 70: 67, 68: 63, 67: 63, 65: 62}
            if name == "post":
                lines.append(([(t, third[p], d) for t, p, d in riff], .46 * force, .6, 1.0))
        for j, (notes, w, pan, size) in enumerate(lines):
            for take in range(2):
                y = phrase(notes, w, a, length, 500 + 31 * j + take * 7 + len(name), size=size * (1 if take else 1.03), mouth=dict(c1=.56, c2=.66, c3=.74, c4=.8).get(name, .6) + .1 * take, edge=.06 if name in ("c1", "post") else .12, late=.012 + .02 * take)
                put(out, y, a, -29 - (2.5 if take else 0), pan if not take else -pan * .85)
    return fx(band(out, 130, 8000), comp(-24, 2, 25, 180))


def descant():
    """One more voice, very high and thin, over the last chorus. And the climb at the end of the bridge, passed from person to person."""
    out = np.zeros((N, 2), "f")
    high = [75, 77, 77, 78, 75, 73]
    a = at(S("c4")) - .3
    y = phrase([(at(S("c4", k)), p, 3.96 * U) for k, p in enumerate(high)], .55, a, at(S("c4", 7)) - a, 911, size=.86, mouth=.6, edge=.03)
    put(out, y, a, -31, .22)
    a = at(S("bridge", 5)) - .3
    for j, (b, p, pan) in enumerate([(0, 58, -.7), (1, 61, .7), (2, 63, -.45), (3, 66, .45), (4, 68, -.2), (5, 70, .55), (6, 73, -.55), (7, 75, .1)]):
        t = at(S("bridge", 6), b * .5)
        y = phrase([(t, p, at(S("bridge", 7), 2) - t)], .4 + .04 * j, a, at(S("bridge", 7), 3) - a, 700 + j, size=1.08 - .03 * j, mouth=.55, edge=.03)
        put(out, y, a, -31, pan)
    return out


def far():
    """What the opening is made of: the last chorus, sung slowly by the same people, from inside the house."""
    out = np.zeros((N, 2), "f")
    for name, first, bars, w in [("intro", 0, 4, .6), ("land", 0, 2, .75), ("out", 0, 5, .55)]:
        a = at(S(name)) - .6
        length = at(S(name, bars)) - a + 1.0
        for v in range(3):
            notes = [(at(S(name, k)), STACK[BARS[S(name, k)]][v], 3.98 * U) for k in range(bars)]
            for take in range(2):
                y = phrase(notes, w, a, length, 80 + v * 5 + take, size=1.05 - .05 * v, mouth=.5, late=.05 * v + .03 * take)
                put(out, y, max(0, a), -29, (-.6, .6, .15)[v] * (1 if take else -.8))
    return out


def doubles():
    """The singer again, and again. Wide pairs of the same tune, then a harmony under it, then an octave under that."""
    out = np.zeros((N, 2), "f")
    pairs = {"same": [(611, .8, .014, .97, 0), (977, -.8, .024, 1.04, 0)], "under": [(433, .55, .02, 1.0, 0), (257, -.55, .03, .95, 0)], "octave": [(389, .35, .012, .9, -1), (199, -.35, .022, .94, -1)]}
    plan = dict(c1=dict(same=-4), c2=dict(same=-2, under=-3.5), c3=dict(same=-1.5, under=-2.5, octave=-5), c4=dict(same=-1, under=-2, octave=-4))
    for name, kinds in plan.items():
        rows = [r for r in LINES if r[0] == name and (name != "c3" or r[1][0][0] > at(SLAM, -1.2)) and not (name == "c4" and r[1][0][0] > at(S("c4", 6), -1))]
        a, z = rows[0][1][0][0] - .3, rows[-1][1][-1][0] + rows[-1][1][-1][2] + .4
        for kind, vol in kinds.items():
            groups = [[(t, below(n, t, d) if kind == "under" else n, d, w) for t, n, d, w in r[1]] for r in rows]
            for seed, pan, late, size, octave in pairs[kind]:
                flow = longer(performance(groups, [r[2] for r in rows], [r[3] for r in rows], a, z - a, seed, late), 1.0)
                y = sing(replace(flow, weight=flow.weight ** .66), seed, size=size, octave=octave, opening=.8, edge=.2)
                put(out, y, a, vol - 26, pan)
    return fx(band(out, 140, 9000), comp(-26, 2.2, 15, 150))


PLAYERS = dict(lead=lead, choir=lambda: stack("choir"), riff=lambda: stack("riff"), descant=descant, far=far, doubles=doubles)
