"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys

from soundings.desk import Desk
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

BUS = dict(drums=dict(kick=3.5, snare=4, toms=4, over=-7, hats=-12, air=3, shakes=2), bass=dict(bass=0), picked=dict(fingers=0, second=-4, strum=-5), wide=dict(ring=0, glide=-3.5),
           floor=dict(strings=0, piano=0), crew=dict(twins=0, above=-1.5, joiners=-3, asking=0), voice=dict(lead=0), world=dict(ours=0, theirs=1, ride=0, tunnel=1, passing=-6.5))
PLAN = dict(
    drums=dict(v1=(-3, -1), c1=(1, 2.2), v2=(-1.5, 0), c2=(3.8, 4.4), tunnel=(-10, 3), c3=(4.6, 5), out=(-6, -14)),
    bass=dict(c1=(0, 1), v2=-1.5, c2=2, tunnel=(-8, 1), c3=2.4, out=(-4, -8)),
    picked=dict(open=(-4.5, -3), v1=(-3.5, -3), c1=(-4, -3), v2=(-4.5, -4), c2=-3.2, c3=-3, out=(-4, -7)),
    wide=dict(open=(-9, -6), c1=(-6, -4), v2=-14, c2=(-3.5, -3), c3=(-2.8, -2.4), out=(-9, -9)),
    floor=dict(c1=(-10, -7), v2=-16, c2=-6.5, tunnel=(-9, -4), c3=-5, out=(-8, -9)),
    crew=dict(c1=(-9, -6), v2=-10, c2=(-6, -4), tunnel=(-9, -1), c3=(-3, -2), out=-20),
)
SING = dict(v1=0, c1=1.4, v2=.4, c2=2.8, tunnel=-1, c3=3.4, out=-.5)
FADE = dict(open=(-.5, 0), v1=(-.4, -.2), c1=(-.4, 0), v2=(-1.2, -1), c2=.6, tunnel=(-4, -.6), c3=1.2, out=(-2.5, -4))
TONE = dict(lead=lambda y: fx(y, bell(2600, 2, .8), comp(-26, 2.5, 4, 80)), twins=lambda y: fx(y, bell(300, -4)), above=lambda y: fx(y, bell(300, -4)), joiners=lambda y: fx(y, bell(300, -3)),
            asking=lambda y: fx(y, bell(320, -3)), bass=lambda y: fx(y, bell(62, 2, .8), bell(200, -1.5)), strum=lambda y: fx(y, bell(220, -6, .7), shelf(5000, -2)), second=lambda y: fx(y, bell(250, -3)),
            ring=lambda y: fx(y, bell(2800, -2, .9)))
YIELDS = dict(ring=7, fingers=4.5, second=5, strum=6, piano=4, glide=2.5, strings=3, twins=2, above=2, over=3, hats=2, snare=1.5, bass=3, toms=2)
HALL = dict(lead=.09, twins=.16, above=.18, joiners=.3, asking=.24, glide=.35, fingers=.08, second=.16, ring=.12, piano=.2, strings=.1, snare=.08, theirs=.15)
NEAR = dict(lead=.08, twins=.15, asking=.2, fingers=.08, strum=.08, ring=.06, piano=.08, ours=.12, theirs=.12, shakes=.08)
PAN = dict(fingers=-.22, second=.5, strum=-.5, piano=.2)

DESK = Desk(SCORE, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="c3", asis=("drums", "world"), duck=dict(bass=2.5, wide=1.2), throw=-13, goal=-10.2)

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only", DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
