"""Who sings. Nobody stands out in front: the same person three times, close to the microphone and half in the wall, each time a little differently, the third a third below. There is some air over them. Behind them in the
choruses a soft bed with no top; and in the half nobody has heard, the whole street, which has no words for it."""
import numpy as np

from soundings import SR
from soundings.sound import band, bell, fx, shelf
from soundings.voice import airy, close
from soundings.voice.lead import sung_by
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

HOW = dict(v1=(.26, .89, 2.4, .19, .002), c1=(.42, .95, 1.8, .22, 0), v2=(.28, .89, 2.4, .19, .003), c2=(.46, .96, 1.7, .23, 0), wheel=(.46, .96, 1.7, .23, -.002), bridge=(.22, .9, 2.4, .17, .008), again=(.18, .88, 2.8, .18, .008), c3=(.52, .97, 1.6, .25, -.003), bet=(.48, .96, 1.7, .23, 0), stop=(.12, .84, 3.4, .24, .012))
HARD = dict(v1=(.8, .82, .8, .95, .9, 1), c1=(.85, .7, .8, 1, .72, .9), c2=(.95, .75, .9, 1, .8, 1), wheel=(1, .7, .85, 1, .75, .95), bridge=(.55, .6, .7, .72, 1), again=(.6,), stop=(.45,))
TOUCH = {(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}
STEPS = [0, 2, 4, 5, 7, 9, 11]


class Straight(Gestures):
    """His timing and his breath, and some of his bends."""

    def __init__(self, much=.6):
        super().__init__()
        self.much = much

    def perform(self, *a, **k):
        return super().perform(*a, **k | dict(much=self.much))


def said(sections=None, move=None, short=.8):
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
    """Underneath, on the notes the guitars leave ringing: a third where that is one of them, a fourth or a fifth where it isn't."""
    k, o = STEPS.index(round(p - 2) % 12), round(p - 2) // 12
    return 2 + 12 * o + {0: -3, 1: -5, 2: 0, 3: 2, 4: 4, 5: 4, 6: 7}[k]


def take(rows, seed, vary, air, late=0.0, much=.6):
    how = {k: (*v[:4], v[4] + late) for k, v in HOW.items() if any(q == k for q, _ in rows)}
    y = close.lead(s, rows, how, seed, vary=vary, reach=.03, gestures=Straight(much), touch=TOUCH)
    where = np.zeros((s.N, 1), "f")  # over 3 kHz only, lower down it is a growl; and only inside the band, by itself it scrapes
    for k in BAND:
        a, z = s.edges(k)
        where[round(a * SR):round(z * SR)] = 1
    return y + air * where * airy.breath(y, seed, low=3000)


def hummed():
    """The one without words, to sing over."""
    plain = ("v1", "v2")  # low down his bends turn to rubber: the verses are nearly talked
    song = [k for k in s.form if k not in (*plain, *LAST)]
    return take(said(song), 841, .6, .1) + take(said(plain), 841, .6, 0, much=.25) + last()


LAST = dict(c3=(.54, .98, 1.5, .26, -.003), bet=(.5, .97, 1.6, .24, 0), stop=(.12, .84, 3.4, .24, .012))


def last():
    """In the last chorus nothing is held back: every bend is his whole bend, no word is cut short, and there is more edge on it. Three listeners out of three chose this over the straight one, and only here."""
    y = close.lead(s, said(LAST, short=1), LAST, vary=.75, reach=.04, gestures=Gestures(), touch={k: v for k, v in TOUCH.items() if k[0] in LAST})
    return fx(y, bell(2900, 1.5, .8), shelf(6500, 4))


class All(Gestures):
    """The same bends section by section, for the one with words: hardly any low down, every one of them at the end."""

    def perform(self, lines, begin, *a, **k):
        name = min((abs(r[0][0] - lines[0][0][0]), n) for n, r in every())[1]
        return super().perform(lines, begin, *a, **k | dict(much=1.0 if name in LAST else .25 if name in ("v1", "v2") else .6))


def every():
    return sorted(said([k for k in s.form if k not in LAST]) + said(LAST, short=1), key=lambda q: q[1][0][0])


def lead():
    """He has the words: somebody who doesn't exist, an octave under the page, moving the way the hum moved."""
    rows, how = every(), HOW | LAST
    return sung_by("tenor", s, rows, {k: how[k] for k in dict(rows)}, vary=.6, reach=.03, touch=TOUCH, gestures=All)


BAND = ("c1", "c2", "wheel")
ALSO = ("c1", "c2", "wheel", "c3", "bet")
THIRD = ("c1", "c2", "wheel", "c3", "bet")


def again():
    """The same person once more, further into the microphone, not quite together."""
    return take(said(ALSO, short=.66), 397, .6, .16, .013)


def third():
    return take(said(THIRD, under, .66), 612, .6, .16, -.009)


def bed():
    rows = [r for k, r in said(("c1", "c2", "wheel", "c3"))]
    who = [(81, .8, .018, .95, 0), (82, -.8, .008, 1.05, 0), (83, .4, .03, 1.1, 0), (84, -.45, .024, .9, 0)]
    return band(close.many(s, rows, who, .2, 1.4), 160, 5200)


def others():
    """Everybody else on the street, behind their windows."""
    y = close.many(s, page.sings("crowd"), close.CROWD, .36, 1.1)
    return y + .15 * airy.breath(y, 5, low=3000)


PLAYERS = dict(lead=lead, hummed=hummed, again=again, third=third, bed=bed, others=others)
