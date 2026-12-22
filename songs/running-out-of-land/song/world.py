"""Where it happens: a wooden pier with the sea under it, a gull or two, a boat leaving. Her feet are the first drum.

She runs in shoes until "I'm taking off my shoes", when two of them drop. The next time she runs, it is in bare feet, and she does not stop at the end."""
import numpy as np

from soundings.players import ensemble
from soundings.players.field import found, whole
from soundings.sound import SR, band, bell, comp, fx, put, room, silence, trim
from .score import SCORE as s, STOPS

S = s.S
SHOE = (.017, .518, .945, 1.478, 2.652, 3.068, 3.602, 4.110)  # 459970, one step at a time, from a quiet floor
BARE = (5.912, 6.912, 7.413, 7.917, 8.372, 8.860, 9.334, 9.817)  # 273395


def step(name, at, long, low, high):
    y = found(name, max(0, at - .012), long)
    y = trim(fx(band(y, low, high), comp(-28, 2.5, 2, 70)), .004, long * .5)
    return y * (.25 / (np.abs(y).max() + 1e-9))


def feet():
    out, rng = silence(s.N), np.random.default_rng(3)

    def run(bar, q, v, pan, j, bare=False):
        y = step("273395", BARE[j % 8], .2, 90, 7000) if bare else step("459970", SHOE[j % 8], .24, 70, 6500)
        put(out, y, s.at(bar, q) - .012 + rng.normal(0, .003), 20 * np.log10(v) + rng.normal(0, .7), pan + .12 * (-1) ** j)
    j = 0
    for bar in range(s.total):
        name, k = s.section(bar)
        for q in range(4):
            j += 1
            if name == "harbour":  # from the far end of the pier to right here
                near = min(1, (4 * bar + q) / 14)
                run(bar, q, .22 + .78 * near, -.75 * (1 - near), j)
                if bar >= 1:
                    run(bar, q + .5, (.12 + .3 * near) * (1 if q % 2 else .7), -.75 * (1 - near) + .1, j + 3)
            elif name in ("v1", "v2", "after1") or name in ("pre1", "pre2") and (k < 3 or q < 2):
                run(bar, q, .85 if q % 2 == 0 else 1, .05, j)
                if name != "v1" or k >= 4:
                    run(bar, q + .5, .34, .1, j + 3)
            elif name == "run" and (k < 3 or q < 3):  # a run-up
                near = (4 * k + q) / 15
                run(bar, q, .6 + .5 * near, 0, j, True)
                if k >= 1:
                    run(bar, q + .5, .25 + .7 * near, .05, j + 3, True)
    a, q, _ = STOPS[1]  # two shoes
    put(out, step("459970", 5.502, .3, 60, 3800), s.at(a, q + .45), 1, -.3)
    put(out, step("459970", 2.652, .3, 60, 3800), s.at(a, q + .95), 2, .15)
    return out + .22 * room(band(out, 150, 4000), .5, .5, 3600)


def sea():
    """Under the planks. Loudest where the wood runs out."""
    lap = band(whole("838025"), 130, 5200)
    out = silence(s.N)
    for at, begin, long, g, pan in ((0, 11.0, 7.0, 0, -.2), (s.at(4), 18.0, 6.0, -5, .3), (s.at(S("pre1", 3), 1.6), 13.0, 2.2, 5, 0), (s.at(S("pre2", 3), 1.6), 2.0, 2.2, 5, .1), (s.at(S("bridge")), 11.0, 13.0, -4, .2), (s.at(S("run")) - .4, 2.0, 6.4, -1, -.1), (s.at(S("last", 1)), 11.0, 14.0, 1, 0)):
        y = trim(lap[round(begin * SR): round((begin + long) * SR)].copy(), min(.5, long * .15), min(1.6, long * .3))
        put(out, y * (.06 / (y.std() + 1e-9)), at, g, pan)
    return out


def gulls():
    """One at a time. 829207 is a harbour full of them with the wind in it, so only the cries are used."""
    raw, out = band(whole("829207"), 900, 9000, 3), silence(s.N)
    for at, begin, long, g, pan in ((1.0, 4.05, 1.1, 0, .6), (s.at(3, 1), 8.25, 1.6, -3, -.7), (s.at(S("v1", 3), 2.2), 7.0, .9, -6, .75), (s.at(S("run"), 2), 5.55, .9, -5, .7), (s.at(S("last", 2)), 8.25, 1.6, -4, .6), (s.at(S("last", 5)), 4.05, 1.1, -8, -.5)):
        y = trim(raw[round(begin * SR): round((begin + long) * SR)].copy(), .06, .3)
        put(out, y * (.09 / np.abs(y).max()), at, g + 4, pan)
    return out + .5 * room(out, 1.8, 1.0, 5200)


def jump():
    """She is in the air for half a beat."""
    out = silence(s.N)
    y = found("260131", 1.48, 5.0)
    y = trim(fx(band(y, 45, 11000), bell(120, 3), comp(-20, 2, 4, 120)), .01, 2.5)
    put(out, y * (.5 / np.abs(y).max()), s.at(S("h3")) - .03, 0)
    return out


def whistle():
    """A below middle C: the note she has to get up to."""
    return ensemble.whistle(s, [(0, 1.2, 57, 7, 0, .4), (S("pre1", 3), 2, 57, 3, -7, .5), (S("over the water"), 0, 57, 7, -3, .6), (S("over the water", 4), 0, 57, 7, -5, .6), (S("last", 3), 1.5, 57, 8, -4, .5)])


PLAYERS = dict(feet=feet, sea=sea, gulls=gulls, jump=jump, whistle=whistle)
