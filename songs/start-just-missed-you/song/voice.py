from paperband.voice import close as v
from .score import SCORE as s, TUNE
HOW = {"bare": (.42, .94, 2.0, .16, .004), "hook": (.62, .97, 1.4, .2, -.002)}
hook = [r for k, r in TUNE if k == "hook"]


def lead():
    return v.lead(s, TUNE, HOW)


def others():
    return v.many(s, [hook[0], hook[1], hook[3], hook[4]], v.CROWD, .5, 1.0) + .8 * v.many(s, [hook[2]], v.CROWD[:2], .45, 1.0, move=s.above)


def joiners():
    return v.joiners(s, TUNE, lambda n, k: (n == "hook" and k in (2, 4)) or (n == "bare" and k == 2), 1.2)


PLAYERS = dict(lead=lead, others=others, joiners=joiners)
