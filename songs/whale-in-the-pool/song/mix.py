"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.desk import Desk
from soundings import SR
from soundings.sound import band, bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

s = SCORE
BUS = dict(
    drums=dict(kick=0, snare=9, top=4, sprinkler=-13, slaps=-5), bass=dict(bass=0), guitars=dict(picked=0, scuffl=0, scuffr=0, answer=1, vibes=-7),
    whale=dict(whale=0), pod=dict(pod=0), crew=dict(twins=0, above=-1, street=1), chest=dict(low=0), voice=dict(lead=0),
    bells=dict(rungs=0), dive=dict(board=-3, splash=2), world=dict(place=2, under=-3))
PLAN = dict(
    drums=dict(open=-15, dive=(-5, -2), verse=(-2, .5), lift=(-3, 0), chorus=4.5, verse2=1.5, lift2=(-1, 2), chorus2=5.5, floor=(-7, -2), chorus3=6.5, flood=(6, 2), end=-20),
    bass=dict(chorus=4, verse2=0, chorus2=4.5, floor=-3, chorus3=5, flood=(4.5, 3)),
    guitars=dict(open=(-14, -11), dive=(-6.5, -2.5), verse=(-2, .5), lift=(-5, -2), chorus=4, verse2=0, lift2=(-3, .5), chorus2=5, floor=(-7, -4), chorus3=5.5, flood=(5, 1.5)),
    whale=dict(dive=(1, 0), verse=-7, lift=-7, lift2=-6, chorus=-2, verse2=-8, chorus2=-1, floor=-.5, chorus3=0, flood=2, end=-3),
    pod=dict(dive=(-10, -6), verse=-10, lift=-8, lift2=-7, chorus=-8, verse2=-10, chorus2=-7, floor=-7, chorus3=-6, flood=-5),
    crew=dict(chorus=-7, verse2=-8, chorus2=-3.5, chorus3=-1.5, flood=(1, 3)),
    chest=dict(verse=-3, lift=-4, chorus=-6, verse2=-2.5, lift2=-4, chorus2=-6, floor=-2, chorus3=-6, flood=-6, end=-3),
    bells=dict(open=-4, lift=-9, lift2=-8, floor=-8, end=-5),
)
SING = dict(verse=0, lift=.3, chorus=4.6, verse2=0, lift2=.6, chorus2=5.0, floor=-.8, chorus3=5.8, flood=5.0, end=-2.5)
FADE = dict(open=0, dive=0, verse=(-.8, -.8), lift=(-.8, -.6), chorus=0, verse2=-1.2, lift2=-.8, chorus2=.3, floor=(-3.5, -1.5), chorus3=.8, flood=(.8, -1.8), end=-2.5)
TONE = dict(
    whale=lambda y: fx(y, comp(-32, 3, 25, 220), bell(1050, -2, .8)),  # its own cry swells a lot; the tune still has to be heard
    bass=lambda y: fx(y, bell(46, 8, .8), bell(95, -2.5, 1.0)), kick=lambda y: fx(y, bell(48, 3, .9), bell(90, -3.5, 1.0), shelf(3000, 3)),
    scuffl=lambda y: fx(y, bell(180, -3, .8), shelf(3600, 4)), scuffr=lambda y: fx(y, bell(180, -3, .8), shelf(3600, 4)), top=lambda y: fx(y, shelf(7000, 4)),
    lead=lambda y: fx(y, bell(220, 2, .8), bell(800, -2.5, 1.0), bell(2000, 2.5, .7)), low=lambda y: fx(y, bell(170, 2, .8), bell(400, -2.5, .9)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2)), above=lambda y: fx(y, bell(320, -4), shelf(4000, 1)),
    street=lambda y: fx(y, bell(300, -3), shelf(4000, 1)))
YIELDS = dict(picked=4, scuffl=4.5, scuffr=4.5, answer=2, whale=1.5, pod=3, top=1.5)
HALL = dict(lead=.08, low=.05, twins=.16, above=.2, street=.24, picked=.10, scuffl=.05, scuffr=.05, answer=.16, vibes=.2, whale=.42, pod=.2, snare=.09, slaps=.12, rungs=.42, board=.06, splash=.10)
NEAR = dict(lead=.1, twins=.2, street=.2, picked=.12, scuffl=.14, scuffr=.14, snare=.15, top=.06, kick=.03, board=.1)


def water(x, desk):
    """Where everybody's head is. At the first splash everything goes under with her, and it is up again by the end of the verse; on the floor it goes all the way down. She never does."""
    A = s.at
    # (seconds, how far up: 0 is the bottom, 1 is out)
    line = [(0, 1), (A(s.S("dive")) - .01, 1), (A(s.S("dive")) + .03, .1), (A(s.S("dive")) + .9, .45), (A(s.S("verse")), .6), (A(s.S("verse", 4)), .75), (A(s.S("verse", 8)), 1), (A(s.S("chorus2", 15), 2), 1),
            (A(s.S("floor")), .08), (A(s.S("floor", 6)), .18), (A(s.S("floor", 8)), .4), (A(s.S("floor", 10)), 1), (s.N / SR, 1)]
    up = np.interp(np.arange(s.N) / SR, *zip(*line)).astype("f")
    steps = [(0, 420), (.25, 900), (.5, 2000), (.75, 5000)]
    wet = np.flatnonzero(up < .999)
    parts, pre = np.split(wet, np.flatnonzero(np.diff(wet) > 1) + 1), SR // 2  # only the places that are under, and half a second for the filters to settle

    def dip(job):
        name, much, span = job
        i, j = max(0, span[0] - pre), span[-1] + 1
        raw, here, y = x[name][i:j], 1 - (1 - up[i:j]) * much, np.zeros((j - i, 2), "f")
        for n, (at, hz) in enumerate([*steps, (1, None)]):
            w = np.clip(1 - np.abs(here - at) / .25, 0, 1)[:, None].astype("f")
            if w.max() > 0:
                y += w * (band(raw, 28, hz) * (1.35 - .35 * at) if hz else raw)
        return name, span, y[span[0] - i:]
    jobs = [(name, much, span) for name, much in (("picked", 1), ("scuffl", 1), ("scuffr", 1), ("vibes", .6), ("kick", .7), ("slaps", .6), ("sprinkler", .5), ("pod", .4), ("bass", .3)) if name in x for span in parts if len(span)]
    with ThreadPoolExecutor(4) as crew:
        for name, span, y in crew.map(dip, jobs):
            x[name][span[0]: span[-1] + 1] = y

DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=dict(scuffl=-1, scuffr=1, picked=-.12, answer=.2, vibes=.3), yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="chorus3",
            asis=("drums", "world", "dive"), duck=dict(bass=2.5, guitars=1.5, pod=3, whale=1), goal=-10.4, treat=water, crew=("crew", "chest"))

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only", DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
