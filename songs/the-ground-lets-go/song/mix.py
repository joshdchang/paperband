"""Levels, section by section, in dB against the piano where it is fullest. It keeps its own louds and softs. Two numbers are a hand that keeps moving from the one to the other: nothing before an arrival stands still. paperband mix [final]"""
from paperband import moves
from paperband.ensemble import KIT
from paperband.instruments.synth import breathe
from paperband.mixer import Desk
from paperband.mixer.stage import Stage
from paperband.sound import bell, fx, highpass, lowpass, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

BUS = dict(drums=KIT | dict(kick=5, shakes=-15, toms=5, snare=-3, over=-7), hits=dict(drum=4, cymbal=-8), low=dict(bass=0, sub=0), growl=dict(growl=0), run=dict(ka=0, machine=-7), bed=dict(glow=0), bows=dict(held=0), high=dict(high=0),
           stay=dict(stay=0, body=-5), tune=dict(tune=0), under=dict(under=0), rewind=dict(rewind=0), answers=dict(answers=0), round=dict(round=0), again=dict(said_again=0), left=dict(left=0), voice=dict(grand=0))
PLAN = dict(
    left=dict(alone=-6, up=-6, run=(-6, -5), hop=-6, back=-6, again=(-7, -5), breath=-6, air=-6, sky=-5, loose=-6, top=-8, down=-7),
    stay=dict(alone=(-9, -7), up=(-7, -6), run=(-9, -8), hop=-8, back=-7, again=-10, breath=-9, air=(-7, -9), sky=-8, loose=-8, top=-10, down=(-9, -10)),
    round=dict(air=(-9, -11), down=-14),
    answers=dict(alone=-10, up=(-9, -7), back=-7, air=-9),
    run=dict(alone=-22, up=(-17, -12), run=(-14, -8), hop=-12, back=(-17, -14), again=(-13, -6), air=(-15, -9), sky=-11, loose=(-16, -8), top=-12, down=-20),
    bed=dict(alone=(-22, -15), up=(-13, -10), run=(-11, -7), hop=-10, back=-13, again=(-11, -6), air=(-13, -8), sky=-9, loose=(-11, -4), top=-8, down=(-9, -16)),
    bows=dict(run=(-20, -10), hop=-14, again=(-15, -7), air=(-24, -9), sky=-12, loose=(-16, -6), top=-10, down=(-12, -20)),
    under=dict(run=(-13, -9), again=(-12, -6), air=-10),
    tune=dict(hop=-9, air=-9, sky=-3.5, loose=(-9, -4), top=-3, down=-10),
    high=dict(breath=(-10, -9), air=(-16, -21), down=(-11, -19)),
    low=dict(alone=-15, up=(-11, -8), run=(-6, -1), hop=-1.5, back=(-10, -8), again=(-7, -1), air=(-1, 1), sky=1, top=2.5, down=(-4, -10)),
    growl=dict(run=(-16, -9), hop=-12, again=(-14, -7), air=-11, sky=-10, top=-8),
    rewind=dict(run=-9, breath=-9, air=-9, loose=-7),
    again=dict(alone=-16, up=-15, run=-15, hop=-13, back=-15, again=-15, breath=-10, air=-12, sky=-13, loose=-12, top=-15, down=-13),
    drums=dict(up=-18, run=(-15, -6), hop=-3, back=-16, again=(-11, -4), air=(-1, -2), sky=0, loose=(-15, -8), top=.5, down=-5))
SING = 0

# (left to right, how far back), in metres. The piano in the middle; the one that answers is on the other side of the room; the bows are a half circle round them
CHAIRS = dict(grand=(-.3, 3), left=(-.5, 3.2), stay=(.5, 7), tune=(-.4, 5.5), said_again=(.8, 6), answers=(1.7, 4), round=(1.1, 3.2), ka=(-.9, 3.4), held=(0, 6), under=(1.4, 5), drum=(0, 8), cymbal=(1, 9))
STAGE = Stage(CHAIRS, wet=.26, early=.45, near=3.0, longer=.9)
TONE = dict(answers=lambda y: fx(y, shelf(3500, -1)), ka=lambda y: fx(y, bell(300, -2, .8)), glow=lambda y: fx(y, bell(300, -2, .8), shelf(4000, 1)), grand=lambda y: fx(y, bell(300, -1.5, .8), bell(2600, 1, .7)), tune=lambda y: fx(y, bell(320, -1.5, .8), bell(3200, -2.5, .7), shelf(6000, -3)),
            stay=lambda y: fx(y, bell(400, -1.5, .7)), left=lambda y: fx(y, bell(260, -2, .8)), held=lambda y: fx(y, bell(260, -2, .8), shelf(4000, -3)), under=lambda y: fx(y, bell(220, -1.5, .8), shelf(3500, -3)), high=lambda y: highpass(y, 400), body=lambda y: fx(y, bell(300, -2, .8)), growl=lambda y: fx(y, bell(220, -2, .8)))


def treat(x, d):
    """The machines duck under the foot, everybody made of wood goes into the hall, and each arrival is heard backwards first."""
    beats = [s.at(b, q) - d.skip / 48000 for k in ("top",) for b in range(s.S(k), s.S(k) + s.form[k][1]) for q in (0, 1.5, 2.75, 3.5)]
    for k, deep in dict(glow=5, growl=2.5, sub=2).items():
        if k in x:
            x[k] = breathe(x[k], beats, deep, .3)
    for k, beats, gain in (("up", 3, -15), ("run", 3, -12), ("hop", 6, -7), ("back", 2, -14), ("air", 3, -5), ("sky", 4, -5), ("top", 4, -3)):
        moves.back(x, d, "glow", (s.S(k), 0), beats=beats, gain=gain, take=2, lo=110)
    a = s.at(s.S("top")) - d.skip / 48000
    x["grand"] *= d.fader([0, a - .06, a - .02, a + 4 * 4 * s.U, a + 4 * 4 * s.U + .1], [1, 1, 1.4, 1.4, 1])  # everybody else is louder there, and it has the tune
    fed = 0
    for k in list(x):
        if k in CHAIRS:
            x[k], into = STAGE.hear(k, x[k])
            fed = fed + into
    x["hall"] = STAGE.ring(fed)


DESK = Desk(s, BUS, PLAN, lead="grand", sing=SING, tone=TONE, yields=dict(ka=2, machine=3, glow=3, held=2, round=1, growl=2, answers=1, under=1), hall=dict(machine=.1, glow=.1, rewind=.1, snare=.4, toms=.3, shakes=.35, kick=.03), near=dict(growl=.03),
            stops=STOPS, loud="top", asis=("drums", "hits"), treat=treat, throw=None, crew=(), duck=dict(low=3, bed=0), clear=dict(low=2, growl=2, bed=1.5, run=1), sides=.4, wide_from=160,
            wide=dict(glow=4, machine=3, tune=2, held=3, stay=3), fade=dict(alone=(1.5, 1), up=(1, .5), hop=-1, air=-2, sky=-2.6, loose=-3), goal=-11.5)

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
