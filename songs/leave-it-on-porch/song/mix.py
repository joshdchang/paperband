"""Everybody in the same room, with the microphones left where they were."""
import sys

import numpy as np

from soundings import SR
from soundings.measure import strongest
from soundings.rides import Rides, apply, finish, load
from soundings.sound import band, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, ZOOP

at, S, U, TOTAL = SCORE.at, SCORE.S, SCORE.U, SCORE.total
DESK = Rides(SCORE)
WORN = ("slide",)
TONE = dict(
    lead=lambda: fx(load("lead"), bell(240, -2.5, .7), bell(1000, 1.5, .8), bell(3000, 2), shelf(6500, 1)), sides=lambda: fx(load("sides"), bell(300, -2.5), bell(3200, 1)), over=lambda: band(load("over"), 350, 8000),
    low=lambda: fx(load("low0") + load("low1"), bell(230, -3, .8), shelf(5000, 1.5)), high=lambda: fx(load("high0") + load("high1"), bell(300, -2), shelf(4000, 1)), other=lambda: fx(band(load("other"), 130, 12000), bell(260, -3)),
    piano=lambda: fx(load("piano"), bell(260, -3, .8), bell(2500, 1.5)), vibes=lambda: load("vibes"), pad=lambda: fx(load("pad"), bell(260, -3.5, .7)), strings=lambda: fx(load("strings"), bell(420, -1.5), bell(2200, 1)), cello=lambda: fx(load("cello"), bell(280, -2.5, .8), bell(1400, 1.5)),
    slide=lambda: load("slide"), bass=lambda: load("bass"),
    kick=lambda: fx(band(load("kick"), 30, 6000), bell(62, 1.5), bell(270, -3), comp(-14, 2.2, 14, 90)), snare=lambda: fx(load("snare") + load("clap") * db(-3), bell(190, 1.5), comp(-18, 2.5, 8, 95)),
    hat=lambda: load("hat"), shaker=lambda: load("shaker"), tambourine=lambda: load("tambourine"), brush=lambda: fx(load("brush") + load("rim"), comp(-24, 2, 8, 90)), tom=lambda: load("tom"), mallet=lambda: load("mallet"), light=lambda: load("light"),
)


VOICES = ("lead", "sides", "over")
STOPS = ((S("c1"), -1.0), (S("c2"), -1.0), (S("c3"), -.75))
LEAN_ON = ("low", "high", "other", "piano", "strings", "pad", "cello", "sides", "over")
UNDER = dict(lead=0, sides=-6, over=-12, low=-6, high=-10, other=-9, piano=-7, vibes=-13, pad=-12, strings=-7, cello=-7, slide=-11, bass=0, kick=4, snare=1, hat=-16, shaker=-16, tambourine=-12, brush=-7, tom=-4, mallet=-3)
WHERE = dict(sides="c1", over="c2", low="c1", high="v2", other="c1", piano="c1", vibes="v2", pad="v2", strings="c1", cello="c1", slide="c2", bass="c1", kick="c1", snare="c1", hat="c1", shaker="c1", tambourine="c1", brush="v2", tom="c1", mallet="c1")
PANS = dict(low=-.4, other=.52, high=.58, piano=.12, vibes=-.34)
HALL = dict(lead=.17, sides=.25, over=.5, low=.16, high=.3, other=.25, piano=.24, vibes=.5, pad=.3, strings=.34, cello=.32, slide=.45, snare=.24, brush=.22, hat=.14, shaker=.12, tambourine=.22, tom=.25, mallet=.2, kick=.04, light=.2)
NEAR = dict(lead=.28, sides=.25, low=.35, high=.35, other=.35, piano=.35, cello=.3, strings=.25, bass=.08, kick=.12, snare=.45, brush=.5, hat=.5, shaker=.5, tambourine=.45, tom=.3, light=.4)


