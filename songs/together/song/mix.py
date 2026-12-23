"""How loud each of them is, and which side of a wall. soundings mix [final]."""
import sys

import numpy as np

from soundings import moves  # noqa: F401
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import band, bell, db, fx, room, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8, snare=8, over=-3), people=dict(floor=0), bass=dict(bass=0), upright=dict(upright=0), piano=dict(piano=0), harp=dict(harp=0), squeeze=dict(squeeze=0), reeds=dict(reeds=0), horns=dict(horns=0), glow=dict(glow=0),
           guitars=dict(fingers=-2, strum=0), lead=dict(lead=0), howl=dict(howl=0), crowd=dict(crowd=0), fan=dict(fan=0, switch=-3))
# dB, all against one another; (start, end) moves through the section. Not named: silent there.
PLAN = dict(drums=dict(lift1=(-11, -7), c1=5, v2=1, lift2=(-3, 2), c2=6, c3=7, home=5),
            people=dict(lift1=(-14, -11), c1=-6, v2=-8, c2=-6, c3=-5),
            bass=dict(c3=4, home=3), upright=dict(lift1=-2, c1=2, v2=-1, lift2=0, c2=2.5),
            piano=dict(shaft=-3, open=0, v1=-3, lift1=-6, c1=-2, v2=-3, lift2=-4, c2=-2, alone=0, spin=0, hum=-7, c3=-2, home=-3),
            harp=dict(open=-7, v1=(-6, -4), c1=-1, v2=-4, c2=-1, spin=-5, c3=0, home=-11),
            squeeze=dict(v1=-11, lift1=(-3, -1), c1=1, lift2=(-2, 1), c2=2, c3=2.5, home=0),
            reeds=dict(lift1=(-14, -6), lift2=(-13, -5), alone=(-16, -13), spin=-7),
            horns=dict(c1=0, v2=0, lift2=(-6, -1), c2=1, c3=1, home=1), glow=dict(c3=-6),
            guitars=dict(v1=-5, lift1=-6, c1=-4, v2=-5, lift2=-6, c2=-3, c3=-3),
            lead=dict(hum=1, c3=4.5, home=0), howl=dict(hum=(-8, -1)), crowd=dict(c3=1.5),
            fan=dict(shaft=-1, open=-6, spin=(-14, 0), hum=2, c3=-6, home=0))
FADE = {}
TONE = dict(piano=lambda y: fx(y, bell(330, -2, .7)), strum=lambda y: fx(y, bell(300, -5, .7), shelf(5000, 2)), squeeze=lambda y: fx(y, bell(420, -2, .8), bell(2600, 1.5)), horns=lambda y: fx(y, bell(300, -2)), glow=lambda y: band(y, 250, 9000), over=lambda y: fx(y, shelf(5000, 4)), hats=lambda y: fx(y, shelf(6000, 3)))


def wall(y):
    """The same thing in the next room: what a wall lets through, and the corridor."""
    y = band(y, 110, 750) + .16 * band(y, 750, 2200)
    y = y.mean(1, keepdims=True).repeat(2, 1)
    return y + .7 * room(y, 1.1, .6, 1800)


def opens(d, x, k, way):
    """way: [(second, how far open his door is)]."""
    if k in x:
        t = [a - d.skip / 48000 for a, _ in way]
        g = d.curve(np.interp(d.clock, t, [v for _, v in way]))
        x[k] = x[k] * g + 1.7 * wall(x[k]) * (1 - g)


def treat(x, d):
    S, at = s.S, s.at
    gone = [(at(S("alone")), 1), (at(S("alone", 4)), 0)]
    home = [(at(S("home"), 1), 1), (at(S("home"), 3), 0)]
    his = [at(S("c3", 12)) - .3, at(S("c3", 12)), at(S("c3", 15)) - .4, at(S("c3", 15))]  # the bars where the tune is his: the people under it are a floor and not a second singer
    for k, much in dict(crowd=-9, squeeze=4, harp=4).items():
        if k in x:
            x[k] = x[k] * db(d.curve(np.interp(d.clock, [t - d.skip / 48000 for t in his], [0, much, much, much if much > 0 else 0])))
    if "crowd" in x:  # a choir behind a guitar tells people what to feel: far off, until the tune is his
        x["crowd"] = x["crowd"] * db(d.curve(np.interp(d.clock, [t - d.skip / 48000 for t in (at(S("c3", 11), 2), at(S("c3", 12)))], [-12, 0])))
    # his hole is a hole: feet, bass and him. With the band playing on through it four listeners in a row asked for the small voice that was already there
    hole = [t - d.skip / 48000 for t in (at(S("c3", 8)) - .05, at(S("c3", 8)) + .05, at(S("c3", 9), 2.4), at(S("c3", 9), 3))]
    for k, much in dict(crowd=-40, horns=-40, strum=-40, floor=-40, squeeze=-40, piano=-12, snare=-40, clap=-40, toms=-40, air=-20, over=-6, kick=-3, bass=-3).items():
        if k in x:
            x[k] = x[k] * db(d.curve(np.interp(d.clock, hole, [0, much, much, 0])))
    if "harp" in x:
        x["harp"] = x["harp"] * db(d.curve(np.interp(d.clock, [t - d.skip / 48000 for t in (at(S("c3", 8)) - .3, at(S("c3", 8)), at(S("c3", 9), 3), at(S("c3", 10)))], [0, 7, 9, 0])))
    opens(d, x, "harp", [(at(S("v1")), 0), (at(S("v1", 4)), .15), (at(S("lift1")), .45), (at(S("c1")), 1), *gone, *home[1:]])
    opens(d, x, "squeeze", [(at(S("v1", 4)), 0), (at(S("lift1")), .6), (at(S("lift1", 2)), 1), *home])
    opens(d, x, "horns", [(at(S("c1")), .5), (at(S("c1", 4)), 1), *home])
    opens(d, x, "floor", [(at(S("lift1")), .3), (at(S("c1")), 1)])


DESK = Desk(s, BUS, PLAN, fade=FADE, tone=TONE, yields={}, hall=dict(piano=.12, harp=.2, squeeze=.12, horns=.16, lead=.12, crowd=.2, strum=.06, snare=.05, reeds=.12), near=USUAL["near"] | dict(piano=.12, upright=.08), stops=STOPS, loud="c3", asis=("drums", "fan"), treat=treat, throw=None,
            pan=dict(harp=-.3, squeeze=.28, horns=.1, fingers=-.35, howl=.15), duck=dict(bass=3, upright=2, guitars=1, glow=2, fan=3), clear=dict(bass=4, squeeze=2, horns=2, guitars=3, glow=3, fan=3, crowd=1.5), wide_from=140, lifts=page.lifts(), wide=dict(strum=5, glow=5, piano=2, crowd=3), goal=-10.5)

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
