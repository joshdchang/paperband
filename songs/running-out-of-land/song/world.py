"""Where it happens: a pier at night with the sea under it and a boat going. Three real things only, water, a horn and a man's voice, and none of them plays while she sings a verse.

The first version had gulls, running feet, shoes dropping and a jump into the sea, all real recordings. A listener who knew nothing heard a cartoon. The running is
in the low drums and the guitar now, where it can be felt."""
from soundings import ensemble
from soundings.world.field import whole
from soundings import SR
from soundings.sound import band, put, room, silence, trim
from .score import SCORE as s, SHEET as page

S = s.S


def sea():
    """Small waves under the planks, dark enough not to hiss. You notice them where the wood runs out."""
    out = silence(s.N)
    for at, long, g in ((0, 8.0, -7), (s.at(S("pre1", 3), 1.4), 2.4, 1), (s.at(S("v2", 5), 1), 4.0, -5), (s.at(S("bridge")), 13.0, -8), (s.at(S("rise", 7), 2.4), 8.0, -5), (s.at(S("last", 2), 2), 18.0, -4)):
        for begin, pan in ((4.0 + at % 5, -.7), (12.0 - at % 4, .7)):
            y = band(whole("376796")[round(begin * SR): round((begin + long) * SR)], 90, 1500)
            y = trim(y.copy(), min(1.2, long * .25), min(4, long * .5))
            y = y * (.045 / (y.std() + 1e-9))
            if at > s.at(S("last")):  # the end is as far from the water as the beginning: a listener had it at her feet
                y = .45 * band(y, 90, 800) + 1.1 * room(band(y, 120, 1200), 2.6, 1.1, 1800)[: len(y)]
            put(out, y, at, g, pan)
    return out


def man():
    """Somebody on the water saying something she can't make out. He is real: the crew of an old film talked while they recorded waves against a boat (the
    reel is found/boat). Far enough off that it is a voice and not words. He is only ever there at the start."""
    y = band(whole("boat")[round(3.0 * SR): round(8.1 * SR)], 380, 1700)
    out = silence(s.N)
    put(out, trim(y.copy(), .5, .5) * (.06 / y.std()), .35, 0, .35)
    return .35 * out + room(out, 2.8, 1.2, 2600)


def horn():
    """F below middle C, one long note: her first word before she sings it."""
    where = {"far": .25, "pre1": .5, "water": .6, "last": .4}
    return ensemble.whistle(s, [(b, q, n, d, 26 * (v - .67), where.get(s.section(b)[0], .3)) for b, q, n, d, v in page.notes("horn", 46, .67)])


PLAYERS = dict(sea=sea, man=man, horn=horn)
