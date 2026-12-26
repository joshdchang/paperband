"""Levels, section by section, in dB against the tune, and what happens once. paperband mix [final]"""
from paperband import moves
from paperband.instruments.synth import breathe
from paperband.mixer import Desk
from paperband.ensemble import KIT
from paperband.sound import bell, fx, lowpass, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=5, clap=-5, shakes=-4, hats=-13), low=dict(sub=0), pulse=dict(pulse=0, root=-3), figure=dict(fig=0, wood=-9, pluck=-5), gaps=dict(thumb=-3, gtr=-1), glints=dict(runs=0),
           air=dict(glow=0, thread=-9, reeds=-4), second=dict(keys=0, cello=-5), voice=dict(lead=0))
PLAN = dict(
    drums=dict(rise=(-22, -14), walk=(-11, -8), wide=-3, climb=(-14, -4), big=(-1, 1.5), end=1),
    low=dict(open=(-4, -2), rise=(0, 2), walk=2, wide=6, under=(-6, -1), climb=(0, 5), big=(6, 8), end=(5, 1)),
    pulse=dict(rise=(-14, -7), walk=-8, wide=-4, climb=(-12, -4), big=(-2, -1), end=-4),
    figure=dict(open=(-3, -2), rise=(-2, -1), walk=-5, wide=-3, under=-3, climb=(-6, -3), big=(-2.5, -.5), end=(1, -5)),
    gaps=dict(rise=(-13, -9), walk=-10, wide=-7, under=-13, climb=(-13, -6), big=-5, end=-2),
    glints=dict(rise=-15, walk=-14, wide=-12, under=-13, climb=(-15, -11), big=(-12, -9)),
    air=dict(open=(-16, -11), rise=(-11, -7), walk=-8, wide=-3, under=-7, climb=(-10, -4), big=(-3, 0), end=(-2, -10)),
    second=dict(big=(-9, -5), end=-6))
SING = dict(walk=0, wide=3, under=-1, climb=1.5, big=5)
FADE = dict(open=-2, under=-1, end=-1)


def treat(x, d):
    """The first note arrives backwards, out of its own echo; so does each of the two arrivals. In between the whole room leans with the low pulse."""
    beats = [s.at(b, q) for b in range(s.S("wide"), s.S("under")) for q in (0, 2)] + [s.at(b, q) for b in range(s.S("big"), s.S("end")) for q in (0, 2)]
    for k, deep in dict(glow=5, sub=4, reeds=3, thread=3, runs=2).items():
        if k in x:
            x[k] = breathe(x[k], [t - d.skip / 48000 for t in beats], deep, .36)
    moves.back(x, d, "fig", (0, 0), beats=1.5, gain=0, take=1.5)
    moves.back(x, d, "glow", (s.S("wide"), 0), beats=4, gain=-3, take=2)
    moves.back(x, d, "fig", (s.S("wide"), 0), beats=2, gain=-2, take=1.5)
    moves.back(x, d, "glow", (s.S("climb"), 0), beats=3, gain=-8, take=2)
    moves.back(x, d, "glow", (s.S("big"), 0), beats=4, gain=0, take=2)
    moves.back(x, d, "fig", (s.S("big"), 0), beats=3, gain=0, take=1.5)
    moves.suck(x, d, (s.S("big"), 0), beats=.8, keep=("lead", "moves", "runs"), depth=-24)
    moves.back(x, d, "glow", (s.S("big", 8), 0), beats=2, gain=-1, take=2)
    moves.ring_out(x, d, (s.S("end", 1), 0), beats=1.5, gain=-3, keep=("lead", "sub"))


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, yields=dict(fig=4, wood=6, pluck=5, thumb=6, gtr=5, glow=6, reeds=3, thread=1, keys=5, cello=3, pulse=2, runs=2),
            tone=dict(lead=lambda y: fx(y, bell(320, -5, .7), bell(1100, -2.5, .7), shelf(3600, 7)), clap=lambda y: lowpass(y, 3600), keys=lambda y: fx(y, bell(330, -3, .7))), pan=dict(fig=-.08, wood=-.3),
            hall=dict(lead=.16, fig=.12, wood=.14, pluck=.2, thumb=.2, gtr=.08, runs=.2, reeds=.25, glow=.1, thread=.2, keys=.16, cello=.2, clap=.5, snare=.1, floor=.1), near=dict(lead=.09, fig=.09, wood=.12, thumb=.1, gtr=.12, reeds=.12, keys=.08,  shakes=.1),
            stops=STOPS, loud="big", asis=("drums",), crew=(), treat=treat, throw=-18, duck=dict(low=5, pulse=2, air=1.5), clear=dict(low=2, pulse=3, air=2, gaps=2, figure=1.5), sides=.3, wide_from=140,
            lifts=page.lifts(), wide=dict(glow=5, gtr=3, pluck=4, runs=3, thread=3, reeds=2))

if __name__ == "__main__":
    DESK.out(SLUG, TITLE)
