"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.sound import bell, fx, shelf
from soundings.desk import Desk
from . import SLUG, TITLE

HUM = "hum" in sys.argv  # soundings mix hum: the one without words, to sing over
from .band import MISSED
from .score import SCORE as s, STOPS

BUS = dict(hands=dict(clap=4, own=10, body=8), door=dict(kick=0), floor=dict(bass=0), grain=dict(grain=0), small=dict(spoon=0), teeth=dict(teeth=0), air=dict(drawer=0, house=0),
           sister=dict(other=0), back=dict(answer=0), crowd=dict(crowd=0), choir=dict(choir=0), wood=dict(table=0), far=dict(far=5), many=dict(many=4), voice={"hummed" if HUM else "lead": 0})
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    hands=dict(open=(3, 6), fall=-1, v1=-1, c1=3, v2=0, c2=4, who=-4, v3=2, c3=4, c4=(3, 4), miss=4),
    door=dict(v1=3, c1=6, v2=4.5, c2=7, who=2, v3=6, c3=8, c4=8.5),
    floor=dict(fall=10.5, v1=5, c1=7, v2=7, c2=7.5, who=4, v3=6.5, c3=8, c4=9.5),
    grain=dict(fall=-2, v1=-9, c1=-2, v2=-7, c2=0, who=-10, v3=-3, c3=1, c4=(-2, -3)),
    small=dict(c1=-13, c2=-12, v3=-13, c3=-11, c4=-10),
    teeth=dict(v2=-9),
    back=dict(miss=-4),
    sister=dict(c2=0, who=-1, v3=0, c3=0, c4=(6, 1)),
    crowd=dict(c2=-3, c3=-2, c4=0), choir=dict(open=(-12, 5), c1=-3, v2=(-7, -4), c2=-1, c3=1, c4=(5, 7.5)), wood=dict(c3=-6, c4=(-3, -7)), far=dict(c4=-6), many=dict(c3=-5, c4=(-1.5, -1.5)))
SING = dict(v1=2.5, c1=5, v2=3, c2=5.2, who=1, v3=5, c3=7.5, c4=10.5, miss=-2.5)
FADE = dict(open=-1, v1=-1.5, c1=-1.8, v2=-1, c2=-1.3, v3=-1, c3=-.6, c4=1)


def treat(x, d):
    """Nothing rings through the miss. Everything stops, everywhere, in the same hundredth of a second."""
    x["choir"] = x["choir"] * d.curve(np.interp(d.clock, [MISSED - .01, MISSED + .006, s.at(s.S("fall")), s.at(s.S("fall")) + .1], [1, 0, 0, 1]))
    if "v3" in d.score.form:  # "your hand goes through" is the line it all turns on: her sister is under it, not over it, until the "don't you" she has alone
        a, z = (d.score.at(s.S("v3") + 6, 3.4), d.score.at(s.S("v3") + 7, 2.9))
        x["other"] = x["other"] * d.curve(np.interp(d.clock, [a - .05, a, z - .05, z], [1, .4, .4, 1]))
    if "miss" in d.score.form:
        t = d.score.at(s.S("miss"), 0)
        for k in x:
            if k not in ("clap", "own", "body", "house"):
                x[k] = x[k] * d.curve(np.interp(d.clock, [t - .012, t + .004, t + 1.5, t + 1.6], [1, 0, 0, float(k in ("lead", "hummed", "answer"))]))


HALL = dict(lead=.05, hummed=.05, other=.06, crowd=.25, choir=.3, clap=.03, many=.1)
NEAR = dict(lead=.1, hummed=.1, other=.1, crowd=.15, clap=.06, own=.06, spoon=.1, choir=.12, table=.1, many=.1)
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=dict(lead=lambda y: fx(y, bell(2300, -5, .6), shelf(3200, -4.5)), hummed=lambda y: fx(y, bell(260, -1.5, .7), bell(1050, 3.5, .8), bell(3000, 2.5, .7), shelf(4800, 3)), other=lambda y: fx(y, bell(1700, 1, .7), shelf(5000, -1)),
            choir=lambda y: fx(y, bell(300, -3, .7), bell(2200, 2.5, .7)), crowd=lambda y: fx(y, bell(330, -3.5, .7), bell(2600, 2))), yields=dict(grain=5, crowd=3, choir=3, clap=6, own=5, many=6, table=3), hall=HALL, near=NEAR, stops=STOPS, lead="hummed" if HUM else "lead", loud="c4", asis=("hands", "door", "air"), crew=("sister", "back", "crowd", "choir"), treat=treat, throw=None,
            duck=dict(floor=4, grain=2), clear=dict(grain=5, crowd=2, choir=2), sides=.3, wide_from=140, wide=dict(grain=5, crowd=6, choir=6, own=2), goal=-10)

if __name__ == "__main__":
    DESK.build()
    SLUG += "-hummed" * HUM
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""  # soundings mix pre..chorus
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
