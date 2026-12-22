"""Who carries the tune: two hums over a bowed guitar, a third below when it opens, an octave under when it refuses to stop, and at the end everybody."""
import numpy as np

from soundings import SR
from soundings.sound import db, trim
from soundings.voice import carrier
from .score import DOWN, SCORE, TUNE

at, S, N, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.total
# How hard each breath is sung.
PUSH = ([.68, .66, .72, .63] + [.76, .82, .9] + [.95, .95, .9, .98] + [.67, .65, .57, .55] + [.76, .82, .92]
        + [1.0, 1.0, .95, 1.04] + [.56, .56, .72, .92, 1.1] + [1.05, 1.05, 1.0, 1.1] + [1.08, 1.05, 1.13, 1.0])


def line():
    """The one line all of them follow."""
    return carrier.written([[n[:4] for n in row] for _, row in TUNE], N, 23, push=PUSH)


def voice():
    sung = line()
    join = carrier.drawn(SCORE, [(0, 0), (S("p1", 2), 0), (S("p1", 6), .3), (S("h1", 2), .42), (S("h1", 5), .85), (S("h1", 8), .9),
                  (S("v2"), 0), (S("p2", 2), 0), (S("p2", 5), .45), (S("h2"), .8), (S("h2", 4), 1), (S("h2", 8), 1),
                  (S("bridge"), 0), (S("bridge", 4), 0), (S("bridge", 6), .5), (S("bridge", 7), 1), (TOTAL, 1)])
    y = carrier.duet(sung, 67 + DOWN, join, colour=1.0)
    # An octave below, only when the picture refuses to stop.
    low = carrier.smooth(carrier.drawn(SCORE, [(0, 0), (S("h3", 0), 0), (S("h3", 1), .55), (S("h4"), .9), (TOTAL, .9)]), .2)
    deep = carrier.Line(sung.pitch - 12, sung.effort * low, sung.closed, sung.open, sung.starts)
    a, b = round(at(S("h3")) * SR) - SR, round(at(S("out")) * SR) + 2 * SR
    cut = carrier.Line(*(v[a:b] for v in (deep.pitch, deep.effort, deep.closed, deep.open)), [])
    y[a:b] += carrier.hum(cut, 19, .8) * db(-4)
    return y


def crowd():
    """Everyone who was in the video. They drift in halfway through the third chorus and
    hum the last one, not quite together, some of them an octave down."""
    sung = line()
    a, b = round(at(S("h3", 3)) * SR), round((at(S("out")) + 3) * SR)
    here = carrier.smooth(carrier.drawn(SCORE, [(0, 0), (S("h3", 3.5), 0), (S("h3", 5), .6), (S("h4") - .5, .8), (S("h4"), 1), (TOTAL, 1)]), .2)
    cut = carrier.Line(sung.pitch[a:b], (sung.effort * here)[a:b], sung.closed[a:b], sung.open[a:b], [])
    out = np.zeros((N, 2), "f")
    out[a:b] = trim(carrier.crowd(cut, 9), .05, 1.0)
    return out


PLAYERS = dict(voice=voice, crowd=crowd)
