"""The singer. She sings lightly, a little behind, and stands in the same room as the band."""
from paperband.voice import wordless
from paperband.voice.wordless import EASY
from .score import LINES, SCORE

# section: octave below, mouth, edge, level
HOW = dict(v1=(.2, .62, .1, -25), p1=(.18, .68, .14, -24.6), c1=(.16, .74, .18, -23.6), v2=(.22, .62, .11, -25), p2=(.18, .7, .15, -24.4), c2=(.17, .76, .2, -23.4),
           bridge=(.28, .56, .08, -25.2), c3=(.17, .78, .22, -23.2), c4=(.19, .8, .22, -23.2), out=(.28, .5, .06, -26.5))


def lead():
    return wordless.lead(SCORE.N, LINES, HOW, EASY, .014, (-18, 2, 16, 130), 1.0, .4, wet=.6, even=.6)


def sides():
    return wordless.people(SCORE, LINES, dict(c1=dict(same=-4), c2=dict(same=-2), bridge=dict(low=-4), c3=dict(same=-1), c4=dict(same=-1, low=-6)), EASY)


def over():
    return wordless.people(SCORE, LINES, dict(c2=dict(above=-3), c3=dict(above=-1), c4=dict(above=0)), EASY)


PLAYERS = dict(lead=lead, sides=sides, over=over)
