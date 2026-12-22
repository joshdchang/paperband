from soundings.voice import close as v
from .score import SCORE as s, TUNE
HOW = {"verse": (.35, .92, 2.2, .14, .004), "hook": (.6, .97, 1.4, .2, -.002)}
hook = [r for k, r in TUNE if k == "hook"]


def lead():
    return v.lead(s, TUNE, HOW)


def others():
    return v.many(s, [hook[0], hook[1], hook[3]], v.CROWD, .5, 1.0) + .8 * v.many(s, [hook[2], hook[4]], v.CROWD[:2], .5, 1.0, move=s.above)


def joiners():
    return v.joiners(s, TUNE, lambda n, k: n == "hook" and k in (2, 4), 1.2)


PLAYERS = dict(lead=lead, others=others, joiners=joiners)
