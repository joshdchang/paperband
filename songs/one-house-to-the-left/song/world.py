"""The tower. Six bells an English foundry would know, ringing one plain course of Plain Bob Minor from the first line of the song to the last, and never stopping for anybody. What changes is where you are:
under them with a rope, out in the street, or up where nobody goes."""
import numpy as np

from soundings.instruments import bells
from soundings.world.field import whole
from soundings import SR
from soundings.sound import band, put, room, silence, trim
from .band import BELLS, lines, where
from .method import ME, ROUNDS, ROWS, YOU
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


AT = {}
_ = 1
for _name in ("v1", "c1", "v2", "c2", "cross", "days", "dodge", "c3"):
    _n = 2 * len(lines(_name))
    AT[_name] = ROWS[_:_ + _n]
    _ += _n
assert _ == 61 and AT["c3"][-1] == ROUNDS


def belfry():
    """Among them: the first six, every chorus, and the end. After "Stand" each one is caught at the top of its swing and the tenor is the last thing there is."""
    row = blows("rounds", [ROUNDS, (), ROUNDS, ROUNDS]) + blows("c1", AT["c1"], hard=.8) + blows("c2", AT["c2"], hard=.85) + blows("cross", AT["cross"][6:], 3, .9) + blows("c3", AT["c3"], hard=.95) + blows("home", [ROUNDS, ROUNDS], hard=1)
    return bells.above(bells.ring(row, s.N, 1) + bells.ring(blows("home", [ROUNDS], 1, 1), s.N, 5, seconds=20.))


def ropes():
    """Under them: through two floors, while she counts the walls. And the two that matter, coming down the stairs to you, when everything else stops."""
    far = bells.through_the_floor(bells.ring(blows("days", AT["days"], hard=.8) + blows("dodge", AT["dodge"][:5], hard=.6), s.N, 2))
    near = bells.ring(blows("dodge", [(), *AT["dodge"][1:5]], hard=.8, only=(ME, YOU)), s.N, 3, spread=.8)
    return .22 * far + 1.3 * bells.above(near, .3)


def street():
    return bells.street(bells.ring(blows("v1", AT["v1"]) + blows("v2", AT["v2"]) + blows("cross", AT["cross"][:6]), s.N, 4))


def oak():
    """Six people take hold; the frame takes the weight. An old barn door's worth of oak, from a film library."""
    out, x = silence(s.N), whole("wood")
    for begin, long, at, g, pan in ((17.0, 1.2, .1, -9, -.4), (30.2, 1.0, 1.35, -5, .35), (51.2, 1.3, 2.15, -1, 0)):
        y = trim(band(x[round((begin / 4 if begin > 95 else begin) * SR):][: round(long * SR)].copy(), 60, 5000), .02, .2)
        put(out, y / (np.abs(y).max() + 1e-9) * .4, at, g, pan)
    return out + .5 * room(out, 1.8, .9, 3500)


PLAYERS = dict(belfry=belfry, ropes=ropes, street=street, oak=oak)
