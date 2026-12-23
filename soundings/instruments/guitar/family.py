"""The guitar's relatives, on the same strings, bridge and fingers as flattop.py: what is different about each is all that is here.

String weights and lengths are those of ordinary sets, stiffness and stretch follow from them. How long the overtones last, and `colour`, are fitted to single notes of a real one by
banks/tools/family.py: 74 of a banjo, 39 of a mandolin (Philharmonia sound samples, measured and not played). The twelve strings stand on the guitar's own body."""
from typing import NamedTuple

from . import STANDARD
from .flattop import STEEL, Kind


class String(NamedTuple):
    """The first four things a Kind has for each of its strings."""
    mass: float
    stiff: float
    loss: tuple
    stretch: float


def strung(strings, **more):
    """An instrument with these strings, lowest first."""
    return Kind(*zip(*strings), **more)


# The low four have a thin one an octave up beside them, the top two a twin.
THIN = (String(.71e-3 * .648, 5e-5, (.75, .6, 1.15), 640.), String(.41e-3 * .648, 3e-5, (.75, .6, 1.1), 600.), String(.52e-3 * .648, 4e-5, (.75, .6, 1.1), 600.), String(.33e-3 * .648, 3e-5, (.85, .6, 1.1), 560.))
OWN = [String(*s) for s in zip(STEEL.mass, STEEL.stiff, STEEL.loss, STEEL.stretch)]
TWELVE = strung([x for s, own in enumerate(OWN) for x in (own, THIN[s] if s < 4 else own)], across=STEEL.across, twin=(12, 12, 12, 12, 0, 0))

FOUR = (String(1.85e-3, 2.0e-4, (.8, 2.4, .75), 1300.), String(.84e-3, 1.5e-4, (.8, 2.4, .75), 1400.), String(.357e-3, 1.6e-4, (.9, 2.4, .75), 1500.), String(.169e-3, 4.7e-5, (1., 2.4, .75), 1700.))
MANDOLIN = strung([r for r in FOUR for _ in (0, 1)], across=(0, 1, 1, 2), twin=(0, 0, 0, 0), size=.62, drain=((300, 60, 1.), (560, 90, 2.5)),
            colour=((111, 0), (138, 0), (171, 0), (212, 0), (262, -5.9), (325, -13.5), (404, -10.3), (500, -2.5), (621, 2.4), (769, 4.4), (954, 7.4), (1183, 13), (1466, 14.5), (1818, 7.2), (2254, 2.2), (2794, 8.9), (3464, 15.4), (4294, 14), (5323, 11.8), (6599, 12.1), (8181, 13.4), (10142, 13.9), (12573, 12.6)))

# Lowest first, and the short fifth string, which the thumb keeps returning to, last.
FIVE = (String(.87e-3, 6e-5, (1., 4.8, .75), 700.), String(.45e-3, 7e-5, (1., 4.8, .75), 620.), String(.324e-3, 4e-5, (1., 4.8, .75), 590.), String(.268e-3, 2.6e-5, (1., 4.8, .75), 570.), String(.165e-3, 3e-5, (1.2, 4.8, .75), 800.))
BANJO = strung(FIVE, across=(0, 1, 1, 2, 0), size=.8, ring=.035, drain=((490, 70, 8.), (860, 120, 11.), (1300, 250, 4.)),
            colour=((111, 0), (138, 0), (171, 0), (212, -3.8), (262, -8.6), (325, -6.6), (404, -2.4), (500, 1.2), (621, 6), (769, 10.3), (954, 14.9), (1183, 15.5), (1466, 9), (1818, 5.9), (2254, 6.7), (2794, 5), (3464, 2.6), (4294, 1.5), (5323, 3.1), (6599, 6.5), (8181, 7.6), (10142, 7.6), (12573, 9.8)))

TUNED = dict(guitar=STANDARD, twelve=STANDARD, mandolin=(55, 62, 69, 76), banjo=(50, 55, 59, 62, 67))
KINDS = dict(guitar=STEEL, twelve=TWELVE, mandolin=MANDOLIN, banjo=BANJO)
