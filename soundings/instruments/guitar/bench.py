"""Short passages that ask a lot of the guitars and their relatives, to hear a change to one of them on: soundings guitars [FOLDER] [picked|strummed|slid|twelve|banjo|mandolin|tapped|wall|driven ...] [old] [band]

picked      one guitar alone, fingers, with hammered notes inside the chords
strummed    a verse of plain strumming, two takes, one each side
slid        a steel guitar singing over two picked acoustics, a soft bass and a kick and snare
twelve      a 12-string in front of a six-string, with the same bass and drums
banjo       a soft one and a guitar, the same
mandolin    single notes, pairs of them and two short tremolos over a guitar, the same
tapped      a clean electric in F A C G C E, tapped with one hand and picked with the other
wall        two fuzzed electrics strummed with the arm in the hand, a chord that turns minor
driven      two electrics on eighths and one singing over them

old         the guitar that did that job before. band: the last three with bass and drums under them.

The notes are ours and belong to no song. One file each, with nothing done to it but the level."""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from ... import SR
from ... import ensemble as p
from ...measure import level
from ...score import Score
from ...sound import db
from . import arm, clean, driven, folk

CAPO = 2  # shapes in D, sounding in E
SHAPE = {"E": [(0, "xx0230"), (6, "xx0232"), (12, "xx0230")], "C#m": [(0, "x24430"), (6, "x24432")], "A": [(0, "320003"), (10, "300003"), (12, "320003")], "Am": [(0, "310003")],
         "E/G#": [(0, "200232")], "Bsus": [(0, "x02230"), (8, "x02220")], "B": [(0, "x02220"), (10, "x02223")], "F#m": [(0, "022000"), (6, "022030")]}
LOW = {"E": "4", "C#m": "5", "A": "6", "Am": "6", "E/G#": "6", "Bsus": "5", "B": "5", "F#m": "6"}
CHORDS = {k: (40, [52, 56, 59]) for k in SHAPE}
ROOT = {"E": 28, "C#m": 37, "A": 33, "Am": 33, "E/G#": 32, "Bsus": 35, "B": 35, "F#m": 30}


# What the thumb and fingers do, a bar at a time and no two bars the same: it thins out where a phrase ends, so that there is somewhere for it to go.
HAND = ["l.3.2.3.4.2.3.2.|l.3.2.3.l.3.2.4.|l.32..3.4.2.3.2.|l.3.2...4.3.2...|l.3.2.3.4.3.2.3.|l.3.2.3.l.2.3.2.|l.4.3.2.l.3...3.|l...4.3.2.......",
        "l.2.3.4.l...3.2.|l...3.2.4.3.2.3.|l.3.4.2.3.2.3.2.|l.2.3.4.l.3.....|l.3...2.l.3.2.3.|l.2.3.2.4...3.2.|l.3.2.3.l...2.3.|l.3.2.4.3......."]
# and the tune it plays on top while it does: (bar, beat, midi, beats, how hard)
TOP = [(0, 1, 68, 1.5, .62), (0, 3, 71, 1, .7), (1, 0, 73, 2.5, .8), (1, 3, 71, .5, .5), (1, 3.5, 68, .5, .46), (2, 0, 69, 1.5, .7), (2, 2, 73, 1.5, .84), (3, 0, 72, 3, .66),
       (4, .5, 71, 1, .6), (4, 2, 76, 2, .98), (5, 0, 73, 1.5, .74), (5, 2, 69, 1, .56), (5, 3, 66, 1, .5), (6, 0, 66, 1.5, .62), (6, 2, 64, .5, .48), (6, 2.75, 63, 1.25, .56), (7, .06, 64, 4, .6)]


