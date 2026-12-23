"""Levels, section by section, in dB against the singer, and what happens once."""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8, snare=8), bass=dict(bass=0), guitars=dict(left=0, right=0), solo=dict(tune=0), wall=dict(ring=0), tower=dict(belfry=3, street=-9, ropes=2, oak=0), door=dict(other=0), voice=dict(lead=0))
PLAN = dict(drums=dict(rounds=5, v1=0, c1=5, v2=0, c2=5.5, cross=(-1, 5), days=(-4, 4), dodge=4, c3=6.5, home=2), bass=dict(c1=4.5, v2=0, c2=5, cross=4, days=(0, 4), dodge=3, c3=5.5, home=0),
            guitars=dict(rounds=.5, v1=-1, c1=1, v2=-1, c2=1.5, cross=(-1, 4), days=(-4, 1), dodge=-1, c3=2.5), solo=dict(cross=3), wall=dict(rounds=-1, c1=-3, c2=-2.5, cross=-5, days=-3, dodge=-2, c3=-1.5, home=-3), door=dict(c2=-5, c3=-3))
SING = dict(v1=3.5, c1=5.5, v2=3, c2=6, cross=2.5, days=2.5, dodge=3, c3=6.5, home=8, last=1.5)
FADE = dict(open=0, last=0)

# How near the bells are, bar by bar. The first six are the loudest thing until the first chorus; when the band stops at the end there is nothing else.
BELLS = dict(belfry=[(b, -2) for k in ("c1", "c2") for b in range(s.S(k), s.S(k) + 9)] + [(b, 10.5) for b in range(s.S("rounds") + 3)] + [(s.S("rounds", k), 6) for k in (3, 4, 5)] + [(b, 2.5) for b in range(s.S("cross", 9), s.S("days"))] + [(b, 5 if b < s.S("c3") + 3 else -2.5) for b in range(s.S("c3"), s.S("home"))] + [(b, -.5 if b < s.S("home") + 5 else 4) for b in range(s.S("home"), s.total)])


def treat(x, d):
    pass


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE,
            tone=USUAL["tone"] | dict(lead=lambda y: fx(y, bell(330, -2, .7), bell(2500, 3.5, .8), shelf(7000, 1)), belfry=lambda y: fx(y, bell(1700, -3, .7)), ring=lambda y: fx(y, bell(3500, 2, .7), shelf(6500, 4)), left=lambda y: fx(y, bell(2500, 1.5), shelf(6000, 2)), right=lambda y: fx(y, bell(3200, 1.5), shelf(6000, 2))),
            yields=USUAL["yields"] | dict(left=7, right=7, tune=7, ring=8, belfry=12, street=6, ropes=4), hall=USUAL["hall"] | dict(left=.05, right=.05), near=USUAL["near"] | dict(left=.08, right=.08), stops=STOPS, loud="c3", asis=("drums",),
            crew=("door",), treat=treat, throw=-18, duck=dict(bass=2.5), clear=dict(bass=5, wall=5, guitars=2.5), sides=.3, wide_from=125, lifts=page.lifts() | BELLS, wide=dict(ring=4), goal=-9.8)

if __name__ == "__main__":
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""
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
