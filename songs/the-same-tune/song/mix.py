"""The same levels for whoever sings, so that only the singer differs."""
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=6, snare=3), low=dict(bass=0), wood=dict(pick=0), hands=dict(strum=0), voice=dict(lead=0))
PLAN = dict(drums=dict(verse=(-4, -2), lift=3), low=dict(verse=-2, lift=1.5), wood=dict(open=0, verse=-4, lift=-3, end=(-3, -1)), hands=dict(lift=-2))
SING = dict(verse=2.5, lift=5, end=2.5)
TONE = USUAL["tone"] | dict(pick=lambda y: fx(y, bell(230, -2.5), shelf(1800, 3), shelf(5000, 3)), strum=lambda y: fx(y, bell(280, -5), shelf(4000, 5)))
FADE = dict(open=-3, verse=-3, lift=0, end=(-3, -5))


def desk(bus=None, plan=None, **more):
    return Desk(s, BUS | (bus or {}), PLAN | (plan or {}), sing=SING, fade=FADE, tone=TONE, yields=USUAL["yields"] | dict(strum=8, pick=5), hall=USUAL["hall"], near=USUAL["near"] | dict(lead=.13, pick=.12), stops=STOPS, loud="lift", asis=("drums",),
                duck=dict(low=2.5, hands=1), clear=dict(low=5, hands=4, wood=2), sides=.35, wide_from=125, lifts=page.lifts(), wide=dict(strum=6, pick=4), **more)


DESK = desk()

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
