"""Who sings. PLACEHOLDER levels: say here why she is close, or doubled, or joined, in each section."""
from soundings.voice import close
from .score import SCORE, TUNE

# section: (how bright 0-1, how open 0-1, how much hum under it 0-1.5, how much chest, seconds behind the beat)
HOW_SHE_SINGS = dict(verse=(.35, .9, 1.0, .5, .01), lift=(.6, .96, .7, .4, .004))


def lead():
    return close.lead(SCORE, TUNE, HOW_SHE_SINGS)


def others():
    """A few people behind her. move=SCORE.above has them sing a harmony on chord notes instead of doubling her."""
    return close.many(SCORE, [r for k, r in TUNE if k == "lift"])


def joiners():
    """Two people already holding her note and the one above as she lets go of it. He rated this higher than anything else tried."""
    return close.joiners(SCORE, TUNE, lambda section, line: section == "verse" and line % 2)


# soundings/voice/choir.py is an older, brighter singer that cuts through a loud band; alone she reads as a saxophone.
PLAYERS = dict(lead=lead, others=others, joiners=joiners)
