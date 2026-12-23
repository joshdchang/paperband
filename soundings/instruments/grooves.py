"""Drum parts that last: what a drummer plays for four minutes of one song, not one bar of it many times.

    from soundings.instruments.grooves import groove, both
    p.drums(s, groove("motorik", s, 4, 68), kit="live", loose=.35, own=.3)
    p.drums(s, both(page.drums(), groove("headlong", s, 24, 40, seed=2)), kit="live", push=7)

    motorik    straight eighths on the hat, the foot on every one of them that the snare leaves free, no hurry and no fills to speak of. What changes is small and slow: the hat opens a
               little for sixteen bars, a cymbal marks the thirty-second, the snare answers itself once
    headlong   everything leaning forward: a foot that trips over itself, a wash instead of a hat, a fill every fourth bar and a big one every eighth, half time when it can't go on
    chopped    a break with air in it and a left hand that never stops, to play as it is or to cut up with instruments/breakbeat.py

and parts with a shape, that go somewhere and stop on purpose: `shaped(name, s, sections)`, and `holes(name, sections)` for where everybody else has to stop too

    racing     a big fast song: verse | lift | chorus | last. The foot goes away in the lift, everything stops for a breath, and the second half of the chorus goes up a gear
    gathering  a minute of holding back: verse | drop. One figure from the first bar, one more thing let go every quarter of the way, the foot let loose at the end

`hard` is 0-1, or a function of the bar for one that grows. Each says in `HANDS` how the player at the live kit should sit."""
import numpy as np

HANDS = dict(motorik=dict(loose=.35, ghosts=.1, own=.25), headlong=dict(loose=.8, ghosts=0, own=.3, push=7), chopped=dict(loose=.9, ghosts=.9, own=.7, push=-5, room=.7, long=.12))
SPOT = {"x": .78, "X": .95, "o": .52, "-": .3, ",": .17}


def rows(bar):
    """One line for each drum -> [(sixteenth, drum, how hard)]"""
    return [(q, k, SPOT[c]) for k, row in bar.items() for q, c in enumerate(row) if c in SPOT]