s, step, OFF = S, DESK.step, -60
RIDES = dict(
    lead=step((0, 0), (s("v1") - .1, 3.6), (s("p1") - .1, 4.4), (s("c1") - .2, 4.4), (s("v2") - .1, 4), (s("p2") - .1, 4.5), (s("c2") - .2, 5), (s("bridge") - .1, 5.6), (s("c3") - .2, 6), (s("c4") - .2, 6.2), (s("out"), 3)),
    sides=step((0, 0), (s("c1"), -1), (s("c2"), 0), (s("bridge"), 0), (s("c3"), 1), (s("c4"), 1.5)),
    low=step((0, 2.5), (s("v1"), 1.5), (s("c1"), 0), (s("v2"), 1), (s("c2"), .5), (s("bridge"), 2), (s("c3"), .8), (s("out"), 1.5)),
    high=step((0, 0), (s("p1"), 0), (s("c1"), 0), (s("bridge"), 0), (s("c3"), 1)),
    other=step((0, 0), (s("c1"), -1), (s("c2"), 0), (s("c3"), 1)),
    piano=step((0, 2.5), (s("v1"), 1), (s("p1"), .5), (s("c1"), 0), (s("v2"), .5), (s("bridge"), 2), (s("c3"), .8), (s("out"), 1.5)),
    pad=[(0, -14), (.6, -8), (2, -1), (3, 1.5), (s("v1"), 0), (s("p1"), 1), (s("p1", 3), 3), (s("c1") - .1, 3), (s("c1"), -3), (s("v2"), 0), (s("p2"), 1), (s("p2", 3), 3), (s("c2") - .1, 3), (s("c2"), -3), (s("bridge"), 2), (s("bridge", 7), 4), (s("c3"), -3), (s("out"), 2), (TOTAL, 0)],
    strings=step((0, -1.5), (s("c2"), -.7), (s("c3"), .3), (s("c4"), .8)),
    cello=step((0, 1), (s("v1"), 1), (s("c1"), 0), (s("v2"), 1), (s("c2"), 0), (s("bridge"), 1.5), (s("c3"), 0), (s("out"), 1)),
    kick=step((0, 0), (s("v1"), -1), (s("c1"), 0), (s("v2"), -.5), (s("c2"), .3), (s("bridge"), -2), (s("c3"), .8)),
    shaker=step((0, -1), (s("v1"), .5), (s("c1"), 0), (s("v2"), .5), (s("c2"), 0), (s("bridge"), 0), (s("c3"), .5)),
    bass=step((0, -3), (s("v1"), -2), (s("c1"), 0), (s("v2"), -1.5), (s("c2"), .3), (s("bridge"), -2), (s("c3"), .8), (s("out"), -2)),
)
# how big, how wide, how much of the squeezed copy, how much echo at the ends of her lines
SIZE = ((0, 2), (s("v1"), 1), (s("p1"), 1), (s("c1"), 0), (s("v2"), 1), (s("p2"), .9), (s("c2"), .5), (s("bridge"), 1.8), (s("c3"), 1), (s("c4"), 1.3), (s("out"), 1.6))
WIDE = ((0, .95), (s("v1"), .9), (s("p1"), .95), (s("c1"), 1), (s("v2"), .95), (s("p2"), 1), (s("c2"), 1.08), (s("bridge"), 1), (s("c3"), 1.15), (s("c4"), 1.2), (s("out"), .95))
LEAN = ((0, -14), (s("v1"), -12), (s("p1"), -11), (s("c1"), -8), (s("v2"), -11), (s("p2"), -10), (s("c2"), -7), (s("bridge"), -11), (s("c3"), -6), (s("out"), -14))
THROW = ((0, OFF), (s("v1"), -19), (s("p1"), -17), (s("c1"), -15), (s("v2"), -19), (s("p2"), -16), (s("c2"), -14), (s("bridge"), -15), (s("c3"), -13), (s("c4"), -12), (s("out"), -11))


def build():
    x = DESK.tones(TONE, WORN)
    piece = lambda name, bar, beats: x[name][round(at(bar) * SR):round((at(bar) + beats * U) * SR)]
    vr = strongest(piece("lead", S("c1"), 28), .4)
    g = {}
    for k in x:
        base = vr * db(UNDER[k]) / max(1e-6, strongest(piece(k, S(WHERE[k]), 14 if WHERE[k] == "intro" else 28), .4)) if k in WHERE else 1.0
        g[k] = (db(DESK.ride(*RIDES[k])) if k in RIDES else DESK.ones()) * np.float32(base)

    # Backwards chords, always short, always on the same beats.
    chord = {b: DESK.mixture(x, dict(low=1, piano=.7, strings=.8, high=.6), S("c2", b), vr, 3.2, .05) for b in range(4)}
    x["back"], g["back"] = np.zeros((SCORE.N, 2), "f"), DESK.ones()
    pull = lambda src, bar, beats, gain, pan=0.0, **k: DESK.backwards(x["back"], src, bar, beats, vr * db(gain), pan, **k)
    pull(chord[2], S("v1"), 2.6, -10, seconds=4)
    for sec, v in (("c1", -6), ("c2", -5), ("c3", -4)):
        pull(chord[0], S(sec), 2.4, v, seconds=3.5)
    for sec, v in (("c1", -12), ("c2", -10), ("c3", -9), ("c4", -8)):
        for half in range(2):
            for j, b in enumerate(ZOOP):
                bar = S(sec, half * 4 + int(b // 4))
                pull(chord[int(b // 4)], bar, .46, v, (-.75, .75)[j % 2], beat=b % 4, seconds=1.2, half=j % 2 == 1)
    for bar in (S("v2"), S("bridge"), S("bridge", 4)):
        pull(chord[2], bar, 1.8, -11, .3, seconds=2.8)
    ends = [(at(bar, beat), at(bar) - .003) for bar, beat in STOPS]
    DESK.let_go(g, [(a - .09, a, z, z + .002) for a, z in ends], free=("lead", "back", "light"))
    return DESK.together(
        x, g, stops=STOPS, duck=dict(low=.6, other=1, pad=1.5, strings=1.5, piano=.7, bass=1.5, back=1), pans=PANS, hall=HALL, near=NEAR,
        lean_on=LEAN_ON, squeeze=(comp(-32, 5, 10, 160), bell(280, -2, .7)), lean=LEAN, smack=dict(snare=1, brush=.7, tom=.4, kick=.2), room_of=(5600, .8, .7, 4600),
        smacked=((0, -8), (S("v1"), -5), (S("c1"), -5), (S("v2"), -5), (S("c2"), -5), (S("bridge"), -7), (S("c3"), -4)), echo=THROW, also={}, wide=WIDE, narrow=("bass", "kick", "lead", "light"), shut=("pad", "cello", "back"),
        off=(at(S("out", 3), 3) + .015, .28), left=.5, floor=.3)


def master(x, goal=-12.4):
    apply(x, db(DESK.ride(*DESK.step(*SIZE))))
    return finish(x, goal, bell(290, -1.6, .7), bell(2600, 1.2, .6), shelf(8000, 2.8), comp(-17, 1.6, 30, 170))


if __name__ == "__main__":
    mix = build()
    DESK.report(mix, DESK.print(SLUG, TITLE, mix, VOICES, master, "final" in sys.argv), VOICES)
