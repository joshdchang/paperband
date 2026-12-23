"""Drum parts that last: what a drummer plays for four minutes of one song, not one bar of it many times.

    from soundings.instruments.grooves import groove, both
    p.drums(s, groove("motorik", s, 4, 68), kit="live", loose=.35, own=.3)
    p.drums(s, both(page.drums(), groove("headlong", s, 24, 40, seed=2)), kit="live", push=7)

    motorik    straight eighths on the hat, the foot on every one of them that the snare leaves free, no hurry and no fills to speak of. What changes is small and slow: the hat opens a
               little for sixteen bars, a cymbal marks the thirty-second, the snare answers itself once
    headlong   everything leaning forward: a foot that trips over itself, a wash instead of a hat, a fill every fourth bar and a big one every eighth, half time when it can't go on
    chopped    a break with air in it and a left hand that never stops, to play as it is or to cut up with instruments/breakbeat.py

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
