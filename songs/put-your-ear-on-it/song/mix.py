"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings import moves  # noqa: F401
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=dict(kick=0, snare=-5.5, tick=-5, split=-11.5, tom=-3), far=dict(pew=-3), bass=dict(bass=0), steel=dict(fingers=0), glass=dict(glass=0), arp=dict(arp=0), drip=dict(drip=0), moan=dict(moan=0), other=dict(two=0), voice=dict(lead=0), air=dict(steps=-12.5, runs=16, lake=-8, night=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(ice=-5, cabin=-6, v1=-5, pre1=(-4, 2), h1=7, after1=7, v2=(3, 4), h2=7.5, h3=8, end=(-3, -8)),
    far=dict(ice=2, cabin=-6, v1=-7, v2=-5, end=(-3, -10)),
    bass=dict(h1=5.5, after1=6, v2=2, h2=6, h3=6.5),
    steel=dict(ice=-1, cabin=1, v1=-3, pre1=-3, h1=-3.5, after1=2.5, v2=-4, h2=-4.5, bridge=-3, h3=-4.5, end=(-1, -2)),
    glass=dict(h1=-5, after1=-4, h2=-5, h3=-4),
    arp=dict(pre1=(-16, -8), h1=-.5, after1=(-2.5, -4.5), v2=-9, h2=-1.5, h3=(-6, 2)),
    drip=dict(v2=-9, h2=-8, h3=-7),
    moan=dict(v1=-13, pre1=-10, h1=-5, after1=-5, v2=-9, h2=-4, bridge=(-8, -4), h3=-3, end=-10),
    other=dict(bridge=-5, h3=0))
SING = dict(v1=1, pre1=1.5, h1=4, v2=2.5, h2=4.5, bridge=1.5, h3=5, end=.5)
FADE = dict(v1=-.5, end=-1)
TONE = USUAL["tone"] | dict(moan=lambda y: fx(y, bell(500, -3, .8)), arp=lambda y: fx(y, bell(450, -2, .8), shelf(3000, 4)), tick=lambda y: fx(y, shelf(5000, 4)), runs=lambda y: fx(y, shelf(2600, -6)), snare=lambda y: fx(y, shelf(2800, -5.5)), lead=lambda y: fx(y, bell(260, -2, .7), bell(560, -2, .8), bell(1250, -2.5, .8), bell(3000, -1.5, .8), shelf(6000, 3)), two=lambda y: fx(y, bell(300, -3, .7), bell(1100, -3, .8), shelf(2200, -3)), fingers=lambda y: fx(y, bell(98, -5, 1.4), bell(250, -2), shelf(4500, 3)))


def treat(x, d):
    """One thing at a time, and each only once."""


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=dict(fingers=-.08), yields=USUAL["yields"] | dict(moan=6, glass=4, drip=4, arp=3, fingers=4), hall=USUAL["hall"] | dict(glass=.12, arp=.06, snare=.1, pew=.25, tom=.1, two=.12, split=.12), near=USUAL["near"] | dict(fingers=.05, two=.1),
            stops=STOPS, loud="h2", asis=("drums", "air", "far"), crew=("other",), treat=treat, throw=-19, goal=-10.5,
            duck=dict(bass=3, moan=2), clear=dict(bass=5, moan=4, glass=2, drip=2, arp=2, steel=2), sides=.3, wide_from=125, lifts=page.lifts(), wide=dict(arp=4, moan=5, glass=3, drip=5, tom=2, pew=3, tick=2))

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
