"""Who sings. Nobody stands out in front: the same person three times, close to the microphone and half in the wall, each time a little differently, the third a third below. There is a lot of air in it. Behind them in the
choruses a soft bed with no top; and in the half nobody has heard, the whole street, which has no words for it."""
from soundings.sound import band, bell, fx
from soundings.voice import airy, close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

HOW = dict(v1=(.2, .86, 2.9, .24, .002), c1=(.3, .9, 2.3, .24, 0), v2=(.22, .86, 2.9, .24, .003), c2=(.33, .92, 2.2, .24, 0), wheel=(.33, .92, 2.2, .24, -.002), bridge=(.16, .86, 3.1, .22, .008), again=(.16, .86, 3.1, .24, .008), c3=(.38, .93, 2.0, .26, -.003), bet=(.32, .92, 2.2, .24, 0), stop=(.12, .84, 3.4, .24, .012))
HARD = dict(v1=(.8, .82, .8, .95, .9, 1), c1=(.85, .7, .8, 1, .72, .9), c2=(.95, .75, .9, 1, .8, 1), wheel=(1, .7, .85, 1, .75, .95), bridge=(.6, .55, .7, .65, .8, .95), again=(.5, .6, .7, .6), stop=(.45,))
TOUCH = {(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}
STEPS = [0, 2, 4, 5, 7, 9, 11]


class Straight(Gestures):
    """His timing and his breath, and a third of his bends: notes that start where they are."""

    def perform(self, *a, **k):
        return super().perform(*a, **k | dict(much=.35))


def said(sections=None, move=None, short=.72):
    """The tune as it is spoken: a small word is over before the next one starts."""
    out = []
    for k, r in TUNE:
        if sections and k not in sections:
            continue
        up = page.up(s.S(k))
        r = [(t, up + 66 if k == "c3" and p == 66 else p, *q) for t, p, *q in r]  # the word before it, too, is already in the key of coming
        out.append((k, [(t, (move(p - up) + up) if move else p, d * short if d < .3 and not w else d, x, w) for t, p, d, x, w in r]))
    return out


def under(p):
    """A third lower, in the key."""
    k, o = STEPS.index(round(p - 2) % 12), round(p - 2) // 12
    i = o * 7 + k - 2
    return 12 * (i // 7) + STEPS[i % 7] + 2


def take(rows, seed, vary, air, late=0.0):
    how = {k: (*v[:4], v[4] + late) for k, v in HOW.items() if any(q == k for q, _ in rows)}
    y = close.lead(s, rows, how, seed, vary=vary, reach=.03, gestures=Straight(), touch=TOUCH)
    return y + air * airy.breath(y, seed)


def lead():
    return take(said(), 841, .35, .34)


ALSO = ("v1", "c1", "c2", "wheel", "bridge", "c3", "bet")
THIRD = ("c1", "c2", "wheel", "c3", "bet")


def again():
    """The same person once more, further into the microphone, not quite together."""
    return take(said(ALSO, short=.66), 397, .6, .5, .013)


def third():
    return take(said(THIRD, under, .66), 612, .6, .5, -.009)


def bed():
    rows = [r for k, r in said(("c1", "c2", "wheel", "c3"))]
    who = [(81, .8, .018, .95, 0), (82, -.8, .008, 1.05, 0), (83, .4, .03, 1.1, 0), (84, -.45, .024, .9, 0)]
    return band(close.many(s, rows, who, .2, 1.4), 160, 5200)


def others():
    """Everybody else on the street, behind their windows."""
    y = close.many(s, page.sings("crowd"), close.CROWD, .36, 1.1)
    return y + .3 * airy.breath(y, 5)


PLAYERS = dict(lead=lead, again=again, third=third, bed=bed, others=others)
