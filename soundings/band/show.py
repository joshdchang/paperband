"""The players in guests.py, each in a small band for twenty seconds: python -m soundings.band.show FOLDER [harmonium accordion people felt tape synth together ...] [solo]

Run it before and after changing one of them. solo also writes the instrument by itself. The music is ours and belongs to no song."""

import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from ..players import ensemble as p
from ..score import Score
from ..sound import SR, band, comp, db, fx, keys, level, limit, room, silence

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


def picked(s, up, way, start=0, seed=4, pan=-0.3):
    ways = way.split("|")

    def hand(bar):
        low = str(6 - next(i for i, c in enumerate(SHAPE[s.bars[bar]]) if c != "x"))
        return [(q, 32 if c == "l" else 22, low if c == "l" else c, 0) for q, c in enumerate(ways[bar % len(ways)]) if c != "."] if bar >= start else []
    return p.side(p.pick(s, {c: SHAPE[c] for c in SHAPE}, hand, up, seed, body="wood", sway=0.03), pan)


def low(s, up, way, start=0, **k):
    """way: beats and how long, "0:1.5 2.5:1 ..", bars split by |."""
    ways = [[tuple(map(float, q.split(":"))) for q in w.split()] for w in way.split("|")]

    def play(bar):
        root = ROOT[s.bars[bar]] + up
        return [(q, root + (12 if root < 30 else 0), d, 0.72 if q == 0 else 0.6) for q, d in ways[bar % len(ways)]] if bar >= start else []
    return p.bass(s, play, smooth=True, sub=0.4, **k)


def beat(s, rows, start=0, stop=99, fills=()):
    """rows: {drum: sixteenths}, x hard, o medium, . rest; bars split by |."""
    big = {"KICK": "kick", "SNARE": "snare", "HAT": "hat", "FLOOR": "floor", "CRASH": "crash"}

    def play(bar, H, X):
        if not start <= bar < stop:
            return
        for name, way in rows.items():
            w = way.split("|")
            for q, c in enumerate(w[bar % len(w)]):
                if c != ".":
                    v = {"x": 0.75, "o": 0.5, "-": 0.3}[c]
                    (H if name in big else X)(q / 4, big.get(name, name), v)
    d = p.drums(s, play)
    return sum(d[k] * db(p.KIT[k]) for k in p.KIT)


def people(s, stomps, claps, start=0, seed=3):
    from .kit import play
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
    solo = keys("harmonium", notes(s, up, rows), s.N / SR, 2)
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
    solo = keys("accordion", notes(s, up, tune), s.N / SR, 5)
    return s, solo, dict(solo=(solo, -20, 0.12), strum=(strummed(s, up, "D.d.d.u.D.d.d.u."), -21.5, 0.08), bass=(low(s, up, "0:1.8 2:1.8"), -21.5, 0),
                         kit=(beat(s, dict(kick="x...x...x...x...", snare_low="....o.......o..-", tambourine="..o...o...o...o."), 2), -20, 0.1))


def crowd():
    s, up = score(152, "D D D D Bm G D A Bm G A A"), 2
    solo = people(s, "x.....o.x.......|x.....o.x...o.o.", "....x.......x...")
    return s, solo, dict(solo=(solo, -22.5, 0.12), strum=(strummed(s, up, "D...d.u.D.u.d.u.|D...d.u...u.d.uu", 2), -19.5, 0.08), bass=(low(s, up, "0:1.4 1.5:0.9 3:0.9", 4), -21, 0),
                         extra=(picked(s, up, "l.3.2.1.l.3.2.3.", 4), -22, 0.1), reeds=(keys("harmonium", notes(s, up, [(b, 0, c, 3.9, 0.7) for b, c in ((8, [47, 54, 62, 66]), (9, [43, 55, 62, 67]))] + [(10, 0, [45, 57, 61, 69], 7.6, 0.9)]), s.N / SR), -25, 0.1))


