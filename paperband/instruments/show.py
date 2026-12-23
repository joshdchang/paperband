"""Instruments with habits, each in a small band for twenty seconds: python -m paperband.instruments.show FOLDER [harmonium accordion people felt tape glitter cold drums bass harmonica horns together ...] [solo]

Run it before and after changing one of them. solo also writes the instrument by itself. The music is ours and belongs to no song."""

import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from .. import ensemble as p
from ..score import Score
from .. import SR, instruments
from ..measure import level
from ..sound import band, comp, db, fx, limit, room, silence
from . import synth

# Everything is written in D; a piece says how many frets up it is.
SHAPE = {"D": "xx0232", "Bm": "x24432", "G": "320033", "A": "x02220", "Em": "022000", "F#m": "244222", "D/F#": "200232", "Gmaj": "320002", "Asus": "x02230"}
ROOT = {"D": 38, "Bm": 35, "G": 31, "A": 33, "Em": 28, "F#m": 30, "D/F#": 30, "Gmaj": 31, "Asus": 33}
CHORDS = {k: (ROOT[k], [62, 66, 69]) for k in SHAPE}


def score(bpm, bars, tail=2.0, **k):
    bars = bars.split()
    return Score(bpm, [("a", len(bars))], bars, CHORDS, lead=0.15, tail=tail, **k)


def notes(s, up, rows):
    """[(bar, beat, midi or [midis], beats, 0-1)] -> seconds, moved up."""
    return [(s.at(b, q), m + up, s.long(b, q, d), v) for b, q, ms, d, v in rows for m in (ms if isinstance(ms, list) else [ms])]


def strummed(s, up, way, start=0, hard=1.0, **k):
    ways = way.split("|")

    def hand(bar):
        row = ways[bar % len(ways)] if bar >= start else ""
        return [(q, hard * (0.72 if c == "D" else 0.5 if c == "d" else 0.34), "u3" if c == "u" else "d", 1) for q, c in enumerate(row) if c != "."]
    return p.strum(s, {c: SHAPE[c] for c in SHAPE}, hand, up, body="wood", **k)


def picked(s, up, way, start=0, seed=4, pan=-0.3, body="wood", rest=()):
    ways = way.split("|")

    def hand(bar):
        low = str(6 - next(i for i, c in enumerate(SHAPE[s.bars[bar]]) if c != "x"))
        return [(q, 32 if c == "l" else 22, low if c == "l" else c, 0) for q, c in enumerate(ways[bar % len(ways)]) if c != "."] if bar >= start and bar not in rest else []
    return p.side(p.pick(s, {c: SHAPE[c] for c in SHAPE}, hand, up, seed, body=body, sway=0.03), pan)


def low(s, up, way, start=0, **k):
    """way: beats and how long, "0:1.5 2.5:1 ..", bars split by |."""
    ways = [[tuple(map(float, q.split(":"))) for q in w.split()] for w in way.split("|")]

    def play(bar):
        root = ROOT[s.bars[bar]] + up
        return [(q, root + (12 if root < 30 else 0), d, 0.72 if q == 0 else 0.6) for q, d in ways[bar % len(ways)]] if bar >= start else []
    return p.bass(s, play, smooth=True, sub=0.4, **k)


def page(rows, start=0, stop=99):
    def play(bar, H, X):
        for a, z, some in rows if isinstance(rows, list) else [(start, stop, rows)]:
            for name, way in some.items() if a <= bar < z else ():
                w = way.split("|")
                for q, c in enumerate(w[bar % len(w)]):
                    if c != ".":
                        (H if name.isupper() else X)(q / 4, name.lower(), {"x": 0.75, "o": 0.5, "-": 0.3}[c])
    return play


def beat(s, rows, start=0, stop=99, **kit):
    """rows: {drum: sixteenths}, x hard, o medium, . rest; bars split by |. Capitals are the big kit. Or several of those: [(from bar, to bar, rows), ..], one drummer all through."""
    d = p.drums(s, page(rows, start, stop), **kit)
    return sum(d[k] * db(p.KIT[k]) for k in p.KIT)


def people(s, stomps, claps, start=0, seed=3):
    from .small_kit import play
    ev = []
    for name, way in (("stomps", stomps), ("claps_all", claps)):
        ways = way.split("|")
        for bar in range(start, s.total):
            ev += [(s.at(bar, q / 4), name, {"x": 0.9, "o": 0.6, "-": 0.35}[c]) for q, c in enumerate(ways[bar % len(ways)]) if c != "."]
    return sum(play(ev, s.N / SR, seed).values())


def mixed(s, **parts):
    """parts: name=(sound, loudness). Everybody in one room, a little glue."""
    out = silence(s.N)
    wet = silence(s.N)
    for y, to, send in parts.values():
        y = y[: s.N]
        y = np.pad(y, ((0, s.N - len(y)), (0, 0)))
        y = y * db(to - level(y))
        out += y
        wet += y * send
    out = fx(out + band(room(wet, 1.4, 0.8, 5200), 220, 9000), comp(-18, 1.8, 20, 160))
    out *= db(-14.5 - level(out))
    return limit(out, -1.2)


