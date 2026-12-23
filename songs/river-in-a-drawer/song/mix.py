"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.sound import bell, fx, shelf
from soundings.desk import Desk
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

BUS = dict(hands=dict(clap=0, own=6, body=8), door=dict(kick=0), floor=dict(bass=0), grain=dict(grain=0), small=dict(spoon=0), teeth=dict(teeth=0), air=dict(breath=0, drawer=0, house=0),
           sister=dict(other=0), crowd=dict(crowd=0), voice=dict(lead=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    hands=dict(open=(3, 6), fall=-1, v1=-1, c1=3, v2=0, c2=4, who=-4, v3=2, c3=4, c4=(3, 5), miss=4),
    door=dict(v1=3, c1=6, v2=4.5, c2=7, who=2, v3=6, c3=8, c4=8.5),
    floor=dict(fall=8, v1=5, c1=8, v2=6, c2=8.5, who=4, v3=7, c3=9, c4=9.5),
    grain=dict(fall=-2, v1=-9, c1=-2, v2=-7, c2=0, who=-10, v3=-3, c3=1, c4=2.5),
    small=dict(c1=-13, c2=-12, v3=-13, c3=-11, c4=-10),
    teeth=dict(v2=-9),
    sister=dict(who=-1, v3=1, c3=0, c4=0),
    crowd=dict(c2=-2, c3=0, c4=1.5))
SING = dict(v1=1, c1=4, v2=1.8, c2=5, who=.5, v3=3, c3=6, c4=7, miss=-3)
FADE = dict(open=-1, v1=-1, c3=.4, c4=.8)


def treat(x, d):
    """Nothing rings through the miss. Everything stops, everywhere, in the same hundredth of a second."""
    if "miss" in d.score.form:
        t = d.score.at(s.S("miss"), 0)
        for k in x:
            if k not in ("clap", "own", "body", "house"):
                x[k] = x[k] * d.curve(np.interp(d.clock, [t - .012, t + .004, t + 1.5, t + 1.6], [1, 0, 0, float(k == "lead")]))


HALL = dict(lead=.05, other=.06, crowd=.25, clap=.03)
NEAR = dict(lead=.1, other=.1, crowd=.15, clap=.06, own=.06, spoon=.1)
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=dict(lead=lambda y: fx(y, bell(260, -1.5, .7), bell(1250, -1, .9), bell(3000, 2, .7), shelf(5000, 7)), other=lambda y: fx(y, bell(1800, 2.5, .7), shelf(6000, 3)),
            crowd=lambda y: fx(y, bell(330, -3.5, .7), bell(2600, 2))), yields=dict(grain=5, crowd=3, clap=1), hall=HALL, near=NEAR, stops=STOPS, loud="c3", asis=("hands", "door", "air"), crew=("sister", "crowd"), treat=treat, throw=None,
            duck=dict(floor=4, grain=2), clear=dict(grain=5, crowd=2), sides=.3, wide_from=140, wide=dict(grain=5, crowd=6, own=2), goal=-10)

if __name__ == "__main__":
    DESK.build()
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
