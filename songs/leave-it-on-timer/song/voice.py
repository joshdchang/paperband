"""The singer, talking more than singing. She hardly shakes, never swells, and lets go of words early."""
from dataclasses import replace

import numpy as np

from soundings import SR
from soundings.sound import band, put, trim
from soundings.voice import wordless
from soundings.voice.wordless import TALKING, performance, sing
from .score import CHOP, LINES, SCORE

# section: octave below, mouth, edge, level
HOW = dict(v1=(.36, .5, .1, -25), p1=(.26, .56, .14, -24.6), c1=(.24, .62, .18, -23.6), v2=(.36, .5, .11, -25), p2=(.26, .58, .15, -24.4), c2=(.26, .64, .2, -23.4),
           bridge=(.5, .42, .06, -25.5), c3=(.28, .66, .22, -23.2), c4=(.3, .66, .22, -23.2), out=(.5, .42, .06, -27))


def lead():
    return wordless.lead(SCORE.N, LINES, HOW, TALKING, .014, (-20, 2.6, 8, 110), 1.0, .4, wet=.2, even=.5)


def sides():
    return wordless.people(SCORE, LINES, dict(c1=dict(same=-3), v2=dict(low=-7), c2=dict(same=-1), bridge=dict(low=-1), c3=dict(same=0, low=-3), c4=dict(same=0, low=-2)), TALKING)


def over():
    return wordless.people(SCORE, LINES, dict(c2=dict(above=-3), c3=dict(above=-1), c4=dict(above=0)), TALKING)


def chop():
    """Scissors: one vowel, cut short, thrown left and right."""
    out = np.zeros((SCORE.N, 2), "f")
    for name in ("c3", "c4"):
        for half in range(2):
            for j, (b, p, d) in enumerate(CHOP):
                t = SCORE.at(SCORE.S(name, half * 4), b, True)
                flow = performance([[(t, p, d * SCORE.U, "ah")]], [[90]], [.7], t - .05, d * SCORE.U + .3, 50 + j, way=TALKING)
                y = sing(replace(flow, weight=flow.weight ** .4), 611, size=.9, octave=0, opening=.8, edge=.25)
                n = round((d * SCORE.U + .05) * SR)
                put(out, trim(y[:n], .004, .02), t - .05, -26, .7 if j % 2 else -.7)
    return band(out, 250, 7000)


PLAYERS = dict(lead=lead, sides=sides, over=over, chop=chop)
