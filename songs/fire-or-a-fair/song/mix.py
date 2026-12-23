"""Levels, section by section, in dB against the singer."""
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8.8, snare=6.5, hats=-15, over=-3, air=4, toms=4, shakes=-4), low=dict(upright=0, sub=-1), figure=dict(fingers=0, twelve=-3), hands=dict(mandolin=-10, banjo=-10, piano=0), strums=dict(strum=0),
           chord=dict(harmonium=-3, cello=0, glow=-11), bows=dict(fiddle=0), crying=dict(steel=0), people=dict(everybody=0, high=-2.5), far=dict(people=0), asks=dict(ask=0), self=dict(doubles=0), after=dict(joiners=0), voice=dict(lead=0))
PLAN = dict(
    drums=dict(open=(-1.7, 0.3), v1=(0.8, 1.8), pre=(2.3, 3.3), c1=(7.8, 8.8), go=7.8, v2=(3.3, 5.3), c2=(8.3, 8.8), bridge=(-1.7, 5.3), c3=(8.8, 9.3), home=(7.8, 7.3), end=(-5.7, -8.7)),
    low=dict(open=(-3.7, -1.7), v1=(-2.7, -1.2), pre=-0.2, c1=(2.8, 3.8), go=2.8, v2=(-0.7, 1.3), c2=3.8, bridge=(-3.7, 1.3), c3=(3.8, 4.3), home=(3.3, 2.3), end=(-5.7, -6.7)),
    figure=dict(open=(-0.5, 0), v1=-5, pre=(-6.5, -4), c1=(-1.5, 0), go=(1.5, 0.5), v2=(-6.5, -4.5), c2=(-1, 0), bridge=(-7, -4.5), c3=(-.5, .5), home=(-1.5, -1.5), end=(-5.5, -6.5)),
    hands=dict(pre=-10.5, c1=(-4.5, -2.5), go=-2, v2=(-6.5, -5.5), c2=(-3.5, -2), bridge=-11.5, c3=(-2.5, -1.5), home=(-3.5, -2.5)),
    strums=dict(v1=-14.5, c1=(-2.5, -1), go=-3.5, v2=-8.5, c2=-1.5, bridge=-8.5, c3=(-1, -.5), home=-2.5),
    chord=dict(open=(-4.5, -2.5), v1=-7.5, pre=(-7.5, -4.5), c1=(-5, -7.5), go=-6.5, v2=-8.5, c2=(-5.5, -7.5), bridge=(-9, -6.5), c3=(-5, -6), home=-6.5, end=(-7.5, -6.5)),
    bows=dict(c1=-9.5, c2=-10, c3=(-9.5, -8.5), home=-6.5),
    crying=dict(open=-5, c1=-8.5, go=-4.5, c2=-8.5, bridge=(-8, -8.5), c3=-8.5, home=-6, end=-9.5),
    people=dict(c1=(-6, -4), c2=-4.5, bridge=-6, c3=(-3.5, -2), home=(-2.5, -3), end=-3),
    far=dict(open=-2, bridge=(-7, -3)),
    asks=dict(c2=.5),
    self=dict(c1=-10, c2=-9, c3=-8, home=-9),
    after=dict(v1=-8, pre=-7, c1=-6, v2=-8, bridge=-8, c3=-8))
SING = dict(v1=2.4, pre=3.4, c1=6.2, v2=3, c2=7.4, bridge=2, c3=8, home=6.6, end=2)
FADE = dict(open=(-1.8, -1), v1=-1, pre=-.6, c1=-.8, go=(-.4, -.6), v2=(-1, -.3), bridge=(-1.6, -.6), c2=-.3, c3=.6, home=(1.2, .6), end=(-1.5, -2))
PAN = dict(fingers=-.2, twelve=.35, mandolin=.45, banjo=-.5, cello=.12)
# The key went down a fourth and took the light with it: 1 to 4 kHz sat 6 dB under Stay Till the Static. The shine is the strings ringing (from 1.5 kHz up, in shelves), never the pick; the mud under 300 goes.
TONE = USUAL["tone"] | dict(
    fingers=lambda y: fx(y, bell(200, -4, .8), shelf(1500, 4), shelf(6500, 3)), twelve=lambda y: fx(y, bell(220, -5, .8), shelf(1400, 5), shelf(6500, 4)),
    strum=lambda y: fx(y, bell(220, -6, .7), shelf(1300, 4), shelf(6500, 4)), mandolin=lambda y: fx(y, bell(3400, -3, .7), shelf(7000, -2)), banjo=lambda y: fx(y, bell(900, -2, .8), bell(3200, -4, .7), shelf(6000, -3)),
    piano=lambda y: fx(y, bell(230, -5, .8), shelf(1100, 6), shelf(5000, 4)), cello=lambda y: fx(y, bell(260, -4, .7), bell(1500, 2, .7)),
    fiddle=lambda y: fx(y, bell(2800, -2, .8), shelf(5000, 1)), steel=lambda y: fx(y, bell(2300, -1, .9), shelf(3500, 3)), harmonium=lambda y: fx(y, bell(250, -4, .7), bell(1500, 1, .7), shelf(3500, -2)),
    people=lambda y: fx(y, bell(350, -3, .7), shelf(1500, 3)), ask=lambda y: fx(y, bell(350, -3, .7), shelf(1500, 3)), high=lambda y: fx(y, bell(350, -4, .7), shelf(1500, 2)), everybody=lambda y: fx(y, bell(350, -4, .7), shelf(1500, 4)), doubles=lambda y: fx(y, bell(300, -3, .7), shelf(1500, 4)), lead=lambda y: y)
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(fingers=6, twelve=5, strum=7, mandolin=5, banjo=5, piano=6, harmonium=4, steel=5, fiddle=4, everybody=3, glow=4),
            hall=USUAL["hall"] | dict(lead=.17, everybody=.24, high=.3, people=.42, ask=.3, steel=.16, fiddle=.16, twelve=.09, fingers=.07, mandolin=.1, banjo=.08, harmonium=.08, kick=.02), near=USUAL["near"] | dict(lead=.13, kick=.06, twelve=.1, mandolin=.1, banjo=.1, upright=.04), stops=STOPS, loud="c3", goal=-10.3, asis=("drums",),
            crew=("after", "people", "self", "far", "asks"), throw=None, clear=dict(low=5, strums=7, hands=5, chord=4, figure=2.5), sides=.2, wide_from=125, lifts=page.lifts(), wide=dict(strum=5, twelve=4, fingers=2, mandolin=3, piano=6, harmonium=3, cello=3, glow=5, fiddle=4, everybody=4, people=2, high=4, ask=4, joiners=4, steel=3))

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