def felt():
    s, up = score(104, "Bm G D A Bm G D A D"), 1
    rows, left = [], {"Bm": [47, 54], "G": [43, 50], "D": [50, 57], "A": [45, 52]}
    way = [[(0, 66), (1, 62), (1.5, 66), (2.5, 69), (3.5, 66)], [(0, 67), (0.5, 71), (1.5, 74), (3, 71)], [(0, 69), (1, 66), (1.5, 69), (2.5, 74), (3.5, 73)], [(0, 73), (1.5, 69), (2, 64), (3, 69)],
           [(0, 66), (0.5, 71), (1.5, 74), (2.5, 78), (3.5, 74)], [(0, 71), (1, 67), (1.5, 71), (2.5, 74)], [(0, 69), (0.75, 74), (1.5, 78), (3, 76), (3.5, 74)], [(0, 73), (1.5, 69), (2.5, 64)], [(0, 66)]]
    for b, c in enumerate(s.bars):
        rows += [(b, 0, left[c][0], 1.4, 0.5), (b, 2 if b % 2 else 1.5, left[c][1], 1, 0.36)]
        rows += [(b, q, m, 0.9, 0.62 - 0.05 * (i % 2) + 0.08 * (m > 73)) for i, (q, m) in enumerate(way[b])]
        rows += [(b, way[b][0][0], way[b][0][1] - (4 if c in "GD" else 3), 1.2, 0.34)]
    solo = keys("piano_felt", notes(s, up, rows), s.N / SR, 3)
    return s, solo, dict(solo=(solo, -19, 0.12), bass=(low(s, up, "0:2.4 2.5:1.3", 2), -22, 0), kit=(beat(s, dict(kick_soft="x.....o...o.....", rim="........o.......", shaker="o-o-o-o-o-o-o-o-"), 2, 8), -25, 0.1))


def tape():
    s, up = score(118, "G D Em Bm G D A A G"), 0
    held = [[59, 62, 67], [57, 62, 66], [59, 64, 67], [59, 62, 66], [62, 67, 71], [62, 66, 69], [61, 64, 69], [61, 64, 69], [59, 62, 67]]
    walk = "0:2 1:1 1.5:0 2.5:2 3:1|0:1 0.5:2 1.5:0 2:2 3:1 3.5:2"  # one finger after another, as people play these
    fl = [(b, float(q), held[b][int(i)] + 12 * (int(i) == 0 and b > 3), 0.95, 0.62 + 0.1 * (q == "0")) for b in range(8) for q, i in (x.split(":") for x in walk.split("|")[b % 2].split())] + [(8, 0, [62, 67, 71], 4, 0.6)]
    fl += [(b, 0, held[b][0], 3.7, 0.45) for b in range(8)]
    st = [(b, 0, [held[b][1], held[b][2] + 12 * 0], 3.95, 0.6) for b in range(4, 8)] + [(8, 0, [55, 62], 4, 0.6)]
    fl, st = keys("tape_flutes", notes(s, up, fl), s.N / SR, 1), keys("tape_strings", notes(s, up, st), s.N / SR, 2)
    solo = p.side(fl * db(-19 - level(fl)), 0.15) + p.side(st * db(-27 - level(st)), -0.25)
    return s, solo, dict(solo=(solo, -19, 0.16), picks=(picked(s, up, "l.3.2.3.l.2.3.2.|l.2.3.l.3.2.3.2."), -23, 0.1), bass=(low(s, up, "0:1.4 1.5:1 2.5:1.4", 2), -21.5, 0),
                         kit=(beat(s, dict(kick_soft="x.....o.x.......", snare_low="....o.......o...", hat="o.-.o.-.o.-.o.-."), 2, 8), -21, 0.08))


