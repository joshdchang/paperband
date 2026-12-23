"""Who sings: one person, close, who starts by telling you and ends by shouting it down the street. Only vowels until somebody real sings it."""
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(open=(.3, .92, 2.2, .18, 0), v1=(.32, .92, 2.1, .18, .002), c1=(.46, .96, 1.6, .22, 0), v2=(.34, .93, 2.0, .18, .002), c2=(.5, .97, 1.5, .24, -.002), cross=(.26, .9, 2.3, .16, .006), days=(.36, .94, 1.9, .2, .002),
           dodge=(.3, .92, 2.2, .18, .004), c3=(.56, .98, 1.4, .28, -.004), home=(.4, .95, 1.8, .22, 0), last=(.22, .9, 2.5, .16, .01))
HARD = dict(open=(.85, .6), v1=(.8, .7, .8, .85, .8, .85, .75), c1=(.95, 1, .85, .95, 1, .9, .6), cross=(.7, .6, .7, .65), days=(.6, .7, .6, .8, .7, .9, 1), home=(1, .75), last=(.5,))


def lead():
    have = {k for k, _ in TUNE}
    return close.lead(s, TUNE, {k: v for k, v in HOW.items() if k in have}, vary=.55, reach=.032, gestures=Gestures(), touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


PLAYERS = dict(lead=lead)