def harmonium():
    s, up = score(132, "D D Bm Bm G G D A Bm G A A"), 0
    rows = [(0, 0, [50, 57, 62], 7.8, 0.6), (0, 0, 66, 5.9, 0.6), (1, 2, 64, 1.9, 0.6), (2, 0, [47, 54, 62], 7.8, 0.62), (2, 0, 66, 3.9, 0.62), (3, 0, 69, 3.9, 0.6), (4, 0, [43, 55, 62], 7.8, 0.72), (4, 0, 71, 5.9, 0.7), (5, 2, 69, 1.9, 0.7),
            (6, 0, [50, 57, 62, 69], 3.9, 0.75), (7, 0, [45, 57, 64], 3.9, 0.8), (7, 0, 69, 1.9, 0.8), (7, 2, 67, 1.9, 0.8),
            (8, 0, [47, 54, 62, 66], 3.9, 0.85), (8, 0, 74, 3.9, 0.85), (9, 0, [43, 55, 62, 67], 3.9, 0.92), (9, 0, 74, 2.4, 0.9), (9, 2.5, 76, 1.4, 0.9), (10, 0, [45, 57, 64, 69], 7.4, 1.0), (10, 0, 74, 3.9, 1), (11, 0, 73, 3.4, 1)]
    solo = instruments.play("harmonium", notes(s, up, rows), s.N / SR, 2)
    return s, solo, dict(solo=(solo, -19, 0.12), strum=(strummed(s, up, "D...d.u...u.d.u.|D...d.u...u.d.uu", 4), -21, 0.1), bass=(low(s, up, "0:1.4 1.5:1 2.5:1.4", 4), -22, 0),
                         kit=(beat(s, dict(kick_soft="x.....o.x.......", rim="....o.......o...", shaker="o-o-o-o-o-o-o-o-"), 4), -22, 0.1))


def accordion():
    s, up = score(150, "D D G D Bm G A A D G Bm A"), 0
    top = [(0, 0, 69, 1, 0.7), (0, 1, 66, 0.5, 0.55), (0, 1.5, 69, 1, 0.7), (0, 2.5, 71, 1.4, 0.8), (1, 0, 69, 1.9, 0.72), (1, 2.5, 66, 0.5, 0.5), (1, 3, 64, 0.9, 0.5), (2, 0, 67, 1.5, 0.7), (2, 1.5, 71, 1.9, 0.85), (3, 0, 69, 1.4, 0.7), (3, 1.5, 66, 1.8, 0.7),
           (4, 0, 66, 0.5, 0.6), (4, 0.5, 69, 0.5, 0.62), (4, 1, 74, 1.4, 0.9), (4, 2.5, 73, 1.4, 0.8), (5, 0, 71, 1.5, 0.76), (5, 1.5, 69, 0.5, 0.6), (5, 2, 67, 1.9, 0.7), (6, 0, 69, 1.4, 0.8), (6, 1.5, 69, 0.4, 0.55), (6, 2, 69, 1.4, 0.8), (7, 0, 69, 0.4, 0.8), (7, 1, 69, 0.4, 0.6), (7, 2, 71, 0.4, 0.8), (7, 3, 73, 0.8, 0.9),
           (8, 0, 78, 1, 0.9), (8, 1, 74, 0.5, 0.7), (8, 1.5, 76, 1, 0.85), (8, 2.5, 78, 1.4, 0.95), (9, 0, 79, 1.9, 1), (9, 2, 78, 0.5, 0.7), (9, 2.5, 76, 1.2, 0.8), (10, 0, 74, 1.4, 0.8), (10, 1.5, 78, 1, 0.8), (10, 2.5, 74, 1.2, 0.75), (11, 0, 73, 0.9, 0.85), (11, 1, 76, 2.4, 0.9)]
    third = {64: 61, 66: 62, 67: 62, 69: 66, 71: 67, 73: 69, 74: 71, 76: 73, 78: 74, 79: 76}
    tune = top + [(b, q, third[m], d, 0.85 * v) for b, q, m, d, v in top]
    left = [(b, q, [m - 12 if m > 64 else m for m in dict(D=[57, 62], Bm=[59, 62], G=[55, 59], A=[57, 61])[c]], 0.35, 0.5) for b, c in enumerate(s.bars) for q in (1, 3)]
    tune += left
    solo = instruments.play("accordion", notes(s, up, tune), s.N / SR, 5)
    return s, solo, dict(solo=(solo, -20, 0.12), strum=(strummed(s, up, "D.d.d.u.D.d.d.u."), -21.5, 0.08), bass=(low(s, up, "0:1.8 2:1.8"), -21.5, 0),
                         kit=(beat(s, dict(kick="x...x...x...x...", snare_low="....o.......o..-", tambourine="..o...o...o...o."), 2), -20, 0.1))


def crowd():
    s, up = score(152, "D D D D Bm G D A Bm G A A"), 2
    solo = people(s, "x.....o.x.......|x.....o.x...o.o.", "....x.......x...")
    return s, solo, dict(solo=(solo, -22.5, 0.12), strum=(strummed(s, up, "D...d.u.D.u.d.u.|D...d.u...u.d.uu", 2), -19.5, 0.08), bass=(low(s, up, "0:1.4 1.5:0.9 3:0.9", 4), -21, 0),
                         extra=(picked(s, up, "l.3.2.1.l.3.2.3.", 4), -22, 0.1), reeds=(instruments.play("harmonium", notes(s, up, [(b, 0, c, 3.9, 0.7) for b, c in ((8, [47, 54, 62, 66]), (9, [43, 55, 62, 67]))] + [(10, 0, [45, 57, 61, 69], 7.6, 0.9)]), s.N / SR), -25, 0.1))


def felt():
    s, up = score(104, "Bm G D A Bm G D A D"), 1
    rows, left = [], {"Bm": [47, 54], "G": [43, 50], "D": [50, 57], "A": [45, 52]}
    way = [[(0, 66), (1, 62), (1.5, 66), (2.5, 69), (3.5, 66)], [(0, 67), (0.5, 71), (1.5, 74), (3, 71)], [(0, 69), (1, 66), (1.5, 69), (2.5, 74), (3.5, 73)], [(0, 73), (1.5, 69), (2, 64), (3, 69)],
           [(0, 66), (0.5, 71), (1.5, 74), (2.5, 78), (3.5, 74)], [(0, 71), (1, 67), (1.5, 71), (2.5, 74)], [(0, 69), (0.75, 74), (1.5, 78), (3, 76), (3.5, 74)], [(0, 73), (1.5, 69), (2.5, 64)], [(0, 66)]]
    for b, c in enumerate(s.bars):
        rows += [(b, 0, left[c][0], 1.4, 0.5), (b, 2 if b % 2 else 1.5, left[c][1], 1, 0.36)]
        rows += [(b, q, m, 0.9, 0.62 - 0.05 * (i % 2) + 0.08 * (m > 73)) for i, (q, m) in enumerate(way[b])]
        rows += [(b, way[b][0][0], way[b][0][1] - (4 if c in "GD" else 3), 1.2, 0.34)]
    solo = instruments.play("piano_felt", notes(s, up, rows), s.N / SR, 3)
    return s, solo, dict(solo=(solo, -19, 0.12), bass=(low(s, up, "0:2.4 2.5:1.3", 2), -22, 0), kit=(beat(s, dict(kick_soft="x.....o...o.....", rim="........o.......", shaker="o-o-o-o-o-o-o-o-"), 2, 8), -25, 0.1))