def fingers(s, seed=4, light=1.0, which=0, tune=(), **k):
    bars = HAND[which].split("|")
    arc = [.86, .98, 1.08, .8, 1.02, 1.12, .92, .74]

    def hand(bar):
        low = LOW[s.bars[bar]]
        return [(q, light * arc[bar] * (34 if c == "l" else 21) * (1.1 if q == 0 else 1), low if c == "l" else c, 0) for q, c in enumerate(bars[bar]) if c != "."]
    return p.pick(s, SHAPE, hand, CAPO, seed, "fingers", tune, **k)


def picked(**k):
    s = Score(76, [("verse", 8)], ["E", "C#m", "A", "Am", "E/G#", "F#m", "Bsus", "E"], CHORDS, lead=.3, tail=2.5, pace=dict(verse=[.96, 1.0, 1.03, .88, 1.02, 1.05, .92, .8]))
    return fingers(s, tune=TOP, **(dict(sway=.13) | k if k.get("body", "model") != "model" else k))


def strummed(**k):
    s = Score(98, [("verse", 8)], ["E", "E", "C#m", "A", "E", "F#m", "A", "Bsus"], CHORDS, lead=.3, tail=2.5)
    rows = ["D...d.u...u.d.u.|D.....u.d.u.d...|D...d.u...u.d.uu|D.......d.u.d.u.|D...d.u.d.u.d.u.|D..ud.u...u.d.u.|D...d.u.D.u.d.uu|D...............",
            "5   3 2   2 3 2 |5     3 4 2 3   |6   4 3   3 4 23|6       3 2 3 3 |7   4 3 5 3 4 3 |7  24 3   4 5 3 |8   5 4 7 4 6 35|5               "]
    way, hard = (r.split("|") for r in rows)

    def hand(bar):
        return [(q, int(h) / 10, "u3" if c == "u" and int(h) < 3 else c, 1) for q, (c, h) in enumerate(zip(way[bar], hard[bar])) if c != "."]
    return p.strum(s, SHAPE, hand, CAPO, **(dict(sway=.035) | k if k.get("body", "cut") != "cut" else k))


# (bar, beat, [(beats in, midi) ..], where it is let go, how hard) for the steel, and the second voice under some of it
TUNE = [(0, 1.7, [(0, 68), (1.0, 71)], 2.9, .6), (1, .75, [(0, 71), (.3, 71), (1.5, 68)], 2.2, .75), (1, 3.1, [(0, 68), (.9, 64)], 1.0, .42),
        (2, .35, [(0, 64), (1.3, 69)], 1.9, .8), (2, 2.4, [(0, 69), (.7, 73), (2.2, 73), (2.7, 72)], 4.1, .95), (3, 2.6, [(0, 72), (.8, 69)], 1.3, .4),
        (4, .3, [(0, 69), (.7, 71)], 1.1, .6), (4, 1.45, [(0, 71), (.25, 71), (1.5, 76)], 3.4, 1.), (5, .95, [(0, 76), (.5, 76), (1.6, 73)], 1.9, .8), (5, 3.0, [(0, 73), (.7, 69)], 1.3, .5),
        (6, .5, [(0, 69), (.6, 71)], 1.3, .7), (6, 1.9, [(0, 71), (1.2, 66), (2.0, 66), (2.6, 68)], 2.9, .8), (7, 1.0, [(0, 68), (.5, 68), (2.1, 64)], 4.0, .6)]
UNDER = [(4, 1.45, [(0, 68), (1.5, 68)], 3.4, .6), (5, .95, [(0, 73), (.5, 73), (1.6, 69)], 1.9, .55), (6, 1.9, [(0, 66), (1.2, 66), (2.6, 63)], 2.9, .5), (7, 1.0, [(0, 64), (.5, 64), (2.1, 59)], 4.0, .45)]


def even(y, to):
    return y * db(to - level(y)) if np.abs(y).max() > 1e-6 else y


