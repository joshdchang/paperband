"""Everybody in the same room, with the microphones left where they were."""
import sys

import numpy as np

from soundings.rides import Rides, finish, load
from soundings.sound import band, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import SCORE

at, S = SCORE.at, SCORE.S
DESK = Rides(SCORE)
VOICES = ("lead", "deep", "sides", "over", "crowd", "hum")
FREE = ("lead", "deep", "back", "bird", "wings", "slowed", "cup", "old")  # these carry on when the band stops
# Everybody stops, twice: she has asked for quiet. LIGHT is only the drums and the strumming stepping back while somebody else says two words.
STOPS = [(at(S(k, 4), 2.7), at(S(k, 6), -.02)) for k in ("p1", "p2")]
LIGHT = [(at(S(k, b), 1.9), at(S(k, b + 1), -.02)) for k, b in (("v1", 1), ("v1", 5), ("v2", 2), ("v2", 4))] + [(at(S("v2", 6), 2.6), at(S("v2", 7), -.02))] + [(at(S("bridge", 11), 2), at(S("c3"), -.02))]
STAYS = ("low", "high", "piano", "pad", "hum", "slide", "sides", "over", "crowd")  # LIGHT does not touch these


TONE = dict(
    lead=lambda: fx(load("lead"), bell(260, -2, .8), bell(2900, 2, .8), shelf(6000, 2), comp(-26, 2.5, 4, 80)), deep=lambda: load("deep"), sides=lambda: fx(load("sides"), bell(300, -3), shelf(3500, 2)), over=lambda: band(load("over"), 350, 9000), crowd=lambda: fx(band(load("crowd"), 180, 9000), bell(350, -2)), hum=lambda: band(load("hum"), 200, 6000),
    low=lambda: fx(load("low0") + load("low1"), bell(230, -3, .8), shelf(5000, 1.5)), high=lambda: fx(load("high0") + load("high1"), bell(300, -2), shelf(4000, 1.5)),
    left=lambda: load("strumL"), right=lambda: load("strumR"), riff=lambda: load("riff"), wood=lambda: load("wood"), wall=lambda: load("wall"), slide=lambda: load("slide"),
    piano=lambda: fx(load("piano"), bell(260, -3, .8), bell(2500, 2)), pad=lambda: fx(load("pad"), bell(260, -3, .7)), bass=lambda: load("bass"), kick=lambda: fx(load("kick"), bell(185, 5, .8), bell(700, 2.5), bell(2800, 8, .7), shelf(5000, 9)),
    snare=lambda: fx(load("snare"), bell(190, 1.5), shelf(4200, -4), comp(-22, 3, 2, 95)), clap=lambda: fx(load("clap"), comp(-26, 4, 1, 70), bell(1000, 1), shelf(5500, -4)), shaker=lambda: load("shaker"), tambourine=lambda: fx(load("tambourine"), comp(-36, 3, 1, 60), shelf(8000, -2)), tom=lambda: load("tom"), mallet=lambda: load("mallet"), rim=lambda: fx(load("rim"), comp(-30, 3, 1, 60)), brush=lambda: load("brush"),
    bird=lambda: load("bird"), slowed=lambda: fx(load("slowed"), comp(-26, 2.5, 20, 200)), wings=lambda: load("wings"),
    cup=lambda: load("cup"), old=lambda: load("old"),
)
# How loud each player is, section by section, in dB against a singer who hardly moves. A pair grows from the first to the second.
_ = None  # not in the room


def row(*levels):
    return {k: v for k, v in zip(SCORE.form, levels) if v is not _}