def tape():
    s, up = score(118, "G D Em Bm G D A A G"), 0
    held = [[59, 62, 67], [57, 62, 66], [59, 64, 67], [59, 62, 66], [62, 67, 71], [62, 66, 69], [61, 64, 69], [61, 64, 69], [59, 62, 67]]
    walk = "0:2 1:1 1.5:0 2.5:2 3:1|0:1 0.5:2 1.5:0 2:2 3:1 3.5:2"  # one finger after another, as people play these
    fl = [(b, float(q), held[b][int(i)] + 12 * (int(i) == 0 and b > 3), 0.95, 0.62 + 0.1 * (q == "0")) for b in range(8) for q, i in (x.split(":") for x in walk.split("|")[b % 2].split())] + [(8, 0, [62, 67, 71], 4, 0.6)]
    fl += [(b, 0, held[b][0], 3.7, 0.45) for b in range(8)]
    st = [(b, 0, [held[b][1], held[b][2] + 12 * 0], 3.95, 0.6) for b in range(4, 8)] + [(8, 0, [55, 62], 4, 0.6)]
    fl, st = instruments.play("tape_flutes", notes(s, up, fl), s.N / SR, 1), instruments.play("tape_strings", notes(s, up, st), s.N / SR, 2)
    solo = p.side(fl * db(-19 - level(fl)), 0.15) + p.side(st * db(-27 - level(st)), -0.25)
    return s, solo, dict(solo=(solo, -19, 0.16), picks=(picked(s, up, "l.3.2.3.l.2.3.2.|l.2.3.l.3.2.3.2."), -23, 0.1), bass=(low(s, up, "0:1.4 1.5:1 2.5:1.4", 2), -21.5, 0),
                         kit=(beat(s, dict(kick_soft="x.....o.x.......", snare_low="....o.......o...", hat="o.-.o.-.o.-.o.-."), 2, 8), -21, 0.08))


def glitter():
    """Wide and sincere: the chords are held back behind a closed filter while a small figure runs, the bass answers the kick, and then it all opens."""
    s, up = score(136, "Bm G D A Bm G D A Bm G D A Bm G D D"), 0
    T, held = s.N / SR, {"Bm": [59, 62, 66, 71], "G": [59, 62, 67, 71], "D": [57, 62, 66, 69], "A": [57, 61, 64, 69]}
    line = lambda patch, ns, seed, **k: instruments.play("synth", ns, T, seed, patch=patch, **k)
    kicks = [s.at(b, q) for b in range(4, 15) for q in range(4) if (b, q) not in ((7, 2), (7, 3))]
    chords = notes(s, up, [(b, 0, held[s.bars[b]], 3.95, .7) for b in range(14)] + [(14, 0, held["D"], 7.5, .8)])
    stack = line("glitter", chords, 1, knob=[(0, .1), (s.at(6), .3), (s.at(7, 3.5), .55), (s.at(8), .56), (s.at(14), .62), (s.at(16), .2)], gate=synth.steps(s, "x.xx.xx.x.xx.xx.", 0, 8) + [(s.at(8), T, .85)])
    run = line("pluck", synth.arp([(t, m + 12, d, v) for t, m, d, v in chords], synth.steps(s, "x.ox.ox.x.ox.oxo", 0, 14), "0213", 2), 2, knob=[(0, .3), (s.at(8), .6), (T, .5)])
    tune = [(0, 0, 78, 1.5), (0, 1.5, 81, 1.0), (0, 2.5, 78, 1.5), (1, 0, 74, 1.5), (1, 1.5, 76, 1.0), (1, 2.5, 78, 1.5), (2, 0, 81, 2.5), (2, 2.5, 83, .5), (2, 3, 81, 1), (3, 0, 76, 2.5), (3, 2.5, 78, .5), (3, 3, 76, 1)]
    lead = line("beam", notes(s, up, [(8 + 4 * r + b, q, m, d, .7 + .05 * r) for r in (0, 1) for b, q, m, d in tune if (r, b) != (1, 3)]), 3)
    lead = lead + synth.echo(lead, s.long(0, 0, .75))
    low_ = line("offbeat", synth.offbeats(s, lambda b: up + ROOT[s.bars[b]] + 12 * (ROOT[s.bars[b]] < 30), 4, 14), 4)
    kit = beat(s, [(4, 7, dict(KICK="x...x...x...x...")), (7, 8, dict(KICK="x...x...", SNARE="........o.o.xxxx")), (8, 14, dict(KICK="x...x...x...x...", SNARE="....x.......x...", HAT_OPEN="..o...o...o...o.")), (8, 9, dict(CRASH="x...............")), (14, 15, dict(KICK="x...............", CRASH="x..............."))])
    lean = lambda y, deep: synth.breathe(y, kicks, deep)
    solo = lean(stack, 8) * db(-20 - level(stack)) + run * db(-26 - level(run)) + lead * db(-20 - level(lead)) + low_ * db(-19 - level(low_))
    return s, solo, dict(stack=(lean(stack, 8), -19.5, .25), run=(lean(run, 4), -24, .3), lead=(lead, -19, .25), low=(low_, -18, 0), kit=(kit, -17, .04))


