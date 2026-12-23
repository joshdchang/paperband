"""Levels, section by section, in dB against her, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings import moves
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=9.5, foot=5, snare=8.5, hats=-10, over=-7, toms=5, clap=-4, air=0, shakes=-3), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), keys=dict(piano=0), window=dict(far=0), bows=dict(cello=0, violin=-3),
           people=dict(street=0), after=dict(joiners=0), self=dict(doubles=0), kitchen=dict(hums=0), voice=dict(lead=0), place=dict(hum=0, fan=-9, switch=-1, crowd=1, night=-14))
PLAN = dict(
    drums=dict(dark=(-7, -3), v1=(-1, 1.5), pre1=(2, 3.5), h1=6.8, after1=5.5, v2=(0, 2.5), pre2=(3, 7), h2=7.5, after2=7.2, bridge=(-6, -1), flicker=5, h3=8.4, h4=8.8, last=-3),
    bass=dict(h1=6, after1=5, v2=3, pre2=(3.5, 4.5), h2=6.5, after2=6.3, h3=7.2, h4=7.5),
    runner=dict(kitchen=-1, dark=(0, 1), v1=-2.5, pre1=-3, h1=-9, after1=-1.5, v2=-3, pre2=-4, after2=-6, bridge=-3, h4=-7, last=(0, -3)),
    steel=dict(pre1=-7, h1=-1.5, after1=-4, pre2=(-8, -3), h2=-.5, after2=-1.5, bridge=-8, flicker=0, h3=1, h4=1.5),
    keys=dict(h1=-6, h2=-5, after2=-6, h3=-4, h4=-4),
    window=dict(dark=-9, pre1=-9, v2=-7, bridge=-8),
    bows=dict(v1=-9, pre1=(-8, -5), h1=-8, v2=-8, pre2=-5, h2=-5.5, after2=-6, bridge=(-8, -3), h3=-3.5, h4=-2.5),
    people=dict(h1=-6, after1=-.5, h2=-2, after2=-3, h3=-1.5, h4=2),
    after=dict(v1=-8, pre1=-7, h1=-6, v2=-7, pre2=-5, bridge=-7, h4=-4),
    self=dict(h1=-13, h2=-9.5, after2=-10, h3=-8, h4=-7),
    kitchen=dict(kitchen=-3.5))
SING = dict(v1=2.4, pre1=3, h1=5, v2=3, pre2=4, h2=5.8, after2=5, bridge=3, flicker=5, h3=6.8, h4=7.2, last=1.5)
FADE = dict(kitchen=-1, dark=(-2.5, -1), v1=-.8, h1=-.5, v2=(-2, -.8), pre2=(-.5, 0), bridge=(-1.5, -.5), h3=.5, h4=.7, last=-2, home=-2)
PAN = dict(fingers=-.12, cello=.18, violin=-.3, piano=.15, far=.55)
TONE = USUAL["tone"] | dict(strum=lambda y: fx(y, bell(300, -4, .7), bell(3200, -6, .7), shelf(6500, -3)), fingers=lambda y: fx(y, bell(220, -2.5), bell(2600, -1, .7), shelf(5000, 1.5)), violin=lambda y: fx(y, bell(2800, -3, .8)),
                            street=lambda y: fx(y, bell(330, -3, .7), bell(1700, 2, .8)), lead=lambda y: fx(y, bell(260, -2, .7), bell(1400, 1.8, .7), bell(2900, 4.5, .8), shelf(6500, 2)))


def treat(x, d):
    """One thing at a time, and each only once."""
    here = d.score.form
    if "h1" in here and "pre1" in here:  # out of the breath before the first chorus: her first word coming at you backwards
        moves.back(x, d, "lead", (s.S("h1"), 0), beats=1.75, gain=-8, take=1.5)
    if "h1" in here:  # the hole nobody fills: only what hangs in the air
        moves.ring_out(x, d, (s.S("h1", 3), 2), gain=-3)
    if "pre2" in here:  # everything in the house lets go
        moves.throw(x, d, "lead", page.when("go", 0, "pre2"), beats=1, gain=-9)
    if "h4" in here:
        moves.ring_out(x, d, (s.S("h4", 7), 3.5), gain=0)
    if "last" in here:
        moves.throw(x, d, "lead", page.when("lights", 0, "last"), beats=1.5, gain=-10, times=3)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(strum=8, clap=2.5, street=3, far=4), hall=USUAL["hall"], near=USUAL["near"], stops=STOPS, loud="h2", asis=("drums", "place"), crew=("people", "after", "self", "kitchen"), treat=treat,
            throw=-17, goal=-9.5, duck=dict(bass=3.5, steel=1), clear=dict(bass=8, steel=4, keys=4, bows=2, runner=2.5), sides=.25, wide_from=125, lifts=page.lifts(),
            wide=dict(strum=6, over=4, hats=3, street=6, joiners=4, fingers=3, violin=4, piano=4, cello=3))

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
