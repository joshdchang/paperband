"""Everyone who is not singing."""
import numpy as np

from soundings import SR
from soundings import instruments
from soundings.instruments import small_kit
from soundings.instruments import oscillator
from soundings.instruments.guitar import acoustic
from soundings.world import clicks
from soundings.instruments.guitar.wall import tired
from soundings.sound import band, bell, comp, db, fx, put, room, shelf
from .score import BARS, CHORD, RIFF, RIFF4, SCORE, SLAM, SOAR

at, S, N, U, section, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.section, SCORE.total

# --- guitar. position in sixteenths, strength, strings crossed (1 is the highest), milliseconds late
SOFT = [(0, 44, "65", 0), (2, 13, "34", 10), (3, 27, "21", 12), (5, 12, "34", 8), (6, 30, "321", 6), (8, 17, "43", 4), (10, 26, "321", 8), (11, 12, "23", 6), (13, 15, "34", 8), (14, 26, "21", 4)]
SOFT2 = [(0, 40, "654", 0), (3, 26, "321", 10), (4, 12, "4", 6), (6, 28, "21", 8), (7, 12, "34", 6), (9, 24, "321", 8), (11, 16, "43", 4), (12, 25, "21", 10), (14, 20, "32", 4), (15, 11, "3", 6)]
WIDE = [(0, 56, "65432", 0), (2, 18, "234", 10), (3, 38, "4321", 8), (5, 16, "34", 6), (6, 36, "4321", 6), (8, 20, "543", 2), (9, 16, "23", 6), (10, 42, "4321", 4), (12, 18, "43", 6), (13, 30, "321", 8), (15, 16, "23", 4)]
WIDE2 = [(0, 52, "65432", -3), (3, 36, "4321", 8), (4, 14, "34", 6), (6, 38, "4321", 4), (7, 15, "23", 8), (9, 28, "432", 6), (10, 40, "4321", 2), (12, 22, "321", 8), (14, 32, "4321", 4), (15, 14, "23", 6)]
CLIMB = [(0, 40, "65", 0), (2, 20, "4", 4), (4, 24, "3", 4), (6, 28, "2", 4), (8, 32, "21", 4), (10, 26, "3", 4), (12, 34, "21", 4), (14, 30, "321", 4)]
SKIP = [(0, 34, "54", 0), (3, 26, "21", 6), (6, 30, "32", 4), (7, 14, "1", 4), (10, 30, "21", 6), (12, 16, "43", 4), (14, 24, "321", 4)]
DRIVE = [(0, 62, "654321", 0), (2, 34, "4321", 4), (3, 22, "1234", 4), (4, 48, "54321", 2), (6, 40, "4321", 4), (7, 24, "123", 4), (8, 56, "654321", 0), (10, 38, "4321", 4), (11, 22, "1234", 4), (12, 50, "54321", 2), (14, 42, "4321", 4), (15, 26, "1234", 4)]
HOLD = [(0, 74, "654321", 0), (6, 46, "4321", 4), (10, 62, "54321", 0)]
FEW = [(0, 38, "6543", 0), (6, 24, "21", 10), (10, 22, "32", 8)]
# shape, then the top string moving inside the bar: (sixteenth, shape)
HAND = {
    "Cm9": [(0, "x02410"), (6, "x02413"), (11, "x02410")], "Gm/Bb": [(0, "322030"), (6, "322033"), (10, "322030")], "Abmaj9": [(0, "1x3010"), (6, "1x3013"), (13, "1x3010")],
    "Eb/G": [(0, "032010"), (6, "032013")], "Fm9": [(0, "xx0211"), (6, "xx0213"), (11, "xx0210")], "Gm7": [(0, "022030"), (6, "022033"), (11, "022030")],
    "Bb/Ab": [(0, "1x0003"), (6, "1x0001"), (10, "1x0003")], "G7sus": [(0, "020200")], "G7/B": [(0, "4x0100")], "Abm": [(0, "133111"), (10, "133113")], "Abm6": [(0, "133111"), (6, "133113")],
    "Eb": [(0, "x32010"), (6, "x32013"), (11, "x32010")], "Eb/Bb": [(0, "332000"), (6, "332003")],
}
SAME = {"Cbmaj9": "Abmaj9", "Db/Cb": "Bb/Ab", "Bbm7": "Gm7", "Ebm9": "Cm9", "Abm9": "Fm9", "Gb/Bb": "Eb/G", "Cbm": "Abm", "Gb": "Eb"}
HAND.update({k: HAND[v] for k, v in SAME.items()})
HAND["Dbsus"] = [(0, "3x0013")]
HAND["Db7sus"] = [(0, "3x0011")]