def cold():
    """Early eighties and unheated: a sequence that never stops, a plain drummer, a string machine, and somebody playing a glassy tune with one hand; last a sub that slides."""
    s, up = score(126, "Em Em G G D D A A Em Em G G D D A Em Em"), 0
    T, held = s.N / SR, {"Em": [64, 67, 71], "G": [62, 67, 71], "D": [62, 66, 69], "A": [61, 64, 69]}
    line = lambda patch, ns, seed, **k: instruments.play("synth", ns, T, seed, patch=patch, **k)
    root = lambda b: ROOT[s.bars[b]] + 12 * (ROOT[s.bars[b]] < 30)
    seq = line("sequence", [(t, root(s.where(t + .01)[0]) + (0, 0, 12, 0, 0, 7, 12, 10)[i % 8], d * .8, v) for i, (t, d, v) in enumerate(synth.steps(s, "x.o.x.o.x.o.x.o.", 0, 16))], 1, knob=[(0, .35), (s.at(4), .5), (s.at(12), .6), (T, .4)])
    pad = line("machine", notes(s, up, [(b, 0, held[s.bars[b]], 7.9, .6) for b in (4, 6, 8, 10, 12)] + [(14, 0, held["A"], 3.9, .6), (15, 0, held["Em"], 7, .6)]), 2)
    tune = [(4, 0, 71, 1), (4, 1, 69, .5), (4, 1.5, 66, 2), (5, 0, 69, 2.5), (5, 3, 66, .5), (5, 3.5, 64, .5), (6, 0, 64, 1), (6, 1, 69, 2.5), (8, 0, 71, 1), (8, 1, 74, .5), (8, 1.5, 76, 2), (9, 0, 71, 2.5), (9, 3, 69, .5), (9, 3.5, 71, .5), (10, 0, 74, 1), (10, 1, 71, 2.5), (12, 0, 69, 1), (12, 1, 74, .5), (12, 1.5, 78, 2), (13, 0, 76, 2.5), (13, 3, 74, .5), (13, 3.5, 73, .5), (14, 0, 73, 1), (14, 1, 76, 2.5), (15, 0, 76, 6)]
    lead = line("glass", notes(s, up, [(b, q, m, d, .7) for b, q, m, d in tune]), 3)
    deep = line("sub", notes(s, up, [(b, 0, ROOT[s.bars[b]], 6, .8) for b in (8, 10, 12)] + [(9, 2, 40, 2, .7), (11, 2, 43, 2, .7), (13, 2, 45, 2, .7), (14, 0, 33, 4, .8), (15, 0, 28, 7, .85)]), 4)
    kit = beat(s, [(2, 15, dict(KICK="x.....x.x.x.....", SNARE="....x.......x...", HAT="o.o.o.o.o.o.o.o."))])
    solo = seq * db(-19 - level(seq)) + pad * db(-23 - level(pad)) + lead * db(-20 - level(lead)) + deep * db(-20 - level(deep))
    return s, solo, dict(seq=(seq, -18.5, .03), pad=(pad, -23, .25), lead=(lead, -20, .25), deep=(deep, -20, 0), kit=(kit, -19.5, .06))


def drums(kit="live"):
    """A verse with the hat shut, a fill, and the ride and crash for the chorus: what a drummer is asked for in a fast folk song."""
    s, up = score(152, "Bm G D A Bm G D A G A Bm D G A D D", tail=2.5), 0
    rows = [(0, 8, dict(KICK="x.....x.x.......|x.....x...x...o.", SNARE="....x.......x...", HAT="o.-.o.-.o.-.o.-.")), (7, 8, dict(SNARE=".........oo.oxxx")), (8, 15, dict(KICK="x..x..x.x.....x.|x..x..x...x.x...", SNARE="....x.......x...", RIDE="o.o.o.o.o.o.o.o.")), (8, 9, dict(CRASH="x...............")), (12, 13, dict(CRASH="x...............")),
            (14, 15, dict(TOM1="........xx......", FLOOR="..........xoxo.x")), (15, 16, dict(KICK="x...............", CRASH="x...............", SNARE="x..............."))]
    tune = [(0, 0, 64, 1.4), (0, 1.5, 67, 0.9), (0, 2.5, 69, 1.4), (1, 0, 69, 0.9), (1, 1, 67, 2.4), (2, 0, 64, 1.4), (2, 1.5, 67, 0.9), (2, 2.5, 64, 1.4), (3, 0, 62, 3)]
    tune = [(b + 4 * j, q, m, d) for j in (0, 1) for b, q, m, d in tune] + [(8, 0, 72, 1.4), (8, 1.5, 69, 1), (8, 2.5, 72, 1.4), (9, 0, 74, 2.4), (9, 2.5, 71, 1.4), (10, 0, 72, 1.4), (10, 1.5, 76, 2.4), (11, 0, 79, 1.4), (11, 1.5, 76, 2.2), (12, 0, 77, 1.4), (12, 1.5, 76, 0.9), (12, 2.5, 72, 1.4), (13, 0, 74, 2.4), (13, 2.5, 71, 1.4), (14, 0, 72, 5)]
    low = [(b, q, ROOT[s.bars[b]], d, v) for b in range(15) for q, d, v in ((0, 1.4, 0.8), (1.5, 0.45, 0.6), (2, 0.9, 0.7), (3.5, 0.4, 0.6))] + [(15, 0, ROOT["D"], 4, 0.8)]
    parts = dict(kit=(beat(s, rows, kit=kit), -17.5, 0.04), low=(p.both(instruments.play("bass_electric", notes(s, up, low), s.N / SR, 2).mean(1)), -20, 0), strum=(strummed(s, up, "D...d.u.D.u.d.u.|D...d.u...u.d.uu"), -20.5, 0.08),
                 tune=(instruments.play("piano_upright", notes(s, up, [(b, q, m + 2, d, 0.68) for b, q, m, d in tune]), s.N / SR, 4), -20.5, 0.1))
    return s, parts["kit"][0], parts


