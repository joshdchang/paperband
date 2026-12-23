"""Who sings. She is close and low, mostly chest. The words of the title belong to somebody else: a voice from a porch, streets away, that comes back
off the houses. She only ever answers it, until the last chorus, when she is the one who calls."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from paperband.voice import choir
from paperband import SR
from paperband.sound import band, db, put, room
from .score import SCORE, TUNE

HOW_SHE_SINGS = dict(verse1=(.46, .9, -23), pre1=(.56, .9, -22.5), chorus1=(.72, .95, -21.8), verse2=(.52, .92, -23), pre2=(.64, .92, -22.5), chorus2=(.76, .97, -21.8),
                     spring=(.2, .66, -24), wind=(.5, .86, -23), last=(.76, .98, -21.6), home=(.8, 1, -21.6))
DARK = dict(verse1=.3, pre1=.2, chorus1=.12, verse2=.28, pre2=.18, chorus2=.1, spring=.6, wind=.3, last=.1, home=.08)
SOFT = dict(verse1=.45, pre1=.35, chorus1=.25, verse2=.4, pre2=.3, chorus2=.25, spring=.8, wind=.3, last=.2, home=.3)
PLAIN = dict(verse1=.7, pre1=.6, chorus1=.5, verse2=.7, pre2=.6, chorus2=.5, spring=.6, wind=.6, last=.5, home=.5)
LEAN = "leaning"  # nobody here starts or stops two notes alike
CHANT = {"sup", "per's", "al", "most", "read", "y"}
said = lambda line: {w.lower().strip(".,") for _, _, _, w, _ in line}
chant = lambda line: said(line) <= CHANT
more = lambda line: said(line) == {"one", "more"}
answer = lambda line: not chant(line) and len(line) > 2
octave = lambda m, t: m + 12
back = lambda line: SCORE.at(SCORE.S("last", 4)) - .5 < line[0][0] < SCORE.at(SCORE.S("last", 6))  # the porch calls back, on its own
HERS = [(k, [(t, p - 12, d, w, h) for t, p, d, w, h in r] if chant(r) else r) for k, r in TUNE if not chant(r) or k == "home" or k == "last" and not back(r)]


def part(names):
    return choir.lead(SCORE, [r for r in HERS if r[0] in names], HOW_SHE_SINGS, dark=DARK, soft=SOFT, plain=PLAIN, manner=LEAN)


def lead():
    """Every section is sung on its own, so four can be sung at once; the sum is the same."""
    with ProcessPoolExecutor(4) as crew:
        y = sum(crew.map(part, [("verse1", "pre1", "spring"), ("chorus1", "home"), ("verse2", "pre2", "wind"), ("chorus2", "last")]))
    a, z = (round(SCORE.at(SCORE.S("wind", b)) * SR) for b in (1, 3))
    y[a: z] *= np.linspace(db(-5), 1, z - a, dtype="f")[:, None]  # she comes back from a long way off
    return y


def call():
    """The voice from the porch, and the street giving it back: a beat and a half later from one side, three beats from the other, each time with less in it."""
    y = choir.people(SCORE, TUNE, dict(chorus1=0, chorus2=0, last=0, home=1), crew=[(211, .08, 0, .98, 0), (212, -.35, .022, 1.04, 0), (213, .35, .034, .94, 0)], bright=.62, want=chant, loose=2, manner=LEAN)
    out, m = y.copy(), y.mean(1)
    for q, top, vol, pan in ((1.5, 3200, -7, -.75), (3, 2200, -12, .75), (4.5, 1500, -17, -.6)):
        put(out, band(m, 300, top), q * SCORE.U, vol, pan)
    return out + .5 * room(band(out, 300, 5000), 2.2, .9, 4200)[: len(out)]


def others():
    """"One more": two of them ask with her, at her own height. An octave up it was a cartoon."""
    late = SCORE.at(SCORE.S("wind", 2))
    return choir.people(SCORE, [r for r in TUNE if r[0] != "wind" or r[1][0][0] > late], dict(pre1=-3, pre2=-2, wind=-3), bright=.5, want=more, loose=2.4, manner=LEAN)


def street():
    """In the last chorus everybody calls."""
    late = SCORE.at(SCORE.S("last", 8)) - .5  # they come out one door at a time: not before half way
    return choir.people(SCORE, [r for r in TUNE if r[0] == "home" or r[1][0][0] > late], dict(last=0, home=1), crew=choir.CROWD, bright=.75, want=chant, loose=2.4, manner=LEAN)


def twins():
    return choir.people(SCORE, TUNE, dict(verse1=-9, chorus1=-2, verse2=-8, chorus2=-1, last=0, home=0), bright=.65, want=answer, manner=LEAN)


def above():
    """A second line over her answers, from the second chorus; the same line an octave up in the last."""
    half = SCORE.at(SCORE.S("chorus2")) - .5
    rows = [r for r in TUNE if answer(r[1]) and (r[0] == "verse2" and r[1][0][0] > SCORE.at(SCORE.S("verse2", 8)) - .5 or r[0] == "chorus2" and r[1][0][0] > half)]
    return choir.people(SCORE, rows, dict(verse2=-4, chorus2=-1), crew=choir.PAIR, move=SCORE.above, bright=.7, manner=LEAN) + choir.people(SCORE, TUNE, dict(last=-1, home=0), crew=choir.PAIR, move=octave, bright=.6, want=answer, manner=LEAN)


PLAYERS = dict(lead=lead, call=call, others=others, street=street, twins=twins, above=above)
