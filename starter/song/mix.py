"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings import moves  # noqa: F401
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8, snare=9), bass=dict(bass=0), steel=dict(strum=0), keys=dict(piano=0), bows=dict(cello=0), bells=dict(vibes=0), after=dict(joiners=0), voice=dict(lead=0), air=dict(place=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(drums=dict(verse=(-3, 0), lift=7), bass=dict(lift=7), steel=dict(lift=-3), keys=dict(open=(-6, -4), verse=(-6, -4), end=(-4, -9)), bows=dict(verse=-9, lift=-7), bells=dict(lift=-9), after=dict(verse=-7))
SING = dict(verse=2.2, lift=5)  # the singer herself, dB
FADE = dict(open=-2, end=-3)  # one last hand on everything


def treat(x, d):
    """One thing at a time, and each only once: see soundings/moves.py. moves.back(x, d, "lead", (s.S("lift"), 0)) plays her first word backwards into itself."""


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=USUAL["tone"], yields=USUAL["yields"] | dict(strum=8), hall=USUAL["hall"], near=USUAL["near"], stops=STOPS, loud="lift", asis=("drums",), crew=("after",), treat=treat, throw=-17,
            duck=dict(bass=2.5, steel=1), clear=dict(bass=6, steel=4, keys=3, bows=2), sides=.25, wide_from=125, lifts=page.lifts(), wide=dict(strum=6, piano=4, cello=3, vibes=3, joiners=4))

if __name__ == "__main__":
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""  # soundings mix pre..chorus
    with ThreadPoolExecutor(2) as c:
        full = c.submit(lambda: DESK.master(DESK.total()))
        bare = c.submit(lambda: DESK.master(DESK.total(DESK.voices))) if "final" in sys.argv else None
        y = full.result()
        DESK.export(SLUG + part, y, TITLE)
        if bare:
            DESK.export(SLUG + "-band-only" + part, bare.result(), TITLE + " (band only)")
    if not part:
        DESK.note_form()
    DESK.report(y)