def under(s, root, bass, kit):
    """The bass and drums that every one of them has."""
    def beat(bar, H, X):
        for q, v in ((0, .6), (2.5, .42)):
            X(q, "kick_soft", v)
        X(1, "rim", .3), X(3, "snare", .34)
        for q in range(0, 8):
            X(q / 2, "shaker", .22 if q % 2 else .3)
    low = p.bass(s, lambda bar: [(0, root[s.bars[bar]], 2.4, .7), (2.5, root[s.bars[bar]], 1.4, .55)], sub=.5, smooth=True)
    d = p.drums(s, beat)
    return even(low, bass) + even(d["foot"] + .7 * d["clap"] + .25 * d["shakes"], kit)


def slid(old=False, **k):
    s = Score(76, [("solo", 8)], ["E", "C#m", "A", "Am", "E/G#", "C#m", "Bsus", "E"], CHORDS, lead=.3, tail=3.5, pace=dict(solo=[.99, 1, 1.01, .95, 1.01, 1.02, .95, .9]))
    sung = [(s.at(b, q), s.long(b, q, d), v) for b, q, _, d, v in TUNE]
    if old:
        lead = p.glide(s, [(b, q, line, .15, 0) for b, q, line, _, _ in TUNE + UNDER])
        a, b = fingers(s, 4), fingers(s, 41, which=1)
    else:
        lead = p.steel(s, TUNE, UNDER)
        a, b = (fingers(s, seed, which=w, body="measured", hears=sung, sway=.03, **k) for w, seed in enumerate((4, 41)))
    band_ = p.side(a, -.75) + p.side(b, .75)
    return even(lead, -19) + even(band_, -21.5) + under(s, ROOT, -23, -24)


def small(bpm, chords=("E", "C#m", "A", "Am", "E/G#", "F#m", "Bsus", "E"), voices=CHORDS):
    return Score(bpm, [("verse", 8)], list(chords), voices, lead=.3, tail=3, pace=dict(verse=[.98, 1, 1.02, .97, 1, 1.03, .96, .88]))


def twelve():
    s = small(80)
    return even(fingers(s, 6, which=1, tune=TOP, body="twelve", sway=.03), -18) + even(p.side(fingers(s, 9, light=.8, body="measured", sway=.03), -.7), -27) + under(s, ROOT, -23, -25)


OPEN = {"G": [(0, "00000"), (8, "00020"), (12, "00000")], "Em": [(0, "20020")], "C": [(0, "20120"), (8, "20100")], "D": [(0, "02340"), (8, "02320")]}
ROLL = ["3.2.5.1.32.5.1.2", "4.2.5.1.3.2.5.12", "4.2.5.1.32.1.5.2", "3.2.5.1.4...5.1.", "4.2.5.2.3.1.52.1", "4.2.5.1.2.3.5.1.", "3.2.5.1.32.5.12.", "3.2.5.1.4......."]
LEAN = {(0, 0), (0, 6), (1, 0), (1, 6), (2, 2), (2, 12), (3, 0), (4, 4), (4, 10), (5, 6), (5, 8), (6, 6), (7, 0)}


def banjo():
    s = small(104, ("G", "Em", "C", "G", "Em", "C", "D", "G"), {k: (43, [55, 59, 62]) for k in OPEN})
    arc = [.6, .68, .75, .55, .7, .85, .75, .5]
    y = folk.banjo(s, OPEN, lambda b: [(q, arc[b] * (1.15 if q % 8 == 0 else .85 if q % 4 else 1), c) for q, c in enumerate(ROLL[b]) if c != "."], seed=3, tune=LEAN, sway=.02, capo=4)
    low = dict(G="6", Em="6", C="5", D="4")
    g = p.pick(s, {"G": "320003", "Em": "022000", "C": "x32010", "D": "xx0232"}, lambda b: [(0, 32, low[s.bars[b]], 0), (4, 20, "32", 0), (8, 26, "4", 0), (12, 20, "321", 0)], 4, 5, body="measured", sway=.02)
    return even(p.side(y, .3), -19) + even(p.side(g, -.35), -22) + under(s, dict(G=35, Em=32, C=28, D=30), -23, -25.5)