def synth():
    s, up = score(116, "Bm Bm G G D D A A Bm G"), 3
    eighths = [(b, q / 2, ROOT[c] + (12 if ROOT[c] < 30 else 0) + (12 if q in (3, 6) and b % 2 else 0), 0.42 if q % 2 else 0.5, 0.78 if q % 4 == 0 else 0.6) for b, c in enumerate(s.bars[:-1]) for q in range(8)] + [(9, 0, 31, 3.5, 0.8)]
    pads = [(0, 0, [59, 62, 66, 69], 7.8, 0.45), (2, 0, [59, 62, 67, 69], 7.8, 0.55), (4, 0, [57, 62, 66, 69], 7.8, 0.62), (6, 0, [57, 61, 64, 71], 7.8, 0.75), (8, 0, [59, 62, 66, 74], 3.9, 0.85), (9, 0, [59, 62, 67, 74], 4, 0.8)]
    knob = [(0, 0.34), (s.at(4), 0.5), (s.at(7, 3), 0.68), (s.at(8), 0.6), (s.at(10), 0.4)]
    lo, hi = keys("synth_bass", notes(s, up, eighths), s.N / SR, 1, ), keys("synth_poly", notes(s, up, pads), s.N / SR, 2, filter=knob)
    solo = lo * db(-19 - level(lo)) + hi * db(-21 - level(hi))
    return s, solo, dict(solo=(solo, -18, 0.1), picks=(picked(s, up, "l.3.2.3.l.2.3.2.|l.2.3.l.3.2.3.2.", 2), -22, 0.1),
                         kit=(beat(s, dict(kick="x...x...x...x...", snare="....x.......x...", hat="o.-.o.-.o.-.o.--"), 2, 9), -20, 0.07))


