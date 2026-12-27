"""Levels, section by section, in dB against the breath with the tune. Two numbers are a hand on the fader that keeps moving from the one to the other. paperband mix [final]"""
import numpy as np

from paperband.instruments.synth import breathe
from paperband.mixer import Desk
from paperband.mixer.stage import Stage
from paperband.ensemble import KIT
from paperband.sound import bell, fx, highpass, lowpass, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

BUS = dict(voice=dict(tune=0), high=dict(high=0), far=dict(far=0), wood=dict(wood=0), hands=dict(hands=0), push=dict(push=0), low=dict(floor=0, bass=-4), ring=dict(ring=0), under=dict(under=0),
           drums=KIT | dict(kick=6, snare=0, toms=1, over=-10, clap=-40, shakes=-40), rewind=dict(rewind=-5))
PLAN = dict(
    high=dict(light=(-14, -11), higher=(-12, -10), last=-12),
    far=dict(dark=(-10, -9), reach=-13),
    wood=dict(dark=-17, reach=-11, light=-9, higher=-11),
    hands=dict(dark=(-13, -10), reach=(-9, -7), light=(-6, -4), higher=(-1, 0)),
    push=dict(dark=(-9, -7), reach=(-6, -4), light=(-3, -1), higher=(2, 4), last=3),
    low=dict(dark=(-3, 1), reach=(3, 4.5), light=(6, 7), higher=(8, 9), last=7),
    ring=dict(dark=(-11, -9), reach=(-11, -9), light=(-8, -6), higher=(-4, -2), last=-1),
    under=dict(reach=(-14, -9), light=(-6, -3), higher=(-1, 1), last=0),
    drums=dict(dark=-5, reach=(-2, 1), light=(3, 5), higher=(7, 8), last=6))

CHAIRS = dict(tune=(0, 1.3), far=(1.8, 7), wood=(.7, 1.9), hands=(0, 2.6), high=(0, 6), push=(-.3, 2.6))
STAGE = Stage(CHAIRS, wet=.18, early=.4, near=2.2, longer=.8)
TONE = dict(tune=lambda y: fx(y, bell(260, -2, .8), shelf(2600, 4)), wood=lambda y: fx(y, bell(240, -4, .8), shelf(2200, 5)), hands=lambda y: highpass(fx(y, bell(260, -4, .8), shelf(2000, 5)), 110), push=lambda y: fx(y, bell(220, -4, .8), shelf(2500, 3)),
            under=lambda y: fx(y, bell(300, -4, .7), shelf(1800, 4)), kick=lambda y: fx(y, bell(58, 2, .9), bell(250, -4, .8)), snare=lambda y: fx(y, bell(190, 2, .9), shelf(5000, -2)), ring=lambda y: fx(y, bell(300, -5, .6), shelf(1800, 8)), bass=lambda y: fx(y, bell(200, -3, .8)))


def treat(x, d):
    feet = [s.at(b, q) - d.skip / 48000 for k in ("light", "higher") for b in range(s.S(k), s.S(k) + s.form[k][1]) for q in ((0, 2.5) if k == "light" else range(4))]
    for k, deep in dict(ring=2.5, under=2, push=1.5).items():
        if k in x:
            x[k] = breathe(x[k], feet, deep, .28)
    # it gets brighter as it goes, everybody together, as both references do: by 3 dB over 1400 Hz at first and 7 at the end
    n = len(next(iter(x.values())))
    up = np.interp(np.arange(n) / 48000 + d.skip / 48000, [s.at(s.S(k)) for k in ("dark", "reach", "light", "higher", "last")], (.4, .65, 1.05, 1.6, 1.4))[:, None].astype("f")
    for k in x:
        if k not in ("floor", "kick"):
            x[k] = x[k] + (x[k] - lowpass(x[k], 1400, 1)) * up[: len(x[k])] * (.9 if k == "tune" else .5 if k == "high" else 1)  # the breath stays soft
    dies = 10 ** (np.interp(np.arange(n) / 48000 + d.skip / 48000, [s.at(s.S("last"), 2 * q) for q in (0, .5, 1, 2, 3, 3.9)], (0, 0, -4, -11, -20, -38)) / 20)[:, None].astype("f")
    for k in ("bass", "floor", "under", "push", "ring"):
        if k in x:
            x[k] = x[k] * dies[: len(x[k])]
    fed = 0
    for k in list(x):
        if k in CHAIRS:
            x[k], into = STAGE.hear(k, x[k])
            fed = fed + into
    x["hall"] = STAGE.ring(fed)


DESK = Desk(s, BUS, PLAN, lead="tune", sing=.4, tone=TONE, yields=dict(wood=2, push=2, ring=2, hands=2, under=2), hall=dict(rewind=.1, snare=.2, toms=.12, over=.1, under=.15), near=dict(snare=.15), stops=STOPS, loud="higher", asis=("rewind", "drums"), treat=treat, throw=None, crew=(),
            duck=dict(low=2.5), clear=dict(ring=3, under=1.5), sides=.4, wide_from=140, wide=dict(ring=4, under=4, high=3), goal=-10.5, fade=dict(dark=(-3.5, -2.5), reach=(-2, -1), light=(-1, -.5)))

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
