"""Where the van is. Everything the van does to the pitch of the song comes from here: the fall as it goes by, and the sag as it stops.

You are on the kerb at (0, 0), facing the street. Metres and seconds."""
import numpy as np

from soundings.players import van
from .score import SCORE as s

S, V, LANE = s.S, van.SEMITONE, 2.3
T = s.at(S("pass"))  # LEFT
BY = T + .14  # when its closest moment is heard: the note is struck and then falls


def going_by():
    """Out of a side street sixty metres off, past you, round the next corner."""
    near = BY - np.hypot(LANE, 1.6) / van.COLD
    corner, start = near - 58 / V, -7.0
    return van.track([(start, -58, LANE + (corner - start) * V), (corner, -58, LANE), (near + 85 / V, 85, LANE), (near + 85 / V + 20, 85, LANE + 20 * V)]), corner + 58 / van.COLD


STOP = s.at(S("stop"))
BRAKE = s.at(S("bet", 2))  # WON'T


def coming_back():
    """A long straight street, and at the end of it, you."""
    t = np.arange(s.at(S("back")) - 4, s.at(s.total) + 3, .004)
    a = np.clip((STOP - t) / (STOP - BRAKE), 0, 1)
    speed = V * np.where(t < STOP - .02, 1 - (1 - a) ** 1.6, 0)
    x = np.cumsum(speed) * .004
    x = x - x[-1] - 1.2
    return t, np.stack([x, np.full(len(x), LANE)], 1)


def away():
    """The far side of the block, going."""
    a = s.at(S("after", 2))
    return van.track([(a - 4, -10, 62), (a + 12, -10 + 16 * V, 62)])


def bend(t, place, when):
    """Semitones between what the van plays and what you hear, at each of these moments."""
    got = van.heard(t, place)[0]
    te = np.interp(when, got, t)
    r = np.gradient(te, when)
    return 12 * np.log2(np.clip(r, .5, 2))


def lean(step=96):
    """What the whole band does with it, in semitones from what is written, a value every `step` samples."""
    n = s.N // step + 2
    when = np.arange(n) * step / 48000
    out = np.zeros(n)
    (t, p), _ = going_by()
    i = (when > T - 4) & (when < T + 6)
    out[i] = bend(t, p, when[i]) + .5
    out[(when <= T - 4)] = 1
    a, z = s.at(S("back", 3), 2), s.at(S("c3"))  # the arms pull everybody up to meet it
    u = np.clip((when - a) / (z - a), 0, 1)
    out += np.where(when < z, u ** 2.2, 0)
    t, p = coming_back()
    i = when > BRAKE - .3
    out[i] = np.minimum(0, bend(t, p, when[i]) - .5)
    out[when > STOP] = -.5
    return out
