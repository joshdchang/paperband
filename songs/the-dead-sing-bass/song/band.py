"""Who the players are. What they play is on the page, song.txt."""
import numpy as np

from soundings.instruments import drummer
from soundings.instruments import breakbeat, floor
from soundings.instruments.square import seats, side
from soundings import SR
from soundings.sound import band, bell, comp, fx, put, room, shelf, silence, trim
from .score import DOWN, HIGH, ONE, SCORE as s, SHAPE, SHEET as page  # noqa: F401

CAPO = 1
# two bars, played once at 138 and heard at 170. The first is plain; in the second the last snare comes a sixteenth late twice over, and that is the one people remember
PLAYED = dict(kick="9.....7...8.....|9.6.......7.....", snare="....9..2.2..9..3|.2..9..2.3.2..9.", hat_half="6...4.3.5...4..3|5...4.3.5.2.3...")
SNARE = dict(cloth=.6, weight=8)  # damped, with its body forward: first of four in a blind listen to the drop, "weighty, cracking, carries well"
BREAK = dict(ring=(1612, 1188, 6135, 3220)) | SNARE
# who sits where, from the middle, facing the tenors: trebles left, altos behind, and nobody on the right
SIDES = dict(treble=dict(who=("treble", "alto", "girl", "gran"), n=5, pan=-.6, wide=.3, seed=3, down=(0,)), alto=dict(who=("alto", "high", "treble", "gran", "tenor"), n=5, pan=-.05, wide=.6, seed=5, size=1.03, down=(0,)), tenor=dict(who=("tenor", "rough", "alto", "uncle", "high", "treble"), n=8, pan=.1, wide=.38, seed=7, down=(-12, -12, 0, -12, -12, 0)))


def hits(name):
    return [(s.at(e.bar, e.beat), int(e.what) / 9) for e in page.events(name)]


def bench(name):
    """The first two times there is no break to hide in, and more of them, and they are frighteningly ready: everybody on the note at once. After that they are people."""
    how = SIDES[name]
    rows, z = page.sings(name, HIGH), s.at(s.S("break")) - .1
    y, wet = side(s, [r for r in rows if r[0][0] >= z], seats(**how | dict(loose=1.7)), name=name)
    y1, wet1 = side(s, [r for r in rows if r[0][0] < z], seats(**how | dict(n=how["n"] + 3, wide=how["wide"] * 1.25, seed=how["seed"] + 50, loose=.6)), name=name, walls=-3, rt=1.5)
    return y + y1, wet + wet1


def square():
    """Three sides, and the room they are in."""
    got = {k: bench(k) for k in SIDES}
    return {k: v[0] for k, v in got.items()} | {"walls": sum(v[1] for v in got.values())}


def keyer():
    """One man gives the note, low and sure, to people who have been doing this for fifty years."""
    y, wet = side(s, page.sings("keyer", ONE), seats("uncle", 1, .12, 0, seed=2, size=1.08, down=(-12,), loose=.3, roam=.6), name="keyer", bright=0, walls=-6, rt=1.5)
    return y + wet


def bass_side():
    """The side nobody has heard: many, soft, near. Three pairs stay on her first note when the rest go up, so that it is an open fifth and plainly more than one man. They go up as one, and hold it as one long breath each; the ones who run short come back on a closed mouth, where you can't hear them start. Every start in here
    that could be heard made it "several fellows trying to get a phrase started"."""
    (a, p, d, *_), (b, q, e, *_) = page.sings("basses", ONE)[0]
    y, rng = silence(s.N), np.random.default_rng(77)
    for i in range(10):
        long = e * (1 if i < 2 else rng.uniform(.5, .97))
        row = [(a, p, d, "la", 0), (b, p if i in (1, 4, 7) else q, long, "la", 0)]
        near, wet = side(s, [row], seats(("deep", "uncle", "tenor")[i % 3], 2, .4, .55, seed=60 + i, size=1.04, down=(-12, -12), loose=.8, roam=1.6), name="basses", bright=0, walls=-9, rt=1.5)
        y += (near + wet) / 3
        if i > 5:  # back in, under the others
            t = b + long * rng.uniform(.5, .62)
            near, wet = side(s, [[(t, q, b + e - t, "ooh", 0)]], seats(("deep", "uncle"), 2, .42, .45, seed=80 + i, size=1.04, down=(-12, -12), loose=.35, roam=1.3), name="basses", bright=-3, walls=-9, rt=1.5)
            soft = np.interp(np.arange(s.N) / SR, [t - .1, t + .5], [0, 1]).astype("f")[:, None]
            y += (near + wet) * soft / 4
    end = b + e
    fade = np.interp(np.arange(s.N) / SR, [end - 1.5, end], [1, 0]).astype("f")[:, None]  # out of breath, not cut
    return fx(y * fade, shelf(1800, -4), bell(170, 2, .8), bell(90, -3, 1.))


