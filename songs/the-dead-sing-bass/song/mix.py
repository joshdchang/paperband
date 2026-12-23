"""Levels, section by section, in dB against her, and what happens once. The square is in a room; the break and the sub are in no room at all, so when they arrive the walls go. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import moves
from soundings.desk import Desk
from soundings.sound import SR, band, bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=dict(brk=0, kick=5.5, snare=3), floor=dict(sub=0), tramp=dict(feet=0, below=1), sides=dict(treble=-3, alto=-3.5, tenor=-1.5, walls=3), man=dict(keyer=0), right=dict(bass_side=0), under=dict(lows=0), dead=dict(dead=0, early=0), cellar=dict(cellar=0), hits=dict(stab=0), place=dict(chair=0, breath=0, hum=0), voice=dict(lead=0))
PLAN = dict(
    drums={"square": 6, "break": 6, "v1": 2, "pre1": (2, 5), "c1": 6.5, "after1": 7, "v2": 2, "pre2": (2, 5), "c2": 8.3, "window": (0, 7), "c3": (8.5, 10), "shapes": (8.5, 10), "out": (5, 0)},
    floor={"c1": 6.5, "after1": 8, "v2": 4, "pre2": 4.5, "c2": 9, "floor": 2.5, "window": 2.5, "c3": 7.5, "shapes": 7.5, "out": 7, "dead": 7},
    tramp={"open": 2, "square": 4, "break": 3, "v1": 0, "pre1": 0, "c1": 0, "after1": 1, "v2": -4, "pre2": (0, 4), "c2": 0, "floor": 1.5, "window": -1, "c3": 2, "shapes": 2, "out": 2, "dead": 1},
    sides={"open": 6, "square": 8, "break": 5, "v1": 1, "pre1": 3, "after1": 4, "c2": 3, "c3": (3, 7), "shapes": (6, 7.5), "out": 0},
    man=dict(open=0), right=dict(last=(-4, 1)), under={"c2": -9, "floor": -11, "c3": -20, "shapes": -20, "out": (-5, 0), "dead": (0, 1)}, dead={"c1": 11, "v2": (5, 10), "c2": 10, "floor": 2, "window": 4, "c3": (9.5, 11), "shapes": (10, 12)}, cellar={"floor": 2.5, "window": (3, 3)},
    hits={"pre1": -7, "c1": -3, "after1": -4, "pre2": -7, "c2": -4, "c3": -2, "shapes": -3})
SING = dict(v1=2.5, pre1=3, c1=5.5, v2=1.5, pre2=3, c2=6, floor=-1.5, window=1, c3=7.5, out=4.5)
FADE = {}
TONE = dict(brk=lambda y: fx(band(y, 95, 16000), bell(4800, -4, .7)), dead=lambda y: fx(y, bell(260, -6, .8), bell(850, 2, .8), bell(2600, 7, .8)), treble=lambda y: fx(y, bell(400, -3, .8), shelf(5000, 4)), alto=lambda y: fx(y, bell(350, -4, .8), shelf(5000, 2)), tenor=lambda y: fx(y, bell(300, -5, .8), shelf(5000, 2)), lead=lambda y: fx(band(y, 120, 16000), bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 3.5, .8), shelf(5000, 3)))


def treat(x, d):
    here = d.score.form
    if "sub" in x:  # where somebody low comes in, the sub steps back for the front of the syllable, or it is one long note with people in it somewhere
        dip = np.zeros(s.N, "f")
        for row in page.sings("dead", 56) + page.sings("early", 56):
            for t, _, long, *_ in row:
                a = round((t - .03) * SR)
                shape = np.interp(np.arange(round(.3 * SR)) / SR, [0, .025, .13, .3], [0, 1, 1, 0]).astype("f")
                m = min(len(shape), s.N - a)
                dip[a: a + m] = np.maximum(dip[a: a + m], shape[:m])
        x["sub"] = x["sub"] * (10 ** (-9 * dip / 20))[:, None]
        if "brk" in x:  # and the break leans back a little from every word of theirs
            x["brk"] = x["brk"] * (10 ** (-2.5 * dip / 20))[:, None]
    if "c1" in here and "lead" in x:  # the last word before the floor goes round the walls while the floor comes up
        moves.throw(x, d, "lead", (s.S("c1", 3), 0), beats=3.6, every=.75, times=4, gain=-9)
    if "brk" in x:  # while she talks, the tops of the break stay in the case, so that the choruses have something to open
        dull = np.interp(np.arange(s.N) / SR, *zip(*[p for k in ("v1", "v2") if k in here for a, z in [s.edges(k)] for p in ((a - .02, 0), (a, 1), (z - .3, .9), (z, 0))] or [(0, 0)])).astype("f")[:, None]
        x["brk"] = x["brk"] * (1 - dull) + fx(x["brk"], shelf(4500, -9)) * dull
    if "brk" in x and "c3" in here:  # and in the last chorus they are all the way out
        a, z = s.edges("c3")[0], s.edges("shapes")[1]
        lit = np.interp(np.arange(s.N) / SR, [a - .02, a, z, z + 1], [0, 1, 1, 0]).astype("f")[:, None]
        x["brk"] = x["brk"] * (1 - lit) + fx(x["brk"], shelf(6500, 3)) * lit
    if "feet" in x and "out" in here:  # by the end it is boots on boards in the dark, and nothing metal
        far = np.interp(np.arange(s.N) / SR, [s.edges("out")[0], s.edges("dead")[0]], [0, 1]).astype("f")[:, None]
        x["feet"] = x["feet"] * (1 - far) + fx(x["feet"], shelf(1800, -7)) * far
    if "floor" in here and "below" in x:  # somebody puts her foot back: the stamp, the other way round
        moves.back(x, d, "below", (s.S("floor", 6), 0), beats=1.5, gain=3, take=1.5, lo=40, hi=2500)
    if "c3" in here and "lead" in x:
        moves.throw(x, d, "lead", (s.S("c3", 12), 2), beats=1.9, every=.75, times=5, gain=-8)
    if "c1" in here and "lead" in x:  # "up" escapes into the hole it leaves
        moves.throw(x, d, "lead", (s.S("c1", 6), 0), beats=1, every=.75, times=6, gain=-6)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=dict(stab=7, tenor=6, treble=3, alto=5, walls=5, brk=1.5, lows=2, dead=4), hall=dict(lead=.09), near=dict(lead=.12), stops=STOPS, loud="c2", asis=("drums", "place"),
            duck=dict(floor=2), clear=dict(floor=5, sides=4.5, hits=3, dead=4), throw=None, goal=-9.5, crew=("sides", "right", "under", "man", "dead"), treat=treat, sides=.35, wide_from=125, lifts=page.lifts(), wide=dict(dead=4, walls=4, stab=5, brk=7, snare=3))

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
