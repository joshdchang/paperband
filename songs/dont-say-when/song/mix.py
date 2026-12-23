"""Levels, section by section, in dB against the singer. soundings mix [final], then soundings records to see it beside four records."""
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings.sound import band, bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=9.5, snare=3, shakes=-7, over=-6.5, hats=-20, toms=9.5), bass=dict(upright=0, under=0), picked=dict(fingers=0, second=-4), hands=dict(twelve=0, mando=-3, banjo=-9, trem=-9), strums=dict(strum=0), bows=dict(fiddle=-4, cello=4, section=-16, high=-7),
           held=dict(reeds=0, glow=-9, piano=-2), voice=dict(lead=0), others=dict(crowd=0, harm=-3), after=dict(joiners=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(open=(-3, 2), v1=0, pre=(0, 2), dark=1, c1=9.5, out=-1),
    bass=dict(open=(-2, 1), v1=0, pre=(0, 1), dark=1, c1=9, out=-1),
    picked=dict(open=0, v1=-1, pre=-3, dark=2, c1=1.5, out=(-1, -3)),
    hands=dict(open=-2, v1=-8, pre=-6, dark=-6, c1=1.5),
    strums=dict(open=-4, pre=(-10, -6), c1=1.5),
    bows=dict(open=-6, v1=-8, pre=(-9, -8), dark=-6, c1=-3, out=-6),
    held=dict(open=-6, v1=-10, pre=(-9, -7.5), dark=-6, c1=-4, out=-7),
    others=dict(c1=-1.5, out=-6), after=dict(v1=-9, pre=-8, c1=-7))
SING = dict(v1=1.5, pre=2.5, c1=5.7, out=3)  # the singer herself, dB
FADE = dict(open=-1, v1=-2, pre=-1.5, dark=-2, out=(0, -4))
TONE = USUAL["tone"] | dict(fingers=lambda y: fx(y, bell(220, -2), shelf(4000, 3)), twelve=lambda y: fx(y, bell(250, -3), shelf(4000, 5)), mando=lambda y: fx(y, shelf(4000, 1.5)), banjo=lambda y: fx(y, shelf(3000, -4)),
                            strum=lambda y: fx(y, bell(180, 1.5, .8), bell(3800, -2, .8), shelf(5500, 7)), section=lambda y: band(y, 150, 5000), fiddle=lambda y: fx(y, bell(2600, 1, .8)), reeds=lambda y: fx(y, bell(400, -2, .7), shelf(2500, -3)), glow=lambda y: band(y, 160, 4200),
                            shakes=lambda y: fx(y, shelf(7000, -3)))


def treat(x, d):
    """Nothing happens to anybody. They play."""


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=USUAL["yields"] | dict(twelve=5, mando=4, banjo=5, section=7, fiddle=6, reeds=3, glow=3, crowd=2.5, harm=3, high=2, trem=5), hall=USUAL["hall"] | dict(fiddle=.12, high=.2, trem=.2, harm=.22, section=.14, twelve=.08, mando=.12, banjo=.08, reeds=.08, crowd=.22), near=USUAL["near"] | dict(upright=.05, twelve=.08, mando=.1, fiddle=.1, cello=.1, reeds=.06),
            pan=dict(fingers=-.2, second=.55, twelve=.35, mando=-.5, trem=-.6, harm=.1, banjo=.6, fiddle=.35, cello=-.35, piano=-.15), stops=STOPS, loud="c1", asis=("drums",), crew=("others", "after"), treat=treat, throw=-18,
            duck=dict(bass=2.5, strums=1), clear=dict(bass=4, strums=3.5, hands=2, bows=2, held=3), sides=.3, wide_from=125, lifts=page.lifts(), wide=dict(strum=7, piano=3, section=5, glow=5, crowd=4, harm=4, high=4, joiners=4, reeds=3), goal=-10.5)

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
