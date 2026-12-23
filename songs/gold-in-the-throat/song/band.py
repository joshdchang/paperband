"""The band. Everybody has one of the bird's two phrases somewhere. One deep kick, a bass that skips, guitars out at the walls, and hands."""
import numpy as np

from soundings import SR
from soundings import instruments
from soundings.instruments import keys, small_kit
from soundings.instruments.guitar import acoustic
from soundings.instruments.guitar.wall import wall as amplifiers
from soundings.sound import band, bell, comp, fx, put, shelf
from .score import SCORE

at, S, N, U, chord, section, FORM = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.chord, SCORE.section, SCORE.form

# shape, then what one finger does inside the bar. Capo 2 and capo 7.
LOW = {"A": [(0, "320033"), (6, "320030"), (12, "320033")], "D": [(0, "x32010"), (6, "x32013"), (12, "x32030")], "Bm": [(0, "x02010"), (6, "x02013"), (12, "x02010")], "G": [(0, "1x3210")], "GD": [(0, "1x3210"), (8, "1x3213")], "F#m": [(0, "022030"), (6, "022033"), (12, "022030")],
       "E": [(0, "xx0232"), (6, "xx0230"), (12, "xx0232")], "Esus": [(0, "xx0233")], "D/F#": [(0, "032010"), (6, "032013")], "C#m": [(0, "x20202")], "Em": [(0, "xx0211"), (8, "xx0213")], "A/C#": [(0, "x20033")]}
HIGH = {"A": [(0, "xx0230"), (6, "xx0232"), (12, "xx0230")], "D": [(0, "320000"), (6, "320030"), (12, "320000")], "Bm": [(0, "022030"), (6, "022033"), (12, "022030")], "G": [(0, "x32000")], "GD": [(0, "x32000"), (8, "x32003")], "F#m": [(0, "x20202"), (8, "x20200")],
        "E": [(0, "x02220"), (6, "x02420"), (12, "x02220")], "Esus": [(0, "x02230")], "D/F#": [(0, "x20000"), (8, "x20030")], "C#m": [(0, "xx2222")], "Em": [(0, "x02010"), (8, "x02013")], "A/C#": [(0, "2x0232")]}
# position in sixteenths, strength, strings (1 is the highest), ms late. The loud ones are his rhythm: 1, the and of 2, the and of 4, the and of 1, 2.
PICK = [[(0, 46, "65", 0), (2, 22, "3", 4), (4, 26, "2", 4), (6, 42, "21", 4), (8, 26, "4", 0), (10, 22, "3", 4), (11, 14, "2", 4), (12, 26, "4", 4), (14, 40, "21", 4)],
        [(0, 24, "4", 0), (2, 40, "21", 4), (4, 46, "21", 2), (6, 18, "3", 4), (8, 30, "54", 0), (10, 24, "2", 4), (12, 24, "3", 4), (13, 14, "2", 4), (14, 30, "1", 4)]]
ROLL = [[(0, 26, "4", 2), (2, 20, "3", 4), (3, 24, "1", 6), (6, 34, "21", 6), (8, 20, "3", 4), (10, 24, "2", 6), (14, 36, "21", 4)],
        [(2, 36, "21", 6), (4, 40, "21", 4), (7, 20, "3", 4), (8, 22, "2", 4), (10, 28, "1", 4), (12, 20, "3", 4), (14, 26, "2", 4), (15, 18, "1", 4)]]


WHO = dict(intro=.85, v1=.95, p1=.8, c1=1, t1=1, v2=1, p2=.85, c2=1.05, t2=1.1, bridge=.85, c3=1.1, out=.85)


def quiet(bar):
    name, k = section(bar)
    return name == "intro" and k < 4 or name in ("p1", "p2") and k == 5 or name == "out" and k >= 4


def picked(hands, pattern, first, last, seed, capo, who, rests=lambda name, k: False):
    def play(bar):
        name, k = section(bar)
        if not quiet(bar) and not rests(name, k):
            return [(six, v * WHO[name], path, late) for six, v, path, late in pattern[k % 2]]
    return acoustic.picked(SCORE, hands, play, first, last, seed, capo, who, misses=True)


def low(part):
    return picked(LOW, PICK, *((S("intro", 4), S("v2")), (S("v2"), S("out", 4)))[part], 732 + part, 2, "low")


def high(part):
    late = lambda name, k: k < dict(bridge=4, v1=2, v2=3).get(name, 0)
    return picked(HIGH, ROLL, *((S("intro", 6), S("v2")), (S("v2"), S("out", 4)))[part], 611 + part, 7, "high", late)