def parts(only=None):
    """The three long drum parts, eight bars each, with a guitar and a bass that leave them room."""
    from .grooves import HANDS, groove
    out = []
    for name, bpm, chords in (r for r in (("motorik", 148, "Bm Bm G G D D A A"), ("headlong", 176, "Bm G D A Bm G D A"), ("chopped", 98, "Bm G D A")) if only in (None, r[0])):
        s = score(bpm, chords, tail=1.2)
        way = dict(motorik="D.d.D.d.D.d.D.d.", headlong="D.D.D.DuD.D.D.Du", chopped="D.....d...u.d...")[name]
        kit = p.drums(s, groove(name, s, seed=3), kit="live", seed=7, **HANDS[name])
        kit = sum(kit[k] * db(p.KIT[k]) for k in p.KIT)
        out.append(mixed(s, kit=(kit, -16, .03), strum=(strummed(s, 0, way), -23, .08), low=(low(s, 0, dict(motorik="0:.5 .5:.5 1:.5 1.5:.5 2:.5 2.5:.5 3:.5 3.5:.5", headlong="0:.7 .75:.7 1.5:1 2.5:1.4", chopped="0:1.5 2.5:1")[name]), -20, 0)))
    return out


def bass(player="fingers"):
    """A quick song the bass leads, with room round it: drums that leave holes, one electric, and a hum underneath."""
    s, up = score(138, "Bm Bm G G D D A A Bm Bm G G D A D", tail=2.2), 0
    way = {0: [(0, 0, 1.2, .85), (1.5, 0, .45, .6), (2, 12, .45, .6), (2.5, 10, .9, .7), (3.5, 7, .45, .55)], 1: [(0, 0, 1.9, .8), (2.5, 3, .45, .6), (3, 5, .9, .7)]}
    major = {0: [(0, 0, 1.2, .85), (1.5, 0, .45, .6), (2, 12, .45, .6), (2.5, 9, .9, .7), (3.5, 7, .45, .55)], 1: [(0, 0, 1.9, .8), (2.5, 2, .45, .6), (3, 4, .9, .7)]}

    def line(b):
        root = ROOT[s.bars[b]] + (12 if ROOT[s.bars[b]] < 28 else 0)
        return [(0, root, 4, .85)] if b == 14 else [(q, root + m, d, v) for q, m, d, v in (way if s.bars[b] == "Bm" else major)[b % 2]]
    rows = [(0, 14, dict(KICK="x.....x...x.....|x.....x.x.......", SNARE="....x.......x...")), (0, 8, dict(HAT="o.-.o.-.o.-.o.-.")), (8, 14, dict(RIDE="o.-.o.-.o.-.o.-.")), (8, 9, dict(CRASH="x...............")), (13, 14, dict(SNARE=".........o.xoxxx")), (14, 15, dict(KICK="x...............", CRASH="x..............."))]
    new = dict(player=player, kick=p.feet(s, page(rows), take=2), dirt=.35) if player else dict(smooth=True, sub=.4)
    low = p.bass(s, line, **new)
    pick = [(b, q, m, 1.6, v) for b in range(14) for q, m, v in zip((.5, 1.5, 3), {"Bm": (66, 71, 74), "G": (67, 71, 74), "D": (66, 69, 74), "A": (64, 69, 73)}[s.bars[b]], (.5, .55, .6))] + [(14, 0, [62, 66, 69], 4, .6)]
    parts = dict(low=(low, -16.5, 0), kit=(beat(s, rows, kit="live", take=2), -19.5, .05), chime=(p.chime(s, sorted(notes(s, up, pick))), -24, .15), hum=(instruments.play("harmonium", notes(s, up, [(b, 0, {"Bm": [59, 66], "G": [59, 67], "D": [57, 66], "A": [57, 64]}[s.bars[b]], 7.9, .5) for b in range(0, 14, 2)]), s.N / SR, 2), -27, .1))
    return s, low, parts


def harmonica():
    """A walking song. The harp has the tune first, then answers itself in short chords while the guitar takes over the ground."""
    s, up = score(116, "G G D D Em G D D G D G G", tail=2.5), -4
    tune = [(0, 1, 74, .9, .7), (0, 2, 71, .5, .6), (0, 2.5, 74, .5, .65), (0, 3, 79, 2.4, .9), (1, 2, 78, .5, .6), (1, 2.5, 76, 1.4, .75), (2, 0, 74, 2.8, .8), (3, 1, 69, .5, .5), (3, 1.5, 71, .5, .55), (3, 2, 74, 1.9, .7),
            (4, 0, 76, .9, .75), (4, 1, 79, 1.9, .9), (4, 3, 76, .9, .7), (5, 0, 74, 1.4, .75), (5, 1.5, 71, 2.3, .7), (6, 0, 69, .9, .6), (6, 1, 71, .5, .6), (6, 1.5, 74, 2.3, .8), (7, 1, 72, .5, .55), (7, 1.5, 71, .5, .55), (7, 2, 69, 1.9, .65),
            (8, 0, [67, 71, 74], .9, .75), (8, 1, [67, 71], .4, .5), (8, 1.5, [71, 74, 79], 1.9, .85), (9, 0, [69, 74], .9, .75), (9, 1, 72, .5, .6), (9, 1.5, 69, 1.4, .7), (9, 3, 71, .9, .7), (10, 0, [67, 71], 5, .75)]
    solo = instruments.play("harmonica", notes(s, up, tune), s.N / SR, 4)
    low = p.bass(s, lambda b: [(0, up + 12 + ROOT[s.bars[b]] - 12 * (ROOT[s.bars[b]] > 36), 1.9, .75), (2, up + ROOT[s.bars[b]] + (7 if ROOT[s.bars[b]] < 36 else -5) + 12 * (ROOT[s.bars[b]] < 32), 1.9, .65)] if b < 10 else [(0, 39, 6, .7)] if b == 10 else [], player="fingers", dirt=.2)
    parts = dict(solo=(solo, -19, .16), strum=(strummed(s, up, "D...D.u.D.u.d.u."), -21, .08), low=(low, -21, 0), kit=(beat(s, [(2, 10, dict(KICK="x.......x.x.....", SNARE="....o.......o...", HAT="o.-.o.-.o.-.o.-.")), (10, 11, dict(KICK="x...............", CRASH="o..............."))], kit="live"), -23.5, .08))
    return s, solo, parts


