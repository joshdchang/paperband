"""One person on the tenor bench who has stopped facing the leader and is talking to the empty side. Close, plain, amused; she gets louder because she isn't being answered, never because she is sad.
She doesn't exist, and has the words (lead); hummed() is the same without them, for whoever sings it."""
from paperband.voice.gesture import Gestures
from paperband.voice.lead import sung_by
from .score import SCORE as s, SOUNDS, TUNE

WHO = "aunt"
# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.3, .92, 2.1, .2, .004), pre1=(.36, .94, 1.9, .2, .002), c1=(.52, .98, 1.4, .24, -.002), v2=(.26, .9, 2.4, .22, .006), pre2=(.36, .94, 1.9, .2, .002), c2=(.56, .98, 1.4, .24, -.002),
           floor=(.24, .88, 2.6, .24, .008), window=(.4, .95, 1.7, .22, 0), c3=(.6, 1, 1.3, .26, -.002), out=(.46, .96, 1.6, .22, 0))
HARD = dict(v1=(.85, .8, .95), pre1=(.85, .9, 1), v2=(.7, .7, .8, .75), pre2=(.85, .9, 1.05), floor=(.7, .8, .65), window=(.75, .85, .8, 1.1), out=(.95, .9, .8, .7))


def lead(who=WHO):
    return sung_by(who, s, TUNE, HOW, gestures=Gestures, sounds=SOUNDS, vary=.55, reach=.03, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def hummed():
    """The same without words, for whoever is going to sing it: paperband mix hum."""
    return lead("hum")


PLAYERS = dict(lead=lead, hummed=hummed)