# a wrist: position in sixteenths, how hard, which way, ringing or choked
DRIVE = [[(0, .95, "D", 1), (3, .35, "u", 1), (4, .85, "d", 0), (6, .8, "D", 1), (7, .4, "u", 1), (8, .6, "D", 1), (11, .4, "u", 1), (12, .85, "d", 0), (14, .85, "D", 1), (15, .4, "u", 1)],
         [(0, .5, "D", 1), (2, .85, "D", 1), (3, .4, "u", 1), (4, 1, "D", 1), (7, .5, "u", 1), (8, .75, "D", 1), (10, .5, "D", 1), (11, .45, "u", 1), (12, .85, "d", 0), (14, .65, "D", 1), (15, .55, "u", 1)]]
TICK = [[(0, .5, "d", 0), (4, .5, "d", 0), (6, .4, "d", 0), (7, .2, "u", 0), (10, .3, "u", 0), (12, .5, "d", 0), (14, .42, "d", 0)], [(2, .42, "d", 0), (4, .55, "d", 0), (7, .24, "u", 0), (8, .4, "d", 0), (11, .24, "u", 0), (12, .5, "d", 0), (15, .26, "u", 0)]]


def wrist(seed):
    def pattern(bar):
        """(strokes, how hard)"""
        name, k = section(bar)
        if name == "c3" and (k < 4 or k >= 15) or name == "v2" and k < 3:
            return None
        if name == "c1" and k < 8 or name == "c3" and k < 8:
            return TICK[k % 2] if name == "c1" and k < 4 else DRIVE[k % 2], .62
        if name[0] == "c" or name in ("t1", "t2"):
            return DRIVE[k % 2], dict(c1=.9, t1=.95, c2=1, t2=1.02, c3=1.04)[name] + (.06 if name == "c3" and k >= 12 else 0)
        if name == "v1" and k >= 4 or name == "v2":
            return TICK[k % 2], 1.0
        if name in ("p1", "p2") and k < 4 and name == "p2":
            return DRIVE[k % 2], .4 + .08 * k
        if name == "out" and k < 2:
            return TICK[k % 2], .9

    def play(bar):
        strokes, push = pattern(bar) or ((), 1)
        return [(six, v * push, way if way != "u" else "u4" if v > .5 else "u3", rings) for six, v, way, rings in strokes]
    return acoustic.strum(SCORE, LOW, play, seed, 2, "strum", loud=(at(S("c1")), at(S("t1"))))


OHS = [(0, 71, 1), (1, 74, 2), (3, 71, 1.4), (4.5, 74, 1.4), (6, 71, 1), (7, 74, 1), (8, 79, 1.5), (9.5, 78, .5), (10, 76, 1), (11, 74, 1), (12, 73, 1), (13, 71, .5), (13.5, 69, 2)]


def riff():
    """His other phrase on one string, with an octave under it."""
    out = np.zeros((N, 2), "f")
    rng = np.random.default_rng(44)
    for name, bar, f in (("t1", 0, 1.0), ("t2", 0, 1.1), ("c3", 12, 1.1)):
        for q, p, d in OHS:
            for side in (-1, 1):
                t = at(S(name, bar), q) + rng.normal(0, .005) + (.007 if side > 0 else 0)
                for note, s, g in ((p, 5, 1.0), (p - 12, 3, .55)):
                    y = acoustic.steel(s, 2 if q % 1 == .5 else 1, note)[: round((d * U + .5) * SR)]
                    y = y * np.interp(np.arange(len(y)) / SR, [0, d * U, d * U + .5], [1, .8, 0]).astype("f")
                    put(out, y, t, 20 * np.log10(f * g) - 26, .82 * side)
    return fx(band(out, 160, 13000), bell(420, -2), bell(2200, 1.5), comp(-28, 2.5, 12, 140))


def wood():
    """The same phrase twice as fast, on wood, going round and round under everybody. Nobody has to notice."""
    rng = np.random.default_rng(12)
    rows, bells = [], []

    def once(bar, beat, v, up=12, to=rows):
        for q, p, d in ((0, 73, .7), (.75, 73, .9), (1.75, 69, .4), (2.25, 73, .3), (2.5, 76, 1.4)):
            to.append((at(bar, beat + q) + rng.normal(0, .004), p + up, d * U, v * (1 if q in (0, 2.5) else .78)))
    for name, a, z, v in (("c2", 0, 16, .5), ("c3", 8, 14, .58)):
        for k in range(a, z):
            once(S(name, k), 0, v * (.9 if k % 2 else 1), 0 if name == "v2" else 12)
    for name, n in (("c3", 14),):
        for k in range(9, n, 2):
            once(S(name, k), 0, .4, 12, bells)
    y = instruments.play("marimba", rows, N / SR, seed=3)
    b = instruments.play("glockenspiel", bells, N / SR, seed=4)
    return fx(band(y + .35 * b, 300, 11000), comp(-26, 2, 10, 120))


