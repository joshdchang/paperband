"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.signal import butter, sosfiltfilt

from soundings.desk import GONE, SR, WAY, Desk, power  # noqa: F401
from soundings.sound import band, bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

BUS = dict(
    drums=dict(kick=2.5, snare=1, wires=-4, toms=-1, hat=-2, cymbals=-8, over=-5, clap=-10),
    street=dict(sprinkler=0, ball=-1, rope=-4), bass=dict(bass=0), old=dict(loop=0, brass=-4),
    band=dict(marimba=-5, piano=-5, wash=-1.5, chop=-1, runner=-6, bed=-6), crew=dict(call=3.5, others=0, street=-5, twins=-3, above=-4), voice=dict(lead=0),
    world=dict(said=0, tick=-3, crank=6, kids=-3, calls=-4, porch=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(open=(-9, -2), drop=3.5, verse1=.5, pre1=(-.5, 2), chorus1=4, turn=3, verse2=1.5, pre2=(1, 2.5), chorus2=4.5, wind=(-8, 2), last=5, home=5),
    street=dict(verse1=-6.5, pre1=-10, verse2=-3.5),
    bass=dict(drop=4, verse1=1.5, pre1=(.5, 1.5), chorus1=5.2, turn=4, verse2=2.5, pre2=(1, 2), chorus2=5.6, wind=-2, last=5.8, home=5.8),
    old=dict(open=(-3, 0), drop=2, verse1=-3, chorus1=0, turn=.5, verse2=-3, chorus2=0, spring=-3, wind=(-7, 1), last=0, home=2),
    band=dict(open=(-10, -4), drop=-1, verse1=-5, pre1=(-5, -2), chorus1=0, turn=-3, verse2=-4, pre2=(-4, -1.5), chorus2=1, spring=-7, last=-.5, home=.5),
    crew=dict(verse1=-11, pre1=-6, chorus1=-1, verse2=-9, pre2=-5, chorus2=-.5, wind=-5, last=0, home=0))
SING = dict(verse1=.3, pre1=.5, chorus1=4, verse2=1.2, pre2=.5, chorus2=4.4, spring=-.5, wind=.2, last=3.3, home=4.2)
FADE = dict(open=(-4, -2.5), drop=0, verse1=-2.5, pre1=(-2.5, -1), chorus1=-.3, turn=0, verse2=-2, pre2=(-2, -.6), chorus2=.2, spring=-4.5, wind=(-5, -.5), last=.6, home=.9)
TONE = dict(lead=lambda y: fx(band(y, 95, 16000), bell(1500, 2, .8), bell(2800, 4, .8), shelf(7000, 1.5)),
            street=lambda y: fx(y, bell(320, -4), shelf(4000, 2)), wash=lambda y: fx(band(y, 130, 15000), bell(300, -4, .8)), others=lambda y: fx(y, bell(320, -4)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2)), above=lambda y: fx(y, bell(320, -4), shelf(4000, 2)),
            hat=lambda y: band(y, 500, 16000), over=lambda y: band(y, 160, 15000))
YIELDS = dict(loop=4.5, brass=5.5, marimba=3.5, piano=4.5, wash=6.5, runner=3.5, bed=3)
HALL = dict(lead=.07, call=.12, others=.14, street=.16, twins=.12, above=.14, snare=.05, clap=.08, brass=.05, runner=.08)
NEAR = dict(lead=.16, others=.2, street=.2, twins=.2, marimba=.12, piano=.12, wash=.05, loop=.1, brass=.1, snare=.12, clap=.15, bass=.03)
PAN = dict(marimba=.18, piano=-.22, runner=.45)


def give_way_to_the_call(x, desk):
    """The band leans back for the voice from the porch as it does for her."""
    loud = desk.follow(np.sqrt(power(x["call"])), .16)
    there = np.clip(loud / (np.percentile(loud, 96) + 1e-9), 0, 1)
    sos = butter(1, WAY, fs=SR, btype="bandpass", output="sos")
    for k, amount in dict(loop=4, brass=5, wash=5, piano=4, runner=4, bed=3).items():
        x[k] = x[k] - sosfiltfilt(sos, x[k], axis=0).astype("f") * desk.curve(1 - 10 ** (-amount * there / 20))


DESK = Desk(SCORE, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="chorus2",
            duck=dict(bass=3, old=5.5, band=3), throw=-15, goal=-9.4, treat=give_way_to_the_call)

if __name__ == "__main__":
    DESK.build()
    with ThreadPoolExecutor(2) as crew:  # the files are written while the report is worked out
        y = DESK.master(DESK.total())
        jobs = [crew.submit(DESK.export, SLUG, y, TITLE)]
        if "final" in sys.argv:
            jobs.append(crew.submit(lambda: DESK.export(SLUG + "-band-only", .93 * DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")))
        DESK.note_form()
        DESK.report(y)
        [j.result() for j in jobs]