# (bar, beat, midi or midis, beats, how hard, tremolo?)
SMALL = [(0, 1, 71, .5, .5, 0), (0, 1.5, 73, .5, .55, 0), (0, 2, 76, 1.5, .7, 0), (0, 3.5, 75, .5, .4, 0), (1, 0, 73, .75, .6, 0), (1, .75, 71, .25, .4, 0), (1, 1, 68, 1.5, .55, 0), (1, 2.5, 71, .5, .45, 0),
         (1, 3, 73, .5, .5, 0), (1, 3.5, 76, .5, .55, 0), (2, 0, (73, 81), 1.4, .75, .6), (2, 2, 80, .5, .6, 0), (2, 2.5, 78, .5, .5, 0), (2, 3, 76, 1, .55, 0), (3, 0, (72, 76), 2.5, .6, 0),
         (4, .5, 71, .5, .45, 0), (4, 1, 73, .5, .5, 0), (4, 1.5, 76, .5, .6, 0), (4, 2, 80, 1.5, .8, 0), (4, 3.5, 78, .5, .5, 0), (5, 0, 78, .5, .6, 0), (5, .5, 76, .5, .5, 0), (5, 1, 73, 1.5, .55, 0),
         (5, 2.5, 69, .5, .4, 0), (5, 3, 71, .5, .45, 0), (5, 3.5, 73, .5, .5, 0), (6, 0, (71, 78), 1.5, .72, .5), (6, 2, 76, 1, .5, 0), (6, 3, 75, 1, .5, 0), (7, 0, (68, 76), 3.6, .55, 0)]


def mandolin():
    s = small(84)
    return even(p.side(folk.mandolin(s, SMALL, seed=2), .35), -21) + even(p.side(fingers(s, 9, body="measured", sway=.03), -.3), -20.5) + under(s, ROOT, -23, -25.5)


# sixteenths: place, k picked, t tapped, p pulled off to, string (1 thin .. 6 thick), fret
TWINKLE = ["0k60 2k30 4t18 5p10 6k25 8k40 10t17 11p10 12k22 14k30", "0k60 2k32 3t34 4t112 6k24 7p20 8k40 10t110 11t18 13p10 14k25", "0k43 2k30 4t17 5p13 6k24 8k53 10t18 11p13 12k20 14k32",
           "0k43 2k30 4t112 6t110 7p17 8k25 10k53 12t17 13p10 14k22 15k30", "0k50 2k32 4t110 5p18 6k25 8k42 10t112 12t18 13p10 14k25", "0k50 2k32 4t113 6t112 7p18 8k27 10k42 12t110 13p18 14k25",
           "0k55 2k30 4t110 5p16 6k25 8k40 10t18 11p10 12k22 14k30", "0k60 2k30 4k20 6t15 7p10 8k18"]


def rhythm(s, root, kick, hat, bass=((0, 0, 1.4, .7), (1.5, 0, .9, .55), (2.5, 7, 1.3, .55))):
    """A bass with a pick and the live kit."""
    def beat(bar, H, X):
        for q in kick[bar % len(kick)]:
            X(q, "kick", .75)
        X(1, "snare", .65), X(3, "snare", .7)
        for q in range(8):
            X(q / 2, hat, .42 if q % 2 else .57)
    low = p.bass(s, lambda b: [(q, root[s.bars[b]] + up, d, v) for q, up, d, v in bass], player="pick")
    d = p.drums(s, beat, kit="live")
    return even(low, -22) + even(sum(db(p.KIT[k]) * v for k, v in d.items() if k in p.KIT), -21)