def wall():
    def play(bar):
        name, k = section(bar)
        if name in ("c2", "t2") or name == "c3" and 8 <= k < 15:
            return [(0, 2.5, 1), (2.5, 1.5, .8)] if name == "c3" and k >= 12 else [(0, 4, 1)]
    return amplifiers(SCORE, play)


# (section, bar, beat, [(beats in, note)], side, level)
GLIDES = [("t1", 0, 0, [(0, 71), (1.6, 74), (6, 74), (7.6, 79), (11, 79)], .5, 1), ("t2", 0, 0, [(0, 74), (1.6, 79), (6, 79), (7.6, 83), (11, 83)], -.5, 1), ("bridge", 2, 0, [(0, 78), (2, 76), (6, 76)], .4, 0), ("bridge", 6, 0, [(0, 74), (1.6, 78), (5, 78), (6.4, 76), (8, 76)], -.4, 0),
          ("bridge", 8, 0, [(0, 66), (2, 69), (6, 69), (8, 76), (12, 80)], .3, 1), ("c3", 8, 0, [(0, 78), (4, 78), (5, 81), (8, 81)], .6, 0)]


def slide():
    """High and far off, like something under water."""
    return acoustic.glide(SCORE, [(S(sec, k), *row) for sec, k, *row in GLIDES], "slide")


def soft():
    """Piano on his rhythm. A floor under the slow parts."""
    p, w = [], []
    rng = np.random.default_rng(5)
    for bar in range(SCORE.total):
        name, k = section(bar)
        root, mid = chord(bar)
        deep = root + 12 if root < 36 else root
        key = lambda q, notes, d, f, roll=.01: p.extend((at(bar, q) + roll * j + rng.normal(0, .004), n, d * U, f * (1.08 if j == len(notes) - 1 else .92)) for j, n in enumerate(notes))
        if name in ("p1", "p2") and k < 5:
            key(0, [deep, mid[1], mid[3]], 3.8, .42 + .03 * k, .02)
        if name[0] == "c" or name in ("t1", "t2"):
            big = dict(c1=0, t1=0, c2=.05, t2=.06, c3=.09)[name]
            if name == "c3" and (k < 4 or k >= 14):
                if k < 17:
                    key(0, [deep, mid[1], mid[3]] if k != 16 else [deep, deep + 7, mid[1], mid[3]], 3.9 if k < 16 else 7.6, .44 if k < 14 else .5, .02)
                continue
            for q, d, f in ((0, 1.3, .62), (1.5, 1.6, .56), (3.5, .9, .56)) if k % 2 == 0 else ((.5, .4, .5), (1, 1.4, .66), (2.5, .9, .46), (3.5, .45, .42)):
                key(q, ([deep, deep + 12] if q in (0, 1) else []) + list(mid[1:]), d, f + big)
        if name == "v2" and k == 4:  # the joke
            for q, n, d, f in ((2.25, 79, .2, .5), (2.625, 78, .2, .44), (3, 74, .2, .5), (3.875, 83, .5, .36)):
                key(q, [n], d, f)
        if name == "bridge" and k < 11:
            key(0, [deep, mid[1], mid[3]], 3.9, .4 + (.05 * (k - 7) if k > 7 else 0), .02)
        if name == "intro" and k in (4, 6, 8):
            key(0, [deep, *mid], 7.6, .42, .03)
        if name == "out" and k in (0, 2):
            key(0, [deep, mid[1], mid[2]], 3.9 if k else 7, .4, .03)
        if name in ("p1", "p2") and k < 4 or name == "bridge" and k < 11 or name == "intro" and 4 <= k:
            w += [(at(bar) - .12, m, 4 * U + .16, .4) for m in (deep, *mid[:3])]
    sec = N / SR
    return dict(piano=instruments.play("piano_soft", p, sec, seed=3), pad=instruments.play("pad", w, sec, seed=6))


