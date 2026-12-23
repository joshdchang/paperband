"""Levels, section by section, in dB against the singer."""
from soundings import moves  # noqa: F401
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8.5, snare=6, hats=-15, over=-3, air=3, toms=3, shakes=0), low=dict(upright=0, sub=0), hand=dict(thumb=0), strums=dict(strum=0), water=dict(deep=0), bows=dict(cello=0),
           after=dict(joiners=0), crowd=dict(everybody=0, below=-4), far=dict(steel=0), reeds=dict(harmonium=0), keys=dict(piano=0), voice=dict(lead=0), place=dict(steps=3.5, splash=-3, drop=-9, boards=1, drips=-8, bubbles=-4))
PLAN = dict(
    drums=dict(c1=(5.5, 6), v1=(-4, -1), up=0, v2=(0, 2), c2=(6.5, 7), down=-1, c3=(7.5, 8.5)),
    low=dict(v1=(-3, -1), c1=(3, 3.5), up=-1, v2=(-2, 0), c2=(3.5, 4), down=(1, 1.5), c3=(4, 4.5), end=(2, 0)),
    hand=dict(v1=(-1.5, -2.5), c1=-6, up=2, v2=-2, c2=-6, c3=-6),
    strums=dict(c1=(-4.5, -3.5), v2=(-13, -9), c2=(-4.5, -3.5), c3=(-4, -3)),
    water=dict(run=-10, under=4.5, v1=(-9, -13), c1=(-2.5, -2), up=(-14, -40), c2=(-2, -1.5), down=(-1, 0), again=0, c3=(-1, 0), end=(4, 1)),
    bows=dict(v1=(-12, -8), v2=-9),
    after=dict(v1=-8),
    crowd=dict(c2=-3, down=-5, c3=(-3.5, -2)),
    far=dict(c1=-9, up=-6, v2=-9, c2=-8, c3=-10, end=-7),
    reeds=dict(v1=(-12, -9), v2=-10, c2=-10, c3=(-9, -8)),
    keys=dict(c2=-10, c3=(-9.5, -8.5)))
SING = dict(v1=2.4, c1=5, v2=2.8, c2=6.6, down=2.6, c3=7.8)
FADE = dict(run=-1, under=0, v1=-1, c1=-.4, up=-1, v2=-1, c2=0, down=-1.2, again=0, c3=(.6, 1.2), end=(0, -2))
TONE = USUAL["tone"] | dict(lead=lambda y: fx(y, bell(330, -2, .7), shelf(1500, 2.5)), thumb=lambda y: fx(y, bell(160, -6, .8), bell(330, -3, .8), shelf(900, 6), shelf(3500, 0)), strum=lambda y: fx(y, bell(200, -7, .7), shelf(900, 7), shelf(3000, 5)), cello=lambda y: fx(y, bell(260, -4, .7), bell(1500, 2, .7)))
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=USUAL["yields"] | dict(thumb=4, strum=9, deep=6), hall=USUAL["hall"] | dict(lead=.17, thumb=.07, joiners=.3, everybody=.28, below=.2, steel=.3, piano=.15, harmonium=.08, kick=.02), near=USUAL["near"] | dict(lead=.13, thumb=.1, kick=.05, upright=.04),
            stops=STOPS, loud="c3", goal=-11, asis=("drums",), crew=("after", "crowd"), throw=None, clear=dict(low=4, strums=6, water=3), sides=.2, wide_from=125, lifts=page.lifts(), wide=dict(strum=5, cello=3, joiners=4, thumb=2, everybody=5, piano=5, harmonium=4, steel=2))

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
