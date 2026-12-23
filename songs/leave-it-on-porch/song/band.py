"""The band. Everything here is a recording of somebody playing something, except the picked guitars, which are a model of a string."""
import numpy as np

from soundings import instruments
from soundings.instruments import keys, small_kit
from soundings.instruments import bowed
from soundings.instruments.guitar import acoustic
from soundings import SR
from soundings.sound import band, bell, comp, fx, put, shelf, trim
from .score import SCORE

at, S, N, U, section, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.section, SCORE.total

# --- guitars. position in sixteenths, strength, strings crossed (1 is the highest), milliseconds late
SOFT = [(0, 44, "65", 0), (2, 15, "34", 10), (3, 28, "21", 12), (5, 14, "34", 8), (6, 30, "321", 6), (8, 19, "43", 4), (10, 27, "321", 8), (11, 14, "23", 6), (13, 17, "34", 8), (14, 26, "21", 4)]
SOFT2 = [(0, 40, "654", 0), (3, 27, "321", 10), (4, 14, "4", 6), (6, 28, "21", 8), (7, 14, "34", 6), (9, 25, "321", 8), (11, 17, "43", 4), (12, 26, "21", 10), (14, 21, "32", 4), (15, 13, "3", 6)]
WIDE = [(0, 56, "65432", 0), (2, 20, "234", 10), (3, 38, "4321", 8), (5, 18, "34", 6), (6, 36, "4321", 6), (8, 22, "543", 2), (9, 18, "23", 6), (10, 42, "4321", 4), (12, 20, "43", 6), (13, 30, "321", 8), (15, 18, "23", 4)]
WIDE2 = [(0, 52, "65432", -3), (3, 36, "4321", 8), (4, 16, "34", 6), (6, 38, "4321", 4), (7, 17, "23", 8), (9, 28, "432", 6), (10, 40, "4321", 2), (12, 22, "321", 8), (14, 32, "4321", 4), (15, 16, "23", 6)]
WALK = [(0, 40, "65", 0), (2, 20, "4", 4), (4, 26, "32", 4), (6, 28, "21", 4), (8, 32, "54", 4), (10, 24, "3", 4), (12, 32, "21", 4), (14, 28, "321", 4)]
FEW = [(0, 38, "654", 0), (3, 20, "3", 8), (6, 25, "21", 10), (10, 22, "32", 8), (13, 18, "1", 6)]
RING = [(0, 46, "65432", 0)]
# Up the neck: single notes and pairs, the little answers.
STEP = [(0, 34, "43", 3), (3, 28, "1", 14), (5, 21, "2", 10), (6, 31, "1", 8), (9, 24, "3", 5), (10, 29, "21", 9), (13, 22, "2", 4), (14, 27, "1", 6)]
HOP = [(1, 22, "3", 6), (3, 30, "21", 12), (6, 27, "1", 4), (7, 18, "2", 8), (10, 31, "21", 6), (12, 20, "3", 4), (13, 25, "1", 10)]
PLUME = [(0, 30, "32", -4), (2, 26, "1", 12), (4, 30, "1", 6), (6, 24, "2", 4), (8, 27, "3", 4), (10, 31, "1", 8), (12, 24, "2", 4), (14, 28, "1", 2)]
# shape, then what one finger does inside the bar
LOW = {"Cm7": [(0, "x02010"), (6, "x02013"), (11, "x02010")], "Cm/Bb": [(0, "3x2010"), (6, "3x2013"), (12, "3x2010")], "Abmaj7": [(0, "1x3210"), (6, "1x3213"), (13, "1x3210")], "Bb": [(0, "320003"), (6, "320033"), (12, "320003")],
       "Fm9": [(0, "xx0211"), (6, "xx0213"), (11, "xx0211")], "Eb/G": [(0, "032010"), (6, "032013"), (11, "032010")], "Gm7": [(0, "022030"), (6, "022033"), (11, "022030")], "Bbsus": [(0, "3x0013")], "Eb": [(0, "x32010"), (6, "x32013"), (11, "x32010")]}
