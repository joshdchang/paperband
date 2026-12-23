"""Levels against the singer, and the only build there is: how far away the town is. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.desk import Desk
from soundings.players import distance
from soundings.sound import SR, bell, fx, trim
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

TOWN = ("snares", "tenors", "basses", "cymbals", "tune", "low", "feet", "crowd")
BUS = dict(tap=dict(tap=0), whisper=dict(whispers=0), thump=dict(heel=0, knuckle=-2), nails=dict(nail=0), bass=dict(bass=0), hums=dict(hum=0), other=dict(other=0), harmony=dict(high=0), after=dict(joiners=0),
           town=dict(snares=4, tenors=-1, basses=5, cymbals=-6, tune=-1.5, low=-3.5, feet=-6, crowd=0), breath=dict(breath=0), room=dict(bed=0, night=-10), air=dict(air=0), voice=dict(lead=0))
PLAN = dict(
    tap=dict(open=2, stay=1),
    whisper=dict(open=0, stay=0),
    thump=dict(v1=-1, c1=3, v2=0, c2=3, stairs=-5, c3=3, c4=3),
    nails=dict(v1=-15, c1=-13, v2=-15, c2=-13, c3=-12, c4=-12),
    bass=dict(v1=1, c1=3, v2=1, c2=3.5, stairs=0, c3=4, c4=4),
    hums=dict(v1=-8, stairs=-7),
    other=dict(v1=-9),
    air=dict(open=-13, v1=-14, c1=-14, v2=-14, c2=-14, stairs=-12),
    harmony=dict(c1=-7, c2=-5, c3=-3, c4=-3),
    after=dict(v1=-10, v2=-10, stairs=-11),
    town=dict(open=(-1, -7), v1=(-13, -9), c1=(-7, -6), v2=(-5, -3), c2=(1, 3), stairs=(-8, -3), c3=8, c4=(8.5, 9.5)),
    breath=dict(stay=-7),
    room=dict(open=(-26, -24), v1=-26, c1=-26, v2=-26, c2=-26, stairs=-24, stay=-26))
SING = dict(open=0, v1=1, c1=3, v2=1.5, c2=4, stairs=.5, c3=6, c4=6.5)
FADE = dict(open=-1, v1=-4, c1=-2.5, v2=-3, c2=-1.2, stairs=(-4, -6), c3=0, c4=0, stay=-1)
at = lambda name, bar=0, beat=0: s.at(s.S(name, bar), beat)
# Where they are. Nothing else in the song gets bigger.
WALK = [(0, "hill"), (at("v1", 0), "hill"), (at("v1", 2), "valley"), (at("v1", 4), "valley"), (at("c1", 3), "hill"), (at("v2", 0), "hill"), (at("v2", 4), "lane"), (at("v2", 7), "lane"), (at("c2", 1), "street"), (at("c2", 6), "street"), (at("stairs") - .25, "garden"), (at("stairs"), "stairs"), (at("c3") - .02, "stairs"), (at("c3"), "room")]
SIDE = [(0, .55), (at("c1"), .45), (at("v2", 6), -.25), (at("c2", 6), -.1), (at("stairs"), .4), (at("c3") - .3, .3), (at("c3"), 0)]


def treat(x, d):
    skip = d.skip / SR
    town = sum(x[k] for k in TOWN if k in x)
    for k in TOWN:
        x.pop(k, None)
    names = [k for k in d.order if k in d.plan["town"]]
    y = distance.walk(town, [(t - skip, p) for t, p in WALK], [(t - skip, v) for t, v in SIDE])
    times, gains = [], []
    for name in names:  # distance changes the tone; how loud it is was decided above
        a, z = d.score.edges(name)
        i, j = round(a * SR), round(z * SR)
        times += [a, z - .05]
        gains += [np.sqrt((town[i:j] ** 2).mean()) / (np.sqrt((y[i:j] ** 2).mean()) + 1e-9)] * 2
    y = y * np.interp(np.arange(len(y)) / SR, times, gains).astype("f")[:, None]
    x["town"], d.bus["town"] = y, dict(town=0)


TONE = dict(tune=lambda y: fx(y, bell(480, -4.5, .8), bell(2600, 4, .7)), low=lambda y: fx(y, bell(420, -4.5, .7), bell(1900, 3, .8)), lead=lambda y: fx(y, bell(1150, -2.5, .9), bell(3000, 2, .8)))
DESK = Desk(s, BUS, PLAN, tone=TONE, sing=SING, fade=FADE, hall=dict(high=.02, joiners=.05), near=dict(high=.03, hum=.05), stops=STOPS, loud="c4", asis=(), crew=("harmony", "after", "whisper"), treat=treat, throw=None, goal=-13,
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
