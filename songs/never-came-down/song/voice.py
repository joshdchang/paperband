"""Who sings. Close and low in the verses, open over the band in the hooks; and from the third hook on, the one from the far side of the bar sings with
her: when she leaps up on "down", the other one falls."""
from paperband.voice import choir
from .score import CODA, L, LAST, SCORE, TUNE, moved  # noqa: F401

# section: (how bright 0-1.2, how open 0-1, dB)
HOW_SHE_SINGS = dict(verse=(.3, .7, -23), hook=(.72, .95, -21.5), ohs=(.7, .95, -23), two=(.4, .75, -23), pre=(.45, .82, -22), hook2=(.76, .96, -21.5), push=(.8, 1, -21.5), inside=(.42, .78, -23),
                     spiral=(.5, .8, -22), hook3=(.85, 1, -21.3), coda=(.8, 1, -21.5), end=(.2, .6, -23.5))
DARK = dict(verse=.4, hook=.15, ohs=.15, two=.32, pre=.3, hook2=.12, push=.1, inside=.3, spiral=.3, hook3=.08, coda=.1, end=.6)
SOFT = dict(verse=.55, hook=.3, ohs=.3, two=.45, pre=.35, hook2=.3, push=.25, inside=.7, spiral=.4, hook3=.25, coda=.3, end=.85)
PLAIN = dict(verse=.6, hook=.45, ohs=.4, two=.65, pre=.8, hook2=.5, push=.4, inside=.85, spiral=.75, hook3=.4, coda=.4, end=.5)

# the hook upside down, kept on the notes of these chords: it leaves from A and falls
F_IT = L((-2, 69, "it"), (-1.5, 69, "NEV"), (-1, 69, "er"), (-.5, 67, "came"), (0, 62, "DOWN."), 5)
F_ME = L((5.5, 69, "you"), (6, 69, "NEV"), (6.5, 69, "er"), (7, 67, "came"), (7.5, 62, "DOWN."), (9.5, 59, "~"), 13)
_N = ((-1.5, 69, "NEV"), (-1, 69, "er"), (-.5, 67, "came"))
FALL = dict(hook3=[F_IT, F_ME, moved(32, F_IT), moved(32, F_ME)], coda=[F_IT[:-1] + (2,), moved(4, L(*_N, (0, 66, "DOWN."), 2)), moved(8, L(*_N, (0, 59, "DOWN."), 6.5))])
# up there: other voices take the note as she lets it go
JOIN = [dict(inside=[L((q, p, "ooh"), z) for q, p, z in row]) for row in (((17, 64, 20.2), (25.5, 67, 28.2), (33, 66, 35.8), (41.5, 69, 47.6)), ((17.5, 72, 20.2), (26, 74, 28.2), (33.5, 74, 35.8), (42.5, 76, 47.6)))]


def lead():
    return choir.lead(SCORE, TUNE, HOW_SHE_SINGS, dark=DARK, soft=SOFT, plain=PLAIN)


def twins():
    return choir.people(SCORE, TUNE, dict(hook=-3, ohs=-2, pre=-5, hook2=-2, push=-3, inside=-6, spiral=-7, hook3=-1, coda=-1), bright=.7)


def pair():
    """A third above, only on the lines that end the thought."""
    a, z = SCORE.at(SCORE.S("verse", 4)), SCORE.at(SCORE.S("verse", 7), 3)
    return choir.people(SCORE, TUNE, dict(verse=0, hook2=-2, push=-4, hook3=-2, spiral=-6), crew=choir.PAIR, move=SCORE.above, bright=.6,
                        want=lambda r: a - .3 < r[0][0] < z or r[0][0] > SCORE.at(SCORE.S("hook")) and (len(r) >= 8 or r[0][0] > SCORE.at(SCORE.S("spiral", 3))))


def crowd():
    """Everybody at the fence."""
    return choir.people(SCORE, TUNE, dict(ohs=-1, coda=0, hook3=-4), crew=choir.CROWD, bright=.8)


def other():
    """The one who went over."""
    return choir.people(SCORE, SCORE.tune(FALL), dict(hook3=0, coda=0), crew=[(521, .45, .012, 1.0, 0), (522, -.45, .02, .95, 0)], bright=.8)


def join():
    soft = [(81, .7, .03, .95, 0), (82, -.7, .05, 1.05, 0), (83, .3, .07, 1.1, 0)]
    return sum(choir.people(SCORE, SCORE.tune(j), dict(inside=0), crew=[(q + 9 * i, pan, late, size, up) for q, pan, late, size, up in soft], bright=.35) for i, j in enumerate(JOIN))


PLAYERS = dict(lead=lead, twins=twins, pair=pair, crowd=crowd, fallen=other, join=join)