HIGH = {"Cm7": [(0, "022030"), (6, "022033"), (12, "022032")], "Cm/Bb": [(0, "xx0030"), (4, "xx0033"), (10, "xx0030")], "Abmaj7": [(0, "x32000"), (6, "x32003"), (12, "x32000")], "Bb": [(0, "xx0232"), (6, "xx0230"), (10, "xx0232")],
        "Fm9": [(0, "x02010"), (6, "x02013"), (12, "x02010")], "Eb/G": [(0, "x20033"), (6, "x20030"), (12, "x20033")], "Gm7": [(0, "x20202"), (8, "x20200")], "Bbsus": [(0, "xx0233")], "Eb": [(0, "320033"), (8, "320030")]}
TONE = (-1.5, 1.0, .8, -4.6, 1.7)


def low(part):
    """The hand that never stops. It carries the song from the first bar to the last."""
    def play(bar):
        name, k = section(bar)
        pair = (SOFT, SOFT2)[k % 2]
        return {"intro": (pair, .92 + .03 * k), "v1": (pair, .96 + .015 * k), "p1": (WALK, 1.0 + .06 * k) if k < 3 else (RING, 1.0), "c1": ((WIDE, WIDE2)[k % 2], .92),
                "v2": (pair, 1.06), "p2": (WALK, 1.08 + .06 * k) if k < 3 else (RING, 1.05), "c2": ((WIDE, WIDE2)[k % 2], .98), "bridge": (FEW, .95) if k < 4 else (pair, .95 + .04 * k) if k < 7 else (RING, 1.1),
                "c3": ((WIDE, WIDE2)[k % 2], 1.04), "c4": ((WIDE2, WIDE)[k % 2], 1.08), "out": (pair, .95 - .06 * k) if k < 3 else (RING, .85)}[name]
    a, z = ((0, S("v2")), (S("v2"), TOTAL))[part]
    return acoustic.brushed(SCORE, LOW, play, a, z, 732 + part, 3, TONE, "low")


def high(part):
    """A second guitar up the neck, on the other side. It mostly speaks when the singer does not."""
    def play(bar):
        name, k = section(bar)
        if name == "v1":
            return (HOP, .95) if k >= 4 or k == 3 else None
        if name == "v2":
            return ((STEP, HOP)[k % 2], 1.02)
        if name in ("p1", "p2"):
            return (PLUME, .92 + .05 * k) if k < 3 else None
        if name[0] == "c":
            return ((PLUME, STEP, STEP, HOP)[k % 4], 1.05)
        if name == "bridge":
            return (PLUME, .8 + .04 * k) if 4 <= k < 7 else None
        if name == "out":
            return (STEP, .8) if k < 2 else None
    a, z = ((S("v1", 3), S("v2")), (S("v2"), S("out", 2)))[part]
    return acoustic.brushed(SCORE, HIGH, play, a, z, 611 + part, 8, TONE)


def other():
    """The same strum again from the far side of the room, choruses only."""
    play = lambda bar: ((WIDE2, WIDE)[section(bar)[1] % 2], 1.0)
    return sum(acoustic.brushed(SCORE, LOW, play, S(a), S(z), 337 + S(a), 3, TONE) for a, z in (("c1", "v2"), ("c2", "bridge"), ("c3", "out")))