def dead():
    """The bass side when it is not empty: a crowd of them, under the boards and all round, never in a chair. The one who sits down at the end is somebody else."""
    y, wet = side(s, page.sings("dead", HIGH), seats(("deep", "uncle", "rough", "tenor", "deep", "uncle"), 12, .5, .5, seed=31, size=1.05, down=(-24, -12, -12, -12, -24, -12), loose=2.4), name="dead", bright=5, walls=-3)
    return fx(y + wet, bell(180, 3, .8))


def early():
    """One man, on the right, who can't wait. He is why she says it. When she says there is nobody at the window he is an arm's length away, and hardly singing."""
    rows, (a, z) = page.sings("early", HIGH), s.edges("window")
    who = seats("uncle", 1, .5, 0, seed=41, size=1.03, down=(-12,), loose=.5)
    y, wet = side(s, [r for r in rows if not a <= r[0][0] < z], who, name="early", bright=5, walls=-5)
    by, hall = side(s, [[(*n[:4], 0) for n in r] for r in rows if a <= r[0][0] < z], seats("uncle", 1, .62, 0, seed=43, size=1.05, down=(-12,), loose=.4), name="early", vol=-21, bright=-2, walls=-19)
    return y + wet + fx(by + hall, bell(150, 5, .8), shelf(6000, 3))


def lows():
    """The sub's own tune, sung an octave over it by people you can't quite find. It is hardly there at first and more there every chorus."""
    rows, now, end = [], [], None
    for b, q, p, d, v in page.notes("sub", 44 - DOWN):
        t = s.at(b, q)
        if now and t - end > .05:
            rows.append(now)
            now = []
        now.append((t, p, d * s.U, "ooh", 2))
        end = t + d * s.U
    y, wet = side(s, rows + [now], seats("deep", 3, 0, .5, seed=13, size=1.06), bright=-3)
    return fx(y + 1.2 * wet, bell(700, -4), bell(2500, -4))


def stab():
    """One chord of the square, taken once and played like a sampler: the lower it goes the slower and bigger they get."""
    one = silence(round(1.4 * SR))

    class T:
        N = len(one)
    for who, p, pan, seed in (("treble", 72, -.4, 21), ("treble", 77, .4, 22), ("tenor", 65, .1, 23), ("tenor", 60, -.2, 24), ("tenor", 53, 0, 25)):
        y, wet = side(T, [[(.1, p - DOWN + 12, .5, "la", 2)]], seats(who, 4, pan, .4, seed=seed), bright=8)
        one = one + y + .8 * wet
    one = fx(band(one, 190, 8000), comp(-24, 5, 2, 80))[round(.045 * SR):]
    one = np.tanh(one * 2.2 / np.abs(one).max()).astype("f") * .3
    out = silence(s.N)
    for e in page.events("stab"):
        r = 2 ** ((s.chord(e.bar)[0] + DOWN - 29 - (12 if s.chord(e.bar)[0] + DOWN > 35 else 0)) / 12)
        k = np.arange(0, len(one) - 1, r)
        y = np.stack([np.interp(k, np.arange(len(one)), c) for c in one.T], 1).astype("f")
        y = trim(y[: round(.34 * SR)], .002, .12)
        t, v = s.at(e.bar, e.beat), int(e.what) / 9
        for i in range(4):  # and it goes off round the walls, three sixteenths at a time
            put(out, band(y, 190 + 120 * i, 8000 * .62 ** i) if i else y, t + i * .75 * s.U, 20 * np.log10(v) - 7.5 * i, 0 if not i else .6 * (-1) ** i)
    return out


def brk():
    """The break, and under its big strokes one clean kick and one clean snare, so that it lands as well as rattles."""
    src = breakbeat.source(PLAYED, **BREAK)
    got = drummer.play(breakbeat.heard(s, page, "brk", src), s.N / SR, 3, note=62, tone=205, long=.09, room=.3, **SNARE)
    return dict(brk=breakbeat.chop(s, page, "brk", src), kick=got["kick"][: s.N], snare=(got["snare"] + .5 * got["air"])[: s.N])


def cellar():
    """The same break, played by whoever is under the floor: the boards keep the top of it, and it comes up through the whole room."""
    y = breakbeat.chop(s, page, "under", breakbeat.source(PLAYED, **BREAK))
    y = band(y, 45, 650)
    return fx(y * 2.2 + 1.5 * room(y, .9, .5, 1000)[: s.N], bell(70, 4, .9), comp(-26, 3, 6, 120))


def sub():
    return floor.sub(s, page.notes("sub", 44 - DOWN, .9))


def feet():
    return floor.feet(s, hits("feet"))


def below():
    return floor.below(s, hits("below"))


PLAYERS = dict(square=square, keyer=keyer, bass_side=bass_side, lows=lows, dead=dead, early=early, cellar=cellar, stab=stab, brk=brk, sub=sub, feet=feet, below=below)
