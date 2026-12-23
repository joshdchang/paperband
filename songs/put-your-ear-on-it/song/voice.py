"""Who sings. He is close, low and dry, and doesn't raise his voice until the lake does. From the bridge on there is a second person in it, a little to one side, and by the end you can't say which of them is the one who isn't afraid."""
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.22, .9, 2.4, .18, .004), pre1=(.26, .92, 2.2, .18, .002), h1=(.42, .95, 1.8, .22, 0), v2=(.28, .92, 2.2, .18, .002), h2=(.46, .96, 1.6, .24, 0), bridge=(.2, .88, 2.6, .18, .01), h3=(.5, .97, 1.5, .26, 0), end=(.18, .88, 2.7, .18, .008))
HARD = dict(v1=(.72, .6, .75, .72, .66, .72, .68, .55), pre1=(.72, .8), h1=(1, .8, 1, .85, .9, .7), v2=(.85, .75, .8, .8), h2=(1, .85, 1.02, .9, .95, .75), bridge=(.62, .56, .6, .58, .68), h3=(1.05, .9, 1.06, .95, 1, .85), end=(.55, .42))


def lead():
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}, gestures=Gestures())


def two():
    """The other one. One person, not a choir."""
    rows = page.sings("two")
    return close.many(s, rows, [(72, .3, .018, .96, 0)], .34, 1.7) if rows else 0


PLAYERS = dict(lead=lead, two=two)