# --- keys and bows
def players():
    """Piano, vibraphone, and a small string section that stays in the middle of the chord."""
    p, v, s, w = [], [], [], []
    rng = np.random.default_rng(5)

    def key(bar, beat, notes, beats, f, roll=.012):
        for j, n in enumerate(notes):
            p.append((at(bar, beat, True) + roll * j + rng.normal(0, .004), n, beats * U, f * (1.1 if j == len(notes) - 1 else .92)))

    def tap(bar, beat, n, f, beats=1.3):
        v.append((at(bar, beat, True) + rng.normal(0, .006), n, beats * U, f))
    motif = [(.5, 67, .34), (.75, 67, .36), (1, 70, .5), (2.5, 65, .32), (2.75, 65, .34), (3, 67, .46)], [(1.5, 67, .32), (1.75, 67, .34), (2, 65, .42), (2.5, 63, .4)], [(.5, 67, .34), (.75, 67, .36), (1, 70, .5), (2.5, 67, .34), (2.75, 70, .38), (3, 72, .5)], [(1, 70, .38), (1.5, 67, .34), (2, 65, .42)]
    for bar in range(TOTAL):
        name, k = section(bar)
        big = {"c1": 0, "c2": .05, "c3": .09, "c4": .12}.get(name)
        for beat, c, n in SCORE.inside(bar):
            low_, mid = SCORE.chord_at(bar, beat)
            root = low_ + 12 if low_ < 36 else low_
            if name in ("intro", "out"):
                key(bar, beat, [root, mid[1], mid[2]], n * .95, .3 if name == "intro" else .28, .02)
            if name in ("v1", "v2"):
                key(bar, beat, [root, mid[1], mid[3]], n * .9, .34 if name == "v1" else .38)
                if n == 4:
                    key(bar, 2.5, mid[1:], 1.3, .27 if name == "v1" else .31)
            if name in ("p1", "p2"):
                key(bar, 0, [root, *mid], 3.8, .36 + .035 * k)
                if k < 3:
                    key(bar, 2, mid[1:], 1.8, .3 + .035 * k)
            if big is not None:
                for q, f, d in [(0, .5, 1.4), (1.5, .37, .8), (2.5, .42, min(1.3, beat + n - 2.5)), (3, .4, .9)]:
                    if not beat <= q < beat + n or q == 3 != beat:
                        continue
                    key(bar, q, [root, *mid] if q == 0 else mid[1:], d, f + big)
            if name == "bridge":
                key(bar, beat, [root, mid[1], mid[3]], n * .95, .36 + .015 * k)
                if n > 2:
                    key(bar, 2, [mid[2], mid[3]], n - 2.1, .28 + .02 * k)
        if name == "intro" or name == "out" and k < 2:
            for q, n, f in motif[k]:
                p.append((at(bar, q, True), n, 1.6 * U, f * (1.05 if name == "intro" else .85)))
                if name == "intro" and k >= 2:
                    tap(bar, q, n + 12, f * .5)
        # The answers. Three soft mallet notes from the chord, falling, wherever a line ends.
        low_, mid = SCORE.chord_at(bar, 1 if k == 7 else 3)
        fall = [mid[3] + 12, mid[2] + 12, mid[0] + 12] if mid[3] < 67 else [79, 75, 72]
        for beat, on in ((2.75, name == "v1" and k in (0, 2)), (3, name == "v1" and k in (4, 6) or name == "v2" and k in (0, 1, 6)), (1, name in ("v1", "v2") and k == 7), (2.5, name in ("p1", "p2") and k == 0), (2.75, big is not None and k % 2 == 1)):
            if on:
                for j, n in enumerate(fall):
                    tap(bar, beat + .5 * j, n, (.36, .3, .33)[j] + (big or 0), .7 if big is not None and k == 3 else 1.3)
        # The section. The top note hardly moves; everything underneath it does.
        if name in ("intro", "v1", "v2", "p1", "p2", "bridge", "out"):
            push = {"intro": .22 + .05 * k, "v1": .24 + .01 * k, "v2": .3, "p1": .3 + .03 * k, "p2": .34 + .03 * k, "bridge": .27 + .025 * k, "out": .28}[name]
            for beat, c, n in SCORE.inside(bar):
                low_, mid = SCORE.chord_at(bar, beat)
                w += [(at(bar, beat) - .22, m, n * U + .4, push) for m in (low_ + 12 if low_ < 36 else low_, *mid[:3])]
        if big is not None:
            for beat, c, span in SCORE.inside(bar):
                low_, mid = SCORE.chord_at(bar, beat)
                top = [67, 67, 67, 65, 65, 67, 67, 65][k]
                for n, f in [(low_ + 12 if low_ < 36 else low_, .5), (mid[0], .42), (mid[1], .42), (mid[2], .42), (top, .46)] + ([(top + 12, .3)] if name in ("c3", "c4") else []):
                    s.append((at(bar, beat) - .12, n, span * U + .16, f + big))
    sec = N / SR
    return dict(piano=instruments.play("piano_soft", p, sec, seed=3), vibes=band(instruments.play("vibraphone", v, sec, seed=8), 240, 6000), pad=instruments.play("pad", w, sec, seed=6), strings=fx(instruments.play("strings", s, sec, seed=4), shelf(3600, -2)))


