"""A parked car. Close, dry, and very low; the size comes from underneath and from the sides."""
import sys

import numpy as np

from soundings import SR
from soundings.measure import strongest
from soundings.rides import Rides, apply, finish, load, tame
from soundings.sound import band, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, ZOOP

at, S, U, TOTAL = SCORE.at, SCORE.S, SCORE.U, SCORE.total
DESK = Rides(SCORE)
WORN = ("glow", "pick")
TONE = dict(
    lead=lambda: fx(load("lead"), bell(240, -4, .7), bell(1000, 2.5, .8), bell(3000, 3.0), shelf(6500, 1.5)), sides=lambda: fx(load("sides"), bell(300, -2.5), bell(3200, 1.5)), over=lambda: band(load("over"), 350, 8000), chop=lambda: load("chop"),
    pick=lambda: fx(load("pick"), bell(260, -3), shelf(5000, -2)), glow=lambda: load("glow"),
    wall=lambda: np.stack([load("walll").mean(1), load("wallr").mean(1)], 1),
    dim=lambda: band(np.stack([load("chordl").mean(1), load("chordr").mean(1)], 1), 90, 620, 1),
    lit=lambda: fx(band(np.stack([load("chordl").mean(1), load("chordr").mean(1)], 1), 180, 6500), bell(480, -2), bell(2400, 2)),
    boom=lambda: load("boom"),
    kick=lambda: fx(band(load("kick"), 30, 6000), bell(62, 2), bell(270, -4), comp(-14, 2.4, 14, 90)),
    snare=lambda: fx(load("snare") * db(-2) + load("clap") * db(3), bell(190, 1.5), shelf(6500, -2), comp(-18, 3, 5, 95)),
    hat=lambda: tame(load("hat") * db(7), .1), ticks=lambda: load("ticks"), light=lambda: load("light"),
)


VOICES = ("lead", "sides", "over", "chop")
STOPS = ((S("v1"), -.75), (S("c1"), -2.0), (S("c2"), -2.0), (S("c3"), -2.0))
LEAN_ON = ("pick", "wall", "dim", "lit", "sides", "over")
UNDER = dict(lead=0, sides=-5, over=-13, chop=-8, pick=-6, glow=-1, wall=-8, dim=-4, lit=-4.5, boom=5, kick=7, snare=4, hat=-12, ticks=-8)
WHERE = dict(sides="c1", over="c2", chop="c3", pick="v2", glow="intro", wall="c2", dim="c1", lit="c1", boom="c1", kick="c1", snare="c1", hat="c2", ticks="c1")
PANS = dict(pick=.55)
HALL = dict(lead=.1, sides=.22, over=.5, chop=.3, pick=.25, glow=.4, wall=.2, dim=.05, lit=.22, back=.2, snare=.2, hat=.2, ticks=.15, light=.1)
NEAR = dict(lead=.3, sides=.2, chop=.3, pick=.4, snare=.45, hat=.5, ticks=.5, glow=.4, light=.4)


