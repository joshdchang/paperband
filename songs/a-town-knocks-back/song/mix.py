"""Levels against the singer, and the only build there is: how far away the town is. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.desk import Desk
from soundings.players import distance
from soundings.sound import SR, bell, fx, trim
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

TOWN = ("snares", "tenors", "basses", "cymbals", "tune", "low", "crowd")
BUS = dict(tap=dict(tap=0), whisper=dict(whispers=0), thump=dict(heel=0, knuckle=-2), nails=dict(nail=0), bass=dict(bass=0), hums=dict(hum=0), other=dict(other=0), harmony=dict(high=0),
           town=dict(snares=3, tenors=-1, basses=6.5, cymbals=-7.5, tune=-1.5, low=-2, crowd=-2.5), walk=dict(feet=0), breath=dict(breath=0), room=dict(bed=0, night=-10), words=dict(words=0), voice=dict(lead=0))
PLAN = dict(
    tap=dict(open=2, stay=1),
    whisper=dict(open=0, stay=0),
    words=dict(open=-2, v1=-2, c1=-6, v2=-2, c2=-5.5, stairs=0, c3=-2, hush=0, lean=-1),  # the whisper that goes with the voice
    thump=dict(v1=0, c1=3, v2=1, c2=4, stairs=-3, c3=8, wall=9, lean=-2),
    nails=dict(v1=-13, c1=-12, v2=-13, c2=-12, c3=-14, lean=-14),
    bass=dict(v1=2, c1=3.5, v2=2.5, c2=4.5, stairs=0, c3=7.5, lean=0),
    hums=dict(v1=-9, stairs=-8),
    other=dict(v1=-18),
    harmony=dict(c1=-8, c2=-5, c3=-2),
    town=dict(open=(-3, -5), v1=(-9, -7), c1=(-6, -4), v2=(-4, -1), c2=(4, 6), stairs=(-8, -2), c3=(10, 11.5), wall=18, lean=-9),
    walk=dict(open=-12, v1=(-9, -6), c1=-5, v2=(-3, -2), c2=-1, stairs=-3, c3=3, wall=7, lean=-10),
    breath=dict(c3=-9, wall=-7, hush=-9, lean=-12, stay=-7),
    room=dict(open=(-26, -24), v1=-26, c1=-26, v2=-26, c2=-26, stairs=-24, c3=-26, wall=-24, hush=-24, lean=-25, stay=-26))
SING = dict(open=0, v1=1, c1=2.5, v2=1.5, c2=4, stairs=.5, c3=8.5, hush=0, lean=0)
FADE = dict(open=-3, v1=-8, c1=-6, v2=-6.5, c2=-2.5, stairs=(-5, -7), c3=0, wall=0, hush=-5, lean=-5, stay=-4)
at = lambda name, bar=0, beat=0: s.at(s.S(name, bar), beat)
# Where they are. Nothing else in the song gets bigger.
WALK = [(0, "hill"), (at("v1", 5), "hill"), (at("v2", 1), "lane"), (at("v2", 6), "lane"), (at("c2") - .1, "street"), (at("c2", 7, 2), "street"), (at("stairs"), "garden"), (at("stairs", 1), "stairs"), (at("c3") - .02, "stairs"), (at("c3"), "room")]
SIDE = [(0, .5), (at("c1"), .4), (at("v2", 6), -.25), (at("c2"), 0), (at("c2", 7), 0), (at("stairs", 1), .4), (at("c3") - .3, .3), (at("c3"), 0)]


def away(d, y, bus):
    """The same thing from where they are now. Distance changes the tone; how loud it is was decided by the plan and stays."""
    skip = d.skip / SR
    far = distance.walk(y, [(t - skip, p) for t, p in WALK], [(t - skip, v) for t, v in SIDE])
    times, gains = [], []
    for name in (k for k in d.order if k in d.plan[bus]):
        a, z = d.score.edges(name)
        i, j = round(a * SR), round(z * SR)
        times += [a - .02, z - .06]
        gains += [np.sqrt((y[i:j] ** 2).mean()) / (np.sqrt((far[i:j] ** 2).mean()) + 1e-9)] * 2
    return far * np.interp(np.arange(len(y)) / SR, times, gains).astype("f")[:, None]


def treat(x, d):
    town = sum(x.pop(k) for k in TOWN)
    x["town"], d.bus["town"] = away(d, town, "town"), dict(town=0)
    x["feet"] = away(d, x["feet"], "walk")


TONE = dict(tune=lambda y: fx(y, bell(480, -4.5, .8), bell(2600, 4, .7)), low=lambda y: fx(y, bell(420, -4.5, .7), bell(1900, 3, .8)), lead=lambda y: fx(y, bell(1150, -2.5, .9), bell(3000, 2, .8)))
DESK = Desk(s, BUS, PLAN, tone=TONE, sing=SING, fade=FADE, hall=dict(high=.02), near=dict(high=.03, hum=.05), stops=STOPS, loud="c3", asis=(), crew=("harmony", "words", "whisper"), treat=treat, throw=None, goal=-11,
            yields=dict(tune=6, snares=2, low=5, tenors=2, hum=5), sides=.3, duck=dict(bass=2), wide=dict(high=3))

if __name__ == "__main__":
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""  # soundings mix pre..chorus
    with ThreadPoolExecutor(2) as c:
        full = c.submit(lambda: DESK.master(DESK.total()))
        bare = c.submit(lambda: DESK.master(DESK.total(DESK.voices))) if "final" in sys.argv else None
        last = round((at('stay', 5, 3) - DESK.skip / SR) * SR)  # they have breathed out; nothing after it
        y = trim(full.result()[:last], .001, .6)
        DESK.export(SLUG + part, y, TITLE)
        if bare:
            DESK.export(SLUG + "-band-only" + part, bare.result(), TITLE + " (band only)")
    if not part:
        DESK.note_form()
    DESK.report(y)