def cello_lines():
    """(section, bar, [(beat, note)], beat it stops, level)"""
    verse = [(2, [(0, 56), (2.9, 58)], 4, 0), (3, [(0, 60), (2, 58), (3, 53)], 4, 0), (4, [(0, 56), (2.9, 53)], 4.1, 0), (5, [(0.1, 51), (2.5, 55)], 4, 0), (6, [(0, 56), (2.75, 60)], 4.1, 1), (7, [(.1, 58), (1.5, 60), (2, 63), (3, 62)], 4.1, 2.5)]
    chorus = [(0, [(0, 56), (2, 60)], 4, 0), (1, [(0, 58), (2.6, 55), (3.3, 58)], 4, .5), (2, [(0, 60), (2, 58)], 4, 0), (3, [(0, 58), (2.4, 62)], 4, 1), (4, [(0, 60), (2, 56)], 4, 0), (5, [(0, 55), (2.5, 58), (3.25, 60)], 4, .5), (6, [(0, 63), (2, 60)], 4, .5), (7, [(0, 58), (1.5, 60), (2, 63), (3, 62)], 4.1, 1.5)]
    rows = [("intro", 1, [(2.9, 58), (4, 60)], 6.4, -2), ("intro", 3, [(0, 58), (2, 63), (3, 62)], 4.2, 0), ("p1", 0, [(0, 56), (2.2, 60)], 4, 0), ("p1", 1, [(0, 60), (2.4, 63)], 4, 0), ("p1", 2, [(0, 58), (2, 62)], 4, 1),
            ("p2", 0, [(0, 60), (2.2, 65)], 4, 1), ("p2", 1, [(0, 63), (2.4, 60)], 4, 1), ("p2", 2, [(0, 58), (2, 62), (3, 65)], 4, 2),
            ("bridge", 0, [(2.4, 63), (3.2, 67)], 5.3, 3), ("bridge", 1, [(2.4, 58), (3.2, 60)], 5, 3), ("bridge", 2, [(2.4, 65), (3.4, 63)], 4.6, 3), ("bridge", 3, [(3.2, 55), (4, 60)], 6.2, 2), ("bridge", 5, [(2.3, 55), (3, 58), (3.6, 60)], 4, 3),
            ("bridge", 6, [(0, 60), (1, 63), (2, 65), (3, 68)], 4, 4), ("bridge", 7, [(0, 67), (1.5, 65), (2.5, 63), (3, 62)], 3.8, 4), ("out", 0, [(0, 55), (2, 60)], 4, 0), ("out", 1, [(0, 58), (2, 55)], 4, 0), ("out", 2, [(1.5, 60), (3, 58)], 4, 0), ("out", 3, [(0, 55)], 3, 0)]
    rows += [("v1", k, g, e, v - 1) for k, g, e, v in verse] + [("v2", k, g, e, v) for k, g, e, v in [(0, [(2.4, 60), (3.2, 63)], 5, 1), *verse]]
    for sec, up in (("c1", 1), ("c2", 2.5), ("c3", 3), ("c4", 3.5)):
        rows += [(sec, k, g, e, v + up) for k, g, e, v in chorus]
    return rows


def slide_lines():
    """(section, bar, beat, [(beats in, note)], side, level)"""
    answer = [(1, 2.6, [(0, 67), (.9, 70), (2.6, 70)], .4), (3, 2.7, [(0, 70), (.9, 77), (2.4, 77), (3, 75)], -.4), (5, 2.6, [(0, 70), (.8, 75), (2.8, 75)], .45), (7, .8, [(0, 70), (1, 75), (2.2, 75), (2.8, 74)], -.35)]
    rows = [("intro", 3, .5, [(0, 70), (1.2, 75), (2.4, 75), (3.2, 74)], .35, -3), ("v1", 7, .2, [(0, 70), (1.1, 75), (3, 75)], -.4, -2), ("v2", 1, 2.9, [(0, 63), (1, 67), (3, 67)], .4, -2), ("v2", 3, 2.6, [(0, 70), (.8, 74), (1.4, 72), (3.6, 72)], -.4, -2),
            ("v2", 7, .2, [(0, 70), (1.1, 77), (2.5, 75), (3.5, 75)], .4, 0), ("bridge", 1, 2.6, [(0, 67), (1.2, 72), (3, 72)], .4, -1), ("bridge", 3, 2.6, [(0, 67), (1.2, 72), (3.2, 72)], -.4, -1), ("bridge", 7, 0, [(0, 70), (1.2, 77), (3.4, 77)], .3, 1), ("out", 1, 2.6, [(0, 67), (1.2, 72), (4, 72)], .4, -3), ("out", 3, 0, [(0, 70), (1.2, 75), (3.4, 75)], -.3, -4)]
    for sec, v in (("c1", -1), ("c2", 1), ("c3", 2), ("c4", 2.5)):
        rows += [(sec, k, b, line, pan, v) for k, b, line, pan in answer if sec != "c1" or k in (3, 7)]
    return rows