def horns():
    """Three horns who wait, answer, and then get the tune."""
    s, up = score(132, "D D G G Bm A G A D G D D", tail=2.5), 0
    row = [(0, 2.5, [50, 57, 62], .45, .75), (0, 3, [50, 57, 66], .9, .85), (1, 2.5, [50, 57, 62], .45, .7), (1, 3, [50, 57, 64], .9, .75), (2, 2.5, [50, 59, 62], .45, .75), (2, 3, [50, 59, 67], .9, .85), (3, 2, [47, 55, 62], .9, .7), (3, 3, [48, 57, 64], .9, .8),
           (4, 0, 71, 1.4, .75), (4, 1.5, 69, .5, .7), (4, 2, 66, 1.9, .75), (5, 0, 64, .9, .7), (5, 1, 66, .5, .7), (5, 1.5, 69, 2.4, .85), (6, 0, 71, 1.4, .8), (6, 1.5, 74, .5, .8), (6, 2, 76, 1.4, .95), (6, 3.5, 74, .5, .8), (7, 0, 73, .9, .8), (7, 1, 74, .5, .75), (7, 1.5, 69, 1.9, .8),
           (8, 0, [50, 57, 66], 2.4, .85), (8, 3, [50, 57, 69], .9, .85), (9, 0, [47, 59, 71], 2.4, .95), (9, 3, [47, 59, 67], .9, .8), (10, 0, [50, 57, 66], .45, .95), (10, 1, [50, 57, 66], .45, .95), (10, 2, [50, 62, 69], 4, .9)]
    solo = instruments.play("horns", notes(s, up, row), s.N / SR, 4)
    rows = [(0, 10, dict(KICK="x.....x.x.......", SNARE="....x.......x...", HAT="o.-.o.-.o.-.o.-.")), (10, 11, dict(KICK="x...x...x.......", SNARE="x...x...........", CRASH="........x.......")), (7, 8, dict(SNARE="..........x.xxxx"))]
    way = lambda b: [(0, ROOT[s.bars[b]], 1.4, .8), (1.5, ROOT[s.bars[b]], .45, .6), (2, ROOT[s.bars[b]] + 7, .9, .7), (3, ROOT[s.bars[b]] + 5, .9, .65)] if b < 10 else [(0, 38, .45, .85), (1, 38, .45, .85), (2, 38, 5, .85)] if b == 10 else []
    parts = dict(solo=(solo, -19.5, .14), low=(p.bass(s, way, player="fingers", kick=p.feet(s, page(rows))), -20, 0), kit=(beat(s, rows, kit="live"), -20, .06), strum=(strummed(s, up, "D...d.u...u.d.u."), -23, .08),
                 keys_=(instruments.play("piano_upright", notes(s, up, [(b, q, [62, 66, 69] if s.bars[b] == "D" else [62, 67, 71] if s.bars[b] == "G" else [62, 66, 71] if s.bars[b] == "Bm" else [61, 64, 69], .9, .55) for b in range(10) for q in (0, 1, 2, 3)]), s.N / SR, 2), -25, .1))
    return s, solo, parts