def guitar_low():
    def play(bar):
        name, k = section(bar)
        if name == "land":
            return [SOFT, SOFT2][k % 2], 1.1
        if name == "v1":
            return (SOFT if k % 2 == 0 else SOFT2), .86 + .02 * k
        if name in ("p1", "p2"):
            return (FEW, .9) if k == 3 else (CLIMB, .95 + .14 * k)
        if name in ("c1", "c2"):
            return (WIDE if k % 2 == 0 else WIDE2), .84 if name == "c1" else .95
        if name == "post":
            return (FEW, 1.0) if k == 3 else (SKIP, 1.15)
        if name == "v2":
            return (FEW, .9) if k < 1 else (SKIP, 1.05)
    return acoustic.brushed(SCORE, HAND, play, S("land"), S("bridge"), 732, 3)


def guitar_high():
    def play(bar):
        name, k = section(bar)
        if name == "bridge":
            return None if k < 2 or k > 6 else (FEW if k < 4 else SOFT, .8 + .06 * k)
        if name == "c3":
            return (DRIVE, 1.0) if k >= 4 else None
        if name == "c4":
            return (DRIVE, 1.1) if k < 6 else None
        if name == "out" and k < 4:
            return FEW, .84 - .08 * k
    return acoustic.brushed(SCORE, HAND, play, S("bridge"), S("out", 5), 611, 6)


def guitar_answer():
    """A second guitar on the other side that only joins from the second chorus."""
    def low(bar):
        name, k = section(bar)
        return ((WIDE2 if k % 2 == 0 else WIDE), .85) if name in ("c1", "c2") else None

    def high(bar):
        name, k = section(bar)
        return ((WIDE if k % 2 == 0 else DRIVE), 1.0) if name == "c3" and k >= 4 or name == "c4" and k < 6 else None
    return acoustic.brushed(SCORE, HAND, low, S("c1"), S("post"), 337, 3) + acoustic.brushed(SCORE, HAND, low, S("c2"), S("bridge"), 338, 3) + acoustic.brushed(SCORE, HAND, high, SLAM, S("out"), 339, 6)


def wall(side):
    """The same chords, struck and left to ring through a tired amplifier, one player on each side. A colour, not a part: no attack, all body."""
    y = np.zeros((N, 2), "f")
    for a, z, capo, vol in [(S("c1"), S("post"), 3, -5), (S("c2"), S("bridge"), 3, 0), (SLAM, S("c4", 6), 6, 1.5)]:
        y += acoustic.brushed(SCORE, HAND, lambda bar: (HOLD, 1.0), a, z, 900 + 37 * side + capo + a, capo, who="wall") * db(vol)
    return tired(y, side)


GLOW = [
    [(0, 44, .5), (.06, 51, .42), (.13, 60, .34), (.25, 67, .4), (1.02, 70, .42), (1.77, 75, .36), (2.52, 72, .3), (3.26, 67, .26)],
    [(0, 43, .48), (.07, 50, .38), (.15, 58, .32), (.5, 65, .36), (1.27, 70, .4), (2.27, 74, .38), (3.03, 70, .26)],
    [(0, 41, .5), (.07, 48, .4), (.15, 56, .34), (.5, 63, .38), (1.02, 67, .4), (1.78, 72, .42), (2.54, 75, .4), (3.28, 68, .28)],
    [(0, 44, .52), (.07, 51, .42), (.15, 59, .36), (.5, 65, .4), (1.02, 71, .44), (1.78, 77, .44)],
]