def bass():
    """It skips. On the word at the end of his phrase it is already there."""
    rows = []
    for bar in range(SCORE.total):
        name, k = section(bar)
        r = chord(bar)[0]
        r = r + 12 if r < 28 else r
        near = chord(bar + 1)[0]
        near = near + 12 if near < 28 else near
        lead = near + (2 if near < r else -2)
        odd = k % 2
        if name == "v1" and k >= 2 or name == "v2":
            plan = [(0, r, 1.2, .7), (1.5, r, .4, .52), (2.5, r + 7 if r < 36 else r - 5, .45, .5), (3.5, lead, .4, .52)] if not odd else [(0, r, .4, .56), (.5, r, .4, .6), (1, r, 1.2, .72), (2.5, r, .45, .5), (3.5, lead, .4, .54)]
        elif name in ("p1", "p2") and k < 5:
            plan = [(0, r, 3.8, .6)] if name == "p1" or k == 4 else [(0, r, 1.4, .64), (1.5, r, .4, .5), (2, r, 1.8, .6)]
        elif name == "c3" and (k < 4 or k >= 14):
            plan = [(0, r, 3.8, .56 if k < 14 else .66)] if k < 18 else []
        elif name[0] == "c" or name in ("t1", "t2"):
            f = .06 if name != "c1" else 0
            plan = ([(0, r, .9, .8), (1, r, .4, .56), (1.5, r, .9, .74), (2.5, r, .4, .56), (3, r, .4, .6), (3.5, r, .45, .74)] if not odd else [(0, r, .4, .6), (.5, r, .4, .72), (1, r, .9, .82), (2, r, .4, .62), (2.5, r + 12 if name != "c1" else r, .4, .6), (3, r, .4, .62), (3.5, lead, .45, .68)])
            plan = [(q, n, d, v + f) for q, n, d, v in plan]
        elif name == "bridge" and k >= 4:
            plan = [(0, r, 3.8, .5)]
        elif name == "out" and k in (0, 2):
            plan = [(0, r, 7, .56)]
        else:
            continue
        rows += [(at(bar, q) + .003, n, d * U, min(1, v)) for q, n, d, v in plan]
    y = keys.recorded("bass_electric", rows, N / SR, seed=2)
    return fx(y, bell(70, 2), bell(230, -2), bell(800, 2), shelf(2500, -3), comp(-24, 3.5, 12, 100))


