"""Everybody in the same room, with the microphones left where they were."""
import sys

import numpy as np

from soundings.rides import Rides, finish, load
from soundings.sound import band, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import SCORE

at, S = SCORE.at, SCORE.S
DESK = Rides(SCORE)
VOICES = ("lead", "sides", "over", "crowd")
STOPS = ((S("p1", 3), 2.32), (S("p2", 3), 2.32), (S("bridge", 11), 1.95))  # everything lets go here, and is back on the next bar line


TONE = dict(
    lead=lambda: fx(load("lead"), bell(260, -2, .8), bell(2900, 2, .8), shelf(6000, 2), comp(-26, 2.5, 4, 80)), sides=lambda: fx(load("sides"), bell(300, -3), shelf(3500, 2)), over=lambda: band(load("over"), 350, 9000), crowd=lambda: fx(band(load("crowd"), 180, 9000), bell(350, -2)),
    low=lambda: fx(load("low0") + load("low1"), bell(230, -3, .8), shelf(5000, 1.5)), high=lambda: fx(load("high0") + load("high1"), bell(300, -2), shelf(4000, 1.5)),
    left=lambda: load("strumL"), right=lambda: load("strumR"), riff=lambda: load("riff"), wall=lambda: load("wall"), slide=lambda: load("slide"),
    piano=lambda: fx(load("piano"), bell(260, -3, .8), bell(2500, 2)), vibes=lambda: load("vibes"), pad=lambda: fx(load("pad"), bell(260, -3, .7)), bass=lambda: load("bass"), kick=lambda: fx(load("kick"), bell(185, 5, .8), bell(700, 2.5), bell(2800, 8, .7), shelf(5000, 9)),
    snare=lambda: fx(load("snare"), bell(190, 1.5), comp(-18, 2.5, 8, 95)), clap=lambda: fx(load("clap"), comp(-26, 4, 1, 70), bell(1000, 1), shelf(5500, -4)), shaker=lambda: load("shaker"), tambourine=lambda: fx(load("tambourine"), comp(-36, 3, 1, 60), shelf(8000, -2)), tom=lambda: load("tom"), mallet=lambda: load("mallet"),
    ring=lambda: load("ring"), field=lambda: load("field"), steps=lambda: load("steps"), phone=lambda: load("phone"), wire=lambda: load("wire"), rain=lambda: load("rain"), old=lambda: load("old"), thunder=lambda: load("thunder"),
)
# How loud each player is, section by section, in dB against a singer who hardly moves. A pair grows from the first to the second.
_ = None  # not in the room


def row(*levels):
    return {k: v for k, v in zip(SCORE.form, levels) if v is not _}


