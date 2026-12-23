from paperband.voice import close as v
from .score import SCORE as s, TUNE
HOW = {"verse": (.3, .9, 2.4, .16, .004), "hook": (.55, .97, 1.5, .2, -.002)}
hook = [r for k, r in TUNE if k == "hook"]


def lead():
    return v.lead(s, TUNE, HOW)


def others():
    return v.many(s, hook[1:], v.CROWD[:4], .45, 1.1) + .8 * v.many(s, [hook[1], hook[3]], v.CROWD[4:], .5, 1.0, move=s.above)


def joiners():
    return v.joiners(s, TUNE, lambda n, k: n == "hook" and k in (0, 1, 3), 1.5)


PLAYERS = dict(lead=lead, others=others, joiners=joiners)