def slide():
    """An electric guitar with the volume rolled in, sliding between long notes."""
    return acoustic.glide(SCORE, [(S(sec, k), beat, line, pan, v) for sec, k, beat, line, pan, v in slide_lines()], "slide", .7, (.11, 4.7), (.5, .7), 170, -2.5)


def bass():
    """Flat-wound strings and fingers."""
    rows = []

    def note(bar, q, n, d, v):
        rows.append((at(bar, q, True) + .004, n, d * U, v))
    for bar in range(TOTAL):
        name, k = section(bar)
        r = SCORE.chord_at(bar)[0]
        nxt = SCORE.chord_at(min(bar + 1, TOTAL - 1))[0]
        near = nxt + (2 if nxt < r else -1 if (nxt - 1) % 12 in (2, 7, 0) else -2)
        if name == "intro" and k < 2:
            continue
        if name == "v1" and k == 3 or name == "v2" and k == 3:
            for q, n, d, v in [(0, 32, 1.4, .62), (1.5, 32, .45, .48), (2, 34, 1.4, .62), (3.5, 31, .45, .5)]:
                note(bar, q, n, d, v)
        elif name in ("intro", "bridge", "out") or name == "v1" and k < 2:
            note(bar, 0, r, 3.7 if name != "out" or k < 3 else 3, .56)
        elif name in ("v1", "v2"):
            for q, n, d, v in [(0, r, 1.35, .64), (1.5, r, .42, .48), (2, r, 1.1, .58), (3.25, r + 12 if r < 34 else r + 7, .2, .4), (3.5, near, .45, .52)]:
                note(bar, q, n, d, v)
        elif name in ("p1", "p2"):
            for q, d, v in [(0, 1.9, .62), (2, 1.8, .56)] if k < 3 else [(0, 2.4, .66)]:
                note(bar, q, r, d, v + .03 * k)
        else:
            full = name in ("c3", "c4")
            for q, n, d, v in [(0, r, 1.4, .76), (1.5, r, .45, .6), (2, r, .46, .62), (2.5, r, .9, .7), (3.5, near, .45, .62)] if not full else [(j / 2, near if j == 7 else r, .46, .76 if j in (0, 5) else .62) for j in range(8)]:
                note(bar, q, n, d, v)
    y = keys.recorded("bass_electric", rows, N / SR, seed=2)
    return fx(y, bell(85, 1.5), bell(230, -1.5), bell(800, 1.5), comp(-24, 3, 18, 120))