def glow():
    rng = np.random.default_rng(77)
    x = np.zeros((N, 2), "f")

    def tap(bar, beat, note, v, seconds=3.4):
        put(x, oscillator.touch(note, seconds, rng, v), at(bar, beat) + rng.normal(0, .006), 0, float(np.clip((note - 62) / 34 + rng.uniform(-.1, .1), -.5, .55)))
    for k, row in enumerate(GLOW):
        for beat, note, v in row:
            tap(k, beat, note, v)
    # The landing, the space between lines, and the second hook, all the same small hands.
    for sec, bars, v in [("land", (0, 2), .32), ("post", (0, 1, 2, 3), .4)]:
        for j, k in enumerate(bars):
            for beat, note, d in RIFF[k]:
                tap(S(sec, j), beat, note, v, 2.2)
    for sec, k, notes in [("v1", 0, [(3.5, 75), (3.75, 74)]), ("v1", 1, [(0, 70), (.75, 67)]), ("v1", 3, [(.5, 79), (1.25, 75), (2.0, 74), (2.75, 70)]), ("v1", 7, [(0, 74), (.75, 72), (1.5, 70), (2.5, 67)]),
                          ("v2", 2, [(.25, 75), (1.0, 79), (2.0, 74)]), ("v2", 3, [(.5, 75), (1.25, 74), (2.0, 70), (2.75, 72)])]:
        for beat, note in notes:
            tap(S(sec, k), beat, note, .24, 2.4)
    # From the second chorus on, a few of them run up into the gap before the others answer.
    for sec, up, v in (("c2", 0, .26), ("c3", 3, .3), ("c4", 3, .34)):
        for k, notes in [(1, (70, 74, 77, 82)), (3, (70, 75, 79, 82)), (5, (75, 79, 82, 87))]:
            for beat, note in zip((.5, .75, 1.0, 1.5), notes):
                tap(S(sec, k), beat, note + up, v, 2.2)
    for k, up in [(0, 3), (1, 3), (2, 3)]:
        for beat, note, v in GLOW[(0, 1, 2)[k]]:
            n = {0: note + 3, 1: {43: 46, 50: 54, 58: 61, 65: 66, 70: 73, 74: 78}.get(note, note + 3), 2: note + 3}[k]
            tap(S("out", k), beat * 1.0, n, v * .9)
    for beat, note, v in [(0, 47, .42), (.08, 54, .34), (.17, 62, .3), (.55, 68, .32), (1.2, 74, .34), (2.98, 66, .3), (3.5, 68, .3)]:
        tap(S("out", 3), beat, note, v)
    for beat, note, v in [(0, 42, .42), (.09, 49, .34), (.2, 58, .3), (.04, 73, .42), (1.55, 70, .32)]:
        tap(S("out", 4), beat, note, v, 4.5)
    return fx(x, bell(794, -1.4), shelf(2600, -2.4))


