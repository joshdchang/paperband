"""Levels, section by section, in dB against the singer, and what happens once."""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import moves  # noqa: F401
from soundings.desk import Desk
from soundings.players import stairwell
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import band, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import FOOT, SCORE as s, SHEET as page, STILL, STOPS

BUS = dict(drums=KIT | dict(clap=KIT["clap"] - 11, kick=7, snare=7.5, hats=-6, over=-2), bass=dict(bass=0), guitars=dict(left=0, right=-1, cry=.8), lights=dict(night=0, lamps=-3), corner=dict(corner=0), four=dict(low=0, mid=0, top=0), crowd=dict(everybody=0), man=dict(man=0), seat=dict(seat=-3, driver=-3), road=dict(wheels=5, tyres=-2, sings=-3, cooling=0, car=0, cabin=0, plate=0, window=0, engine=0), voice=dict(lead=0))
PLAN = dict(drums=dict(lock=2, v1=3, pre1=4, c1=6, on1=4, v2=4, c2=6.5, clouds=(5.5, 8), c3=8), bass=dict(lock=2, v1=1, pre1=2, c1=4, on1=2, v2=2, c2=4, clouds=4, c3=5),
            guitars=dict(pre1=-4, c1=1, on1=-4, v2=-5, c2=1, clouds=(0, 5), c3=1), lights=dict(c1=-2, c2=-1.5, clouds=(-6, 2), c3=3), crowd=dict(clouds=(-7, 0), c3=5), corner=dict(away=0, lock=1, v1=-3, pre1=-4, on1=-3, v2=-5), four=dict(v1=-3, pre1=-4, c1=.5, v2=-5, c2=1, clouds=(3, 5), c3=5, brake=-2))
SING = dict(away=2, on1=2.2, v1=3.2, pre1=4, c1=6.6, v2=4.2, c2=6.7, dark=2.5, c3=7.8)
FADE = {}
TONE = dict(hats=lambda y: fx(y, shelf(6000, 5)), over=lambda y: fx(y, shelf(5000, 7)), air=lambda y: fx(y, shelf(5000, 4)), snare=lambda y: fx(y, shelf(4000, 5)), lamps=lambda y: fx(y, bell(330, -3), shelf(4000, 5)), left=lambda y: fx(y, bell(350, -4), shelf(3500, 6)), right=lambda y: fx(y, bell(350, -4), shelf(3500, 6)),
            bass=lambda y: fx(y, bell(260, -2), bell(1500, 3), shelf(3000, 3)), clap=lambda y: fx(y, shelf(3500, -6)), lead=lambda y: fx(y, bell(1100, -1.5, .9)))


def gone_at(d, t, fall):
    return d.curve(np.interp(d.clock, [t, t + fall], [1, 0]))


def treat(x, d):
    skip = d.skip / 48000
    for k in ("low", "mid", "top"):
        if k in x:
            x[k] = stairwell.stairs(x[k], .5)
    if "man" in x:
        far = d.curve(np.interp(d.clock, [s.lead + 4.6 - skip, s.lead + 6.4 - skip], [.8, 1]))
        y = x["man"] * far
        # over the bass's D his own F two notes up would grind at the bottom: there he is only his voice, without the floor under it
        for a, b in ((s.S("v1"), s.S("c1")), (s.S("on1"), s.S("c2"))):
            a, b = s.at(a) - skip, s.at(b) - skip
            thin = d.curve(np.interp(d.clock, [a - .05, a, b - .05, b], [0, 1, 1, 0]))
            y = y * (1 - thin) + band(y, 125, 2800) * thin
        # lights off: it is only a road, until he is asked whose the lamp is
        ask, go = s.at(s.S("dark", 6), 2) - skip, s.at(s.S("dark", 11)) - skip
        here = d.curve(np.interp(d.clock, [s.at(s.S("dark")) - skip - .2, s.at(s.S("dark")) - skip - .1, ask - .1, ask, go - .1, go, s.at(s.S("c3")) - skip - .2, s.at(s.S("c3")) - skip - .1], [1, 0, 0, .8, .8, 0, 0, 1]))
        y = y * here
        # beside you in the verses, on the stairs when it opens
        room_ = d.curve(np.interp(d.clock, [s.at(s.S(k)) - skip + o for k in ("c1", "on1", "c2") for o in (-.05, 0)], [.15, 1, 1, .15, .15, 1]))
        x["man"] = y + (stairwell.stairs(y, .3, 1.5) - y) * room_
    # the road starts in the middle and is all round you by the time there are four of them
    lock = s.at(s.S("lock")) - skip
    for k in ("tyres", "sings", "wheels"):
        if k in x:
            narrow = d.curve(np.interp(d.clock, [s.lead + 1.5 - skip, lock], [1, 0]))
            x[k] = x[k] * (1 - narrow) + x[k].mean(1, keepdims=True) * narrow
    # headlights off: the whole band is gone between two words, and all of it is back on the first word of the last chorus
    a = s.at(s.S("dark")) - skip
    if 0 < a < d.clock[-1]:
        gone = d.curve(np.interp(d.clock, [a - .01, a + .09, s.at(s.S("c3")) - skip - .3, s.at(s.S("c3")) - skip - .2], [1, 0, 0, 1]))
        for k in ("bass", "everybody", "low", "mid", "top", *BUS["guitars"], *BUS["lights"], *BUS["drums"]):
            if k in x:
                x[k] = x[k] * gone
    # the brakes: the band and the driver are gone on the word, not after it
    for k in ("bass", "lead", "everybody", *BUS["guitars"], *BUS["lights"], *BUS["drums"]):
        if k in x:
            x[k] = x[k] * gone_at(d, FOOT - skip + .06, .1)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=USUAL["tone"] | TONE, yields=USUAL["yields"] | dict(low=4.5, mid=5.5, top=4.5, everybody=4, night=4, corner=2, tyres=2.5, sings=3, window=3), hall=USUAL["hall"] | dict(lead=.035), near=USUAL["near"], stops=STOPS, loud="c1", asis=("drums", "road"), crew=("corner", "four", "crowd", "man"), treat=treat, throw=-30,
            duck=dict(bass=2.5), clear=dict(bass=5, four=1.5, guitars=2, lights=2, crowd=1), sides=.25, wide_from=125, lifts=page.lifts(), wide=dict(low=4, mid=4))

if __name__ == "__main__":
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""
    with ThreadPoolExecutor(2) as c:
        full = c.submit(lambda: DESK.master(DESK.total()))
        bare = c.submit(lambda: DESK.master(DESK.total(DESK.voices))) if "final" in sys.argv else None
        y = full.result()
        DESK.export(SLUG + part, y, TITLE)
        if bare:
            DESK.export(SLUG + "-band-only" + part, bare.result(), TITLE + " (band only)")
    if not part:
        DESK.note_form()
    DESK.report(y)
