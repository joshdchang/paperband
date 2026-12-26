"""Levels, section by section, in dB against the piano where it is fullest. It keeps its own louds and softs. Two numbers are a hand that keeps moving from the one to the other: nothing before an arrival stands still. paperband mix [final]"""
from paperband import moves
from paperband.ensemble import KIT
from paperband.instruments.synth import breathe
from paperband.mixer import Desk
from paperband.mixer.stage import Stage
from paperband.sound import bell, fx, highpass, lowpass, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

BUS = dict(drums=KIT | dict(kick=5, shakes=-10, toms=6, snare=-3, over=-6), hits=dict(drum=4, cymbal=-5), low=dict(bass=0, sub=0), growl=dict(growl=0), run=dict(ka=0, machine=-5), bed=dict(held=0, glow=-2), high=dict(high=0),
           catch=dict(catch=0), slow=dict(slow=0, body=-4), under=dict(under=0), rewind=dict(rewind=0), answers=dict(answers=0), again=dict(said_again=0), voice=dict(grand=0))
PLAN = dict(
    catch=dict(alone=-10, up=(-9, -7), hop=-6, back=(-10, -9), down=-11),
    answers=dict(alone=-10, up=(-9, -7), hop=-8, back=(-7, -5), air=-8),
    run=dict(alone=-24, up=(-20, -14), run=(-14, -7), hop=-11, back=(-18, -14), again=(-13, -5), air=(-11, -7), sky=-8, down=-20),
    bed=dict(alone=(-22, -16), up=(-14, -10), run=(-10, -5), hop=-8, back=(-14, -11), again=(-10, -4), air=(-8, -6), sky=-5, down=(-9, -16)),
    under=dict(run=(-11, -7), hop=-9, again=(-9, -4), air=(-9, -6), sky=-3),
    slow=dict(air=(-6, -5), sky=-2, down=-10),
    high=dict(breath=(-10, -8), down=(-10, -18)),
    low=dict(alone=-15, up=(-12, -7), run=(-5, 0), hop=.5, back=(-10, -8), again=(-6, 0), air=(2, 2.5), sky=3.5, down=(-4, -10)),
    growl=dict(run=(-14, -6), hop=-9, again=(-12, -4), air=-8, sky=-5),
    rewind=dict(run=-9, breath=-9, air=-9),
    again=dict(alone=-16, up=-15, run=-15, hop=-13, back=-14, again=-14, breath=-10, air=-13, sky=-14, down=-13),
    drums=dict(up=-17, run=(-13, -3), hop=-.5, back=-14, again=(-9, -1), air=1, sky=2.5, down=-6))
SING = 0

# (left to right, how far back), in metres. The piano in the middle; the one that answers is on the other side of the room; the bows are a half circle round them
CHAIRS = dict(grand=(-.3, 3), said_again=(.8, 6), answers=(1.7, 4), ka=(-.9, 3.4), held=(0, 6), catch=(-1.4, 5), slow=(-.6, 6), under=(1.4, 5), drum=(0, 8), cymbal=(1, 9))
STAGE = Stage(CHAIRS, wet=.26, early=.45, near=3.0, longer=.9)
TONE = dict(answers=lambda y: fx(y, shelf(3500, -1)), ka=lambda y: fx(y, bell(300, -2, .8)), glow=lambda y: fx(y, bell(300, -2, .8), shelf(4000, 1)), grand=lambda y: fx(y, bell(300, -1.5, .8), bell(2600, 1, .7)), slow=lambda y: fx(y, bell(320, -2, .8), bell(3200, -3, .7), shelf(6000, -3)),
            catch=lambda y: fx(y, bell(3000, -2, .7), shelf(5000, -3)), held=lambda y: fx(y, bell(260, -2, .8), shelf(4000, -3)), under=lambda y: fx(y, bell(220, -1.5, .8), shelf(3500, -3)), high=lambda y: highpass(y, 400), body=lambda y: fx(y, bell(300, -2, .8)), growl=lambda y: fx(y, bell(220, -2, .8)))


def treat(x, d):
    """The machines duck under the foot, everybody made of wood goes into the hall, and each arrival is heard backwards first."""
    beats = [s.at(b, q) - d.skip / 48000 for k in ("hop", "air", "sky") for b in range(s.S(k), s.S(k) + s.form[k][1]) for q in (0, 1.5, 2.75, 3.5)]
    for k, deep in dict(glow=5, growl=2.5, sub=2).items():
        if k in x:
            x[k] = breathe(x[k], beats, deep, .3)
    for k, beats, gain in (("up", 3, -15), ("run", 3, -12), ("hop", 6, -7), ("back", 2, -14), ("air", 3, -4), ("sky", 4, -3)):
        moves.back(x, d, "glow", (s.S(k), 0), beats=beats, gain=gain, take=2, lo=110)
    fed = 0
    for k in list(x):
        if k in CHAIRS:
            x[k], into = STAGE.hear(k, x[k])
            fed = fed + into
    x["hall"] = STAGE.ring(fed)


DESK = Desk(s, BUS, PLAN, lead="grand", sing=SING, tone=TONE, yields=dict(ka=2, machine=3, glow=3, held=2, growl=2, answers=1, under=1), hall=dict(machine=.1, glow=.1, rewind=.1, snare=.4, toms=.3, shakes=.35, kick=.03), near=dict(growl=.03),
            stops=STOPS, loud="sky", asis=("drums", "hits"), treat=treat, throw=None, crew=(), duck=dict(low=3, bed=0), clear=dict(low=2, growl=2, bed=1.5, run=1, slow=.5), sides=.4, wide_from=160,
            wide=dict(glow=4, machine=3, slow=3, held=3), fade=dict(alone=(1.5, 1), up=(1, .5), hop=-1, air=-1.2), goal=-11.5)

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