# --- piano, strings, bells
def room_players():
    p, s, pad, g = [], [], [], []
    rng = np.random.default_rng(5)

    def key(bar, beat, notes, beats, v, roll=.011):
        for j, n in enumerate(notes):
            p.append((at(bar, beat, True) + roll * j + rng.normal(0, .004), n, beats * U, v * (1.08 if j == len(notes) - 1 else .92)))

    def bow(bar, beat, n, beats, v, lead=.1):
        s.append((at(bar, beat) - lead, n, beats * U + .12, v))

    for bar in range(TOTAL):
        name, k = section(bar)
        for beat, c, n in SCORE.inside(bar):
            low, mid = CHORD[c]
            root = low + 12 if low < 36 else low
            if name == "intro" and k >= 1:
                pad += [(at(bar) - .3, m, 4.3 * U, .2 + .06 * k) for m in mid[:3]]
            if name == "intro":  # a felt piano under the same fingers, so the close notes are made of something
                p += [(at(bar, q) + .004, m, min(2.6, 3.9 - q) * U, .5 * v) for q, m, v in GLOW[k]]
            if name == "out" and k in (1, 3):
                key(bar, 0, [root, *mid[1:]], 3.8, .2, .03)
            if name == "out" and k >= 3:
                p += [(at(bar, q) + .004, m, 1.6 * U, .24) for q, m in ([(2.98, 66), (3.5, 68)] if k == 3 else [(.03, 73), (1.55, 70)])]
            if name == "land":
                key(bar, 0, [root, *mid[1:]], 2.2, .4)
                key(bar, 2.5, mid[1:], 1.2, .3)
            if name == "v1" and k >= 4 or name == "v2":
                key(bar, beat, [root, mid[1], mid[3]], n * .9, .3)
                if n == 4:
                    key(bar, 2.5, mid[2:], 1.2, .24)
            if name in ("p1", "p2"):
                key(bar, beat, [root, *mid], n * .95, .3 + .04 * k)
                for m in mid[:3]:
                    pad.append((at(bar, beat) - .15, m, n * U + .3, .26 + .06 * k))
            if name == "c3" and k < 4:
                key(bar, 0, [root, *mid], 3.8, .34 + .04 * k, .02)
                key(bar, 2.5, mid[2:], 1.3, .26 + .04 * k)
            elif name in ("c1", "c2", "c3", "c4") and not (name == "c4" and k >= 6):
                big = dict(c1=0, c2=.05, c3=.1, c4=.14)[name]
                for q, v, d in [(0, .5, 1.6), (1.75, .36, .6), (2.5, .42, 1.3)]:
                    key(bar, q, [root, *mid] if q == 0 else mid[1:], d, v + big)
            if name == "post":
                key(bar, 0, [root, *mid], 3.4, .42)
            if name == "bridge":
                key(bar, 0, [root, mid[1], mid[3]], 3.6, .32 + .02 * k)
                if k < 6:
                    key(bar, 2, [mid[2], mid[3] + 12 if k != 5 else 73], 1.8, .22 + .02 * k)
            if name == "c4" and k >= 6 or name == "out" and k in (0, 2, 4):
                key(bar, 0, [root, *mid[1:]], 3.8, .3 if name == "c4" else .2, .03)

    # The opening swell: each player starts on a separate breath, and only the last bar really leans.
    for b, beat, n, beats, v in [(0, 1, 63, 3.1, .16), (1, 0, 58, 4.2, .16), (1, 2, 67, 5.5, .2), (2, 0, 60, 4.2, .24), (2, 1.5, 72, 2.45, .28), (3, 0, 59, 3.05, .36), (3, 0, 63, 3.05, .36),
                                 (3, 0, 71, 3.05, .42), (2, 3.5, 75, 1.6, .32), (3, 1, 77, 2.05, .56), (3, 1.5, 65, 1.55, .5)]:
        bow(b, beat, n, beats, v, .2)
    # The landing is held, wide and warm, before the verse takes most of it away again.
    for k, notes in enumerate([(48, 55, 67, 72, 79), (44, 56, 67, 72, 75)]):
        for n in notes:
            bow(S("land", k), 0, n, 4.0, .42 - .06 * k)
    # One line under the second half of the first verse, one above the second verse.
    for sec, k, beat, n, beats, v in [("v1", 4, 0, 55, 4.1, .2), ("v1", 5, 0, 58, 4.1, .22), ("v1", 6, 0, 60, 4.1, .25), ("v1", 7, 0, 58, 2.1, .27), ("v1", 7, 2, 56, 2.1, .3),
                                      ("v2", 0, 0, 79, 4.1, .16), ("v2", 1, 0, 77, 4.1, .18), ("v2", 2, 0, 75, 4.1, .2), ("v2", 3, 0, 75, 2.1, .23), ("v2", 3, 2, 72, 2.1, .25)]:
        bow(S(sec, k), beat, n, beats, v)
    for sec, m in (("p1", 0), ("p2", .06)):
        for k, beat, n, beats, v in [(0, 0, 56, 4.1, .22), (0, 0, 72, 4.1, .2), (1, 0, 58, 4.1, .26), (1, 0, 74, 4.1, .24), (2, 0, 60, 2.1, .32), (2, 0, 75, 2.1, .3), (2, 2, 62, 2.1, .4), (2, 2, 77, 2.1, .38),
                                     (3, 0, 60, 1.1, .5), (3, 0, 79, 2.0, .5), (3, 1, 59, 1.0, .54), (3, 0, 67, 2.0, .46)]:
            bow(S(sec, k), beat, n, beats, v + m)
    for sec, m, up in (("c1", 0, 0), ("c2", .1, 0), ("c3", .14, 3), ("c4", .22, 3)):
        for k in range(8 if sec != "c4" else 6):
            bar = S(sec, k)
            low, mid = CHORD[BARS[bar]]
            if sec == "c3" and k < 4:  # voices only, and one high line a long way up
                bow(bar, 0, (82, 80, 80, 78)[k], 4.1, .2 + .06 * k)
                if k >= 2:
                    bow(bar, 0, mid[2], 4.1, .2 + .05 * k)
                continue
            for n in (low + 12, low + 19 if BARS[bar][:2] in ("Ab", "Cb", "Eb") and "/" not in BARS[bar] else mid[1]):
                bow(bar, 0, n, 4.1, .28 + m)
            inner = [63, 62, 62, 63, 65, 67, 65, 67][k] + up
            bow(bar, 0, inner, 2.1, .3 + m)
            bow(bar, 2, inner + {0: 2, 3: 2, 4: 2, 6: -2}.get(k, 0), 2.1, .32 + m)
            if sec == "c1":
                bow(bar, 0, [79, 77, 77, 75, 75, 75, 75, 70][k], 4.1, .3)
            else:  # they stop holding and sing, in octaves
                q = 0
                for n, d in SOAR[k]:
                    bow(bar, q, n + up, d + .1, .42 + m)
                    bow(bar, q, n + up - 12, d + .1, .34 + m)
                    q += d
    for k, n in enumerate([75, 74, 72, 71]):
        bow(S("post", k), 0, n - 12, 4.1, .3)
        bow(S("post", k), 0, [63, 63, 60, 59][k] - 12, 4.1, .3)
    for k, row in enumerate([(66, 70), (66, 70), (66, 75), (73, 78), (70, 75), (73, 77), (75, 80), (78, 83)]):
        for n in row:
            bow(S("bridge", k), 0, n, 4.1 if k < 7 else 2.0, .16 + .055 * k)
        bow(S("bridge", k), 0, CHORD[BARS[S("bridge", k)]][0] + 12, 4.1 if k < 7 else 2.0, .22 + .05 * k)
    for sec in ("post", "c4"):
        for k in range(4 if sec == "post" else 6):
            for beat, note, d in RIFF[k % 4] if sec == "post" else RIFF4[k]:
                g.append((at(S(sec, k), beat), note + 12, d * U, .3))
    sec = N / SR
    return dict(piano=instruments.play("piano_soft", p, sec, seed=3), strings=instruments.play("strings", s, sec, seed=4), pad=instruments.play("pad", pad, sec, seed=6), bells=instruments.play("glockenspiel", g, sec, seed=8))


