"""Levels against the singer, and the only build there is: how far away the town is. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.mixer import Desk
from soundings.world import distance
from soundings import SR
from soundings.sound import bell, fx, shelf, trim
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

TOWN = ("doors", "snares", "tenors", "basses", "cymbals", "tune", "low", "crowd")
BUS = dict(tap=dict(tap=0), whisper=dict(whispers=0), thump=dict(heel=0, knuckle=-2), nails=dict(nail=0), bass=dict(bass=0), hums=dict(hum=0),
           town=dict(doors=5, snares=1.5, tenors=-1, basses=6.5, cymbals=-11, tune=-1, low=-3, crowd=5), walk=dict(feet=0), breath=dict(breath=0), room=dict(bed=0, night=-10), words=dict(words=0), voice=dict(lead=0))
PLAN = dict(
    tap=dict(open=2, stay=1),
    whisper=dict(open=0, stay=0),
    words=dict(open=1, v1=1, c1=-2, v2=1, c2=-2, stairs=2, c3=0, hush=2, lean=2),  # the whisper is who she is; the voice under it only keeps the tune
    thump=dict(v1=0, c1=3, v2=1, c2=4, stairs=-3, c3=5, wall=10, lean=-2),
    nails=dict(v1=-13, c1=-12, v2=-13, c2=-12, c3=-14, lean=-14),
    bass=dict(v1=2, c1=3.5, v2=2.5, c2=4.5, stairs=0, c3=6.5, lean=0),
    hums=dict(v1=-9, stairs=-8),
    town=dict(open=(-3, -5), v1=(-9, -7), c1=(-6, -4), v2=(-4, -1), c2=(4, 6), stairs=(-8, -2), c3=(9.5, 11), wall=20, lean=-9),
    walk=dict(open=-12, v1=(-9, -6), c1=-5, v2=(-3, -2), c2=-1, stairs=-3, c3=3, wall=7, lean=-10),
    breath=dict(c3=-14, wall=-13, hush=-14, lean=-18, stay=-13.5),
    room=dict(open=(-26, -24), v1=-26, c1=-26, v2=-26, c2=-26, stairs=-24, c3=-26, wall=-24, hush=-24, lean=-25, stay=-26))
SING = dict(open=-4, v1=-3, c1=2.5, v2=-3, c2=5, stairs=-3, c3=8.5, hush=0, lean=0)
FADE = dict(open=-3, v1=-8, c1=-6, v2=-6.5, c2=-2.5, stairs=(-5, -7), c3=0, wall=0, hush=-5, lean=-6.5, stay=-4)
at = lambda name, bar=0, beat=0: s.at(s.S(name, bar), beat)
# Where they are. Nothing else in the song gets bigger.
WALK = [(0, "hill"), (at("v1", 5), "hill"), (at("v2", 1), "lane"), (at("v2", 6), "lane"), (at("c2") - .1, "street"), (at("c2", 7, 2), "street"), (at("stairs"), "garden"), (at("stairs", 1), "stairs"), (at("c3") - .02, "stairs"), (at("c3"), "room")]
SIDE = [(0, .5), (at("c1"), .4), (at("v2", 6), -.25), (at("c2"), 0), (at("c2", 7), 0), (at("stairs", 1), .4), (at("c3") - .3, .3), (at("c3"), 0)]


OUTSIDE = [w for w in WALK if w[0] < at("c2") - 1] + [(at("c2") - .1, "street"), (at("lean") - 1, "street"), (at("lean"), "lane")]  # the ones who sing never come in


def away(d, y, bus, walk=WALK):
    """The same thing from where they are now. Distance changes the tone; how loud it is was decided by the plan and stays."""
    skip = d.skip / SR
    far = distance.walk(y, [(t - skip, p) for t, p in walk], [(t - skip, v) for t, v in SIDE])
    times, gains = [], []
    for name in (k for k in d.order if k in d.plan[bus]):
        a, z = d.score.edges(name)
        i, j = round(a * SR), round(z * SR)
        times += [a - .02, z - .06]
        gains += [np.sqrt((y[i:j] ** 2).mean()) / (np.sqrt((far[i:j] ** 2).mean()) + 1e-9)] * 2
    return far * np.interp(np.arange(len(y)) / SR, times, gains).astype("f")[:, None]


broad = lambda y, k=2.2: (lambda m, s_: np.stack([m + k * s_, m - k * s_], 1))(y.mean(1), (y[:, 0] - y[:, 1]) / 2)  # the whole street, end to end


def treat(x, d):
    singing, town = x.pop("crowd"), sum(x.pop(k) for k in TOWN if k != "crowd")
    x["town"], d.bus["town"] = away(d, town, "town") + broad(away(d, singing, "town", OUTSIDE)), dict(town=0)
    x["feet"] = away(d, x["feet"], "walk")


TONE = dict(snares=lambda y: fx(y, bell(3400, -3, .8), shelf(6000, -3)), basses=lambda y: fx(y, bell(150, 5, .8), bell(48, -2, .9)), bass=lambda y: fx(y, bell(150, 5, .7)), tune=lambda y: fx(y, bell(480, -2, .8), bell(2600, 4, .7)), low=lambda y: fx(y, bell(170, 3, .8), bell(420, -2, .7), bell(1900, 3, .8)), crowd=lambda y: fx(y, bell(190, 3, .8), bell(760, -4, .7), bell(2400, 2, .7)), lead=lambda y: fx(y, bell(1150, -2.5, .9), bell(3000, 2, .8)))
DESK = Desk(s, BUS, PLAN, tone=TONE, sing=SING, fade=FADE, hall={}, near=dict(hum=.05), stops=STOPS, loud="c3", asis=(), crew=("words", "whisper"), treat=treat, throw=None, goal=-11,
            yields=dict(tune=6, snares=2, low=5, tenors=2, hum=5), sides=.3, duck=dict(bass=2))

if __name__ == "__main__":
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""  # soundings mix pre..chorus
    with ThreadPoolExecutor(2) as c:
        full = c.submit(lambda: DESK.master(DESK.total()))
        bare = c.submit(lambda: DESK.master(DESK.total(DESK.voices))) if "final" in sys.argv else None
        last = round((at('stay', 5, 4) + 2.2 - DESK.skip / SR) * SR)  # they have breathed out; nothing after it
        y = trim(full.result()[:last], .001, .6)
        DESK.export(SLUG + part, y, TITLE)
        if bare:
            DESK.export(SLUG + "-band-only" + part, bare.result(), TITLE + " (band only)")
    if not part:
        DESK.note_form()
    DESK.report(y)