def motorik(i, n, rng):
    far = (i // 16) % 4  # sixteen bars is as often as anything may change
    got = rows(dict(kick="x.o...x.x.o...x." if i % 2 == 0 or rng.uniform() < .6 else "x.o...x.x.x...o.", snare="....x.......x...", hat="x.-.x.o.x.-.x.o."))
    if far in (2, 3):
        got = [(q, "hat_loose" if k == "hat" and q % 4 == 0 else k, v) for q, k, v in got]
    if i % 32 == 0 and i:
        got = [g for g in got if (g[0], g[1]) != (0, "hat")] + [(0, "crash" if i % 64 else "crash2", .6)]
    if i % 16 == 15:
        got += [(14, "snare", .42), (15, "snare", .3)] if rng.uniform() < .6 else [(10, "snare", .4)]
    elif i % 8 == 7:
        got = [g for g in got if g[:2] != (14, "hat") and g[:2] != (14, "hat_loose")] + [(14, "hat_half", .55)]
    wave = 1 + .13 * np.cos(2 * np.pi * np.arange(17) / 16) + .06 * np.sin(2 * np.pi * (i % 4 + np.arange(17) / 16) / 4)  # the right arm leans into the one and comes off it, and leans more as four bars go by
    return [(q, k, v * wave[q] if k.startswith("hat") else v) for q, k, v in got]


def headlong(i, n, rng):
    top = "ride" if (i // 8) % 2 else "crash2"
    foot = ("x..x..x...x..x..", "x..x..x.x..x..x.", "x.xx..x...x.x...", "x..x..x...xx..x.")[int(rng.integers(4))]
    got = rows(dict(kick=foot, snare="....X.......X..."))
    lean = 1 + .14 * np.sin(2 * np.pi * (i % 4) / 4 - .8) + rng.normal(0, .05, 16)  # the arm comes up over four bars and drops again
    got += [(q, top, (.76 if q % 8 == 0 else .5) * lean[q]) for q in range(0, 16, 4)]
    if top == "ride":
        got += [(q, "ride", .34 * lean[q]) for q in range(2, 16, 4)]
    if i % 4 == 2 and top == "ride":  # a bar to stand still in, so that the fill is worth something
        got = [g for g in got if g[1] != "kick" or g[0] in (0, 6, 10)]
    if i % 8 == 0:
        got += [(0, "crash", .92)]
    if i % 8 == 7:  # the big one, with the foot under it
        fill = ("xx-xxx-xxx-xxxxX", "x-xxx-xxx-xxXXXX", "x.xxx.xxx.xxxxXX")[int(rng.integers(3))]
        way = ["snare"] * 5 + ["tom1"] * 4 + ["tom2"] * 3 + ["floor"] * 4
        got = [g for g in got if g[1] == "kick" and g[0] % 4 == 0 or g[0] == 0] + [(q, way[q], SPOT[c] * (.5 + .5 * q / 15)) for q, c in enumerate(fill) if c in SPOT]  # two hands climbing: it starts at half and arrives
    elif i % 4 == 3:
        got = [g for g in got if g[0] < 10] + [(q, k, v) for q, k, v in ((10, "snare", .42), (11, "snare", .5), (12, "snare", .85), (14, "tom2", .7), (15, "floor", .85))]
    return got


def chopped(i, n, rng):
    ways = (dict(kick="x.....o...x.....", snare="....X..-.,..X..-", hat="x.o.x.o.x.o.x.o."),
            dict(kick="x..o......xo....", snare="....X..,.-..X.,.", hat="x.o.x.o.x.o.x.o."),
            dict(kick="x.o.......x..o..", snare="....X.,-.,....X.", hat="x.o.x.o.x.x.o.o."),
            dict(kick="x.......o.x.....", snare="....X..-.-.-..x.", hat="x.o.x.o.x.o.x..."))
    got = [(q, k, v * (1.12 - .1 * (q % 4 == 2) - .16 * (q > 8) + rng.normal(0, .07)) if k == "hat" else v) for q, k, v in rows(ways[i % 4])]
    if i % 4 in (1, 3):
        got = [g for g in got if g[:2] != (14, "hat")] + [(14, "hat_half" if i % 4 == 1 else "hat_open", float(rng.uniform(.28, .48)))]
    return got


PARTS = dict(motorik=motorik, headlong=headlong, chopped=chopped)


def groove(name, s, first=0, last=None, seed=1, hard=1.0, end=True):
    """play(bar, H, X) for ensemble.drums, silent outside bars first to last. end: a cymbal and the foot on the bar after the last one."""
    last = s.total if last is None else last

    def play(bar, H, X):
        if end and bar == last and bar < s.total:
            H(0, "kick", .9)
            H(0, "crash", .85)
        if not first <= bar < last:
            return
        much = hard(bar) if callable(hard) else hard
        for q, k, v in PARTS[name](bar - first, last - first, np.random.default_rng([seed, bar, len(name)])):
            if q / 4 < s.meter(bar):
                H(q / 4, k, min(1.0, v * much))
    return play


def both(*plays):
    """Several pages on one kit."""
    def play(bar, H, X):
        for one in plays:
            one(bar, H, X)
    return play


# parts with a shape: one figure of two bars, held on to, and what changes only changes when the song does
#
# On the records measured (Wildest Dreams, Feels Like, War) the feet and the backbeat play the same two bars for eight or sixteen at a time, a question and an answer. A listener called four feet
# picked at random "fidgeting". So nothing here is drawn by lot but how hard and how late: what a drummer decides is what to leave out before the chorus, and when to change hands.

def racing(kind, i, n, rng, hook):
    """Fast and wide: four on the floor, the hat opening between the feet, everybody's rhythm in the last bar.   verse | lift | chorus | last (a chorus with the arm on the crash)"""
    odd, end, got, extra = i % 2, i == n - 1, [], []
    if kind == "verse":
        got = rows(dict(kick="x...x.o...x.x..." if odd else "x...x...x...x...", snare="....x.......x...", hat="-.o.-.o.-.o.-.o."))
        got = [(q, k, v * (1.15 if k == "kick" else .78)) for q, k, v in got]
        extra = [(12, "tambourine", .5)] * odd
        late = .004
    elif kind == "lift":  # the foot goes, and is missed
        up = (i + np.arange(16) / 16) / n
        got = [(q, "floor", .3 + .5 * up[q]) for q in range(0, 16, 2)] + [(q, "snare", (.2 + .62 * up[q]) * (1 if q % 4 == 0 else .72)) for q in range(0, 16, 2 if i < n // 2 else 1) if i >= n // 4]
        extra = [(q, "tambourine", (.12 + .34 * up[q]) * (1 if q % 4 == 2 else .6)) for q in range(0, 16, 2)]
        if end:  # and then nobody: what is left is two strokes and the breath before the one
            got = [g for g in got if g[0] < 8] + [(8, "kick", .9), (8, "snare", .95), (14, "snare", .7), (15, "snare", .85)]
            extra = []
        late = 0.
    else:
        gear = i % 8 > 3  # the second half goes up one: the foot runs with the bass, the arm goes from the hat to the crash, the backbeat stays where it was and gets hands on it
        got = rows(dict(kick=("X..XX.X.X.XXX.X." if odd else "X..XX.X.X..XX...") if gear else "X...X.xX..X.X..." if odd else "X...X...X...X...", snare="....X.......X..."))
        if kind == "last" or gear:
            got += [(q, "crash2" if q % 8 else "crash", .62 if q % 8 else .72) for q in (0, 4, 8, 12) if q or i % 8]
        else:
            got += [(q, "hat_open", .56 + .08 * (q == 14)) for q in (2, 6, 10, 14)] + [(q, "hat", .32) for q in (0, 4, 8, 12)]
        if i % 8 == 3 and not end:  # a catch: the arm stops in the air, and the foot alone runs up to the next one
            got = [g for g in got if g[0] < 8] + [(8, "kick", .95), (8, "snare", .9), (13, "kick", .8), (14, "kick", .95), (15, "snare", .8)]
        if i % 8 == 0:
            got += [(0, "crash", .95)]
        extra = [(q, "tambourine", v * (.6 if i < 4 else .74)) for q, v in enumerate(SHAKEN) if q < 8 or i % 8 != 3]
        if gear and not end:
            extra += [(4, "clap", .9), (12, "clap", .95)]
        if i % 8 == 7 and not end:  # everybody leans over the bar line together
            got = [g for g in got if g[0] < 14] + [(14, "kick", .85), (14, "snare", .8), (14, "crash2", .6)]
        if end:  # the tune's own rhythm, going down the drums
            at = [q for q, c in enumerate(hook) if c != "."]
            way = ["snare", "snare", "tom1", "tom2", "floor"]
            got = [(q, "kick", .8) for q in (0, 4, 8, 12)] + [(q, way[min(4, 5 * j // len(at))], .6 + .35 * j / len(at)) for j, q in enumerate(at)] + [(q, "floor", .6 + .3 * j / len(at)) for j, q in enumerate(at) if j > len(at) // 2]
            extra = []
        late = -.005
    return got, extra, late


SHAKEN = (.30, .12, .24, .14, .78, .13, .26, .16, .32, .11, .25, .14, .84, .15, .28, .20)  # the palm on two and four, the rest is the way there and back


def gathering(kind, i, n, rng, hook):
    """A minute of holding back. One figure from the first bar to the last; a quarter of the way at a time somebody lets one more thing go.   verse (as long as it lasts) | drop (a bar or two of almost nothing)"""
    odd, x = i % 2, i / max(1, n - 1)
    if kind == "drop":
        return ([(0, "kick", .7), (0, "crash2", .3)] if i == 0 else []) + ([(q, "foot", .4) for q in (4, 12)]) + ([(12, "snare", .5), (14, "snare", .7), (15, "snare", .8)] if i == n - 1 else []), [], 0.
    step, turn = min(3, int(4 * i / n)), (i + 1) * 4 // n != i * 4 // n and i < n - 1  # turn: the last bar before something is added
    hard = .5 + .4 * x
    got = [(q, "kick", v * (hard + .1)) for q, v in ([(0, 1), (6, .72), (10, .85)] + [(14, .6)] * (odd and step > 1))]
    got += [(q, "rim" if step < 2 else "snare", hard * (.95 if step < 2 else 1.02 if step < 3 else 1.12)) for q in ((12,) if step == 0 else (4, 12))]
    if step < 3:
        got += [(q, "hat", hard * (.34 if q % 4 else (.58, .4, .5, .44)[q // 4])) for q in range(0, 16, 4 if step == 0 else 2)]
    elif i * 4 // n != max(0, i - 2) * 4 // n:  # what it was all holding back: two bars of the figure it began with, by the whole weight of the body, and air round it
        got = [(0, "kick", 1.), (6, "kick", .85), (10, "kick", .95), (12, "snare", 1.), (12, "floor", .8)] + [(0, "crash", .9)] * (i * 4 // n != (i - 1) * 4 // n) + [(q, "foot", .5) for q in (4, 8)]
    elif i < n - 2:  # and then what it was all holding back: the same figure, wide open, and nothing clever
        got = [(q, k, v) for q, k, v in got if k != "kick"] + [(q, "kick", v) for q, v in ([(0, 1.), (3, .85), (6, 1.), (8, .75), (10, 1.), (11, .85), (14, .95)] if odd else [(0, 1.), (3, .85), (6, .95), (10, 1.), (13, .85)])] + [(q, "ride", .62 if q % 4 == 0 else .4) for q in range(0, 16, 2)] + [(0, "crash2", .55)] * (not odd)
    else:  # two bars of floor tom, climbing, are the way out of it
        got += [(q, "floor", (.5 + .4 * (q / 16 + i + 2 - n) / 2) * (1 if q % 4 == 0 else .8)) for q in range(0, 16, 2)]
    if step == 2 and x > .62:  # the figure from the first bar comes back with the body behind it, and pushes the door open
        got = [(q, k, min(1, v * 1.35) if k == "kick" else v) for q, k, v in got] + [(q, "floor", .5 + .3 * (x - .62) / .13) for q in (6, 10)]
    if turn:  # ghosts are only for saying that something is coming
        got += [(7, "snare", .16), (9, "snare", .2), (15, "snare", .3)]
        got = [g for g in got if g[:2] != (14, "hat")] + [(14, "hat_half", .5 * hard + .2)] * (step < 3)
    extra = [(q, "shaker", (.34 if q % 4 == 2 else .2) * (.7 + .4 * x)) for q in range(0, 16, 2)] * (step in (1, 2)) + [(q, "tambourine", .2 + .25 * x) for q in ((12,) if step == 2 else (4, 12))] * (step > 1)
    return got, extra, .009 - .009 * x  # far behind to begin with, and on it by the end


SHAPES = dict(racing=racing, gathering=gathering)


def holes(name, sections):
    """[(bar, from beat, to beat)] where the part stops dead. It only lands if the bass and the guitars stop too."""
    got = []
    for kind, a, z in sections:
        n = z - a
        if name == "racing" and kind == "lift":
            got.append((z - 1, 2.25, 4))
        if name == "racing" and kind in ("chorus", "last"):
            got += [(a + i, 2.25, 4) for i in range(3, n - 1, 8)]
        if name == "gathering" and kind == "drop":
            got.append((a, 1, 4 * n))
    return got


def shaped(name, s, sections, seed=1, hook="x..x..x.x.x.x...", end=True):
    """play(bar, H, X) for ensemble.drums. sections: [(kind, first bar, bar after the last)]. hook: the tune's rhythm in sixteenths, for the one fill that is this song's own.
        p.drums(s, shaped("racing", s, [("verse", 0, 8), ("lift", 8, 12), ("chorus", 12, 28)], hook="x..x..x.x......."), kit="live", loose=.4, ghosts=0)"""
    stop = max(z for _, _, z in sections)

    def play(bar, H, X):
        if end and bar == stop and bar < s.total:
            H(0, "kick", .9)
            H(0, "crash", .85)
        for kind, a, z in sections:
            if a <= bar < z:
                got, extra, late = SHAPES[name](kind, bar - a, z - a, np.random.default_rng([seed, bar]), hook)
                for hit, rows_ in ((H, got), (X, extra)):
                    for q, k, v in rows_:
                        if q / 4 < s.meter(bar):
                            hit(q / 4, k, min(1.0, float(v)), late)
    return play
