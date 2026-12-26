"""Levels, section by section, in dB against the tune, which is the piano's. Two numbers are a hand that keeps moving from the one to the other: nothing before an arrival stands still. paperband mix [final]"""
from paperband import moves
from paperband.ensemble import KIT
from paperband.instruments.synth import breathe
from paperband.mixer import Desk
from paperband.mixer.stage import Stage
from paperband.sound import bell, fx, highpass, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

BUS = dict(drums=KIT | dict(kick=6, clap=-10, shakes=0, hats=-9, toms=6, over=-3), hits=dict(drum=2, cymbal=-4), low=dict(bass=-1, sub=0), growl=dict(growl=0), thread=dict(felt=0, strokes=-1, machine=-3), bed=dict(held=0, glow=0), high=dict(high=0),
           line=dict(strings=0, bell_guitar=-9), answer=dict(answer=0), again=dict(said_again=0), voice=dict(grand=0))
PLAN = dict(
    thread=dict(run=(-10.5, -8.5), feet=(-8, -4.5), hop=(-3, -2.5), back=(-8, -7), again=(-7, 0), breath=(-12, -9), air=(-2, 0), down=(-6, -17)),
    bed=dict(run=(-19, -14), feet=(-13, -8), hop=-5, back=(-12, -10), again=(-10, -2), air=(-3, -1), down=(-5, -14)),
    high=dict(run=(-28, -20), feet=(-22, -13), hop=-15, back=(-20, -17), again=(-16, -8), breath=(-14, -4), air=-13, down=(-12, -20)),
    low=dict(run=(-20, -13), feet=(-12, -4), hop=3, back=(-10, -8), again=(-8, 2), air=(5, 6.5), down=(-1, -10)),
    growl=dict(hop=-8, again=(-14, -5), air=(-6, -3)),
    answer=dict(feet=(-14, -6), hop=-6, again=(-8, -4), air=(-5, -3)),
    line=dict(hop=(-3, -1), again=(-6, 0), air=(0, 2)),
    again=dict(feet=-14, hop=-14, back=-13, again=-13, breath=-12, air=-12, down=-13),
    drums=dict(feet=(-22, -5), hop=0, back=-13, again=(-10, 1), air=(2.5, 4), down=-5))
SING = dict(feet=-7, hop=-1, back=-7, again=(-3), breath=-6, air=2, down=-8)

# (left to right, how far back), in metres. The figure is one thing in the middle, as wide as it is; the strings are a half circle round the piano
CHAIRS = dict(grand=(-.3, 3), said_again=(.8, 6), felt=(.2, 2.8), strokes=(0, 4.2), held=(0, 6), high=(-1, 9), strings=(-.6, 4.6), answer=(1.6, 4.6), drum=(0, 8), cymbal=(1, 9))
STAGE = Stage(CHAIRS, wet=.26, early=.45, near=3.0, longer=.9)
TONE = dict(felt=lambda y: fx(y, shelf(3500, -1)), glow=lambda y: fx(y, bell(300, -2, .8), shelf(4000, 1)), grand=lambda y: fx(y, bell(300, -2, .8), bell(2600, 1, .7)), strings=lambda y: fx(y, bell(320, -2, .8), bell(3200, -2.5, .7), shelf(6000, -3)), strokes=lambda y: fx(y, bell(320, -2, .8), shelf(3800, -5)),
            held=lambda y: fx(y, bell(260, -2, .8), shelf(4000, -3)), answer=lambda y: fx(y, bell(220, -1.5, .8), shelf(4000, -2)), high=lambda y: highpass(y, 400), bell_guitar=lambda y: fx(y, shelf(4000, -3)), growl=lambda y: fx(y, bell(220, -2, .8)))


def treat(x, d):
    """The machines duck under the foot, everybody made of wood goes into the hall, and each arrival is heard backwards first."""
    beats = [s.at(b, q) - d.skip / 48000 for k in ("hop", "air") for b in range(s.S(k), s.S(k) + s.form[k][1]) for q in range(4)]
    for k, deep in dict(glow=6, growl=2.5, sub=3).items():
        if k in x:
            x[k] = breathe(x[k], beats, deep, .3)
    moves.back(x, d, "glow", (s.S("feet"), 0), beats=4, gain=-16, take=2)
    moves.back(x, d, "glow", (s.S("feet", 4), 0), beats=4, gain=-13, take=2)
    moves.back(x, d, "glow", (s.S("hop"), 0), beats=6, gain=-8, take=2, lo=110)
    moves.back(x, d, "strings", (s.S("hop"), 0), beats=4, gain=-9, take=2)
    moves.back(x, d, "glow", (s.S("back"), 0), beats=2, gain=-14, take=2)
    moves.back(x, d, "glow", (s.S("air"), 0), beats=4, gain=-4, take=2, lo=110)
    moves.back(x, d, "strings", (s.S("air"), 0), beats=3, gain=-6, take=2)
    moves.back(x, d, "glow", (s.S("air", 8), 0), beats=4, gain=-3, take=2)
    fed = 0
    for k in list(x):
        if k in CHAIRS:
            x[k], into = STAGE.hear(k, x[k])
            fed = fed + into
    x["hall"] = STAGE.ring(fed)


DESK = Desk(s, BUS, PLAN, lead="grand", sing=SING, tone=TONE, yields=dict(felt=3, strokes=3, machine=3, glow=3, held=2, growl=2, answer=1), hall=dict(machine=.1, glow=.1, bell_guitar=.14, snare=.2, clap=.3, toms=.2, kick=.02), near=dict(growl=.03),
            stops=STOPS, loud="air", asis=("drums", "hits"), treat=treat, throw=None, crew=(), duck=dict(low=3, bed=0), clear=dict(low=2, growl=2, bed=1.5, thread=1, line=.5), sides=.4, wide_from=160,
            rides=dict(sub=[(0, 0), (s.S("air", 8) - .01, 0), (s.S("air", 8), 1), (s.S("down"), 1), (s.S("down") + .01, 0)], drums=[(0, 0), (s.S("air") - .01, 0), (s.S("air"), -1), (s.S("air", 8) - .01, 0), (s.S("air", 8), 1)]), wide=dict(glow=4, machine=3, strokes=2, strings=2, held=3), goal=-11.5)

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
