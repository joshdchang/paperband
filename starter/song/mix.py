"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys

from soundings.desk import GONE, Desk  # noqa: F401
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

BUS = dict(drums=dict(kick=0, snare=0, hat=0), bass=dict(bass=0), guitars=dict(piano=0), crew=dict(others=0, joiners=0), voice=dict(lead=0), world=dict(place=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(verse=(-9, -6), lift=2.5),
    bass=dict(lift=1),
    guitars=dict(open=(-6, -4), verse=(-6, -4), lift=0, end=(-4, -9)),
    crew=dict(verse=-10, lift=-6),
)
SING = dict(verse=0, lift=1.5)  # the singer herself, dB
FADE = dict(open=-2, verse=(-3, -2), lift=.5, end=-3)  # one last hand on everything
TONE = dict(lead=lambda y: fx(y, bell(280, -3, .8), bell(3000, 2.5, .8), shelf(7000, 3)), others=lambda y: fx(y, bell(320, -4), shelf(4000, 2)))
YIELDS = dict(piano=4)
HALL, NEAR = dict(lead=.1, others=.15, piano=.15, snare=.06), dict(lead=.1, others=.2, piano=.1)

DESK = Desk(SCORE, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="lift")

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""  # soundings mix pre..chorus
    DESK.export(SLUG + part, y, TITLE)
    if not part:
        DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only" + part, DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
