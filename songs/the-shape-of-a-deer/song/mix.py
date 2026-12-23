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

BUS = dict(drums=KIT | dict(kick=7, snare=6.5, hats=-6, over=-2), bass=dict(bass=0), guitars=dict(left=0, right=-1, lamps=0), four=dict(low=0, mid=0, top=-2), man=dict(man=0, reply=3), seat=dict(seat=-3, driver=-3), road=dict(wheels=5, tyres=-2, sings=-3, cooling=0, car=0, cabin=0), voice=dict(lead=0))
PLAN = dict(drums=dict(lock=(-7, -1), v1=3, pre1=4, c1=6, on1=4, v2=4, c2=6.5, clouds=7, dark=0, c3=7.5), bass=dict(lock=-3, v1=1, pre1=2, c1=4, on1=3, v2=2, c2=4, clouds=4, dark=0, c3=4),
            guitars=dict(v1=-5, pre1=-3, c1=1, on1=-1, v2=-3, c2=2, clouds=3, c3=3.5), four=dict(lock=(4, 6), v1=-6, pre1=-4, c1=1, v2=-5, c2=1.5, clouds=6, dark=-5, c3=3, brake=-2))
SING = dict(on1=2.2, v1=1.8, pre1=3, c1=4.5, v2=2.2, c2=4.7, dark=0, c3=5.4)
FADE = dict(away=(-6, -4))
TONE = dict(hats=lambda y: fx(y, shelf(6000, 5)), over=lambda y: fx(y, shelf(5000, 7)), air=lambda y: fx(y, shelf(5000, 4)), snare=lambda y: fx(y, shelf(4000, 5)), lamps=lambda y: fx(y, bell(330, -3), shelf(4000, 5)), left=lambda y: fx(y, bell(350, -4), shelf(3500, 6)), right=lambda y: fx(y, bell(350, -4), shelf(3500, 6)),
            bass=lambda y: fx(y, bell(260, -2), bell(1500, 3), shelf(3000, 3)), lead=lambda y: fx(y, bell(330, -2, .7), bell(2500, 2.5, .8), shelf(5500, 5)))


def gone_at(d, t, fall):
    return d.curve(np.interp(d.clock, [t, t + fall], [1, 0]))


def treat(x, d):
    skip = d.skip / 48000
    for k in ("low", "mid", "top"):
        if k in x:
            x[k] = stairwell.stairs(x[k], .5)
    if "reply" in x:
        x["reply"] = stairwell.stairs(x["reply"], .6)
    if "man" in x:
        lock = s.at(s.S("lock")) - skip
        far = d.curve(np.interp(d.clock, [lock - 5.2, lock - 2.2, lock - .1], [.1, .4, 1]))
        x["man"] = stairwell.stairs(x["man"] * far, .3, 1.5)
    # the road stands in the middle until the voices open; then there are sides
    lock = s.at(s.S("lock")) - skip
    for k in ("tyres", "sings", "wheels"):
        if k in x:
            narrow = d.curve(np.interp(d.clock, [lock - .02, lock + .05], [1, 0]))
            x[k] = x[k] * (1 - narrow) + x[k].mean(1, keepdims=True) * narrow
    # headlights off: everything high goes at once, and is all back on the first word of the last chorus
    a, b = s.at(s.S("dark")) - skip, s.at(s.S("c3")) - skip
    if a < d.clock[-1] and b > 0:
        off = d.curve(np.interp(d.clock, [a - .02, a + .25, b - .05, b], [0, 1, 1, 0]))
        for k in ("bass", *BUS["drums"]):
            if k in x:
                x[k] = x[k] * (1 - off) + band(x[k], 25, 520) * off
    # the brakes: the band and the driver are gone on the word, not after it
    for k in ("bass", "lead", *BUS["guitars"], *BUS["drums"]):
        if k in x:
            x[k] = x[k] * gone_at(d, FOOT - skip + .06, .1)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=USUAL["tone"] | TONE, yields=USUAL["yields"] | dict(low=3, mid=4, top=3), hall=USUAL["hall"] | dict(lead=.16), near=USUAL["near"], stops=STOPS, loud="c1", asis=("drums", "road"), crew=("four", "man"), treat=treat, throw=-17,
            duck=dict(bass=2.5), clear=dict(bass=5, four=1.5, guitars=2), sides=.25, wide_from=125, lifts=page.lifts(), wide=dict(low=4, mid=4))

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