SING = row(0, (0, .3), .5, 1.2, .4, .4, .8, 1.6, 1, (0, .6), (1.6, 2), 2.2, 0)
PLAN = dict(
    #          intro      v1        p1          c1    t1    v2    p2        c2    t2          bridge     c3          t3    out
    kick=     row(_,        (1, 2.5),  (2.5, 3.5), 5.5,  5.5,  3,    (3, 4),   6.2,  (6, 6.6),   (0, 4),    (6.3, 6.8), 7,    (3, 1)),
    bass=     row(_,        _,         (-5, -3),   1.8,  1.8,  -1.5, (-1, 0),  3,    (3, 3.4),   (-5, -1),  (3.4, 4),   4,    -3),
    low=      row(-7.5,     (-8.5, -8), -8,        -9,   -8,   -9,   -8.5,     -9,   -9,         (-10, -8), -9,         -9,   -6),
    high=     row(-9,       (-11, -10), -9.5,      -10,  -9,   -10,  -9.5,     -10,  -10,        (-11, -9), -10,        -10,  -7),
    left=     row(_,        (-15, -14), (-13, -10), -3.5, -3,  -14,  (-12, -9), -2.8, (-2.4, -1.8), (-14, -9), (-2.4, -1.8), -1.6, (-9, -12)),
    right=    row(_,        (-15, -14), (-13, -10), -3.5, -3,  -14,  (-12, -9), -2.8, (-2.4, -1.8), (-14, -9), (-2.4, -1.8), -1.6, (-9, -12)),
    riff=     row(_,        _,         _,          _,    -6,   _,    _,        _,    -5,         _,         _,          -6, _),
    ring=     row(-13,      _,         -9,         -9,   -7.5, _,    -8,       -8,   -6.5,       -12,       (-8, -7),   -7.5, _),
    wall=     row(_,        _,         _,          _,    _,    _,    _,        -9.5, (-8.5, -7.5), -12,     (-8, -7),   -7.5, _),
    slide=    row(-9,       -15,       _,          _,    -8,   -14,  _,        _,    (-7, -6),   (-12, -8), (-11, -9),  -9, -13),
    piano=    row(_,        _,         (-13, -11), -9,   -9,   _,    (-12, -10), -8.5, -8.5,     (-12, -10), (-8, -7.5), -7.5, -10),
    vibes=    row(_,        -17,       _,          _,    -11,  -17,  _,        _,    -10,        -17,       _,          -9,   _),
    pad=      row(-17,      _,         _,          _,    _,    -18,  (-17, -14), -15, -14,       (-16, -13), (-14, -13), -13,  -14),
    snare=    row(_,        _,         _,          -4,   -4,   _,    _,        -1.5, -1.5,       _,         (-1.2, -.7), -.6, _),
    clap=     row(_,        _,         (-12, -8),  -5,   -5,   -11,  (-10, -7), -4,  -4,         (-13, -8), (-3.8, -3.4), -3.2, -12),
    shaker=   row(_,        -20,       _,          -18,  -18,  -19,  _,        -17.5, -17.5,     _,         -17,        -17,  _),
    tambourine=row(_,       _,         _,          -14,  -14,  _,    _,        -12.5, -12.5,     _,         (-12.3, -11.6), -11.5, _),
    tom=      row(_,        _,         -5,         -8,   -7,   _,    -4,       -6,   -5.5,       -4,        (-5.6, -5), -5,   _),
    mallet=   row(_,        _,         _,          -4,   -5,   _,    _,        -3,   -4,         _,         -2.5,       -2.5, _),
    sides=    row(_,        _,         _,          -9,   -8,   _,    -14,      -7.5, -5.5,       _,         (-7, -6),   -5,   _),
    over=     row(_,        _,         _,          -15,  _,    _,    _,        -12,  -9,         _,         (-11, -9.5), -8, _),
    crowd=    row(_,        _,         _,          -16,  -11,  _,    _,        -12,  -7,         _,         (-10.5, -9), -5,  _),
    field=    row(-17,      (-18, -21), _,         _,    _,    _,    _,        _,    _,          -19,       _,          _,    -16),
    steps=    row(-7.5,     (-9, -11), _,         _,    _,    _,    _,        _,    _,          _,         _,          _,    _),
    old=      row(-2,       _,         _,          _,    _,    _,    _,        _,    _,          _,         _,          _,    -7),
    phone=    row(-3.5,     _,         -15,        _,    _,    _,    -15,      _,    _,          _,         _,          _,    -7),
    wire=     row(-4,       _,         _,          _,    _,    _,    _,        _,    _,          _,         _,          _,    -6),
    rain=     row(_,        _,         _,          _,    _,    _,    _,        _,    _,          -13,       _,          _,    _),
    thunder=  row(_,        _,         _,          _,    _,    _,    _,        -8,   _,          _,         _,          _,    _),
)
PANS = dict(low=-.86, high=.86, left=-.97, right=.97, piano=.1, vibes=-.3)
HALL = dict(lead=.1, sides=.2, over=.45, crowd=.4, low=.14, high=.2, left=.1, right=.1, riff=.28, wall=.12, piano=.2, vibes=.5, pad=.3, slide=.6, snare=.3, clap=.3, tambourine=.2, tom=.3, mallet=.25, ring=.35)
NEAR = dict(lead=.14, sides=.25, crowd=.4, low=.3, high=.3, left=.22, right=.22, riff=.3, piano=.3, snare=.5, clap=.55, shaker=.4, tambourine=.4, tom=.4, kick=.05, ring=.2)
# How much the guitars and keys step out of the way of the words, 700 Hz to 4.5 kHz, while there are words.
YIELD = dict(low=3, high=3.5, left=3.5, right=3.5, riff=4, wall=4.5, piano=4, vibes=3, pad=3, slide=4, ring=4, crowd=1.5, sides=1.5)
ECHO = row(-60, -20, -18, -16, -14, -19, -17, -15, -12, -15, -14, -13, -11)  # the ends of her lines, from the far side
DUCK = dict(low=.8, high=.6, left=1.8, right=1.8, wall=2.5, pad=3, piano=1.2, bass=4.5, slide=1, back=1)


def build():
    x = DESK.tones(TONE)
    g, her = DESK.plan(x, PLAN, SING, "c1")
    # Backwards chords: one breath in before a drop, and three quick ones at the end of the tune's answer.
    near = [DESK.mixture(x, dict(left=.8, right=.8, piano=.8, low=.6), S("c2", b), her) for b in range(3)]
    x["back"], g["back"] = np.zeros((SCORE.N, 2), "f"), DESK.ones()
    pull = lambda src, bar, beats, gain, pan=0.0, **k: DESK.backwards(x["back"], src, bar, beats, her * db(gain), pan, **k)
    pull(near[1], S("v1"), 2.5, -14, seconds=3.5)
    pull(near[2], S("v1", 2), 1.6, -14, seconds=2.5)
    for sec, v in (("c1", -4), ("c2", -3), ("c3", -2)):
        pull(near[0], S(sec), .95, v, seconds=2.5)
    for sec, v in (("t1", -8), ("t2", -6), ("t3", -9)):
        for j, q in enumerate((14.5, 15.25, 16)):
            pull(near[(1, 2, 0)[j]], S(sec, 0), .62, v + 1.5 * j, (-.8, .8, 0)[j], beat=q, seconds=1.2, half=j == 1)
    for bar in (S("v2"), S("bridge"), S("out")):
        pull(near[2], bar, 1.8, -12, .3, seconds=2.8)
    ends = [(at(bar, beat), at(bar + 1)) for bar, beat in STOPS]
    DESK.let_go(g, [(a - .03, a + .03, z - .012, z - .01) for a, z in ends], free=("lead", "back"))
    return DESK.band(x, g, loud=her, duck=DUCK, yields=YIELD, pans=PANS, hall=HALL, near=NEAR, echo=ECHO, rings=[(a, z, .25) for a, z in ends])


def master(x, goal=-11):
    return finish(x, goal, bell(290, -1.2, .7), shelf(8000, 2), comp(-15, 1.5, 30, 160))


if __name__ == "__main__":
    mix = build()
    DESK.report(mix, DESK.print(SLUG, TITLE, mix, VOICES, master, "final" in sys.argv), VOICES)
