"""Ten steps in the snow, only the weight of them: the crunch on top was heard as scraping beside the microphone, twice. Joseph Sardin's recording (bigsoundbank.com 2890, CC0) is of single slow steps, so each one can be put down by itself."""
import numpy as np

from soundings.players.field import found
from soundings.sound import band, bell, comp, db, fx, put, room, silence, trim
from .score import SCORE as s, STEPS_AT

FEET = (.361, 1.506, 2.788, 3.994, 5.159, 6.396, 7.538, 8.769, 10.039)


def snow():
    out, rng = silence(s.N), np.random.default_rng(10)
    counted = [s.at(b, q) for b, q in STEPS_AT]
    for j, t in enumerate(counted):  # on the way back only the drum: up close and that regular, snow sounds like a pump
        y = found(2890, FEET[j % 9] - .03, .62)
        y = trim(fx(band(y, 60, 520, 3), bell(150, 4, .8), comp(-26, 3, 2, 80)), .02, .25)
        far = -.6 * j  # walking off up the hill
        put(out, y * (.12 / np.abs(y).max()), t + rng.normal(0, .004) - .02, far, .22 * (-1) ** j)
    return out + .5 * room(band(out, 200, 3000), .9, .7, 3000)


PLAYERS = dict(snow=snow)
