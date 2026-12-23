"""Levels, section by section, in dB against her, and what happens once. The square is in a room; the break and the sub are in no room at all, so when they arrive the walls go. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import moves
from soundings.desk import Desk
from soundings.sound import SR, band, bell, fx, shelf, trim
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=dict(brk=0, kick=5, snare=1), floor=dict(sub=0), tramp=dict(feet=0, below=1), sides=dict(treble=-1.5, alto=-2, tenor=0, walls=-2), man=dict(keyer=0), right=dict(bass_side=0), under=dict(lows=0), dead=dict(dead=0), cellar=dict(cellar=0), hits=dict(stab=0), place=dict(chair=0, breath=0, hum=0), voice=dict(lead=0))
PLAN = dict(
    drums={"square": 6, "break": 6, "v1": 2, "pre1": (2, 5), "c1": 6.5, "after1": 7, "v2": 2, "pre2": (2, 5), "c2": 7, "window": (2, 6), "c3": 8.5, "shapes": 9, "out": (6, 0)},
    floor={"c1": 7, "after1": 8, "v2": 4, "pre2": 4.5, "c2": 8, "floor": 6, "window": 5, "c3": 8, "shapes": 8.5, "out": 7, "dead": 7},
    tramp={"open": 2, "square": 4, "break": 3, "v1": 0, "pre1": 0, "c1": 0, "after1": 1, "v2": -4, "pre2": (0, 4), "c2": 0, "floor": 5, "window": 1, "c3": 2, "shapes": 2, "out": 2, "dead": 4, "last": 4},
    sides={"open": 2, "square": 7, "break": 5, "after1": 4, "c2": -2, "c3": 2, "shapes": 7, "out": 0},
    man=dict(open=0), right=dict(last=7), under={"c2": -9, "floor": -8, "c3": -12, "shapes": -12, "out": (-5, 0), "dead": (0, 1)}, dead={"c3": 6, "shapes": 6}, cellar={"floor": 6, "window": (6, 3)},
    hits={"pre1": -7, "c1": -3, "after1": -4, "pre2": -7, "c2": -4, "c3": -2, "shapes": -3})
SING = dict(v1=2.5, pre1=3, c1=5.5, v2=2.5, pre2=3, c2=6, floor=2, window=3.5, c3=6.5, out=4.5)
FADE = {}
TONE = dict(lead=lambda y: fx(y, bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 4.5, .8), shelf(6500, 2)))


def rewind(x, d, at, beats=4., take=9., names=("brk", "kick", "snare", "sub", "treble", "alto", "tenor", "walls")):
    """A hand on the record: the last bars go by backwards, slowly and then all at once, and stop."""
    t = s.at(*at)
    a, z = round((t - take * s.U) * SR), round(t * SR)
    y = sum(x[k][a:z] for k in names if k in x)[::-1]
    n = round((beats * s.U - .06) * SR)
    u = np.linspace(0, 1, n)
    speed = .5 + 3.2 * u ** 1.5
    speed[-round(.1 * SR):] *= np.linspace(1, .15, round(.1 * SR))
    k = np.cumsum(speed)
    k = np.minimum(k * (len(y) - 2) / k[-1], len(y) - 2)
    y = np.stack([np.interp(k, np.arange(len(y)), c) for c in y.T], 1).astype("f")
    y = trim(band(y, 110, 9000) * np.linspace(.5, 1, n, dtype="f")[:, None], .01, .03)
    moves._add(x, d, y, t, -5)


def treat(x, d):
    here = d.score.form
    if "c1" in here and "lead" in x:  # the last word before the floor goes round the walls while the floor comes up
        moves.throw(x, d, "lead", (s.S("c1", 3), 0), beats=3.6, every=.75, times=4, gain=-9)
    if "after1" in here and "brk" in x:
        rewind(x, d, (s.S("after1", 3), 0))
    if "floor" in here and "below" in x:  # somebody puts her foot back: the stamp, the other way round
        moves.back(x, d, "below", (s.S("floor", 11), 0), beats=1.5, gain=3, take=1.5, lo=40, hi=2500)
    if "c3" in here and "lead" in x:
        moves.throw(x, d, "lead", (s.S("c3", 12), 2), beats=1.9, every=.75, times=5, gain=-8)
    if "c1" in here and "lead" in x:  # "up" escapes into the hole it leaves
        moves.throw(x, d, "lead", (s.S("c1", 6), 0), beats=1, every=.75, times=6, gain=-6)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=dict(stab=7, tenor=4, treble=3, alto=4, walls=4, brk=1.5, lows=2, dead=4), hall=dict(lead=.09), near=dict(lead=.12), stops=STOPS, loud="c2", asis=("drums", "place"),
            duck=dict(floor=2), clear=dict(floor=3, sides=2.5, hits=2, dead=2), throw=None, goal=-9.5, crew=("sides", "right", "under", "man", "dead"), treat=treat, sides=.35, wide_from=125, lifts=page.lifts(), wide=dict(dead=4, walls=4, stab=5, brk=2))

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