def broad():
    """The string section twice, two different performances, one on each side of the room. Whole chords, only when it is meant to be big."""
    rows = []
    for sec, m in (("c1", .34), ("c2", .5), ("c3", .58), ("c4", .64), ("bridge", .2)):
        for k in range(8 if sec != "c4" else 6):
            if sec == "c3" and k < 4 or sec == "bridge" and k < 4 or sec == "bridge" and k == 7:
                continue
            low, mid = CHORD[BARS[S(sec, k)]]
            force = m + .09 * (k - 4) if sec == "bridge" else m
            for n in (low + 12, low + 24 if low < 36 else low + 12, *mid[:3], mid[1] + 12):
                rows.append((at(S(sec, k)) - .06, n, 4.05 * U + .1, force))
    rows = sorted(set(rows))
    left, right = (instruments.play("strings", rows, N / SR, seed=s).mean(1) for s in (71, 172))
    d = round(.013 * SR)
    right = np.concatenate([np.zeros(d, "f"), right[:-d]])
    return fx(band(np.stack([left + .12 * right, right + .12 * left], 1), 110, 7500), bell(480, -1.5), comp(-24, 2, 30, 200))


# --- the low end
def boom():
    """A sine that speaks like a drum, slides like a bass, and is warm enough to be heard on a phone."""
    notes = []

    def hit(bar, beat, n, beats, v, slide=None):
        notes.append((at(bar, beat, True), n, beats * U, v, slide))

    for bar in range(TOTAL):
        name, k = section(bar)
        for beat, c, n in SCORE.inside(bar):
            r = CHORD[c][0]
            nxt = CHORD[SCORE.inside(min(bar + 1, TOTAL - 1))[0][1]][0]
            if name in ("land", "v1", "v2"):
                if name == "v2" and k == 0:
                    hit(bar, 0, r, 3.6, .8) if beat == 0 else None
                    continue
                if n < 4:
                    hit(bar, beat, r, 1.5 if beat == 0 else 1.2, .82)
                    if beat:
                        hit(bar, 3.5, r + 12, .3, .5)
                    continue
                if name == "v1" and k < 4:  # one long note a bar; the verse has no drums yet
                    hit(bar, 0, r, 3.4, .72)
                    continue
                if name == "v2":
                    for q, n2, d2, v2 in [(0, r, .7, .95), (1.0, r + 12 if r < 33 else r + 7, .3, .55), (1.5, r, .45, .8), (2.5, r, .6, .84), (3.25, nxt, .5, .6)]:
                        hit(bar, q, n2, d2, v2)
                    continue
                hit(bar, 0, r, .62, .95)
                hit(bar, .75, r, .55, .62)
                hit(bar, 1.75, r + 7 if r < 33 else r, .5, .55)
                hit(bar, 2.5, r, .85, .84)
                hit(bar, 3.5, r + 12 if k % 2 else nxt, .4, .52, None if k % 2 else r)
            elif name in ("p1", "p2"):
                if k == 3 and beat == 1:
                    hit(bar, 1, r, .9, .8, CHORD["G7sus"][0])
                else:
                    hit(bar, beat, r, n * .92, .66 + .06 * k)
            elif name in ("c1", "c2", "c3", "c4", "post"):
                if name == "c4" and k >= 6 or name == "c3" and k < 4:
                    continue
                if name == "post":  # it walks with the feet
                    for q in range(4):
                        hit(bar, q, r + (12 if q == 3 and r < 33 else 0), .86, 1.0 if q % 2 == 0 else .8)
                    continue
                hit(bar, 0, r, 1.72, 1.0)
                hit(bar, 1.75, r, .72, .76)
                hit(bar, 2.5, r, .98 if k % 2 or name in ("c3", "c4") else 1.45, .95)
                if k % 2 or name in ("c3", "c4"):
                    hit(bar, 3.5, r + (12 if r < 33 else 7 if r + 7 < 44 else 0), .22, .55)
                    hit(bar, 3.75, nxt, .22, .5, r)
            elif name == "bridge" and k >= 2:
                if k == 7:
                    hit(bar, 0, r, 1.9, .8)
                else:
                    hit(bar, 0, r, 3.7, .5 + .06 * k)
    return oscillator.boom(SCORE, notes)


