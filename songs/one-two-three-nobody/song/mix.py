"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys

from soundings.desk import Desk
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

BUS = dict(drums=dict(kick=4.5, snare=5.5, toms=3, over=-7, hats=-11, air=1), hands=dict(claps=0, shakes=-6), bass=dict(bass=0),
           guitars=dict(tight=0, bright=-1, picked=-2, hook=0), keys=dict(strum=0, piano=-1, bells=-8),
           crew=dict(twins=0, above=-2, house=0), voice=dict(lead=0), world=dict(clock=0, feet=-2))
PLAN = dict(
    drums=dict(open=3, v1=(.5, 1.5), c1=4.5, v2=1.8, c2=4.8, bridge=(-4, 3.5), c3=5.2, tag=5.2),
    hands=dict(open=-5, v1=(-14, -10), c1=-4.5, v2=-8, c2=-4, bridge=(-11, -6), c3=-3.5, tag=-3.5),
    bass=dict(open=3, v1=(1.5, 2.3), c1=4, v2=2.5, c2=4.2, bridge=(-1.5, 2.5), c3=4.4, tag=4),
    guitars=dict(open=1.5, v1=(-3.5, -2), c1=.2, v2=(-6, -4), c2=.8, bridge=(-6, 0), c3=1, tag=2),
    keys=dict(v1=-9, c1=-3, v2=-7, c2=-2.5, bridge=(-3, -4), c3=-2, tag=-1),
    crew=dict(v2=-3, c1=-5, c2=-3.5, bridge=-9, c3=-2, tag=0),
)
SING = dict(v1=0, c1=2, v2=.3, c2=2.4, bridge=0, c3=2.8, tag=2.4, end=-1)
FADE = dict(open=-.3, v1=(-.8, -.4), c1=.3, v2=(-.8, -.4), c2=.6, bridge=(-3, -.8), c3=1, tag=1, end=-2)
TONE = dict(lead=lambda y: fx(y, bell(280, -2.5, .8), bell(3000, 2, .8), shelf(7000, 2.5), comp(-26, 3, 3, 70)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2)),
            above=lambda y: fx(y, bell(320, -4)), house=lambda y: fx(y, bell(350, -4), bell(1800, 2)), tight=lambda y: fx(y, bell(2900, -4.5, .8), shelf(4500, -4)), kick=lambda y: fx(y, bell(240, -3)), bass=lambda y: fx(y, bell(62, 3.5, .8), bell(180, -2), bell(500, -2)), strum=lambda y: fx(y, bell(200, -5, .7), shelf(5000, 2)))
YIELDS = dict(tight=5.5, bright=7.5, hook=4, picked=3.5, piano=5, strum=4, shakes=1, twins=2, above=2, over=2.5, bass=3, claps=2, snare=1)
HALL = dict(lead=.06, twins=.12, above=.15, house=.22, hook=.10, picked=.2, snare=.05, piano=.06, bells=.15)
NEAR = dict(lead=.11, twins=.2, house=.35, claps=.35, shakes=.1, tight=.06, bright=.06, hook=.1, piano=.1, strum=.08)
PAN = dict(tight=-.85, bright=.85, hook=.15, picked=.4, piano=-.3, strum=.45, bells=-.35)

DESK = Desk(SCORE, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="c3", asis=("drums", "world"), throw=-14, goal=-9.8)

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only", DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