SING = row(0, (0, .3), -.6, (.4, 1.2), .8, .5, -.2, (2.2, 1.7), 1.4, -.4, (.2, 2.2), -.6)
PLAN = dict(
    #          intro      v1          p1          c1           t1    v2          p2         c2           t2    bridge     c3           out
    deep=     row(_,         .5,         _,          -10,         _,    .5,         _,         -7,          _,    _,         (-6, -5),    .5),
    hum=      row(-10,       _,          _,          _,           _,    _,          _,         _,           _,    _,         _,           _),
    kick=row(_, (1.5, 3), 0, (4.2, 5), 5, (3.4, 4), 1, 5.4, 5.4, 0, (4.4, 5.8), 1),
    bass=row(_, (-3, -1.5), -4, (1, 1.8), 1.8, (-.5, .5), -2, 2.4, 2.4, -4, (1, 3.2), -4),
    low=row(-4.5, -6, -7, (-6, -7), -6.5, -6.5, -7.5, -7, -7, -5.5, (-5, -6.5), -5),
    high=row(-7.5, -8.5, -8.5, (-7.5, -8.5), -7.5, -8.5, -8.5, -8.5, -8.5, -7.5, (-7, -8), -7),
    left=row(_, (-15, -13), _, (-9, -5.5), -5, -13, (-15, -12), -4.8, -4.4, _, (-8, -3.6), -14),
    right=row(_, (-15, -13), _, (-9, -5.5), -5, -13, (-15, -12), -4.8, -4.4, _, (-8, -3.6), -14),
    riff=row(_, _, _, _, -6, _, _, _, -5.5, _, -6, _),
    wood=row(_, _, _, _, _, _, _, -14, _, _, (-14, -12.5), _),
    wall=row(_, _, _, _, _, _, _, -12.5, -11.5, _, (-12.5, -10), _),
    slide=row(_, _, _, _, -12, _, _, _, -11, -11, (-14, -12), _),
    piano=    row(-9,        _,          (-11, -9),  -8.5,        -9,   -9,         (-11, -9), -8,          -8,   (-10, -8), (-7.5, -7),  -9),
    pad=      row(-17,       _,          (-17, -15), _,           _,    _,          (-16, -14), _,          _,    (-15, -12), _,          _),
    snare=row(_, _, _, -7.5, -7, _, _, -5.8, -5.6, _, (-5.6, -4.8), _),
    clap=row(_, -13, _, (-10, -7.5), -7.5, -11, _, -6.2, -6.2, _, (-9, -5.2), _),
    shaker=   row(_,         -20,        _,          -17.5,       -17.5, -17.5,     _,         -17,         -17,  _,         -16.5,       _),
    tambourine=row(_, _, _, -16.5, -16.5, _, -20, -15, -15, _, (-15, -14), _),
    tom=row(_, _, -13, -10, -10, -12, -12, -8, -8, _, (-8, -6.5), _),
    mallet=row(_, _, -11, -7, _, _, -10, -6, _, _, -5, _),
    rim=      row(_,         -8,         -11,        _,           _,    -7.5,       -10,       _,           _,    -12,       _,           -10),
    brush=    row(_,         -18,        _,          _,           _,    -17,        _,         _,           _,    _,         _,           _),
    sides=row(_, _, _, -9.5, -8, _, _, -9, -7, -12, (-8, -6.5), _),
    over=     row(_,         _,          _,          -14,         _,    _,          _,         -11,         _,    _,         (-10.5, -9), _),
    crowd=row(_, _, _, -16, -12, _, _, -14, -9, -11, (-13, -10), _),
    bird=row(-6, _, -7, _, _, _, _, _, _, -10, _, -7),
    slowed=row(-11, _, _, _, _, _, _, _, _, -6, _, _),
    cup=row(-15, -23, _, _, _, _, _, _, _, _, _, -18),
    old=row(-4, _, _, _, _, _, -5, _, _, _, _, -6),
    wings=row(_, _, _, _, _, _, _, _, _, _, _, _),
)
PANS = dict(low=-.86, high=.86, left=-.97, right=.97, piano=.1, wood=-.35)
HALL = dict(lead=.09, deep=.05, sides=.2, over=.45, crowd=.4, hum=.5, low=.12, high=.18, left=.08, right=.08, riff=.28, wood=.3, wall=.12, piano=.18, pad=.3, slide=.6, snare=.2, clap=.2, tambourine=.15, tom=.25, mallet=.25, rim=.25)
NEAR = dict(lead=.14, deep=.16, sides=.25, crowd=.4, low=.3, high=.3, left=.22, right=.22, riff=.3, piano=.3, snare=.45, clap=.5, shaker=.4, tambourine=.4, tom=.4, kick=.05, wood=.3, rim=.4, brush=.4)
# How much everybody steps out of the way of the words, 700 Hz to 4.5 kHz, while there are words.
YIELD = dict(low=3, high=3.5, left=5, right=5, riff=4, wood=5, wall=6, piano=5, pad=3, slide=4, crowd=4, sides=3, over=1.5)
ECHO = row(-60, -22, -15, -17, -15, -22, -15, -16, -14, -13, -15, -14)  # the ends of her lines, from the far side
DUCK = dict(low=.8, high=.6, left=1.6, right=1.6, wall=2.5, pad=3, piano=1.2, bass=4, slide=1, back=1)


def build():
    x = DESK.tones(TONE)
    g, her = DESK.plan(x, PLAN, SING, "c1", ring=("bird", "cup"))
    # Backwards chords: one breath in before each way through.
    near = {b: DESK.mixture(x, dict(left=.8, right=.8, piano=.8, low=.6), S("c2", b), her) for b in (0, 8, 12)}
    x["back"], g["back"] = np.zeros((SCORE.N, 2), "f"), DESK.ones()
    pull = lambda src, bar, beats, gain, pan=0.0, **k: DESK.backwards(x["back"], src, bar, beats, her * db(gain), pan, **k)
    for sec, bar, v in (("c1", 8, -11), ("c2", 0, -9), ("c3", 8, -7)):
        pull(near[0 if bar == 0 else 8], S(sec, bar), 1.0, v, seconds=2.2)
    pull(near[12], S("v1"), 1.6, -13, seconds=2.6)
    pull(near[12], S("v2"), 1.6, -12, .3, seconds=2.6)
    lets = lambda a, z, slow=.1: (a - .015, a + slow, z - .002, z)
    stops = [lets(*STOPS[0]), lets(*STOPS[1], .4)]  # the second stop lets go slower
    DESK.let_go(g, stops, FREE)
    DESK.let_go(g, [lets(*r) for r in LIGHT], FREE + STAYS)
    return DESK.band(x, g, loud=her, duck=DUCK, yields=YIELD, pans=PANS, hall=HALL, near=NEAR, echo=ECHO, rings=[(*STOPS[0], .3), (*STOPS[1], .8)])


def master(x, goal=-11):
    return finish(x, goal, bell(290, -1.2, .7), shelf(8000, 2), comp(-15, 1.5, 30, 160))


if __name__ == "__main__":
    mix = build()
    DESK.report(mix, DESK.print(SLUG, TITLE, mix, VOICES, master, "final" in sys.argv), VOICES)