def bass_finger():
    """A real bass, only in the choruses, an octave above the boom so the chords have a wall to lean on."""
    rows = []
    for name in ("c1", "c2", "c3", "c4", "post"):
        for k in range(SCORE.form[name][1]):
            if name == "c4" and k >= 6 or name == "c3" and k < 4:
                continue
            r = CHORD[BARS[S(name, k)]][0]
            r += 12 if r < 33 else 0
            for q, d, v in [(j / 2, .46, .7 if j % 2 == 0 else .52) for j in range(8)] if name in ("c3", "c4") else [(j, .8, .62) for j in range(4)] if name == "post" else [(0, 1.7, .62), (1.75, .7, .5), (2.5, 1.45, .58)]:
                rows.append((at(S(name, k), q, True) + .004, r, d * U, v))
    return fx(instruments.play("bass_electric", rows, N / SR, seed=2), bell(220, -2), bell(900, 2), comp(-24, 3, 18, 120))


def drums():
    rng = np.random.default_rng(9)
    hits, ticks = [], []

    def hit(bar, beat, name, v, late=0.0):
        hits.append((at(bar, beat, True) + late + rng.normal(0, .0015 if "kick" in name else .003), name, v * rng.uniform(.95, 1.04)))

    def tick(bar, beat, v, pan):
        ticks.append((at(bar, beat, True) + rng.normal(0, .002), v * rng.uniform(.85, 1.1), pan))

    for bar in range(TOTAL):
        name, k = section(bar)
        if name == "land" or name == "v1" and k >= 4 or name == "v2" and k >= 1:
            for q, v in [(0, .78), (1.5, .6), (2.5, .7), (3.25, .4)] if name == "v2" else [(0, .74), (.75, .46), (2.5, .66)]:
                hit(bar, q, "kick_soft", v)
            for q in (1, 3):
                hit(bar, q, "snap", .66, .012)
                hit(bar, q, "rim", .3 if name != "v2" else .5, .008)
            if name == "v2":
                for q in range(16):
                    tick(bar, q / 4, (.62, .3, .46, .36)[q % 4], .6 * (-1 if q % 8 < 4 else 1))
            elif name != "v1" or k >= 5:
                for q, v in [(.5, .5), (1.5, .4), (1.75, .62), (2.25, .4), (3.25, .5), (3.5, .62)]:
                    tick(bar, q, v * (.8 if name == "v1" and k < 6 else 1), -.5 if q < 2 else .5)
        if name == "land" and k == 0:
            hit(bar, 0, "mallet", .74)
            hit(bar, 0, "kick", .8)
        if name in ("p1", "p2") and k < 3:
            hit(bar, 0, "mallet_muted", .5 + .08 * k)
            hit(bar, 0, "kick_soft", .5 + .08 * k)
            for q in (1, 3):
                hit(bar, q, "snap", .6 + .06 * k, .012)
            if k >= 1:
                hit(bar, 2.5, "kick_soft", .5 + .08 * k)
                for q in range(16 if k == 2 else 8):
                    beat = q / (4 if k == 2 else 2)
                    tick(bar, beat, .28 + .3 * (k - 1) * beat / 4 + .1 * (q % 4 == 0), -.6 + 1.2 * beat / 4)
        if name in ("p1", "p2") and k == 3:
            hit(bar, 0, "mallet", .72)
            hit(bar, 0, "kick_soft", .8)
        if name == "post":  # feet and hands, on every beat: a street, not a beat
            for q in range(4):
                hit(bar, q, "kick", .95 if q % 2 == 0 else .8)
                hit(bar, q, "kick_soft", .8, .006)
                if q % 2:
                    hit(bar, q, "clap_group", .8, .014)
                    hit(bar, q, "snare_low", .62, .008)
            for q, w in [(.5, .6), (.75, .4), (1.5, .6), (2.5, .6), (2.75, .4), (3.25, .5), (3.5, .7)]:
                tick(bar, q, w, .55 * (-1 if q < 2 else 1))
            if k == 0:
                hit(bar, 0, "mallet", .85)
        if name in ("c1", "c2") or name == "c3" and k >= 4 or name == "c4" and k < 6:
            last = name in ("c3", "c4")
            feet = [(0, 1.0), (1, .84), (1.75, .7), (2, .92), (2.5, .72), (3, .84), (3.75, .6)] if name == "c4" else [(0, 1.0), (.75, .66), (1.75, .74), (2.5, .92), (3.75, .6)] if name == "c3" else [(0, 1.0), (1.75, .74), (2.5, .9)] + ([(.75, .6)] if name == "c2" or k % 2 else [])
            for q, w in feet:
                hit(bar, q, "kick", w)
                hit(bar, q, "kick_soft", w * .85, .006)
            if k % 2 == 0 or last:
                hit(bar, 0, "mallet", .92 if last or k == 0 else .7)
            for q in (1, 3) if last else (2,):  # the backbeat doubles in the last ones
                hit(bar, q, "snare_low", .92, .008)
                hit(bar, q, "snare", .66, .01)
                hit(bar, q, "clap_group", .84, .018)
                hit(bar, q, "tom", .62, .004)
            if not last:
                for q in (1, 3):
                    hit(bar, q, "snap", .62, .012)
            for q, w in [(0, .5), (.5, .62), (1.0, .42), (1.5, .62), (1.75, .5), (2.25, .42), (2.75, .55), (3.0, .42), (3.25, .6), (3.5, .7)]:
                tick(bar, q, w, .55 * (-1 if round(q * 4) % 4 < 2 else 1))
            if name != "c1":
                for q in range(8):
                    hit(bar, q / 2, "hat", (.34, .5, .36, .52, .34, .5, .36, .56)[q], .004)
            if last:  # low drums rolling underneath
                for q, w in [(.5, .4), (.75, .5), (1.5, .4), (2.25, .42), (2.5, .5), (3.5, .52), (3.75, .6)]:
                    hit(bar, q, "tom", w, .003)
            if k == 7 or name in ("c1", "c2") and k == 3:
                for q, w in [(3.0, .5), (3.25, .6), (3.5, .74), (3.75, .86)]:
                    hit(bar, q, "tom", w * (1 if k == 7 else .75))
        if name == "c3" and k == 3:  # the run-up. It stops half a beat early.
            for q in range(10):
                hit(bar, 1 + q / 4, "tom", .3 + .06 * q)
                hit(bar, 1 + q / 4, "snare_low", .16 + .05 * q)
        if name == "bridge":
            if k in (2, 3):
                hit(bar, 0, "mallet", .5)
            if k in (4, 5, 6):
                hit(bar, 0, "mallet", .52 + .06 * (k - 4))
                for q in ([0, 1.5, 3] if k == 4 else [0, .75, 1.5, 2.25, 3, 3.5]):
                    hit(bar, q, "tom", .42 + .16 * (k - 4), .004)
                if k == 6:
                    for q in range(16):
                        tick(bar, q / 4, .3 + .035 * q, -.7 + 1.4 * q / 15)
            if k == 7:
                hit(bar, 0, "mallet", .8)
                hit(bar, 0, "kick_soft", .9)
    stems = small_kit.play(hits, N / SR, seed=31)
    small = np.zeros((N, 2), "f")
    makes = [clicks.switch(j % 2 == 0, np.random.default_rng(40 + j), .5) for j in range(6)]
    for j, (t, v, pan) in enumerate(ticks):
        y = band(makes[int(rng.integers(0, 6))][: round(.09 * SR)], 500, 6500)
        put(small, y, t - .021, 20 * np.log10(max(v, .05)) * 1.3 - 23, pan)
    # The real one. On before every arrival, and off, once, at the end.
    light = np.zeros((N, 2), "f")
    for bar, beat, up, vol in [(S("intro", 3), 3.5, True, -15), (S("p1", 3), 3.5, True, -11), (S("p2", 3), 3.5, True, -11), (S("bridge", 7), 3.5, True, -10), (S("out", 4), 4.75, False, -11)]:
        y = clicks.switch(up, np.random.default_rng(3))
        put(light, y, at(bar, beat) - .021, vol, -.08)
    light += .5 * room(band(light, 200, 6000), .8, .5, 5000)
    return dict(kick=stems["kick"], snare=stems["snare"], clap=stems["clap"], rim=stems["rim"], tom=stems.get("tom", np.zeros((N, 2), "f")), mallet=stems["mallet"],
                hat=stems.get("hat", np.zeros((N, 2), "f")), ticks=small, light=light)


PLAYERS = dict(low=guitar_low, high=guitar_high, answer=guitar_answer, glow=glow, players=room_players, boom=boom, finger=bass_finger, drums=drums, broad=broad, walll=lambda: wall(0), wallr=lambda: wall(1))
