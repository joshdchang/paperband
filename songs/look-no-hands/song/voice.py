"""Who sings. She is a stand-in: she hums the vowels so that somebody real can sing over her."""
from soundings.voice import choir
from soundings.sound import fx, bell, shelf
from .score import OHS, SCORE, TUNE, UNDER

HOW_SHE_SINGS = dict(  # brightness, openness, dB
    verse=(.36, .8, -24), pre=(.52, .88, -23.5), chorus=(.76, .97, -21.8), verse2=(.45, .84, -23.6), pre2=(.58, .9, -23), chorus2=(.8, .98, -21.6), hill=(.2, .66, -25), roll=(.6, .9, -23),
    chorus3=(.86, 1, -21.4), last=(.86, 1, -21.4), end=(.28, .75, -26))
DARK = dict(verse=.36, pre=.28, chorus=.16, verse2=.3, pre2=.24, chorus2=.14, hill=.6, roll=.2, chorus3=.1, last=.1, end=.5)
SOFT = dict(verse=.4, pre=.3, chorus=.15, verse2=.3, pre2=.2, chorus2=.15, hill=.8, roll=.25, chorus3=.1, last=.1, end=.7)


def lead():
    return choir.lead(SCORE, TUNE, HOW_SHE_SINGS, dark=DARK, soft=SOFT, plain=.45, arc=.8)


def low():
    """Herself an octave down, right behind her: the evening side of the voice. High and alone she would be whiny."""
    return choir.people(SCORE, TUNE, {k: 0 for k in HOW_SHE_SINGS}, crew=[(347, 0, .007, .93, -12)], bright=.45, loose=.8)


hooks = lambda line: line[0][3].startswith(("LOOK", "no"))


def twins():
    """The same line on both sides, on the hook only in the first chorus, on everything later."""
    return choir.people(SCORE, TUNE, dict(chorus=-2), want=hooks) + choir.people(SCORE, TUNE, dict(chorus2=-1, chorus3=0, last=0))


def above():
    """A second voice over the lines that aren't the hook, from the second chorus on."""
    a = choir.people(SCORE, TUNE, dict(chorus2=-4, chorus3=-3, last=-3), crew=choir.PAIR, move=SCORE.above, want=lambda r: not hooks(r))
    return a + choir.people(SCORE, TUNE, dict(pre2=-7, roll=-5), crew=choir.PAIR, move=SCORE.above, want=lambda r: len(r) > 3)


def crowd():
    """Oh, from down the street. And at the end the first verse again, sung by the street underneath her."""
    a = choir.people(SCORE, OHS, dict(turn=0), crew=choir.CROWD, bright=.8)
    return a + choir.people(SCORE, UNDER, dict(last=0), crew=choir.CROWD, bright=.7)


PLAYERS = dict(lead=lead, low=low, twins=twins, above=above, crowd=crowd)
