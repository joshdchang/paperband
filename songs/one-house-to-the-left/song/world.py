"""The tower. Six bells an English foundry would know, ringing one plain course of Plain Bob Minor from the first line of the song to the last, and never stopping for anybody. What changes is where you are:
under them with a rope, out in the street, or up where nobody goes."""
import numpy as np

from soundings.instruments import bells
from soundings.world.field import whole
from soundings import SR
from soundings.sound import band, put, room, silence, trim
from .band import BELLS, lines, where
from .method import AT, ME, ROUNDS, YOU
from .score import SCORE as s


def blows(section, rows, first=0, hard=.95, only=None):
    """[(seconds, midi, how hard)]: two rows to a line and then the gap."""
    out = []
    for r, row in enumerate(rows):
        bar = lines(section)[first + r // 2]
        for i, k in enumerate(row):
            if only is None or k in only:
                b, q = where(bar, i + 6 * (r % 2))
                out.append((s.at(b, q), BELLS[k], hard * (1 if i else 1.03)))
    return out


# One church clock, eight blows (JarredGibb, CC0): the same bell from another day each time it is struck.
STRIKES = (("219051", (.04, 2.62), 574.), ("219048", (.18, 2.75, 5.32), 574.), ("219050", (.09, 2.64, 5.22), 574.))


def fired():
    """All six at once, four times, once a bar: "firing". The pattern stands still between rows 48 and 49, while 3 and 5 are side by side, and the handstroke gap before it is the only silence."""
    return [(s.at(s.S(k, b), 0), BELLS[n], .9 if n in (ME, YOU) else .75) for k in ("unpack", "still") for b in (0, 1) for n in ROUNDS]


def belfry():
    """Among them: the first six, every chorus, and the end. After "Stand" each one is caught at the top of its swing and the tenor is the last thing there is."""
    row = blows("rounds", [ROUNDS, (), ROUNDS, ()]) + blows("v1", AT["v1"][:2], hard=.8) + blows("c1", AT["c1"], hard=.8) + blows("c2", AT["c2"], hard=.85) + blows("cross", AT["cross"][2:], 1, .9) + fired() + blows("part", AT["part"], hard=.75) + blows("c3", AT["c3"], hard=.95) + blows("home", [ROUNDS, ROUNDS], hard=1)
    return bells.above(bells.ring(row, s.N, STRIKES, 1) + bells.ring(blows("home", [ROUNDS], 1, 1), s.N, STRIKES, 5, seconds=9.))


def ropes():
    """Under them: through two floors, while she counts the walls. And the two that matter, coming down the stairs to you, when everything else stops."""
    far = bells.through_the_floor(bells.ring(blows("days", AT["days"], hard=.8) + blows("dodge", AT["dodge"], hard=.6), s.N, STRIKES, 2))
    near = bells.ring(blows("dodge", [(), *AT["dodge"][1:]], hard=.8, only=(ME, YOU)), s.N, STRIKES, 3, spread=.8)
    return .22 * far + 1.3 * bells.above(near, .3)


def street():
    return bells.street(bells.ring(blows("v1", AT["v1"][2:], 1) + blows("v2", AT["v2"]) + blows("cross", AT["cross"][:2]), s.N, STRIKES, 4))


def walls():
    """She counts them, and somebody knocks on each: three through three, two through two, and the last one right beside you. A fist on a plank, from a film library."""
    out, y = silence(s.N), trim(whole("wood")[round(91.532 * SR):][: round(.35 * SR)].copy(), .001, .15)
    y /= np.abs(y).max()
    for (k, bar), beats, top, g in ((("days", 9), (2.5, 3, 3.5), 420, -3), (("days", 11), (2.5, 3), 800, -2), (("dodge", 2), (3,), 3200, 0)):
        for q in beats:
            z = band(y, 60, top)
            put(out, z / np.abs(z).max() * .35, s.at(s.S(k, bar), q), g, .3)
    return out + .25 * room(out, .6, .5, 1800)


def oak():
    """"Look to": the first bell is pulled off its balance. One knock of oak, and the treble heard backwards up to the blow, which is what waiting for it is like."""
    out = silence(s.N)
    y = trim(whole("wood")[round(91.532 * SR):][: round(.7 * SR)].copy(), .001, .3)
    put(out, y / np.abs(y).max() * .5, .1)
    y = bells.strike(STRIKES, BELLS[1], 0, 6.)[round(.012 * SR):][: round(.95 * SR)][::-1].copy()
    y *= np.linspace(0, 1, len(y)) ** 2.2
    y = np.stack([y, y], 1) / np.abs(y).max() * .4
    put(out, y, s.at(s.S("rounds"), 0) - len(y) / SR - .004)
    return out + .5 * bells._in(out, bells.stone(2.2, .6))


PLAYERS = dict(belfry=belfry, ropes=ropes, street=street, walls=walls, oak=oak)
