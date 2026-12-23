"""Where it happens. Under a blanket: nothing but the bed giving when somebody moves. The night outside is only heard because a town is in it."""
import numpy as np

from soundings.players.field import found
from soundings.sound import band, fx, put, shelf, silence, trim
from .score import SCORE as s


def bed():
    """Somebody turning over. Each time it is the other person."""
    out = silence(s.N)
    for bar, q, a, long, g, pan in ((s.S("v1", 1), 2.0, .8, .7, -19, .5), (s.S("c1", 2), 0, 5.37, .5, -20, .5), (s.S("v2", 3), 1, 4.36, .55, -20, .5), (s.S("stairs", 5), 3, 2.35, .3, -18, .5), (s.S("stay", 0), 2.5, 2.05, .5, -22, .5)):
        put(out, trim(found("bedmove", a, long, semis=-4, peak=.5), .05, .2), s.at(bar, q), g + 12, pan)
    return fx(band(out, 70, 9000), shelf(4000, -3))


def night():
    """The air of the valley, so the town has somewhere to be."""
    x = found("night", 1.2, 25, rms=.05)  # all of it: a dog that barks the same bark every five seconds is a tape
    out, n = silence(s.N), len(x)
    f = round(1.2 * 48000)
    x = trim(x, 1.2, 1.2)
    for i in range(0, s.N, n - f):
        put(out, x, i / 48000)
    # a dog that barks just after "Or say nothing" is a joke. Quiet night from a little earlier goes there instead
    i, k = round(174.1 * 48000), round(1.7 * 48000)
    g = np.interp(np.arange(k), [0, 9600, k - 9600, k], [0, 1, 1, 0]).astype("f")[:, None]
    j = round(171.4 * 48000)
    out[i:i + k] = out[i:i + k] * np.sqrt(1 - g) + out[j:j + k] * np.sqrt(g)
    # Under a blanket there is no night. The town brings it: it opens with the first answer, and is what is left when they have breathed out.
    a, z = s.at(s.S("open", 2)), s.at(s.S("v1", 1))
    b = s.at(s.S("stay", 4))
    t = np.arange(s.N) / 48000
    return band(out * np.interp(t, [a - .3, a + .8, a + 3.5, z, z + 3, b, b + 2, b + 4], [0, 1, 1, .5, .12, .12, 1, 1]).astype("f")[:, None], 120, 7000)


PLAYERS = dict(bed=bed, night=night)
