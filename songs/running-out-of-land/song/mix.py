"""Levels, section by section, in dB against her. The beat is as loud as she is from the first hook on, which is what makes a fast song fast. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import SR, band, bell, fx
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

W = "over the water"
BUS = dict(drums=KIT | dict(kick=8, hats=-10.5, over=-6), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0, chime=-3.5), keys=dict(piano=0), bows=dict(cello=0, violin=-3), bells=dict(vibes=0), crowd=dict(others=0), rail=dict(boat=0), after=dict(joiners=0),
           ground=dict(feet=0), air=dict(sea=0, gulls=-2, whistle=-1), jump=dict(jump=6), voice=dict(lead=0))
PLAN = dict(
    drums=dict(harbour=(-13, -3), v1=(-1.5, .5), pre1=(-1, 3), h1=7, after1=3, v2=3.5, pre2=(2, 5), h2=8, bridge=-6, rise=(-4, 6), h3=8.5, last=0) | {W: 7},
    bass=dict(harbour=-2, v1=1, pre1=2, h1=7, after1=4, v2=3.5, pre2=4, h2=7.5, bridge=-1, rise=(0, 5), h3=8.2, last=0) | {W: 6.5},
    runner=dict(harbour=(0, 1.5), v1=-2.5, pre1=-2, h1=-4, after1=-1, v2=-2.5, pre2=-3, h2=-5, bridge=-3, rise=-4, run=-5, h3=-5, last=-4) | {W: -3},
    steel=dict(v1=-10, pre1=(-8, -3), h1=2, after1=-3, v2=-5, pre2=(-4, 0), h2=2.2, rise=(-9, 0), h3=2.8, last=-5),
    wide=dict(pre1=-6, h1=3, after1=-4, v2=-7, pre2=(-5, 0), h2=4, rise=(-8, 2), h3=4.6, last=-4) | {W: -1},
    keys=dict(h1=-7, h2=-5.5, bridge=-7, h3=-5, last=-8),
    bows=dict(harbour=(-1, 1), v1=-6.5, pre1=(-7, -4), h1=-6, after1=-3, v2=-6.5, pre2=(-6, -3.5), h2=-5, bridge=-3.5, rise=(-6, -2), h3=-4, last=-3) | {W: -5},
    bells=dict(harbour=-5, v1=-11, h1=-8, v2=-11, h2=-8, bridge=-7, h3=-7.5, last=-7),
    crowd=dict(h1=-4, h2=-2, h3=-1),
    rail={W: (-1, 0)},
    after=dict(v1=-8, pre1=-6, h1=-5, v2=-7, pre2=-6, h2=-5, bridge=-7, h3=-4),
    ground=dict(harbour=(-3, -4), v1=-9, pre1=-8, after1=-7, v2=-10, pre2=-8, run=(-6, -1)),
    air=dict(harbour=(-2, -8), v1=-20, pre1=-9, pre2=-9, bridge=-16, run=-13, last=(-9, -5)) | {W: -9},
)
SING = {"v1": 2.4, "pre1": 2.4, "h1": 5.2, "v2": 3.4, "pre2": 3, "h2": 6.4, W: 4, "bridge": 1.6, "rise": (3), "run": .5, "h3": 7.2, "last": -1}
FADE = {"harbour": (-1.5, 0), "h1": -.8, "bridge": -.8, "run": -1, "h3": .6, "last": (-.5, -2)}
PAN = dict(fingers=-.25, cello=.18, violin=-.3, vibes=.35, piano=-.12)
TONE = USUAL["tone"] | dict(violin=lambda y: fx(y, bell(2800, -2, .8)), boat=lambda y: fx(y, bell(400, -3, .7)))
WET = ("feet", "sea", "gulls", "jump", "whistle", "lead", "others", "throw")


def treat(x, d):
    """She goes under. For a beat and a half the band is heard through the water, and she comes up on the highest note in the song."""
    a, z = d.score.at(s.S("h3")) if d.part is None or "h3" in d.score.form else None, None
    if a is None:
        return
    z = d.score.at(s.S("h3"), 1.5)
    p, q = round((a - .02) * SR), round((z + .05) * SR)
    t = np.arange(q - p, dtype="f") / SR + p / SR
    under = np.interp(t, [a - .01, a + .02, z - .03, z], [0, 1, 1, 0]).astype("f")[:, None]
    for k in x:
        if k not in WET:
            y = x[k][p:q]
            x[k][p:q] = y * (1 - under) + 1.5 * band(y, 30, 420) * under


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(boat=2, ring=9, strum=8, chime=7, clap=2.5), hall=USUAL["hall"] | dict(feet=.03), near=USUAL["near"], stops=STOPS + [(s.S("rise", 7), 3, 1), (s.S("run", 3), 3, 1)],
            loud="h2", asis=("drums",), duck=dict(bass=2.5, wide=1.5, steel=1), throw=-17, goal=-9.5, crew=("crowd", "after", "rail"), treat=treat, sides=.25)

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