def tapped(old=False, band=False):
    root = dict(F=29, C=36, Dm=38, Bb=34)
    s = Score(138, [("v", 8)], ["F", "F", "C", "C", "Dm", "Dm", "Bb", "F"], {k: (v, [53, 57, 60]) for k, v in root.items()}, lead=.25, tail=2.5)
    notes = []
    for bar, row in enumerate(TWINKLE):
        for w in row.split():
            how = next(c for c in w if c in "ktp")
            at, to = w.split(how)
            on = 6 - int(to[0])
            notes.append((s.at(bar, int(at) / 4), clean.OPEN[on] + int(to[1:]), 1.6, dict(k=.75 if int(at) % 4 == 0 else .6, t=.62, p=.5)[how], on, dict(k="pick", t="tap", p="pull")[how]))
    y = p.chime(s, [(t, m, d, v) for t, m, d, v, _, _ in notes], pan=0) if old else clean.tapped(s.N, notes, 5, span=5)
    return even(y, -19) + rhythm(s, root, ((0, 1.5, 2.5), (0, 2.5)), "hat") if band else y


def wall(old=False, band=False):
    root = dict(D=38, Bm7=35, G=31, Gm=31)
    s = Score(92, [("v", 6)], ["D", "Bm7", "G", "Gm", "D", "D"], {k: (v, [50, 57, 62]) for k, v in root.items()}, lead=.3, tail=2.5)
    low = dict(D=[45, 50, 57, 62, 64, 69], Bm7=[47, 54, 57, 62, 64, 69], G=[43, 50, 57, 62, 66, 69], Gm=[43, 50, 58, 62, 67, 69])
    high = dict(D=[50, 57, 62, 66, 69, 74], Bm7=[47, 54, 59, 62, 69, 74], G=[43, 50, 59, 62, 69, 74], Gm=[43, 50, 58, 62, 67, 74])
    left = ["0D9 2d4 4d7 6u5 8D8 12d6 14u5", "0D9 4d5 6u5 8D8 10u4 12d6 14u7", "0D9 3u5 6D7 10d6 12D8 14u5", "0D8 4d5 8D7 10u4 12d5", "0D9 2d4 4d7 6u5 8D9 10u5 12D8 13u4 14d7", "0D9"]
    right = ["0D9 8D7", "0D9 10U6", "0D9 6D6 12D7", "0D8 8d5", "0D9 6U6 12D8", "0D9"]

    def one(page, book, seed, side, deep, **sound):
        play = []
        for bar, row in enumerate(page):
            hits = [(int(w[:-2]) / 4, w[-2], int(w[-1]) / 10 * (.75, .85, 1, .8, .95, 1.05)[bar]) for w in row.split()]
            for (q, c, v), (to, *_) in zip(hits, hits[1:] + [(4,)]):
                play.append((s.at(bar, q), bar, q, book[s.bars[bar]], v, s.long(bar, q, to - q + .1), c))
        if old:
            strokes = [(t, chord, v, long, c in "dD") for t, _, _, chord, v, long, c in play]
            return arm.guitar(s, strokes, arm.lean(s, [(r[0], r[2]) for r in strokes if r[4]], seed, .75 * deep), seed, side, **sound)
        tuned = tuple(min(chord[k] for chord in book.values()) - (k < 2) * 2 for k in range(6))
        return arm.stack(arm.strummed(s, play, arm.dips(s, [(t, v, long) for t, _, _, _, v, long, c in play if c in "dD" and v > .6], seed, deep), tuned, seed), seed, side, **sound)
    if old:
        y = one(left, low, 11, -.85, .42, drive=6, cab="chime", wet=.55, dry=.75) + one(right, high, 23, .8, .7, drive=8, cab="chime", wet=1., dry=.35, long=.34)
    else:
        y = one(left, low, 11, -.85, .45) + .8 * one(right, high, 23, .8, .6, drive=25)
    return even(y, -18) + rhythm(s, root, ((0, 1.5, 2.5), (0, 2.5)), "hat_half", ((0, 0, 1.9, .7), (2, 0, .9, .55), (3, 7, .9, .5))) if band else y


