"""Levels, section by section, in dB against the singer."""
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=9.5, snare=4, hats=-90, over=-12, air=1, toms=4), low=dict(upright=0, sub=1), figure=dict(fingers=0, twelve=-3), hands=dict(mandolin=-8, banjo=-8, piano=-1), strums=dict(strum=0),
           chord=dict(harmonium=-3, cello=0, glow=-11), bows=dict(fiddle=0), crying=dict(steel=0), people=dict(everybody=0), self=dict(doubles=0), after=dict(joiners=0), voice=dict(lead=0))
PLAN = dict(
    drums=dict(open=(-3, 0), v1=(1, 2), pre=(2.5, 3), c1=(8, 9), go=8),
    low=dict(open=(-2, 0), v1=(0, 1), pre=2, c1=(5.5, 6.5), go=5.5),
    figure=dict(open=(2, 2.5), v1=-3, pre=(-4, -1.5), c1=(0, 1.5), go=(1.5, 3)),
    hands=dict(pre=-9, c1=(-3, -1), go=-1),
    strums=dict(c1=(-1, .5), go=0),
    chord=dict(open=(-2.5, -1.5), v1=-6, pre=(-6, -3), c1=(-3.5, -6), go=-5),
    bows=dict(c1=-8),
    crying=dict(open=-4, c1=(-5, -4), go=-3),
    people=dict(c1=(-6, -4)),
    self=dict(c1=-10),
    after=dict(v1=-8, pre=-7, c1=-6))
SING = dict(v1=2, pre=3, c1=5.2)
FADE = dict(open=-1.5, v1=-1, pre=-.6, go=(0, -1))
PAN = dict(fingers=-.2, twelve=.35, mandolin=.45, banjo=-.5, cello=.12)
TONE = USUAL["tone"] | dict(
    fingers=lambda y: fx(y, bell(220, -2), bell(2800, -2, .7), shelf(6000, 1.5)), twelve=lambda y: fx(y, bell(260, -2), bell(3200, -2.5, .7), shelf(7000, 0)),
    strum=lambda y: fx(y, bell(260, -2, .7), bell(3300, -3, .7), shelf(6500, 1.5)), mandolin=lambda y: fx(y, bell(3200, -4, .7), shelf(6000, -5)), banjo=lambda y: fx(y, bell(900, -2, .8), bell(3000, -5, .7), shelf(5000, -6)),
    fiddle=lambda y: fx(y, bell(2800, -4, .8), shelf(4500, -5)), steel=lambda y: fx(y, bell(2300, -3, .9), bell(220, 1.5, .8)), harmonium=lambda y: fx(y, bell(1500, -3, .7), shelf(3000, -5)),
    everybody=lambda y: fx(y, bell(400, -3, .7), shelf(4000, 1)), lead=lambda y: fx(y, bell(260, -1.5, .7), bell(1300, .5, .7), bell(2500, -1.5, .9), shelf(5000, 1)))
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(fingers=4, twelve=4, strum=6, mandolin=4, banjo=4, piano=4, harmonium=4, steel=5, fiddle=4, everybody=3, glow=4),
            hall=USUAL["hall"] | dict(lead=.15, everybody=.28, steel=.16, fiddle=.16, twelve=.09, fingers=.07, mandolin=.1, banjo=.08, harmonium=.08, kick=.02), near=USUAL["near"] | dict(kick=.06, twelve=.1, mandolin=.1, banjo=.1, upright=.04), stops=STOPS, loud="c1", asis=("drums",),
            crew=("after", "people", "self"), throw=None, clear=dict(low=5, strums=7, hands=5, chord=4, figure=2.5), sides=.28, wide_from=125, lifts=page.lifts(), wide=dict(strum=3, twelve=2, fingers=1, mandolin=2, piano=4, harmonium=3, cello=3, glow=5, fiddle=4, everybody=4, joiners=4, steel=3))

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
