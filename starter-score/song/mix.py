"""Levels, section by section, in dB against the lead, and what happens once. soundings mix [final]"""

from soundings import moves  # noqa: F401
from soundings.mixer import Desk
from soundings.ensemble import DESK as USUAL, KIT
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8, snare=9), bass=dict(bass=0), steel=dict(strum=0), keys=dict(figure=0), bows=dict(cello=0), voice=dict(lead=0), air=dict(place=0))
# (start, end) moves through the section. A section left out is silent on that bus. Where the lead is silent these are measured from where it would have been, so the opening has a level too.
PLAN = dict(drums=dict(walk=(-6, -3), wide=6), bass=dict(walk=-2, wide=6), steel=dict(wide=-3), keys=dict(open=(-3, -1), walk=-2, wide=-2, end=(-2, -7)), bows=dict(walk=-10, wide=-7))
SING = dict(walk=0, wide=4)  # the lead itself, dB
FADE = dict(open=-2, end=-3)  # one last hand on everything


def treat(x, d):
    """One thing at a time, and each only once: see soundings/moves.py. moves.suck(x, d, (s.S("wide"), 0)) pulls everybody but the lead backwards into the cut."""


# The band-only file is this without the lead: for a singer, or for under talk
DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=USUAL["tone"], yields=USUAL["yields"] | dict(strum=8, figure=3), hall=USUAL["hall"] | dict(figure=.1), near=USUAL["near"] | dict(figure=.06), stops=STOPS, loud="wide",
            asis=("drums",), crew=(), treat=treat, throw=-17, duck=dict(bass=2.5, steel=1), clear=dict(bass=6, steel=4, keys=3, bows=2), sides=.25, wide_from=125, lifts=page.lifts(), wide=dict(strum=6, cello=3))

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
