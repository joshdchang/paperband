"""The tower. Six bells an English foundry would know, ringing one plain course of Plain Bob Minor from the first line of the song to the last, and never stopping for anybody. What changes is where you are:
under them with a rope, out in the street, or up where nobody goes."""
import numpy as np

from soundings.players import bells
from soundings.players.field import whole
from soundings.sound import SR, band, put, room, silence, trim
from .band import BELLS, rung, where
from .method import ME, ROUNDS, SQUARE, YOU
from .score import SCORE as s


def rounds(*starts, hard=1):
    """The six in order, starting at each of these (bar, beat)."""
    return [(s.at(*where(bar, q + i)), BELLS[k], hard) for bar, q in starts for i, k in enumerate(ROUNDS)]


def blows(section, hard=.95, first=0, last=99, only=ROUNDS):
    """[(seconds, midi, how hard)] of the course, lines first to last of a section."""
    return [(t, BELLS[k], hard * (1 if i else 1.03)) for row, when, j in rung(section) if first <= j < last for i, (k, t) in enumerate(zip(row, when)) if k in only]


# One church clock, eight blows (JarredGibb, CC0): the same bell from another day each time it is struck.
STRIKES = (("219051", (.04, 2.62), 574.), ("219048", (.18, 2.75, 5.32), 574.), ("219050", (.09, 2.64, 5.22), 574.))


def fired():
    """All six at once, fourteen times, once a bar: "firing". The pattern stands still between rows 48 and 49, while 3 and 5 are side by side, and the handstroke gap before it is the only silence."""
    return [(s.at(s.S(k, b), 0), BELLS[n], .9 if n in (ME, YOU) else .75) for k, b in SQUARE for n in ROUNDS]


def belfry():
    """Among them: the first six, every chorus, and the end. After "Stand" each one is caught at the top of its swing and the tenor is the last thing there is."""
    a = s.S("rounds")
    row = rounds((a, 0), (a + 3, 0), hard=.95) + blows("v1", .8, last=1) + blows("c1", .8) + blows("c2", .85) + fired() + blows("part", .7)
    return bells.above(bells.ring(row, s.N, STRIKES, 1) + bells.ring(blows("c3", .75), s.N, STRIKES, 6, seconds=1.3) + bells.ring(blows("home", .85), s.N, STRIKES, 5, seconds=9.))


def ropes():
    """Under them: through two floors, while she counts the walls. And the two that matter, coming down the stairs to you, when everything else stops."""
    far = bells.through_the_floor(bells.ring(blows("days", .8, first=1) + blows("dodge", .6), s.N, STRIKES, 2))
    both = [q for q in blows("dodge", .8, only=(ME, YOU)) if q[0] > rung("dodge")[1][1][0] - .1]  # from row 46
    return .22 * far + 1.3 * bells.above(bells.ring(both, s.N, STRIKES, 3, spread=.8), .3)


def street():
    return bells.street(bells.ring(blows("v1", first=1) + blows("v2") + blows("cross", last=1), s.N, STRIKES, 4) + 1.8 * bells.ring(blows("cross", first=1), s.N, STRIKES, 7, seconds=1.1))


def walls():
    """She counts them, and somebody knocks on each: three through three, two through two, and the last one right beside you. A fist on a plank, from a film library."""
    out, y = silence(s.N), trim(whole("wood")[round(91.532 * SR):][: round(.35 * SR)].copy(), .001, .15)
    y /= np.abs(y).max()
    for (k, bar), beats, top, g in ((("days", 3), (2.5, 3, 3.5), 420, -3), (("days", 5), (2.5, 3), 700, -3), (("dodge", 2), (3,), 1500, -4)):
        for q in beats:
            z = band(y, 60, top)
            put(out, z / np.abs(z).max() * .35, s.at(s.S(k, bar), q), g, .3)
    return out + .25 * room(out, .6, .5, 1800)


def oak():
    """"Look to": the first bell is pulled off its balance. One knock of oak, and a breath."""
    out = silence(s.N)
    y = trim(whole("wood")[round(91.532 * SR):][: round(.7 * SR)].copy(), .001, .3)
    put(out, y / np.abs(y).max() * .3, .1)
    return out + .5 * bells._in(out, bells.stone(2.2, .6))


PLAYERS = dict(belfry=belfry, ropes=ropes, street=street, walls=walls, oak=oak)
