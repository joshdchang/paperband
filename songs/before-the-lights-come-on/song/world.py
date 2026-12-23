"""Where it happens. A kitchen at night with an old fridge humming, a switch, and a street full of people. The fridge is real and really hums a G chord (97, 146, 243, 292 Hz: G, D, B, D), eleven cents flat; it was
moved those eleven cents. When the power goes the motor runs down three half tones to E and the guitar is standing there.

Three times: it goes out in the second bar, it comes back and goes out again before the last chorus, and at the end it comes back and stays."""
import numpy as np

from soundings.world.field import found
from soundings.world.passing import ride
from soundings.instruments.tape import endless, tuned
from soundings import SR
from soundings.sound import band, bell, fx, put, room, silence, trim
from .score import SCORE as s

S = s.S
OUT = (s.at(S("kitchen", 1), 1), s.at(S("flicker", 1), 1))  # the switch: the beat where LIGHTS will be
BACK = (s.at(S("flicker")), s.at(S("home")))


def motor():
    """The fridge alone, as long as we like, with the things between its notes taken down: it was recorded very quietly."""
    x = found("oldfridge", 1.0, 14.0, semis=.11).mean(1)
    x = endless(x, 16.0, seed=3)
    y = tuned(x, 31 + 12, keep=0, width=30, floor=.4, partials=12)
    y = np.stack([y, np.roll(y, 311)], 1)
    y = fx(band(y, 60, 2400), bell(343, -12, 4), bell(98, -3, 2), bell(247, 3, 2.5), bell(490, 2, 2))  # its seventh overtone is an F: out. B is the note she hums
    return (y / y.std() * .1).astype("f")


def hum():
    x, out = motor(), silence(s.N)

    def play(a, z, up, down, gain=0):
        """From a to z. up: it starts from E and climbs. down: the switch at z, and it runs down to E and stops."""
        long = z - a + (1.75 if down else .2)
        knots, semis = [0], [-3.0 if up else 0]
        if up:
            knots, semis = [0, .10, .42], [-3.4, -2.6, 0]
        if down:
            knots, semis = [*knots, z - a, z - a + .95, long], [*semis, 0, -3.0, -3.3]
        y, _ = ride(x, .5, knots, semis, long, .09)
        t = np.arange(len(y)) / SR
        if down:  # the high part of the sound dies first
            k = np.clip((t - (z - a)) / 1.1, 0, 1)[:, None]
            y = y * (1 - k) + band(y, 60, 420) * k
            y = y * np.interp(t, [0, z - a, z - a + .9, long - .1], [1, 1, .62, 0]).astype("f")[:, None]
        if up:
            y = y * np.interp(t, [0, .05, .4], [0, .5, 1]).astype("f")[:, None]
        put(out, trim(y.astype("f"), .02 if up else .004, .1), a, gain)
    play(0, OUT[0], False, True)
    play(BACK[0], OUT[1], True, True, 3)
    end = s.at(s.total) + 3.6
    play(BACK[1], end, True, False, 4.5)  # it has her last word
    a, z = round((end - 3.6) * SR), round(end * SR)
    out[a:z] *= (np.linspace(1, 0, z - a, dtype="f") ** 1.5)[:, None]
    out[z:] = 0
    return out + .35 * room(out, .5, .5, 2600)


def fan():
    """The extractor over the stove: air more than noise. It is on when the lights are."""
    y, out = band(found("fan", 1.0, 11.0, rms=.045), 120, 2200), silence(s.N)
    for a, z in ((0, OUT[0]), (BACK[0], OUT[1]), (BACK[1], s.at(s.total) + 2.6)):
        d = z - a
        put(out, trim(y[: round((d + .5) * SR)].copy(), .02 if not a else .7, .45 if z < s.at(S("home")) else 2.4), a, 0, .3)
    return out


def switch():
    """The breaker: one real switch, a fifth lower than it is, in a hard little room."""
    y = found("toggle", 1.055, .3, semis=-5, peak=.5)
    e = np.abs(y).max(1)
    y = y[max(0, int(np.argmax(e > .25 * e.max())) - 60):]
    out = silence(s.N)
    for t, g in ((OUT[0], 0), (BACK[0], -3), (OUT[1], -2), (BACK[1], -1)):
        put(out, trim(y.copy(), .0008, .05), t, g)
    return out + .5 * room(out, .7, .6, 4200)


def crowd():
    """Everybody at once, from their own kitchens and then from the street: an old film's audience, out of doors. Down when it goes, up when it goes the second time."""
    out = silence(s.N)
    for name, at, begin, long, g, lo, hi in (("ooh", OUT[0] + .55, 60.95, 3.4, -4, 200, 1500), ("ooh", BACK[0] + .3, 5.6, 1.7, -10, 220, 1500), ("ooh", OUT[1] + .28, 51.9, 3.6, -8, 200, 2200), ("ooh", BACK[1] + .8, 60.95, 3.4, -10, 220, 1400)):
        y = band(found(name, begin, long, rms=.06), lo, hi)
        put(out, trim(y, .12, min(1.6, long * .5)), at, g, -.15)
    return .6 * out + .9 * room(out, 2.0, 1.1, 3000)


def night():
    """People on a street, too far off to make out. There in the dark and in the holes; never under a chorus."""
    x = band(found("street", 14.0, 60.0, rms=.05), 240, 1500)  # too dark for words: a listener kept trying to make them out
    out = silence(s.N)
    for a, z, g in ((OUT[0] + 1.2, s.at(S("v1", 1)), 0), (s.at(S("v1", 1)) - 1.2, s.at(S("v1", 6)), -7), (s.at(S("bridge")) - .5, s.at(S("flicker")), -5), (s.at(S("last")) - .5, BACK[1] + 2.5, 0)):
        put(out, trim(x[: round((z - a) * SR)].copy(), 1.5, 1.2), a, g)
    return out + .6 * room(out, 1.8, 1.1, 2600)


PLAYERS = dict(hum=hum, fan=fan, switch=switch, crowd=crowd, night=night)
