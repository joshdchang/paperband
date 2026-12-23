"""Levels, section by section, in dB against her, and what happens once. Every hit has room to land in: the band steps back a tenth of a second for it. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

from soundings import moves
from soundings.desk import Desk
from soundings.ensemble import DESK as USUAL, KIT
from soundings import SR
from soundings.sound import band, bell, fx, room, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=8, snare=9, hats=-9, over=-6, toms=5.5, clap=-3, air=0, shakes=-4), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), keys=dict(piano=0), bows=dict(cello=0, violin=-3), bells=dict(vibes=0),
           crowd=dict(others=0), rail=dict(boat=0), after=dict(joiners=0), air=dict(sea=0, horn=0, man=-3), voice=dict(lead=0))
PLAN = dict(
    drums=dict(harbour=(-9, -3), v1=(.5, 2), pre1=(.5, 4), h1=7, after1=4, v2=(2, 3.5), pre2=(3, 7), h2=7.5, wood=(1, 3), water=7, bridge=-6, rise=(-4, 6.5), alone=-8, h3=8.5, last=2),
    bass=dict(harbour=-2, v1=2, pre1=3, h1=7, after1=5, v2=4, pre2=4.5, h2=7.5, wood=3.5, water=7, bridge=0, rise=(0, 5), h3=8.2, last=2),
    runner=dict(harbour=(0, 1.5), v1=-1.8, pre1=-3, after1=-1, v2=-2, wood=-1.5, water=-1, bridge=-3, rise=-4, alone=-5, last=-4),
    steel=dict(v1=-11, pre1=(-9, -5), h1=-2, after1=-5, v2=-9, pre2=(-7, -3), h2=-3, rise=(-10, -2), h3=-.5, last=-6),
    wide=dict(pre1=-7, h1=-1.5, after1=-5, pre2=(-7, -2), h2=-1.5, wood=(-8, -5), water=-3.5, rise=(-9, 1), h3=1),
    keys=dict(v2=-7, h2=-6, bridge=-7, h3=-4),
    bows=dict(far=(-5, 1), harbour=(-4, 1), v1=-8, pre1=(-7, -4), h1=-8, after1=-2, v2=-8, pre2=(-6, -3), h2=-6, wood=-5, water=-9, bridge=-6, rise=(-6, -1), h3=-4, last=-3),
    bells=dict(harbour=-5, v1=-11, h1=-9, v2=-6, alone=-9),
    crowd=dict(h2=-1, wood=-3, h3=0),
    rail=dict(far=(-9, -8), water=(1, 0)),
    after=dict(v1=-7, pre1=-6, h1=-5, v2=-6, h2=-5, bridge=-7, h3=-4),
    air=dict(far=(-2, -4), harbour=(-7, -16), pre1=-5, v2=-16, water=-4, bridge=-17, rise=-16, last=(-14, -8)))
SING = dict(v1=2.2, pre1=2.6, h1=5, v2=3, pre2=3.6, h2=6, wood=4, water=4.2, bridge=3.8, rise=3.4, alone=.5, h3=7, last=3.5)
FADE = dict(far=(-3, -1), harbour=(-2, 0), h1=-.6, water=0, bridge=-.8, alone=-1.5, h3=.6, last=(-.5, -2))
PAN = dict(fingers=-.25, cello=.18, violin=-.3, vibes=.35, piano=-.12)
# The strummed guitar's top string rings at 880 to 930 Hz on F and B flat, louder than the rest of the chord. Two listeners flinched at it.
TONE = USUAL["tone"] | dict(ring=lambda y: fx(y, bell(340, -2, .7), bell(1300, -3, .7)), strum=lambda y: fx(y, bell(300, -4, .7), bell(3200, -7, .7), bell(905, -6, 3.5), shelf(6500, -4)),
                            fingers=lambda y: fx(y, bell(250, -3), bell(2600, -1.5, .7), shelf(5000, .5)), violin=lambda y: fx(y, bell(2800, -3, .8)), boat=lambda y: fx(y, bell(400, -3, .7)), lead=lambda y: fx(y, bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 4.5, .8), shelf(6500, 2)))
FAR = ("cello", "violin", "boat")


def treat(x, d):
    """It starts far out, and then somebody is sitting next to you with a guitar. After that, one thing at a time."""
    here = d.score.form
    if "far" in here:
        a = round(d.score.at(s.S("far", 2), 1.9) * SR)
        z = a + round(3.0 * SR)
        for k in FAR:  # everything before the guitar is out on the water; the guitar is beside you
            if k in x:
                y = x[k][:z].copy()
                y[a:] = 0
                x[k][:a] = 0
                x[k][:z] += .45 * band(y, 90, 2200) + 1.3 * room(band(y, 120, 2600), 3.0, 1.2, 3400)
    if "h1" in here and "pre1" in here:  # in the hole where the wood stops: the horn, and her first word coming at you backwards
        moves.back(x, d, "lead", (s.S("h1"), 0), beats=1.75, gain=-7, take=1.5)
    for name, up in (("pre1", -3), ("h1", -3), ("h2", 2)):  # where the wood stops, and the hole where the echo should be: only what hangs in the air
        if name in here:
            moves.ring_out(x, d, (s.S(name, 3), 2), gain=up)
    if "v2" in here:  # the last light goes out across the water
        moves.throw(x, d, "lead", page.when("one", 1, "v2"), beats=1.5, gain=-8)
    if "rise" in here:  # it starts as if from under the pier and comes up into the open
        moves.open_up(x, d, ("strum", "ring"), (s.S("rise", 4), 0), 16, low=500)
    if "alone" in here and "h3" in here:
        moves.back(x, d, "lead", (s.S("h3"), 0), beats=1.0, gain=-7, take=1.5)
    if "last" in here:
        moves.throw(x, d, "lead", page.when("ning", -1, "last"), beats=.6, gain=-7, times=7)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(boat=2, ring=9, strum=8, clap=2.5, vibes=4), hall=USUAL["hall"], near=USUAL["near"], stops=STOPS,
            loud="h2", asis=("drums",), duck=dict(bass=2.5, wide=1, steel=1), clear=dict(bass=6, wide=5, steel=4, keys=4, bows=2, runner=3), throw=-17, goal=-9.5, crew=("crowd", "after", "rail"), treat=treat, sides=.25, wide_from=125, lifts=page.lifts(),
            wide=dict(strum=6, ring=6, over=4, hats=3, others=6, joiners=4, fingers=3, vibes=3, violin=4, boat=4, piano=4, cello=3))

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
