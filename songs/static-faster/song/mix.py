"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings.desk import Desk
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

BUS = dict(drums=dict(kick=3, foot=2, snare=1.5, toms=0), bass=dict(bass=0), runner=dict(fingers=0, second=-3), steel=dict(strum=0), floor=dict(cello=0, lamp=-5), crowd=dict(others=0), after=dict(joiners=0), voice=dict(lead=0))
PLAN = dict(
    drums=dict(open=-12, v1=(-3, -.5), c1=(3, 3.8), **{"they hum": (-2.5, 2)}, c3=(5, 6), home=-20),
    bass=dict(c1=(0, .5), **{"they hum": -2}, c3=(2, 2.5), home=-5),
    runner=dict(open=(-6, -3), v1=(-3, -2.5), c1=(-4, -3), **{"they hum": (-4, -2)}, c3=-2.6, home=(-5, -9)),
    steel=dict(c1=-7, c3=(-6, -5.5), home=-8),
    floor=dict(open=-11, v1=(-12, -9), c1=-7, **{"they hum": (-6, -4)}, c3=-6, home=(-7, -11)),
    crowd={"they hum": (-3, 1)},
    after=dict(c1=-10, c3=-7),
)
SING = {"v1": 0, "c1": 2.4, "they hum": .5, "c3": 4.4}
FADE = {"open": -1.5, "v1": -1, "c1": 0, "they hum": (-1, 0), "c3": .8, "home": (-1, -2)}
TONE = dict(lead=lambda y: fx(y, bell(1700, 2.5, .8)), others=lambda y: fx(y, bell(400, -3, .7)), strum=lambda y: fx(y, bell(260, -4, .8), bell(3000, -2, .7), shelf(5500, -2)), fingers=lambda y: fx(y, bell(250, -2), shelf(5200, 1.5)), second=lambda y: fx(y, bell(250, -4)), joiners=lambda y: fx(y, bell(300, -3)))
YIELDS = dict(fingers=5, second=5, strum=6.5, cello=2, lamp=2, others=2, joiners=2, snare=1, bass=2)
HALL = dict(lead=.13, others=.26, joiners=.35, fingers=.07, snare=.06, strum=.05)
NEAR = dict(lead=.1, others=.18, joiners=.15, fingers=.09, strum=.1, snare=.08, bass=.02)
PAN = dict(fingers=-.3, second=.5)

DESK = Desk(SCORE, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="c3", asis=("drums",), duck=dict(bass=2.5), throw=-17, goal=-11, crew=("crowd", "after"))

if __name__ == "__main__":
    DESK.build()
    with ThreadPoolExecutor(2) as c:
        full, bare = c.submit(lambda: DESK.master(DESK.total())), c.submit(lambda: DESK.master(DESK.total(DESK.voices)))
        y = full.result()
        DESK.export(SLUG, y, TITLE)
        DESK.export(SLUG + "-band-only", bare.result(), TITLE + " (band only)")
    DESK.note_form()
    DESK.report(y)
