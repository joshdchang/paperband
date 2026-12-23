"""Levels, section by section, in dB against the singer. The voice is in the wall, not on it, but nobody has to look for it. soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import moves  # noqa: F401
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import SR, bell, fx, shelf
from . import SLUG, TITLE, road
from .score import SCORE as s, SHEET as page, STOPS

HUM = "hum" in sys.argv  # soundings mix hum: the one without words, to sing over
BUS = dict(drums=KIT | dict(kick=8, snare=7.5, hats=-9, over=-5), bass=dict(bass=0), walls=dict(wall=0, wide=0, wash=-12, sweep=1), tune=dict(tune=0, above=-7), top=dict(shine=0), bed=dict(bed=0), crowd=dict(others=0), voice={"hummed" if HUM else "lead": 0}, near=dict(again=0, third=-1),
           van=dict(chime=-2, engine=0, tyres=1, brake=0, comb=1, night=0))
FULL = dict(c1=0, c2=.6, wheel=1, c3=1.6)
PLAN = dict(drums=dict(pass_=6.3, v1=2.2, c1=5.8, after=5.3, v2=2.2, c2=6.3, wheel=6.6, bridge=-9, half=8.2, again=-16, back=(-2, 6.5), c3=7.2, bet=5.8),
            bass=dict(pass_=5, v1=2, c1=4.5, after=4, v2=2, c2=5, wheel=5, bridge=-6, half=6.3, again=-14, back=(-1, 4), c3=5.6, bet=4.5),
            walls=dict(come=2, pass_=5.5, v1=-4, c1=2.6, after=4.5, v2=-4.5, c2=3.2, wheel=3.6, bridge=-5, half=4.2, again=-5, back=(-7, 3.5), c3=4.2, bet=3.5),
            top=dict(pass_=-6, v1=-12, c1=-8, after=-7, v2=-12, c2=-7.5, wheel=-7, half=-5, c3=-6, bet=-8), tune=dict(half=6.8, again=-12), near=dict(c1=-6, c2=-5.5, wheel=-5.5, c3=-8.5, bet=-11), bed=dict(c1=-5, c2=-4, wheel=-3.5, c3=-3), crowd=dict(c2=-7, half=2, c3=-4))
PLAN = {b: {("pass" if k == "pass_" else k): v for k, v in row.items()} for b, row in PLAN.items()}
SING = dict(v1=1.8, c1=3.4, v2=2, c2=4, wheel=4.2, bridge=1.5, half=2.5, again=0, c3=5.6, bet=5.2, stop=-1)
FADE = dict(bridge=-3, half=1.5, again=-3, stop=0)
TONE = USUAL["tone"] | dict(again=lambda y: fx(y, bell(260, -4, .7), shelf(5000, 3)), third=lambda y: fx(y, bell(260, -4, .7), shelf(5000, 3)), tune=lambda y: fx(y, bell(2600, 2, .8)), sweep=lambda y: fx(y, bell(1000, -2, .7)), wall=lambda y: fx(y, bell(1100, -2.5, .6), bell(3000, -2, .8)), wide=lambda y: fx(y, bell(350, -2, .7), bell(2700, -2.5, .8)), lead=lambda y: fx(y, bell(260, -3, .7), bell(1500, 2, .7), bell(3000, 3, .8), shelf(6500, 1)),
                            shine=lambda y: fx(y, bell(250, -8, .6), bell(900, -4, .8), shelf(5000, 4)))
TONE["hummed"] = TONE["lead"]


def treat(x, d):
    """The bass has no arm, so it is leant on here, with the same curve as everybody."""
    if "bass" in x and not d.part:
        c = road.lean(96)
        rate = 2 ** (np.interp(np.arange(s.N), np.arange(len(c)) * 96, c) / 12)
        for a, z in ((road.T - .1, road.T + 2.5), (road.BRAKE - .2, road.STOP + 1)):
            i, j = round(a * SR), round(z * SR)
            r = rate[i:j].copy()
            pos = i + np.cumsum(r) - r[0]
            pos -= (pos - np.arange(i, j)) * 0
            y = np.stack([np.interp(pos, np.arange(i, j + 4800), x["bass"][i:j + 4800, q]) for q in (0, 1)], 1).astype("f")
            w = np.clip((j - np.arange(i, j)) / 4800, 0, 1).astype("f")[:, None]
            x["bass"][i:j] = y * w + x["bass"][i:j] * (1 - w)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=dict(again=-.45, third=.45), yields=USUAL["yields"] | dict(wall=6, wide=6, wash=6, sweep=6, shine=4, bed=0), hall=USUAL["hall"] | dict(wall=.05, wide=.1, bed=.2, snare=.12, others=.25, tune=.2, hummed=USUAL["hall"]["lead"]), near=USUAL["near"] | dict(hummed=USUAL["near"]["lead"]), stops=STOPS, lead="hummed" if HUM else "lead", loud="c2", asis=("drums",), crew=("bed", "crowd", "near"), treat=treat,
            throw=-19, duck=dict(bass=2.5, walls=1.5), clear=dict(bass=5, walls=4, top=3), sides=.25, wide_from=125, wide=dict(wall=2, wide=3, shine=6, bed=7), goal=-9.8)

if __name__ == "__main__":
    DESK.build()
    SLUG += "-hummed" * HUM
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