s, step, OFF = S, DESK.step, -60
RIDES = dict(
    lead=step((0, 0), (s("v1") - .1, 0), (s("p1") - .1, 2), (s("c1") - .2, 2), (s("v2") - .1, .5), (s("p2") - .1, 1.8), (s("c2") - .2, 2.6), (s("bridge") - .1, 1.4), (s("c3") - .2, 4.6), (s("c4") - .2, 4.9), (s("out"), 0)),
    sides=step((0, 0), (s("c1"), -2), (s("v2"), 0), (s("c2"), 0), (s("bridge"), 1), (s("c3"), 1), (s("c4"), 1.5)),
    boom=step((0, 0), (s("v1"), -5.5), (s("p1"), -6), (s("c1"), 0), (s("v2"), -4.5), (s("p2"), -5.5), (s("c2"), .4), (s("c3"), 1)),
    kick=step((0, -3), (s("v1"), -1.5), (s("p1"), -4), (s("c1"), 0), (s("v2"), -1), (s("p2"), -4), (s("c2"), .3), (s("bridge"), -5), (s("c3"), .8)),
    snare=step((0, 0), (s("v1"), 4), (s("c1"), 0), (s("v2"), 4), (s("c2"), .7), (s("c3"), 1.5)),
    dim=[(0, -3), (1, 0), (3, 2), (s("v1") - .1, 2), (s("v1"), -1), (s("v1", 4), .5), (s("p1") - .1, 1), (s("p1"), 1.5), (s("p1", 3), 4)] + step((0, 0), (s("c1"), 0), (s("v2"), .5), (s("p2"), 2.5), (s("c2"), 0), (s("bridge"), 2.5), (s("c3"), 0), (s("out"), 2))[2:],
    lit=[(0, OFF), (.4, -18), (1, -10), (2, -4), (3, 2), (3.75, 8), (s("v1") - .1, 8), (s("v1"), -24), (s("v1", 4), -18), (s("p1") - .1, -15), (s("p1"), -11), (s("p1", 2), -5), (s("p1", 3.5), 1), (s("c1"), 0), (s("v2") - .1, 0), (s("v2"), -12), (s("p2"), -8), (s("p2", 3.5), 2), (s("c2"), 1),
         (s("bridge") - .1, 1), (s("bridge"), -17), (s("bridge", 4), -10), (s("bridge", 7.4), 0), (s("c3"), 1.8), (s("c4"), 2.2), (s("out") - .1, 2.2), (s("out"), -6), (s("out", 2), -20), (TOTAL, OFF)],
    wall=step((0, OFF), (s("c2"), 0), (s("bridge"), OFF), (s("c3"), 1.5), (s("c4"), 2)),
    pick=step((0, 0), (s("v2"), 1), (s("c2"), -1), (s("c3"), -1)),
    ticks=step((0, 0), (s("v1"), 1), (s("c1"), 0), (s("v2"), 1), (s("c2"), 0), (s("bridge"), 2), (s("c3"), 1)),
    over=step((0, 0), (s("c3"), 1.5), (s("c4"), 2)),
)
# how big, how wide, how much of the squeezed copy, how much echo at the ends of her lines
SIZE = ((0, 3), (s("v1"), .4), (s("p1"), .4), (s("c1"), 0), (s("v2"), .8), (s("p2"), .4), (s("c2"), .8), (s("bridge"), .6), (s("c3"), 1.8), (s("c4"), 2.2), (s("out"), 1))
WIDE = ((0, .8), (s("v1"), .55), (s("p1"), .7), (s("c1"), .8), (s("v2"), .75), (s("p2"), .85), (s("c2"), 1.05), (s("bridge"), .9), (s("c3"), 1.25), (s("c4"), 1.35), (s("out"), .7))
LEAN = ((0, OFF), (s("p1"), -12), (s("c1"), -7), (s("v2"), -14), (s("p2"), -10), (s("c2"), -6), (s("bridge"), -14), (s("c3"), -5), (s("out"), OFF))
THROW = ((0, OFF), (s("v1"), -17), (s("p1"), -14), (s("c1"), -11), (s("v2"), -16), (s("p2"), -13), (s("c2"), -10), (s("bridge"), -13), (s("c3"), -9), (s("c4"), -8), (s("out"), -9))


def eighths():
    """The gate that turns long chords into a tick: quick to open, gone before the next one, leaning on the beat."""
    q = (DESK.clock - SCORE.lead) / (U / 2)
    ph = np.mod(q, 1) * U / 2
    lean = np.array([1, .62, .84, .66])[np.floor(q).astype(int) % 4]
    y = np.minimum(ph / .02, 1) * np.exp(-ph / .17) * lean * np.clip((U / 2 - ph) / .02, 0, 1)
    floor = np.interp(DESK.clock, *zip(*[(max(0, at(b)), v) for b, v in DESK.step((0, .3), (s("v1"), .12), (s("p1"), .2), (s("c1"), .4), (s("v2"), .14), (s("p2"), .22), (s("c2"), .45), (s("bridge"), .3), (s("c3"), .5), (s("out"), .3))]))
    return (floor + (1 - floor) * y).astype("f")