def together():
    """Somebody finds a piano in a cold hall. The others come in one at a time and stamp the snow off, and it turns into a dance; twice they all stop at once, and the second time it is the floor that keeps going.
    The tune is held back: a mouth organ tries its first four notes in the verse, everybody has it only at bar 16. One line asks and the horns answer in the hole it leaves."""
    s, up = score(148, "Bm G D A Bm G D A Bm G D A Em Em A A G D A Bm G D Em A Bm Bm G A G D A Bm G D Em A D D", tail=3.5), 0
    T = s.N / SR
    lines = lambda name, rows, seed, **k: instruments.play(name, notes(s, up, rows), T, seed, **k)
    left = dict(Bm=(47, 54), G=(43, 50), D=(50, 57), A=(45, 52), Em=(40, 47))
    air = {"Bm": [54, 59, 62], "G": [55, 59, 62], "D": [57, 62, 66], "A": [57, 61, 64], "Em": [55, 59, 64]}
    hook = [(0, 0, 71, .7), (0, .75, 74, .7), (0, 1.5, 78, .95), (0, 2.5, 76, 1.4), (1, 0, 74, 1.7), (2, 0, 73, .7), (2, .75, 74, .7), (2, 1.5, 76, .95), (2, 2.5, 73, 1.4), (3, 0, 71, 1.7),
            (4, 0, 71, .7), (4, .75, 74, .7), (4, 1.5, 78, .95), (4, 2.5, 81, 1.45), (5, 0, 78, 1.4), (5, 1.5, 76, .95), (5, 2.5, 74, 1.4), (6, 0, 76, .7), (6, .75, 74, .7), (6, 1.5, 71, .95), (6, 2.5, 74, 1.4), (7, 0, 73, 2.6), (7, 3, 69, .45), (7, 3.5, 69, .45)]
    under = {69: 66, 71: 67, 73: 69, 74: 71, 76: 73, 78: 74, 81: 78}
    loud, last = (16, 28), 36
    # the piano: its own figure, then the weight under the tune
    riff = [[(0, 66), (.75, 71), (1.5, 73), (2.5, 74), (3.5, 73)], [(0, 71), (1.5, 66), (2, 67), (3, 71)], [(0, 69), (.75, 74), (1.5, 73), (2.5, 69), (3.5, 66)], [(0, 64), (1.5, 69), (2, 73), (3, 71)]]
    piano = []
    for b, c in enumerate(s.bars[:last]):
        lo, hi = left[c]
        big, lift = 16 <= b < 24 or b >= 28, .06 * (b >= 4) + .05 * (b >= 8)
        if b in (15, 27):
            piano += [(b, 0, [lo, hi, 69], .9, .8)] + ([(15, 3, 66, .45, .62), (15, 3.5, 69, .45, .7)] if b == 15 else [])
        elif big:
            piano += [(b, q, [lo, hi] if q in (0, 2.5) else [m + 12 for m in air[c]], .8, v) for q, v in ((0, .84), (.75, .56), (1.5, .7), (2.5, .78), (3.25, .54))]
        elif 24 <= b:  # the figure it began with, high up and quiet
            piano += [(b, 0, [lo, hi], 3.6, .5)] + [(b, q, m + 12, .8, .34) for q, m in riff[b % 4]]
        elif 12 <= b:
            piano += [(b, q, [lo + 12, air[c][1] + 12], .45, .34 + (.2 if b > 13 else 0) + .03 * q) for q in (0, 1, 2, 3)]
        else:
            piano += [(b, 0, lo, 1.4, .5 + lift), (b, 1.5, hi, .9, .4 + lift), (b, 3, hi, .9, .36 + lift)] + [(b, q, m, .8, .56 + lift + .06 * (q == 0)) for q, m in riff[b % 4]]
    piano += [(36, 0, [38, 50, 57, 62, 66], .5, .9), (36, 2, 66, .9, .4), (36, 3, 69, .9, .36), (37, 0, [50, 62, 74], 4, .42)]
    # bellows
    reed = [(b, 0, air[s.bars[b]] + ([air[s.bars[b]][0] - 12] if b >= 12 else []), 3.95 if b not in (15, 27) else .9, .8) for b in range(2, 36)] + [(36, 0, [50, 57, 62, 66], 7.6, .7)]
    lungs = [(0, .1), (s.at(2), .1), (s.at(4), .5), (s.at(8), .5), (s.at(12), .3), (s.at(13), .32), (s.at(14, 3), 1), (s.at(15, 1), .9), (s.at(16), .8), (s.at(24), .45), (s.at(26), .5), (s.at(27, 1), .95), (s.at(28), .95), (s.at(35, 3), 1), (s.at(36), .55), (s.at(37), .5), (s.at(38), .08)]
    squeeze = [(a + b, q, m, d, v) for a, v in ((16, .8), (28, .92)) for b, q, m, d in hook]
    squeeze += [(b, q, under[m], d, v * .8) for b, q, m, d, v in squeeze]
    squeeze += [(b, q, air[s.bars[b]][1:], .3, .5) for b in (14,) for q in (.5, 1.5, 2.5, 3.5)]
    # the mouth organ tries it in the holes the piano leaves, has the empty floor to itself, and at the end goes over the top
    harp = [(5, 2.5, 71, .45, .55), (5, 3, 74, .9, .65), (7, 2, 73, .7, .6), (7, 2.75, 74, .7, .62), (7, 3.5, 76, 1.4, .7), (9, 2, 71, .7, .6), (9, 2.75, 74, .7, .65), (9, 3.5, 78, 1.3, .8), (10, 1, 76, 1.4, .75), (10, 2.5, 74, 1.9, .7), (11, 2, 73, .9, .6), (11, 3, 71, .9, .6)]
    harp += [(24, 0, 71, .7, .75), (24, .75, 74, .7, .75), (24, 1.5, 78, .95, .9), (24, 2.5, 76, 1.4, .8), (25, 0, 74, 1.4, .8), (25, 1.5, 71, 1.9, .7), (26, 0, 71, .7, .75), (26, .75, 74, .7, .8), (26, 1.5, 79, 1.4, .95), (26, 3, 78, .9, .85), (27, 0, 76, .8, .9)]
    harp += [(29, 2, [74, 78], 1.8, .85), (31, 2, [74, 78], 1.8, .85), (33, 3, 81, .9, .9), (34, 0, 83, 2.9, .95), (34, 3, 81, .9, .8), (35, 0, [76, 81], 3.4, .95)]
    # the answer
    brass = [(a + b, q, m, d, v + .06 * (a > 16)) for a in loud for b, q, m, d, v in ((1, 2, [50, 57, 69], .45, .72), (1, 2.5, [50, 57, 69], .45, .7), (1, 3, [50, 62, 71], .95, .85), (3, 2, [47, 54, 66], .45, .75), (3, 2.5, [47, 54, 69], .45, .75), (3, 3, [47, 59, 71], .95, .9),
             (6, 0, [52, 59, 67], 3.8, .6), (7, 0, [45, 57, 64], 2, .8), (7, 2, [45, 57, 69], 1.6, .95))] + [(b, 0, m, 3.7, .7) for b, m in ((28, [43, 55, 62]), (30, [45, 57, 64]), (32, [43, 55, 62]), (33, [50, 57, 66]))] + [(36, 0, [50, 57, 66], .5, .95)]
    # feet and hands: one pair at first
    floor = []
    for b in range(4, 36):
        far = .42 if b < 8 else .55 if b < 12 else .34 if b < 14 else .7 if b < 15 else .95 if b < 24 else .62 + .06 * (b - 24) if b < 27 else .95
        if b in (15, 27):
            floor += [(b, 0, "stomps", .95), (b, 0, "claps_all", .8)] + ([(27, 2, "stomps", .8), (27, 2.75, "stomps", .85), (27, 3.5, "claps_all", 1)] if b == 27 else [])
            continue
        way = [(0, "stomps", .9), (1.5, "stomps", .62), (2, "stomps", .75 * (b % 2)), (3, "claps_all", .85 * (b not in (4, 12, 13))), (1, "claps_all", .8 * (b >= 8 and b not in (12, 13)))]
        if 24 <= b < 27:
            way += [(.75, "stomps", .45 * (b % 2)), (2.5, "stomps", .6), (3.5, "claps_all", .5), (2.25, "claps_all", .4 * (b % 2))]
        floor += [(b, q, n, v * far) for q, n, v in way if v]
    floor += [(36, 0, "stomps", 1), (36, 0, "claps_all", .9)]
    from .small_kit import play
    crowd_ = sum(play([(s.at(b, q), n, v) for b, q, n, v in floor], T, 6).values())
    fast = dict(KICK="x..x..x.x.....x.|x..x..x...x.x...", SNARE="....x.......x...")
    rows = [(14, 15, dict(FLOOR="o.o.o.o.x.x.x.x.", SNARE="........o.o.xxxx")), (15, 16, dict(KICK="x...............", CRASH="x...............")), (16, 23, fast | dict(HAT="x.o.x.o.x.o.x.o.")), (23, 24, dict(KICK="x..x..x.........", SNARE="....x...o.xoxxxx", HAT="x.o.x.o.........")), (16, 17, dict(CRASH="x...............")),
            (20, 21, dict(CRASH2="x...............")), (24, 25, dict(KICK="x...............", CRASH="x...............")), (27, 28, dict(KICK="x...............", CRASH="x...............", SNARE="............xoxx")), (28, 35, fast | dict(RIDE="x.o.x.o.x.o.x.o.")), (28, 29, dict(CRASH="x...............")), (32, 33, dict(CRASH2="x...............")),
            (34, 35, dict(CRASH="x...............")), (35, 36, dict(KICK="x.....x.........", SNARE="....x...x.x.xxxx", TOM1="......xx........", FLOOR=".........x.x....", CRASH="x...............")), (36, 37, dict(KICK="x...............", SNARE="x...............", CRASH="x..............."))]
    small = [(8, 12, dict(shaker="o-.-o-o-|o-o-.-o-")), (16, 20, dict(tambourine="..o...x...o...x.")), (20, 24, dict(tambourine="..o.-.x...o.-.x.")), (28, 32, dict(tambourine="o.-.x.-.o.-.x.-.")), (32, 36, dict(tambourine="o.-.x.-.o.-.x.--"))]
    root = lambda b: up + ROOT[s.bars[b]] + 12 * (ROOT[s.bars[b]] < 28)

    def growl(b):
        r = root(b)
        if b < 8 or b in (12, 13) or 24 <= b < 27 or b > 36:
            return [(0, r, 7.5, .5)] if b in (24, 26) else []
        if b in (15, 27, 36):
            return [(0, r, .8 if b < 36 else 7, .9)]
        if b < 12:
            return [(0, r, 1.4, .56), (1.5, r, .9, .45), (3, r + (7 if b % 2 else -2 if s.bars[b] == "A" else 5), .9, .45)]
        if b < 15:
            return [(q / 2, r, .45, .4 + .05 * q) for q in range(8)]
        step = {"G": (0, 0, 12, 7, 4), "D": (0, 0, 12, 7, 9), "A": (0, 0, 12, 7, 4), "Bm": (0, 0, 12, 10, 7), "Em": (0, 0, 12, 7, 3)}[s.bars[b]]
        return [(q, r + m, d, v) for q, m, d, v in zip((0, .75, 1.5, 2.5, 3.25), step, (.7, .7, .9, .7, .7), (.9, .62, .74, .8, .62))]
    solo = lines("piano_felt", piano, 3)
    roll = picked(s, up, "l..32.1.3.2.1.3.|l..23.1.2.1.3.2.", 6, 9, .45, "measured", (15, 27, 36, 37))  # never stops from its first bar but where everybody does: what carries it along
    ways = "D...d.u...u.d.uu", "D..ud.u.D.u.d.uu"

    def hand(b):
        way = "" if b < 8 or b in (12, 13, 14) or 24 <= b < 27 or b > 36 else "D..............." if b in (15, 27, 36) else ways[b >= 16]
        return [(q, .72 if c == "D" else .5 if c == "d" else .34, "u3" if c == "u" else "d", 1) for q, c in enumerate(way) if c != "."]
    strum = p.strum(s, dict(SHAPE), hand, up, body="wood")
    glow = [(b, 0, [m + 12 for m in air[s.bars[b]][:2]], 3.95, .6) for b in [*range(16, 24), *range(28, 36)]]
    parts = dict(solo=(solo, -19.5, .12), reeds=(lines("harmonium", reed, 2, bellows=lungs), -22, .14), squeeze=(p.side(lines("accordion", squeeze, 5), .25), -20.5, .12), harp=(p.side(lines("harmonica", harp, 4), -.3), -23, .2), brass=(lines("horns", brass, 6, apart=1.6), -19.5, .14),
                 floor=(crowd_, -25, .1), growl=(p.bass(s, growl, player="fingers", kick=p.feet(s, page(rows)), dirt=.35, sub=.25), -19, 0), glow=(lines("tape_strings", glow, 2), -27, .12),
                 roll=(roll, -23, .12), strum=(strum, -22.5, .08), kit=(beat(s, rows, kit="live", own=.5, flams=.4, weight=8), -16.5, .05), small=(beat(s, small, kit="live"), -31, .1))
    return s, solo, parts


PIECES = dict(harmonium=harmonium, accordion=accordion, people=crowd, felt=felt, tape=tape, glitter=glitter, cold=cold, drums=drums, bass=bass, harmonica=harmonica, horns=horns, together=together)


def save(path, y):
    y = y * min(1, 0.95 / np.abs(y).max())
    sf.write(path, y, SR, subtype="PCM_16")
    print(path, f"{len(y) / SR:.1f} s", flush=True)


def main(argv):
    names = [a for a in argv if a in PIECES] or list(PIECES)
    out = Path(next((a for a in argv if a not in PIECES and a != "solo"), "."))
    out.mkdir(parents=True, exist_ok=True)
    for k in names:
        s, solo, parts = PIECES[k]()
        save(out / f"{k}.wav", mixed(s, **parts))
        if "solo" in argv:
            save(out / f"{k}-solo.wav", solo * db(-18 - level(solo)))


if __name__ == "__main__":
    main(sys.argv[1:])
