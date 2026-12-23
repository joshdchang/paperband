"""Who sings. She is close, low and not impressed; she stands up for the refrain. The other one is her sister: she says nothing for half the song, and then she is right beside you."""
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.24, .9, 2.4, .18, .004), c1=(.4, .95, 1.8, .2, 0), v2=(.27, .9, 2.3, .18, .003), c2=(.46, .96, 1.6, .22, 0), who=(.18, .87, 2.7, .16, .008), v3=(.36, .93, 1.9, .2, 0), c3=(.5, .97, 1.5, .24, -.002), c4=(.56, .98, 1.4, .26, -.004))
SISTER = [(91, .3, .004, 1.1, 0)]


def lead():
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, gestures=Gestures())


def other():
    """Her sister: a little smaller, a little to the right, exactly as close."""
    return close.many(s, page.sings("other"), SISTER, .34, 1.7)


def crowd():
    """Everybody who was ever taught it: her line an octave down and beside her, at the edges."""
    return close.many(s, page.sings("crowd"), close.CROWD, .45, 1.1)


PLAYERS = dict(lead=lead, other=other, crowd=crowd)
