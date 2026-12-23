"""Who sings. One person on the kerb, close, talking fast in the verses. In the choruses there is a bed of soft ones under them with no top on, as on the records: you hear one person, larger."""
from soundings.sound import band
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

HOW = dict(v1=(.2, .86, 2.9, .24, .002), c1=(.44, .96, 1.7, .22, 0), v2=(.22, .86, 2.9, .24, .003), c2=(.48, .97, 1.6, .24, 0), wheel=(.48, .97, 1.6, .24, -.002), bridge=(.22, .9, 2.5, .18, .008), c3=(.54, .98, 1.5, .26, -.003), bet=(.5, .97, 1.6, .24, 0), stop=(.12, .84, 3.4, .24, .012))
HARD = dict(v1=(.8, .82, .8, .95, .9, 1), c1=(.85, .7, .8, 1, .72, .9), c2=(.95, .75, .9, 1, .8, 1), wheel=(1, .7, .85, 1, .75, .95), bridge=(.6, .55, .7, .65, .8, .95), stop=(.45,))
LOUD = ("c1", "c2", "wheel", "c3")


def lead():
    return close.lead(s, TUNE, HOW, vary=.75, reach=.04, gestures=Gestures(), touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def bed():
    rows = [r for k, r in TUNE if k in LOUD]
    who = [(81, .8, .018, .95, 0), (82, -.8, .008, 1.05, 0), (83, .4, .03, 1.1, 0), (84, -.45, .024, .9, 0)]
    return band(close.many(s, rows, who, .2, 1.4), 160, 5200)


def others():
    """Everybody else on the street, behind their windows."""
    return close.many(s, page.sings("crowd"), close.CROWD, .42, 1.1)


PLAYERS = dict(lead=lead, bed=bed, others=others)
