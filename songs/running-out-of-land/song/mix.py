"""Levels, section by section, in dB against her. The beat is as loud as she is from the first hook on, which is what makes a fast song fast. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import SR, band, bell, fx, room, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

W = "over the water"
BUS = dict(drums=KIT | dict(kick=8, snare=4.5, hats=-10.5, over=-6, toms=5.5), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0, chime=-6), keys=dict(piano=0), bows=dict(cello=0, violin=-5), bells=dict(vibes=0), crowd=dict(others=0), rail=dict(boat=0),
           after=dict(joiners=0), air=dict(sea=0, horn=0, man=-3), voice=dict(lead=0))
PLAN = dict(
    drums=dict(harbour=(-9, -3), v1=(-1.5, .5), pre1=(-1, 3), h1=6.5, after1=3, v2=(1, 3.5), pre2=(3, 6.5), h2=7.2, bridge=-6, rise=(-4, 6), alone=-9, h3=8.5, last=0) | {W: 6.5},
    bass=dict(harbour=-2, v1=1, pre1=2, h1=7, after1=4, v2=3.5, pre2=4, h2=7.5, bridge=-1, rise=(0, 5), h3=8.2, last=0) | {W: 6.5},
    runner=dict(harbour=(0, 1.5), v1=-2.5, pre1=-2, h1=-4, after1=-1, v2=-3, pre2=-3, h2=-3, bridge=-3, rise=-4, alone=-6, h3=-5, last=-4) | {W: -3},
    steel=dict(v1=-12, pre1=(-9, -5), h1=-1, after1=-5, v2=-8, pre2=(-7, -3), h2=-2.8, rise=(-10, -2), h3=.5, last=-6),
    wide=dict(pre1=-7, h1=-2, after1=-5, v2=-10, pre2=(-7, -2), h2=-2.4, rise=(-8, 1), h3=1, last=-6) | {W: -1},
    keys=dict(v2=-7, h2=-6, bridge=-7, h3=-5, last=-8),
    bows=dict(far=(-5, 1), harbour=(-4, 1), v1=-8, pre1=(-7, -4), h1=-9, after1=-2, v2=-8.5, pre2=(-6, -3), h2=-9, bridge=-6, rise=(-5, -1), h3=-7, last=-2) | {W: -5},
    bells=dict(harbour=-5, v1=-12, h1=-10, v2=-12, h2=-10, bridge=-10, h3=-8, last=-7),
    crowd=dict(h2=-4, h3=-1),
    rail={W: (-1, 0), "far": (-9, -8), "h3": -5},
    after=dict(v1=-7, pre1=-6, h1=-5, v2=-6, pre2=-6, h2=-5, bridge=-7, h3=-4),
    air=dict(far=(-2, -4), harbour=(-7, -16), pre1=-10, bridge=-18, alone=-17, last=(-10, -9)) | {W: -9},
)
SING = {"v1": 2.4, "pre1": 2.6, "h1": 5.4, "v2": 3.4, "pre2": 3.2, "h2": 6, W: 4, "bridge": 4.6, "rise": 3.4, "alone": .5, "h3": 7.2, "last": 2.5}
FADE = {"far": (-3, -1), "harbour": (-2, 0), "h1": -.6, "bridge": -.8, "alone": -1.5, "h3": .6, "last": (-.5, -2)}
PAN = dict(fingers=-.25, cello=.18, violin=-.3, vibes=.35, piano=-.12)
# The strummed guitar's top string rings at 880 to 930 Hz on F and B flat, louder than the rest of the chord. Two listeners flinched at it.
TONE = USUAL["tone"] | dict(lead=lambda y: fx(y, bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 4.5, .8), shelf(6500, 2)), ring=lambda y: fx(y, bell(340, -3, .7), bell(1300, -4, .7), bell(3600, -5.5, .7)),
    violin=lambda y: fx(y, bell(2800, -3, .8)), boat=lambda y: fx(y, bell(400, -3, .7)), strum=lambda y: fx(y, bell(300, -5, .7), bell(3200, -6, .7), bell(905, -6, 3.5)), chime=lambda y: fx(y, shelf(3500, -4)))
FAR = ("cello", "violin", "boat")
WET = ("sea", "horn", "man", "lead", "others", "throw")


def under(x, d, a, z, top, open_=.03):
    """Between a and z the band is heard through water: only what is under `top` Hz. It takes open_ seconds to come up."""
    p, q = max(0, round((a - .02) * SR)), round((z + .05) * SR)
    t = np.arange(q - p, dtype="f") / SR + p / SR
    wet = np.interp(t, [a - .01, a + .02, z - open_, z], [0 if a > .1 else 1, 1, 1, 0]).astype("f")[:, None]
    for k in x:
        if k not in WET:
            y = x[k][p:q]
            x[k][p:q] = y * (1 - wet) + 1.4 * band(y, 30, top) * wet


def treat(x, d):
    """It starts far out, and then somebody is sitting next to you with a guitar. Before the last chorus she goes under, and comes up on the highest note so far."""
    if d.part is None or "far" in d.score.form:
        z = round((d.score.at(3) + 2.5) * SR)
        for k in FAR:  # everything before the guitar is out on the water; the guitar is beside you
            if k in x:
                y = x[k][:z].copy()
                y[round(d.score.at(3) * SR):] = 0
                x[k][: round(d.score.at(3) * SR)] = 0
                x[k][:z] += .45 * band(y, 90, 2200) + 1.3 * room(band(y, 120, 2600), 3.0, 1.2, 3400)
    if d.part is None or "h3" in d.score.form:
        under(x, d, d.score.at(s.S("h3")), d.score.at(s.S("h3"), 1.5), 420)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(boat=2, ring=9, strum=8, chime=7, clap=2.5, vibes=5), hall=USUAL["hall"], near=USUAL["near"], stops=STOPS + [(s.S("rise", 7), 3, 1), (s.S("alone", 3), 3, 1)],
            loud="h2", asis=("drums",), duck=dict(bass=2.5, wide=1.5, steel=1), throw=-17, goal=-9.5, crew=("crowd", "after", "rail"), treat=treat, sides=.25,
            wide=dict(strum=6, ring=5, chime=4, over=4, hats=3, others=5, joiners=4, fingers=3, vibes=3, violin=3, boat=4, piano=3))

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