def together():
    """Somebody finds a piano in a cold hall, and the others come in stamping the snow off."""
    s, up = score(148, "Bm G D A Bm G D A Bm G D A Em G D A G A Bm D G A D A Bm G D A Bm G D D", tail=3.5), 1
    riff = [[(0, 66), (0.75, 71), (1.5, 73), (2.5, 74), (3.5, 73)], [(0, 71), (1.5, 66), (2, 67), (3, 71)], [(0, 69), (0.75, 74), (1.5, 73), (2.5, 69), (3.5, 66)], [(0, 64), (1.5, 69), (2, 73), (3, 71)]]
    left = dict(Bm=(47, 54), G=(43, 50), D=(50, 57), A=(45, 52), Em=(40, 47))
    piano = []
    for b, c in enumerate(s.bars):
        big = 16 <= b < 24
        lo, hi = left[c]
        lift = 0.1 * (b >= 8) + 0.12 * big - 0.12 * (b >= 28)
        piano += [(b, 0, lo, 1.4, 0.5 + lift), (b, 1.5, hi, 0.9, 0.4 + lift), (b, 3, hi, 0.9, 0.36 + lift)]
        if b < 30:
            piano += [(b, q, m + (12 if big else 0), 0.8, 0.56 + lift + 0.06 * (q == 0)) for q, m in (riff[b % 4] if not big else [(0, dict(G=62, A=64, Bm=66, D=66)[c]), (1.5, dict(G=59, A=61, Bm=62, D=62)[c]), (2.5, dict(G=62, A=64, Bm=66, D=69)[c])])]
        else:
            piano += [(b, 0, 66 if b == 30 else 62, 3, 0.4)]
    air = {"Bm": [54, 59, 62, 66], "G": [55, 59, 62, 67], "D": [57, 62, 66, 69], "A": [57, 61, 64, 69], "Em": [55, 59, 64, 67]}
    reed = [(b, 0, air[s.bars[b]], 3.95, 0.8) for b in [*range(0, 30)]] + [(30, 0, air["D"], 7.9, 0.7)]
    lungs = [(0, 0.2), (s.at(3), 0.62), (s.at(4), 0.35), (s.at(8), 0.62), (s.at(12), 0.55), (s.at(15, 3), 0.95), (s.at(16), 0.85), (s.at(23, 3), 1.0), (s.at(24), 0.5), (s.at(28), 0.6), (s.at(30), 0.62), (s.at(32), 0.1)]
    tune = [(16, 0, 74, 1.4), (16, 1.5, 71, 0.45), (16, 2, 74, 1.9), (17, 0, 76, 1.4), (17, 1.5, 73, 0.45), (17, 2, 69, 1.9), (18, 0, 78, 1.4), (18, 1.5, 74, 0.45), (18, 2, 71, 0.9), (18, 3, 74, 0.9), (19, 0, 76, 0.9), (19, 1, 74, 2.6),
            (20, 0, 74, 1.4), (20, 1.5, 71, 0.45), (20, 2, 74, 1.9), (21, 0, 76, 1.4), (21, 1.5, 78, 0.45), (21, 2, 76, 1.9), (22, 0, 78, 0.9), (22, 1, 79, 1.4), (22, 2.5, 78, 1.4), (23, 0, 76, 3.6)]
    third = {69: 64, 71: 67, 73: 69, 74: 71, 76: 73, 78: 74, 79: 76}
    lead = [(b, q, m, d, 0.8) for b, q, m, d in tune] + [(b, q, third[m], d, 0.62) for b, q, m, d in tune]
    glow = [(b, 0, [m + 12 if m < 57 else m for m in air[s.bars[b]][:3]], 3.95, 0.6) for b in range(12, 28)]
    growl = [(b, q, ROOT[s.bars[b]] + (12 if ROOT[s.bars[b]] < 30 else 0), d, v) for b in range(8, 28) for q, d, v in ((0, 1.4, 0.8), (1.5, 0.9, 0.62), (2.5, 0.45, 0.6), (3, 0.9, 0.68))] + [(28, 0, 35, 3.6, 0.6), (29, 0, 31, 3.6, 0.6), (30, 0, 38, 6, 0.55)]
    T = s.N / SR
    floor = [(b, q, n, v * (0.45 if b < 8 else 0.62 if b < 16 else 0.85)) for b in range(4, 28) for q, n, v in ((0, "stomps", 0.85), (0.75, "stomps", 0.4 * (b % 4 == 3)), (1, "claps_all", (0, 0.5, 0.35, 0.6)[b % 4] * (b >= 8)), (1.5, "stomps", (0.6, 0.45, 0.7, 0)[b % 4]), (2, "stomps", (0, 0.7, 0.4, 0.8)[b % 4]), (3, "claps_all", (0.7, 0.55, 0.75, 0.6)[b % 4]), (3.5, "stomps", (0, 0.4, 0, 0.6)[b % 4])) if v and not (b == 15 and q > 1)]
    from .kit import play
    crowd_ = sum(play([(s.at(b, q), n, v) for b, q, n, v in floor], T, 6).values())
    solo = keys("piano_felt", notes(s, up, piano), T, 3)
    parts = dict(solo=(solo, -19.5, 0.12), reeds=(keys("harmonium", notes(s, up, reed), T, 2, bellows=lungs), -21.5, 0.14), squeeze=(p.side(keys("accordion", notes(s, up, lead), T, 5), 0.25), -23, 0.14),
                 floor=(crowd_, -26, 0.1), growl=(keys("synth_bass", notes(s, up, growl), T, 1), -20.5, 0), glow=(keys("synth_poly", notes(s, up, glow), T, 2, filter=[(s.at(12), 0.3), (s.at(16), 0.6), (s.at(24), 0.4)]), -25, 0.1),
                 strum=(strummed(s, up, "D...d.u.D.u.d.u.|D...d.u...u.d.uu", 8), -21, 0.08), kit=(beat(s, dict(KICK="x.....x...x.....", SNARE="....x.......x...", HAT="o.-.o.-.o.-.o.-."), 16, 28) + beat(s, dict(tambourine="..o...o...-...o.|..o...-...o...o."), 8, 28), -20.5, 0.08))
    return s, solo, parts


PIECES = dict(harmonium=harmonium, accordion=accordion, people=crowd, felt=felt, tape=tape, synth=synth, together=together)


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
