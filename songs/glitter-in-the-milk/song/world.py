"""The barn: a door on a rail, the switch, the pump and eight machines (soundings/players/milking.py). And one milk bottle.

Each machine is switched on by hand, one stall at a time, walking away from you; at the end they go off in the other order, coming back."""
import numpy as np

from soundings.world import milking
from soundings.world.field import found, path
from soundings import SR
from soundings.sound import band, bell, both, fx, put, room, shelf, silence, trim
from .score import ROW, SCORE as s

S = s.S
BEAT = lambda bar, q=0.0: 4 * bar + q
KNOCKS, WOOD = (.095, .43, .775, 1.11), 1.43


def door():
    """The big door on its rail, thrown from inside: it rolls, and it stops against its post on the first beat."""
    out, want = silence(s.N), s.at(0, 0)
    y = milking._speed(found("garage", 1.12, 3.6).mean(1), .86)
    y = fx(band(both(y), 45, 5200), bell(130, 4, .7), shelf(2600, -6))
    u = np.arange(len(y)) / SR
    y *= (np.interp(u, [0, .06, want - .5, want - .02, want + .05, want + .9], [0, .5, .8, 1.15, .4, 0]) / (np.abs(y).max() + 1e-9))[:, None]
    put(out, y.astype("f") * .8, 0)
    n = round(.5 * SR)
    t = np.arange(n) / SR
    post = np.sin(2 * np.pi * np.cumsum(58 + 70 * np.exp(-t / .012)) / SR) * np.exp(-t / .09)
    k = band(found("knocks", WOOD, .5), 40, 1600)
    k = k / (np.abs(k).max() + 1e-9)
    k[: min(n, len(k))] += (.9 * post[: min(n, len(k)), None]).astype("f")
    put(out, trim(k, .0005, .05) * .8, want - .004)
    return out + .7 * room(out, 2.2, 1.3, 3200)


HOW = dict(air=.9, bar=0, iron=2.0, tone=.6, body=.35)


def stalls():
    """Switched on slowly at first and then as fast as you can walk. Off again so that she can hear what is being hummed; on again behind the two of them."""
    on, low = [0, 2, 4, 6, 7, 8, 9, 10], [m - 12 for m in ROW]
    play = lambda a, z, seed: milking.stalls(s, low, a, z, path("knocks"), KNOCKS, seed, lean={0: -2, 1: -.5, 3: 1.5, 6: 1.5}, far=.8, **HOW)
    end = S("off") if "off" in s.form else s.total
    last = [BEAT(end + 3, 2), BEAT(end + 3), BEAT(end + 2, 2), BEAT(end + 2), BEAT(end + 1, 2), BEAT(end + 1), BEAT(end, 2), BEAT(end)]
    if "ask" not in s.form:
        return play(on, last, 3)
    quiet, again = BEAT(S("ask"), 0), BEAT(S("rise"))
    return play(on, [quiet + 2 * (7 - j) + 2 for j in range(8)], 3) + play([again + 2 * j for j in range(8)], last, 4)


def pump():
    """It starts with the switch and it stops in the last bars, and what it does to the ear when it stops is the point of it."""
    cut = s.at(S("off") + 4) if "off" in s.form else s.N / SR - 1
    return milking.pump(s, path("fridge"), s.at(0, 0), cut, note=36, up=2.0, down=2.6)


def bottle():
    """One milk bottle on a plank. Full, it is low and short: she hands it over. Empty, it rings, and it is the note the question has been waiting for."""
    if "off" not in s.form:
        return silence(s.N)
    b = S("off")
    plank = (milking.mono(str(path("knocks"))), WOOD)
    return milking.glass(s, [(s.at(b, 3), 79, .95, -16, .1), (s.at(b + 7, 2), 96, 0, -12, .1)], path("milkbottles"), (2.51, 1.375), plank, wet=1.0, soft=.75)


PLAYERS = dict(bottle=bottle, door=door, stalls=stalls, pump=pump)
