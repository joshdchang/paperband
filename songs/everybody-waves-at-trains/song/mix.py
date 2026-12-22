"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys

import numpy as np

from soundings import SR
from soundings.desk import GONE, Desk  # noqa: F401
from soundings.players.tape import passband
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

BUS = dict(
    drums=dict(kick=0, door=9, joint=3, chain=5, clink=5, puff=3, flap=0), bass=dict(bass=0), rails=dict(rail=0), pads=dict(whistles=0, roar=-3), high=dict(steam=0), horns=dict(horn=0), chimes=dict(chime=0),
    crew=dict(twins=0, above=-2), platform=dict(crowd=0), voice=dict(lead=0),
    # the field, kept at the levels it is played at: .1 is about as loud as she is
    world=dict(train=7, hills=-2, iron_by=-17, bell=-14, far_horn=-24, night=-27, rails=-23, breath=-24, under=-28))
full = lambda v, w=None, x=None: dict(chorus=v, chorus2=v if w is None else w, chorus3=v if x is None else x)
PLAN = dict(
    drums=dict(verse=(0, 2), pre=(1, 3), turn=5, verse2=3, pre2=(2, 4), post=5.5, last=(6, 4), **full(4.5, 5, 5.5)),
    bass=dict(turn=1.5, verse2=0, pre2=0, post=2, last=2.5, **full(1.5, 2, 2.5)),
    rails=dict(verse=-6, pre=(-6, -3), turn=-6, verse2=-6, pre2=(-6, -3), post=-8, last=-8, **full(-6, -7, -7)),
    pads=dict(verse=(-11, -8), pre=(-8, -4), turn=-4, verse2=-8, pre2=(-7, -3), post=-3, last=-2, **full(-4, -3.5, -3)),
    high=dict(post=-6, last=-5, chorus2=-10, chorus3=-9),
    horns=dict(turn=1, post=1, last=1, **full(-4, -3, -2)),
    chimes=dict(turn=-8, verse2=-12, chorus3=-14, last=-12),
    crew=full(-6, -3, -2) | dict(pre2=-10),
    platform=dict(post=-3, last=(-1, -2), chorus3=-5),
)
SING = dict(verse=.3, pre=.8, chorus=2, verse2=.9, pre2=1.3, chorus2=2.3, field=-2.5, chorus3=2.7, last=2.6)
FADE = dict(open=0, verse=-1.2, pre=(-1.2, -.6), verse2=-.8, field=0, chorus3=.4, last=.6)
DUCK = dict(bass=3.5, pads=4, rails=1.5, horns=2, high=2)
TONE = dict(
    kick=lambda y: fx(y, bell(58, 2, 1), bell(300, -4, .9), shelf(3500, 5)),
    flap=lambda y: fx(y, shelf(4500, -4)), chain=lambda y: fx(y, bell(3800, -4, .8)), puff=lambda y: fx(y, shelf(6500, 5)),
    door=lambda y: fx(y, bell(220, 2, 1), shelf(5000, 3)),
    bass=lambda y: fx(y, bell(75, 2, .8), bell(320, -2.5, .9), bell(900, 2, .9)),
    rail=lambda y: fx(y, bell(1700, 2, .8)),
    whistles=lambda y: fx(y, bell(300, -2, .8), bell(1800, 1.5, .8)),
    lead=lambda y: fx(y, bell(260, -2, .8), bell(3000, .5, .8), shelf(7500, 1)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 0)), above=lambda y: fx(y, bell(320, -4), shelf(4000, 0)),
    people=lambda y: fx(y, bell(320, -3)))
YIELDS = dict(whistles=4, horn=4, rail=2.5, roar=4, steam=2)
HALL = dict(flap=.22, chain=.16, puff=.08, lead=.07, twins=.14, above=.16, crowd=.2, horn=.12, steam=.25, chime=.3, bell=.3, door=.05, whistles=.1)
NEAR = dict(lead=.1, twins=.2, rail=.16, door=.12, clink=.15, chain=.18, flap=.22)


def wider(y, by):
    m = y.mean(1, keepdims=True)
    return m + (y - m) * by


def getting_small(x, desk):
    """The word SMALL. Everything on board, her included, goes away down the wrong end of a telescope, still playing, and the next bar is full size."""
    for k, by in dict(whistles=1.7, roar=1.6, horn=1.6, twins=1.4, above=1.4, crowd=1.3, steam=1.5, chain=1.4, flap=1.3).items():
        x[k] = wider(x[k], np.float32(by))
    for name in ("chorus", "chorus2", "chorus3"):
        n = s.form[name][1]
        a, z = s.at(s.S(name, n - 2), 3.5) + .16, s.at(s.S(name, n)) - .012
        i, j = int(a * SR), int(z * SR)
        t = np.linspace(0, 1, j - i, dtype="f")
        fade = (np.clip(np.arange(j - i) / SR / .14, 0, 1) * np.clip(np.arange(j - i)[::-1] / SR / .008, 0, 1)).astype("f")[:, None]
        for k in x:
            if k in ("train", "hills", "iron_by"):
                continue
            pad = 4800
            y = x[k][i - pad: j + pad].mean(1, keepdims=True).repeat(2, 1)
            y = passband(y, 420, 2600, 1)[pad: pad + j - i]
            v = 1 - 6 * t if k == "lead" else 1 - 9 * t
            x[k][i: j] = x[k][i: j] * (1 - fade) + y * fade * 10 ** (v[:, None] / 20)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="chorus2", duck=DUCK, crew=("crew", "platform"), treat=getting_small, pan=dict(rail=-.12), throw=-15)

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only", DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