def build():
    x = DESK.tones(TONE, WORN)
    piece = lambda name, bar, beats: x[name][round(at(bar) * SR):round((at(bar) + beats * U) * SR)]
    vr = strongest(piece("lead", S("c1"), 28), .4)
    g = {}
    for k in x:
        base = vr * db(UNDER[k]) / max(1e-6, strongest(piece(k, S(WHERE[k]), 14 if WHERE[k] == "intro" else 28), .4)) if k in WHERE else 1.0
        g[k] = (db(DESK.ride(*RIDES[k])) if k in RIDES else DESK.ones()) * np.float32(base)
    gate = eighths()
    # Backwards chords, always short, always on the same beats.
    chord = {b: DESK.mixture(x, dict(lit=1, sides=.8), S("c2", b), vr, 3.2, .05) for b in range(4)}
    x["back"], g["back"] = np.zeros((SCORE.N, 2), "f"), DESK.ones()
    pull = lambda src, bar, beats, gain, pan=0.0, **k: DESK.backwards(x["back"], src, bar, beats, vr * db(gain), pan, **k)
    pull(chord[0], S("v1"), 3.2, -6, seconds=4.5)
    for sec, v in (("c1", -4), ("c2", -3), ("c3", -1.5)):
        pull(chord[0], S(sec), 1.9, v, seconds=3)
    for sec, v in (("c1", -8), ("c2", -6), ("c3", -5), ("c4", -4)):
        for half in range(2):
            for j, b in enumerate(ZOOP):
                bar = S(sec, half * 4 + int(b // 4))
                pull(chord[int(b // 4)], bar, .46, v, (-.75, .75)[j % 2], beat=b % 4, seconds=1.2, half=j % 2 == 1)
    for bar in (S("v2"), S("bridge"), S("bridge", 4)):
        pull(chord[2], bar, 1.4, -9, .3, seconds=2.4)
    for k in ("dim", "lit"):
        g[k] = g[k] * gate
    ends = [(at(bar, beat), at(bar) - .003) for bar, beat in STOPS]
    DESK.let_go(g, [(a - .035, a, z, z + .002) for a, z in ends], free=("lead", "back", "light"))
    return DESK.together(
        x, g, stops=STOPS, duck=dict(pick=1.5, lit=3, dim=3, wall=4, sides=1, over=1.5, back=1, boom=1.5), pans=PANS, hall=HALL, near=NEAR,
        lean_on=LEAN_ON, squeeze=(comp(-32, 6, 6, 130), bell(300, -3.5, .7)), lean=LEAN, smack=dict(snare=1, kick=.25), room_of=(5200, .9, .8, 4200),
        smacked=((0, -12), (S("v1"), -9), (S("c1"), 0), (S("v2"), -9), (S("c2"), 0), (S("bridge"), -10), (S("c3"), 0)), echo=THROW, also=dict(chop=.6), wide=WIDE, narrow=("boom", "kick", "lead", "light"), shut=("dim", "lit", "glow", "back"),
        off=(at(S("out", 3), 2) + .015, .03), left=.05, floor=0)


def master(x, goal=-12.4):
    apply(x, db(DESK.ride(*DESK.step(*SIZE))))
    return finish(x, goal, bell(300, -1), bell(2600, 1.2, .6), shelf(8000, 1), comp(-17, 1.6, 30, 170))


if __name__ == "__main__":
    mix = build()
    DESK.report(mix, DESK.print(SLUG, TITLE, mix, VOICES, master, "final" in sys.argv), VOICES)
