"""The barn: a door on a rail, the switch, the pump and eight machines (soundings/players/milking.py). And one milk bottle.

Each machine is switched on by hand, one stall at a time, walking away from you; at the end they go off in the other order, coming back."""
import numpy as np

from soundings.world import milking
from soundings.world.field import found, path
from soundings import SR
from soundings.sound import band, bell, fx, put, room, shelf, silence, trim
from .score import ROW, SCORE as s

S = s.S
BEAT = lambda bar, q=0.0: 4 * bar + q
KNOCKS, WOOD = (.095, .43, .775, 1.11), 1.43


def door():
    """Heavy, on a rail, opened from the inside: it rolls, and stops against its post on the first beat."""
    out = silence(s.N)
    y = found("slide3", .15, 4.0)
    y = fx(band(y, 60, 4200), bell(120, 5, .8), shelf(2500, -5))
    want = s.at(0, 0)
    roll = trim(y[: round((want + .02) * SR)].copy(), .05, .02)
    put(out, roll / (np.abs(roll).max() + 1e-9) * .5, 0)
    k = band(found("knocks", WOOD, .5), 40, 900)
    put(out, k / (np.abs(k).max() + 1e-9) * .9, want - .004)
    return out + .5 * room(out, 1.8, 1.2, 3000)


def stalls():
    """Switched on slowly at first and then as fast as you can walk."""
    on = [0, 2, 4, 6, 7, 8, 9, 10]
    end = S("off") if "off" in s.form else s.total
    off = [BEAT(end + 3, 2), BEAT(end + 3), BEAT(end + 2, 2), BEAT(end + 2), BEAT(end + 1, 2), BEAT(end + 1), BEAT(end, 2), BEAT(end)]
    return milking.stalls(s, ROW, on, off, path("knocks"), KNOCKS, lean={0: 1.5, 3: 1.5, 6: 1.5}, air=.5, bar=.06)


def pump():
    """It starts with the switch and it stops in the last bars, and what it does to the ear when it stops is the point of it."""
    cut = s.at(S("off") + 4) if "off" in s.form else s.N / SR - 1
    return milking.pump(s, path("fridge"), .12, cut, note=36, up=2.0, down=3.4)


def bottle():
    """One milk bottle on a plank. Full, it is low and short: she hands it over. Empty, it rings, and it is the note the question has been waiting for."""
    if "off" not in s.form:
        return silence(s.N)
    b = S("off")
    plank = (milking.mono(str(path("knocks"))), WOOD)
    return milking.glass(s, [(s.at(b, 3), 84, .9, -3, .1), (s.at(b + 7, 2), 96, 0, 0, .1)], path("milkbottles"), (2.51, 1.375), plank)


PLAYERS = dict(bottle=bottle, door=door, stalls=stalls, pump=pump)
