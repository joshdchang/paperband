"""The clock, close, and somebody's feet on the kitchen floor. Dry and short: this is a kick drum's little brother, not weather."""
from soundings.players.field import found
from soundings.sound import band, put, silence, trim
from .score import SCORE

s = SCORE
TICK, TOCK = [.208, 2.363, 4.458, 6.717, 8.871], [1.045, 3.198, 5.355, 7.554]


def clock():
    out, n = silence(s.N), 0
    for bar in range(s.total):
        name, k = s.section(bar)
        four = name in ("c1", "c2", "c3", "tag", "end")
        for q in range(4 if four else 3):
            if name == "bridge" and k == 3:
                continue
            alone = name == "end" and q == 3
            rows = TICK if q % 2 == 0 else TOCK
            y = trim(found("1567", rows[n % len(rows)] - .008, .9 if alone else .2, peak=.5), .003, .4 if alone else .08)
            put(out, y if alone else band(y, 700, 15000), s.at(bar, q) - .008, dict(open=0, bridge=-3, end=2 if alone else -5).get(name, -9), .18)
            n += 1
    return out


def feet():
    """Somebody stamping along with three and forgetting four."""
    out = silence(s.N)
    for bar in range(2):
        for q, a, pan in zip((0, 1, 2), (1.122, 1.748, 2.970), (-.4, -.25, -.1)):
            put(out, trim(found("0165", a - .02, .35, peak=.34), .004, .12), s.at(bar, q) - .02, 0, pan)
    return out


PLAYERS = dict(clock=clock, feet=feet)
