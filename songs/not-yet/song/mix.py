"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys

import numpy as np

from soundings.desk import Desk
from soundings.sound import SR, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, STOPS

BUS = dict(
    drums=dict(kick=0, snare=-2, hat=-4, boom=-9),
    bass=dict(bass=0),
    toys=dict(riff=-1, porch=0, strum=-7, bells=-6),
    pads=dict(air=0, pulse=-2, glass=-3),
    crew=dict(twins=0, above=-1, street=-2),
    street_=dict(callers=0),
    ball=dict(bounce=1, lamps=-5, tone=7, swell=7),
    voice=dict(lead=0),
    world=dict(scene=0, truck=0))
# (start, end) moves through the section. A section left out is silent on that bus; a bus left out keeps its recorded level.
PLAN = dict(
    drums=dict(open=(-14, -4), ride=1, verse=(-1, 1), pre=(0, 3), chorus=6, coast=0, verse2=(.5, 2.5), pre2=(1.5, 4), chorus2=6.5, ball=-3, chorus3=7, climb=7.5, home=-2),
    bass=dict(verse2=0, chorus=6.5, chorus2=6.5, chorus3=7, climb=7.5),
    toys=dict(open=(-14, -7), ride=-2, verse=(-6, -3), pre=(-5, -2), chorus=(-1.5, 2), verse2=-2.5, pre2=(-4, -1), chorus2=(-.5, 2.5), chorus3=(.5, 2.5), climb=(1, 2.5)),
    pads=dict(open=(-20, -6), ride=-5, verse=(-9, -5.5), pre=(-7, -1), chorus=(-1, 4.5), coast=(-8, -16), verse2=-6, pre2=(-6, 0), chorus2=(1, 5), chorus3=(2, 5), climb=(3, 5)),
    crew=dict(verse2=-12, chorus=-7, chorus2=-4, chorus3=-2, climb=-2),
)
SING = dict(verse=0, pre=.8, chorus=4.6, verse2=.5, pre2=1.8, chorus2=4.9, chorus3=5.8, climb=6, home=-3)
FADE = dict(open=(-1, -1), ride=-1, verse=(-2.5, -1.5), pre=(-1.5, -1), chorus=(-1.8, 0), coast=-1, verse2=-2, pre2=-1.5, chorus2=(-1.3, .4), ball=(-1, 0), chorus3=(-.4, .8), climb=(.6, 1.5), home=-1)
WIDER = lambda y, k: np.stack([(1 + k) * y[:, 0] - k * y[:, 1], (1 + k) * y[:, 1] - k * y[:, 0]], 1).astype('f')  # push the sides out
TONE = dict(bass=lambda y: fx(y, bell(48, 3, .8)), air=lambda y: WIDER(fx(y, bell(1400, -3, .6)), .35), glass=lambda y: WIDER(y, .3), porch=lambda y: WIDER(fx(y, bell(1600, -5, .6)), .15), riff=lambda y: fx(y, bell(1800, -3, .7)), snare=lambda y: fx(y, bell(1700, -3, .7)), lead=lambda y: fx(y, bell(280, -1, .8), bell(3000, 2, .8), shelf(7500, 3)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2)), above=lambda y: fx(y, bell(320, -4), shelf(4000, 2)))
YIELDS = dict(strum=5, porch=6.5, air=6, glass=5, riff=3, bells=2.5, pulse=3)
HALL = dict(lead=.09, twins=.15, above=.2, street=.15, riff=.06, porch=.03, strum=.05, bells=.08, snare=.05, pulse=.12)
NEAR = dict(lead=.1, twins=.2, above=.2, street=.2, strum=.12, riff=.12, snare=.12, hat=.05)


def pump(x, desk):
    """Everything soft ducks under the kick in the big sections and swells back before the next one: the whole street breathes with the beat."""
    hit = desk.follow(np.sqrt((x["kick"][: len(x["kick"]) // 480 * 480].reshape(-1, 960) ** 2).mean(1)), .11)
    hit = np.clip(hit / (np.percentile(hit, 98) + 1e-9), 0, 1)
    deep = desk.by_section(dict(ride=2, verse=2, pre=3, chorus=6, verse2=3, pre2=4, chorus2=6.5, chorus3=6.5, climb=6))
    g = desk.curve(db(-deep * hit))
    for k in ("air", "glass"):
        x[k] = x[k] * g


DESK = Desk(SCORE, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="chorus2", treat=pump, asis=("drums", "world", "ball", "street_", "pads"),
            duck=dict(bass=2.5, toys=1), throw=-14)

AIR = lambda y: fx(y, bell(280, -1.5, .7), bell(2600, 1.5, .6), shelf(6500, 3))  # a door slam and a light bulb are dark things; this opens the window

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(AIR(DESK.total()))
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only", DESK.master(AIR(DESK.total(DESK.voices))), TITLE + " (band only)")
