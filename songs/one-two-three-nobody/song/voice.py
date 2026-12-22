"""One bright singer over a band. Doubled when Four arrives, joined from above the second time, and by the whole house at the end."""
from soundings.voice import choir
from .score import GANG, REPLY, SCORE, TUNE

CHORUS = ("c1", "c2", "c3")
HOW_SHE_SINGS = dict(v1=(.6, .92, -23.2), v2=(.68, .95, -23), c1=(.95, 1, -21.8), c2=(1, 1, -21.6), bridge=(.5, .9, -23), c3=(1.05, 1, -21.4), tag=(1.05, 1, -21.6), end=(.45, .85, -24))


def lead():
    return choir.lead(SCORE, TUNE, HOW_SHE_SINGS, late=.004, dark=.12, soft=.35)


def twins():
    return choir.people(SCORE, TUNE, dict(c1=-2, c2=-1, bridge=-5, c3=0, tag=0))


def above():
    return choir.people(SCORE, TUNE, dict(c2=-2, c3=-1), crew=choir.PAIR, move=SCORE.above, bright=.8)


def house():
    """Everybody: for the word FOUR, to answer "nobody" in the second verse, and for the last count."""
    four = choir.people(SCORE, TUNE, dict(c1=-2, c2=-1, c3=0), crew=choir.CROWD, want=lambda r: r[0][3] in ("FOUR", "THREE"))
    return four + choir.people(SCORE, REPLY, dict(v2=0), crew=choir.CROWD) + choir.people(SCORE, GANG, dict(tag=2), crew=choir.CROWD)


PLAYERS = dict(lead=lead, twins=twins, above=above, house=house)