def drums():
    """One drummer, one shaker, one tambourine. Brushes until the first chorus."""
    rng = np.random.default_rng(9)
    hits = []

    def hit(bar, beat, name, v, late=0.0):
        hits.append((at(bar, beat, True) + late + rng.normal(0, .002 if "kick" in name else .004), name, v * rng.uniform(.92, 1.06)))

    for bar in range(TOTAL):
        name, k = section(bar)
        big = name in ("c1", "c2", "c3", "c4")
        if name == "intro" and k >= 2 or name in ("v1", "v2", "p1", "p2") and not (name[0] == "p" and k == 3) or name == "bridge" and 4 <= k < 7 or name == "out" and k < 2:
            for q in range(16):
                f = (.62, .3, .46, .34)[q % 4] * (1 if q % 8 != 4 else 1.15)
                if q % 2 == 0 or name in ("v2", "p2") or name == "v1" and k >= 4 or name == "p1":
                    hit(bar, q / 4, "shaker" if q % 4 < 2 else "shaker_up", f * (.8 if name in ("intro", "out", "bridge") else 1), .004)
        if name in ("v1", "v2"):
            for q, v in [(0, .74), (1.75, .42), (2.5, .62)] + ([(3.75, .36)] if name == "v2" and k % 2 else []):
                hit(bar, q, "kick_soft", v * (.86 if name == "v1" and k < 2 else 1))
            if name == "v2" or k >= 2:
                for q, v in [(1, .62), (3, .66)] + ([(1.75, .2), (2.25, .24), (3.75, .22)] if name == "v2" or k >= 4 else []):
                    hit(bar, q, "brush", v, .01)
                for q in (1, 3):
                    hit(bar, q, "rim", .34 if name == "v1" else .46, .006)
        if name in ("p1", "p2") and k < 3:
            for q, v in [(0, .72), (1.5, .4), (2, .62)]:
                hit(bar, q, "kick_soft", v + .04 * k)
            for q, v in [(1, .62), (3, .66)]:
                hit(bar, q, "brush", v + .05 * k, .01)
            if k == 2:
                for j, q in enumerate((2, 2.5, 2.75, 3, 3.25, 3.5, 3.75)):
                    hit(bar, q, "tom", .26 + .04 * j, .003)
        if name in ("p1", "p2") and k == 3:
            hit(bar, 0, "mallet", .55)
            hit(bar, 0, "kick_soft", .7)
        if name == "bridge":
            if k in (0, 4):
                hit(bar, 0, "mallet", .42)
            if k >= 4 and k < 7:
                for q, v in [(0, .6), (2.5, .5)]:
                    hit(bar, q, "kick_soft", v)
            if k == 6:
                for j in range(8):
                    hit(bar, 2 + j / 4, "tom", .24 + .035 * j, .003)
            if k == 7:
                hit(bar, 0, "mallet", .6)
                hit(bar, 0, "kick_soft", .72)
        if big:
            late = name in ("c3", "c4")
            for q, w in {"c1": [(0, .92), (1.75, .56), (2.5, .82)], "c2": [(0, .95), (.75, .5), (1.75, .6), (2.5, .85)], "c3": [(0, 1), (.75, .56), (1.75, .66), (2.5, .9), (3.75, .46)], "c4": [(0, 1), (.75, .56), (1.75, .66), (2, .6), (2.5, .9), (3.75, .5)]}[name]:
                hit(bar, q, "kick", w * .9)
                hit(bar, q, "kick_soft", w * .9, .005)
            for q in (1, 3):
                hit(bar, q, "snare_low", .78 if not late else .86, .008)
                hit(bar, q, "snare", .5 if not late else .58, .009)
                hit(bar, q, "tambourine", .5 if not late else .62, .012)
                if late:
                    hit(bar, q, "clap_group", .5, .016)
            for q, w in [(.75, .16), (2.25, .2), (3.75, .18)]:
                hit(bar, q, "snare", w, .006)
            for q in range(8):
                hit(bar, q / 2, "hat" if q != 7 or k % 2 == 0 else "hat_half", (.5, .62)[q % 2] + (.06 if late else 0), .003)
            for q in range(16):
                hit(bar, q / 4, "shaker" if q % 4 < 2 else "shaker_up", (.6, .34, .5, .38)[q % 4], .004)
            if k == 0:
                hit(bar, 0, "mallet", .7)
            if k == 7 and name != "c4" or k == 3:
                for q, w in [(3.25, .4), (3.5, .52), (3.75, .62)] if k == 7 else [(3.5, .36), (3.75, .46)]:
                    hit(bar, q, "tom", w, .003)
    stems = small_kit.play(hits, N / SR, seed=31)
    zero = np.zeros((N, 2), "f")
    # The timer: two real clicks of a recorded stick, once before the first chorus and once at the very end.
    light = zero.copy()
    for bar, beat, up, vol in [(S("p1", 3), 3, 1.5, -13), (S("p2", 3), 3, 1.5, -13), (S("out", 3), 3, 1.25, -12)]:
        a = small_kit.hit("rim", .5, np.random.default_rng(3))
        a = a[np.round(np.arange(0, len(a) - 2, up)).astype(int)][: round(.12 * SR)].mean(1)
        for t, g in ((0, -7), (.024, 0)):
            put(light, trim(a / abs(a).max(), .0005, .05), at(bar, beat) - .024 + t, vol + g, .1)
    return dict(**{k: stems.get(k, zero) for k in ("kick", "snare", "hat", "shaker", "tambourine", "brush", "rim", "clap", "tom", "mallet")}, light=light)


PLAYERS = dict(low0=lambda: low(0), low1=lambda: low(1), high0=lambda: high(0), high1=lambda: high(1), other=other, players=players, cello=lambda: bowed.cello(SCORE, cello_lines()), slide=slide, bass=bass, drums=drums)
