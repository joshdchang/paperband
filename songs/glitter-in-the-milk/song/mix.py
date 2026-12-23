"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import moves
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=5, clap=-2, thump=11, over=-14, hats=-90, air=-6, snare=-90), low=dict(between=0), sequence=dict(row=0, beam=0), wash=dict(pad=0), runner=dict(fingers=0), across=dict(twelve=0), strums=dict(strum=0), crying=dict(steel=0),
           after=dict(joiners=0), other=dict(hummer=0), glass=dict(bottle=0), voice=dict(lead=0), barn=dict(door=0, stalls=0, pump=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(floor=6, v1=3, pre1=4, c1=7, go=7, v2=3, pre2=4, c2=7.5, rise=(-8, 3), c3=8, c4=8.5),
    low=dict(floor=4, v1=1, pre1=2, c1=5, go=5, v2=1, pre2=2, c2=5.5, rise=(-8, 2), c3=6, c4=6.5),
    sequence=dict(lean=(-22, -16), floor=-12, v1=-13, pre1=-10, c1=-6, go=-3, v2=-12, pre2=-8, c2=-5, rise=(-16, 2), c3=-3, c4=-1),
    wash=dict(floor=-7, c1=-4, go=0, c2=-3, rise=(-22, 0), c3=0, c4=1.5),
    runner=dict(floor=-2, v1=-3, pre1=-3, go=-4, v2=-3, pre2=-3, open=1.5, rise=(-3, -20)),
    across=dict(open=-1.5, rise=(-6, -24)),
    strums=dict(c1=-4, c2=-4, c3=-3, c4=-3),
    crying=dict(lean=(1, 2), floor=1, c1=1, go=1, ask=-6, open=3, rise=(-3, 1), c3=1, c4=2, off=-1),
    after=dict(c1=-6, c2=-6, c3=-3, c4=-2),
    other=dict(c2=1, hum=1, rise=-2),
    glass=dict(off=-9),
    barn=dict(row=(-1, 0), lean=-4, floor=-6, v1=-8, pre1=-8, c1=-9, go=-8, v2=-9, pre2=-9, c2=-9, ask=(-8, -14), hum=-16, open=-20, rise=(-12, -4), bed=-10, c3=-9, c4=-9, off=(-4, -5)))
SING = dict(v1=2.2, pre1=2.6, c1=5, v2=2.4, pre2=3, c2=5.5, ask=0, hum=-3, open=3, bed=2, c3=6, c4=6.5, off=0)
FADE = dict(row=-1, lean=-.5, off=(-1, -2))
TONE = USUAL["tone"] | dict(row=lambda y: fx(y, bell(400, -3, .8), bell(2800, -3, .7), shelf(7000, 4)), pad=lambda y: fx(y, bell(350, -3, .7), shelf(6000, 5)), strum=lambda y: fx(y, bell(220, -3), shelf(6000, 4)), fingers=lambda y: fx(y, bell(250, -3), bell(2600, 1, .7), shelf(5500, 2.5)),
                            stalls=lambda y: fx(y, bell(900, -2, .9), shelf(4500, 2)), pump=lambda y: fx(y, shelf(500, -3)), lead=lambda y: fx(y, bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 4.5, .8), shelf(6500, 2)))
PAN = dict(fingers=-.25, twelve=.45)


def treat(x, d):
    """Her ear, or yours, is on the flank of a cow: everything outside goes away and what is left is what she hears."""
    for bus, row in d.plan.items():  # the desk only turns a player who isn't there down to -40, and lifts two guitars' idle room noise up to it: a hiss under the last silence. Here gone is gone
        for k in d.score.form:
            if k not in row:
                a, z = d.score.edges(k)
                z = d.score.N / 48000 + 1 if k == list(d.score.form)[-1] else z
                hush = d.curve(1 - np.interp(d.clock, [a, a + .35, z - .03, z], [0, 1, 1, 0]))
                for stem in BUS[bus]:
                    if stem in x:
                        x[stem] = x[stem] * hush
    if "v2" in d.score.form:
        moves.under(x, d, (d.score.S("v2") + 5, 3.0), 7.0, top=300, open_=.4, keep=("lead", "hummer"))


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(strum=5, row=3, steel=4, pad=3), hall=USUAL["hall"] | dict(steel=.05, row=.22, stalls=.08, beam=.18, crowd=.3), near=USUAL["near"] | dict(stalls=.05), stops=STOPS, loud="c1", asis=("drums",), crew=("after", "other"),
            treat=treat, throw=-17, duck=dict(low=4, sequence=3, strums=2, wash=6), clear=dict(low=5, wash=4, sequence=5, strums=4, runner=2, barn=2), sides=.25, wide_from=125, lifts=page.lifts(), wide=dict(strum=6, row=5, pad=5, twelve=4, joiners=4, fingers=2, stalls=3))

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
