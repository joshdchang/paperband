"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings import moves  # noqa: F401
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=5, clap=-2, thump=11, over=-14, hats=-90, air=-6, snare=-90), low=dict(between=0), sequence=dict(row=0), runner=dict(fingers=0), strums=dict(strum=0), crying=dict(steel=0),
           after=dict(joiners=0), other=dict(hummer=0), glass=dict(bottle=0), voice=dict(lead=0), barn=dict(door=0, stalls=0, pump=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(floor=6, v1=3, pre1=4, c1=7, go=7, v2=3, pre2=4, c2=7.5, bed=2, c3=8, c4=8.5),
    low=dict(floor=4, v1=1, pre1=2, c1=5, go=5, v2=1, pre2=2, c2=5.5, c3=6, c4=6.5),
    sequence=dict(lean=(-20, -14), floor=-9, v1=-13, pre1=-10, c1=-6, go=-3, v2=-12, pre2=-8, c2=-5, rise=(-16, 2), c3=-3, c4=-1),
    runner=dict(floor=-2, v1=-3, pre1=-3, go=-4, v2=-3, pre2=-3, open=0),
    strums=dict(c1=-4, c2=-4, c3=-3, c4=-3),
    crying=dict(lean=(1, 2), floor=1, c1=1, off=-1),
    after=dict(c1=-6, c2=-6, c3=-5),
    other=dict(c2=1, hum=1),
    glass=dict(off=3),
    barn=dict(row=(-1, 0), lean=-4, floor=-6, v1=-8, pre1=-8, c1=-9, go=-8, v2=-9, pre2=-9, c2=-9, ask=-9, hum=-14, open=-18, rise=(-10, -5), bed=-10, c3=-9, c4=-9, off=(-5, -3)))
SING = dict(v1=2.2, pre1=2.6, c1=5, v2=2.4, pre2=3, c2=5.5, ask=0, hum=-1, open=2, bed=2, c3=6, c4=6.5, off=0)
FADE = dict(row=-1, lean=-.5, off=(-1, -2))
TONE = USUAL["tone"] | dict(steel=lambda y: fx(y, bell(320, -2, .8), bell(2200, 2, .7)), row=lambda y: fx(y, bell(400, -3, .8), shelf(7000, 2)), fingers=lambda y: fx(y, bell(250, -3), bell(2600, 1, .7), shelf(5500, 2.5)),
                            stalls=lambda y: fx(y, bell(900, -2, .9), shelf(4500, 2)), pump=lambda y: fx(y, shelf(500, -3)), lead=lambda y: fx(y, bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 4.5, .8), shelf(6500, 2)))
PAN = dict(fingers=-.25)


def treat(x, d):
    """One thing at a time, and each only once."""


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(strum=8, row=8, steel=5), hall=USUAL["hall"] | dict(steel=.12, row=.1, stalls=.05), near=USUAL["near"] | dict(stalls=.05), stops=STOPS, loud="c1", asis=("drums",), crew=("after", "other"),
            treat=treat, throw=-17, duck=dict(low=4, sequence=3, strums=2), clear=dict(low=5, sequence=5, strums=4, runner=2, barn=2), sides=.25, wide_from=125, lifts=page.lifts(), wide=dict(strum=6, row=5, joiners=4, fingers=2, stalls=3))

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
