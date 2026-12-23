"""Levels, section by section, in dB against the singer. soundings mix [final]"""
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings.sound import band, bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=6.5, snare=4, hats=-14, over=-9, air=2), low=dict(upright=0), one=dict(figure=0), rows=dict(twelve=0, mando=-3, banjo=-7), hands=dict(strum=0), keys=dict(keys=0), bows=dict(cello=0, fiddle=0), ground=dict(reeds=0, glow=-2),
           after=dict(joiners=0), valley=dict(crowd=0), scene=dict(match=0, fires=0, bird=0), voice=dict(lead=0))
PLAN = dict(
    drums=dict(v1=(-4, -2), pre=(-1, 1), c1=(3.5, 4), go=(3, 0), v2=-3, c2=(3.5, 4.5), dawn=(-6, 3), c3=(4.5, 5), out=(0, -6)),
    low=dict(open=-2, v1=-2.5, pre=-1.5, c1=2, go=(2, -1), v2=-2.5, c2=2, dawn=(-4, 0), c3=2.5, out=(1, -4)),
    one=dict(open=(-1, 2), v1=-3, pre=-3.5, c1=(-2, 0), go=(1, 1), v2=-4, c2=(-1.5, 0), dawn=(-3, -3), c3=(-1, 0), out=(1, 2)),
    rows=dict(open=(-4, -1), v1=(-11, -9), pre=-8, c1=(-5, -4), go=-2, v2=-9, c2=(-5, -3.5), dawn=(-9, -6), c3=(-3.5, -3), out=(-3, -8)),
    hands=dict(c1=(-3, -2), go=-3, c2=(-2, -1), c3=(-1, 0)),
    keys=dict(c1=-10, go=-5, c2=(-10, -8), c3=-8),
    bows=dict(open=-6, v1=-9, pre=(-8, -5), c1=(-9, -11), go=-7, v2=-9, c2=(-10, -8), dawn=(-7, -5), c3=(-8, -7), out=-6),
    ground=dict(pre=(-14, -10), c1=(-15, -17), go=-12, c2=-16, dawn=(-14, -10), c3=(-14, -15), out=-10),
    after=dict(c1=(-8, -10), c2=-9, c3=-8), valley=dict(c1=-8, go=-4, c2=(-2, -5), dawn=(-8, -6), c3=(-4, -2.5), out=-4),
    scene=dict(open=0, pre=-9, c1=-8, v2=-7, c2=-8, dawn=-9, c3=-8, out=-4))
SING = dict(v1=2, pre=3, c1=5, v2=2.5, c2=5, dawn=3.5, c3=5.5, out=3)
FADE = dict(open=-3, v1=-3, pre=(-2.5, -1.5), c1=(-3, -2), go=(-2.5, -4), v2=-4.5, c2=(-2.5, 0), dawn=(-6, -.5), c3=0, out=(-1, -5))
TONE = USUAL["tone"] | dict(lead=lambda y: y, figure=lambda y: fx(y, bell(210, -3), shelf(1300, 4), shelf(5000, 3)), twelve=lambda y: fx(y, bell(230, -4), shelf(1500, 2), shelf(5000, 1)), mando=lambda y: fx(y, bell(3200, -4, .8), shelf(5500, -4)), banjo=lambda y: fx(y, bell(900, -2), shelf(4000, -4)),
                            strum=lambda y: fx(y, bell(220, -5), shelf(1500, 3), shelf(4500, 5)), fiddle=lambda y: fx(y, bell(400, -3), shelf(1000, 4)), keys=lambda y: fx(y, bell(300, -3), shelf(1000, 5)), reeds=lambda y: fx(band(y, 110, 3500), bell(420, -3)), glow=lambda y: band(y, 180, 4500), crowd=lambda y: fx(y, bell(420, -3, .7)))
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=dict(mando=-.7, banjo=.75, keys=.4, cello=-.2), yields=USUAL["yields"] | dict(figure=6, twelve=7, mando=5, banjo=5, strum=9, keys=7, fiddle=3, reeds=4, glow=4, crowd=3),
            hall=USUAL["hall"] | dict(lead=.17, figure=.08, twelve=.12, mando=.14, banjo=.12, fiddle=.1, crowd=.26), near=USUAL["near"] | dict(lead=.13, figure=.1, twelve=.12, mando=.12, upright=.05), stops=STOPS, loud="c3", asis=("drums", "scene"), crew=("after", "valley"), throw=-19,
            duck=dict(low=2.5, hands=1, ground=1.5), clear=dict(low=4, hands=4, rows=2, one=1.5, keys=3, bows=2, ground=3), sides=.5, wide_from=125, lifts=page.lifts(), wide=dict(strum=7, twelve=3, mando=2, keys=5, glow=6, reeds=5, crowd=6, joiners=5, cello=3, fiddle=3), goal=-11)

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