SONG = [(1, 3, [(0, 70), (.35, 72)], 1, .7), (2, 0, 72, 1.5, .8), (2, 1.5, 69, .5, .6), (2, 2, 67, 1, .6), (2, 3, 65, 1, .65), (3, 0, [(0, 67), (.4, 69)], 3, .85), (3, 3.5, 67, .5, .5), (4, 0, 65, 1, .7), (4, 1, 67, .5, .5),
        (4, 1.5, 69, 1, .7), (4, 2.5, 70, .5, .6), (4, 3, 72, 1, .8), (5, 0, [(0, 74), (.3, 77)], 3.2, 1.), (5, 3.3, 74, .7, .7), (6, 0, 72, 1, .75), (6, 1, [(0, 74), (.25, 76), (1.2, 76), (1.5, 74)], 2, .9), (6, 3, 72, 1, .7),
        (7, 0, [(0, 70), (.3, 72)], 2, .8), (7, 2, 69, 1, .6), (7, 3, 67, 1, .6), (8, 0, 65, 4, .8)]


def driven_(old=False, band=False):
    low = dict(F=[41, 48], Dm=[50, 57], Bb=[46, 53], C=[48, 55])
    s = Score(150, [("v", 10)], ["F", "F", "Dm", "Dm", "Bb", "Bb", "C", "C", "F", "F"], {k: (v[0], [53, 57, 60]) for k, v in low.items()}, lead=.3, tail=2)
    lean, push = ("9..6..7.", "8..7.8..", "9.7..8..", "8..7..78"), (.8, .82, .86, .95, .88, 1.05, .98, 1.1, 1., 1.)

    def play(bar):
        v = [(int(c) / 10 if c != "." else .5) * push[bar] for c in lean[bar % 4]]
        return [(e / 2, low[s.bars[bar]], v[e], 0, .46) for e in range(8)] if bar < 9 else [(0, low["F"], .9, 0, 2.4)]
    if old:
        y = p.side(sum(p.mutes(s, lambda b: [(q, m[k], v, .35) for q, m, v, *_ in play(b)], 5 + k, 0) for k in (0, 1)), 0) + .5 * p.chime(s, [(s.at(b, q), m[-1][1] if np.ndim(m) else m, s.long(b, q, d), v) for b, q, m, d, v in SONG], pan=0, drive=12)
    else:
        y = driven.eighths(s, play, 5, -.6) + driven.eighths(s, play, 41, .6, 12, "twin") + driven.lead(s, SONG)
    return even(y, -19) + rhythm(s, dict(F=29, Dm=38, Bb=34, C=36), ((0, 1.5, 2, 2.5), (0, 1.5, 2, 3.5)), "hat", [(e / 2, 0, .45, .6 if e % 2 else .75) for e in range(8)]) if band else y


def main(argv):
    made = dict(picked=picked, strummed=strummed, slid=slid, twelve=twelve, banjo=banjo, mandolin=mandolin, tapped=tapped, wall=wall, driven=driven_)
    names = [a for a in argv if a in made] or list(made)
    out = Path(next((a for a in argv if a not in made and a not in ("old", "band")), "."))
    out.mkdir(parents=True, exist_ok=True)
    for k in names:
        if k in ("tapped", "wall", "driven"):
            y = made[k]("old" in argv, "band" in argv)
        elif "old" in argv:
            y = made[k](**(dict(old=True) if k == "slid" else {}))
        else:
            y = made[k](**dict(picked=dict(body="measured"), strummed=dict(body="wood")).get(k, {}))
        y = y * db(-17 - level(y))
        y = y * min(1, .95 / np.abs(y).max())
        sf.write(out / f"{k}.wav", y, SR, subtype="PCM_16")
        print(out / f"{k}.wav", f"{len(y) / SR:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