def drums():
    """A kick on every beat once it starts, and the skip in it is his. Dry, close, a bit of a clatter."""
    rng = np.random.default_rng(9)
    kick, hits = np.zeros((N, 2), "f"), []

    def boom(bar, beat, v):
        put(kick, small_kit.thump(int(rng.integers(5)), round(min(1, v) * 8) / 8), at(bar, beat) + rng.normal(0, .0015), 20 * np.log10(max(.05, v)))

    def hit(bar, beat, name, v, late=0.0):
        hits.append((at(bar, beat) + late + rng.normal(0, .003), name, min(1, v * rng.uniform(.93, 1.06))))

    def hands(bar, beat, v, people=5):
        for j in range(people):
            hit(bar, beat, ("clap_group", "clap", "snap", "clap_group", "clap")[j % 5], v * rng.uniform(.75, 1), .004 + abs(rng.normal(0, .009)))

    def roll(bar, a, n, lo, hi, step=.25, what="tom"):
        for j in range(n):
            hit(bar, a + step * j, what, lo + (hi - lo) * j / max(1, n - 1))
    for bar in range(SCORE.total):
        name, k = section(bar)
        odd = k % 2
        full, late = name[0] == "c" or name in ("t1", "t2"), name in ("c2", "t2", "c3")
        if name == "intro" and k >= 6:
            if k >= 8:
                for q in (0, 1.5, 3.5) if not odd else (.5, 1, 2.5, 3.5):
                    boom(bar, q, .5)
        if name in ("v1", "v2"):
            two = name == "v2" and k >= 3
            if name == "v2" and k < 3:  # it was all going round, and now it is one drum and the moon
                for q, v in ((0, .85), (1.5, .55), (3.5, .6)) if not odd else ((.5, .5), (1, .8), (2.5, .5)):
                    boom(bar, q, v)
                hit(bar, 3, "rim", .5)
                continue
            if two and k == 5:
                hit(bar, 2, "rim", 1)
                hit(bar, 2.375, "rim", .9)
            for q, v in (((0, 1), (1, .55 if two else 0), (1.5, .6), (2, .9), (3, .55 if two else 0), (3.5, .66)) if not odd else ((0, .8), (.5, .55), (1, .9), (2, .9), (3, .55 if two else 0), (3.5, .6))):
                if v:
                    boom(bar, q, v * (.84 if not two else .94))
            for q in (1, 3):
                hit(bar, q, "rim", .7)
                hit(bar, q, "snap", .5, .004)
                if two or k >= 4:
                    hands(bar, q, .4 if not two else .5, 3)
            for q in range(16):
                if two or k >= 2 or q % 2 == 0:
                    hit(bar, q / 4, "shaker" if q % 4 < 2 else "shaker_up", (.5, .2, .56, .26)[q % 4])
            if k >= 2:
                for q in (.75, 1.25, 1.75, 2.75, 3.75):
                    hit(bar, q, "brush", .22 + (.06 if two else 0))
            if k == 9:
                roll(bar, 2.5, 6, .3, .5)
        if name in ("p1", "p2") and k < 4:
            boom(bar, 0, .8)
            boom(bar, 2, .6)
            if name == "p2" or k > 1:
                boom(bar, 1.5, .4)
            for q in (1, 3):
                hit(bar, q, "rim", .5)
            if name == "p2":
                for q in range(8):
                    hit(bar, q / 2, "tambourine", (.2, .3)[q % 2])
            if k == 3:
                roll(bar, 2, 8, .22, .5)
        if name in ("p1", "p2") and k == 4:
            boom(bar, 0, 1)
            hit(bar, 0, "mallet", .6)
        early = name == "c1" and k < 8 or name == "c3" and k < 8  # the beat is there, the noise is not
        if name == "c3" and (k < 4 or k >= 14):
            if 0 < k < 16:
                boom(bar, 0, .5 if k < 14 else .7)
                if k >= 14:
                    boom(bar, 2, .5)
        elif full:
            top = name == "c3" and k >= 12
            for q in range(4):
                boom(bar, q, (1 if q % 2 == 0 else .92) * (.84 if early else 1))
            for q, v in (((1.5, .62), (3.5, .7)) if not odd else ((.5, .66), (2.5, .5), (3.75, .4))):
                boom(bar, q, v * (.84 if early else 1))
            for q in (1, 3):
                if early:
                    hit(bar, q, "rim", .6)
                    hands(bar, q, .4 + .03 * (k % 8), 4)
                else:
                    hit(bar, q, "snare_low", .78 if late else .66, .003)
                    hit(bar, q, "snare", .4 if late else .3, .002)
                    if q == 3 or k % 4 > 1:
                        hands(bar, q, .7 if late else .6, 5)
                    hit(bar, q, "tambourine", .5 if late else .4, .006)
            if not early:
                for q, v in ((.75, .14), (2.25, .18), (2.75, .14)) if not odd else ((1.75, .18), (2.25, .14), (3.75, .2)):
                    hit(bar, q, "snare", v)
            for q in range(0, 16, 1 if k % 4 > 1 or name[0] == "t" else 2):  # two bars open, two bars busy
                hit(bar, q / 4, "shaker" if q % 4 < 2 else "shaker_up", (.6, .26, .62, .32)[q % 4])
            if late and not early:
                for q in (.5, 1.5, 2.5, 3.5):
                    hit(bar, q, "tambourine", .34)
                if name == "c3" or k % 4 in (2, 3):
                    for q, v in (((0, .4), (1.5, .46), (3.5, .5)) if not odd else ((.5, .46), (1, .55), (2.75, .3), (3.5, .36))):
                        hit(bar, q, "tom", v * (1.1 if top else 1))
            if k in (0, 8) and not (name == "c3" and k == 0) or top and k % 4 == 0:
                hit(bar, 0, "mallet", .7)
            if name[0] == "c" and k % 8 == 7:
                roll(bar, 2.5, 6, .3, .66)
            elif name[0] == "c" and k % 4 == 3 and not early:
                roll(bar, 3, 4, .3, .5)
            if name in ("t1", "t2") and k == 3:
                roll(bar, 2, 7, .3, .55)
        if name == "bridge" and 4 <= k < 11:
            boom(bar, 0, .55)
            if k < 8:
                hit(bar, 2, "rim", .35)
            else:
                boom(bar, 2, .4)
        if name == "out" and k < 1:
            for q in (0, 1.5, 3.5):
                boom(bar, q, .6)
            for q in (1, 3):
                hit(bar, q, "rim", .5)
    stems = small_kit.play(hits, N / SR, seed=31)
    zero = np.zeros((N, 2), "f")
    return dict(kick=fx(band(kick, 28, 7000), bell(50, 1.5), bell(260, -4, .8), bell(3000, 2), comp(-12, 2, 12, 80)), **{k: stems.get(k, zero) for k in ("snare", "shaker", "tambourine", "clap", "tom", "mallet", "rim", "brush")})


PLAYERS = dict(low0=lambda: low(0), low1=lambda: low(1), high0=lambda: high(0), high1=lambda: high(1), strumL=lambda: wrist(12), strumR=lambda: wrist(29),
               riff=riff, wood=wood, wall=wall, slide=slide, soft=soft, bass=bass, drums=drums)
