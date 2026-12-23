"""Clean electric guitar with the strings let ring, tapped and picked: the string engine of the acoustic (instruments/guitar/flattop.py) on a solid body, heard by a pickup and not by a microphone.

    y = tapped(score.N, notes, seed)      # notes: [(seconds, midi, seconds long, how hard 0-1, string 0-5 low to high, "tap" | "pull" | "pick" | "harmonic")]

A string is one string from the first bar to the last: a tap cuts the shape that was ringing on it, a pull lets it go again, a pick comes in on top. What a magnet at a place x from the bridge sees is the
string moving there, and that is the bridge force a moment ahead minus the same a moment late, the moment being x over the speed of the wave: one for each string, whatever fret is held. So a tapped note
high up and an open string have the one guitar in common. A tap is a fingertip arriving at the fret: it pushes the string near its far end, so it is round, quick and nearly even; a pick bites near the bridge."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import numpy as np

from ... import SR, ledger
from ...sound import band, bell, both, comp, filtered_noise, fx, room, shelf
from .. import instrument
from . import fingering
from .electric import amp
from .flattop import STEEL, Touch, bend, left

SCALE = .648
OPEN = (41, 45, 48, 55, 60, 64)  # F A C G C E, low to high
# light nickel strings on a plank: nothing takes their movement away but themselves
PLANK = replace(STEEL, mass=tuple(m * SCALE * 1e-3 for m in (6.4, 4.2, 2.5, 1.55, .62, .40)), stiff=(5e-5, 4.2e-5, 3.4e-5, 6e-5, 3e-5, 1.8e-5), loss=((.35, .75, 1.6),) * 3 + ((.35, .45, 1.5), (.4, .4, 1.4), (.45, .4, 1.3)), drain=())


def pickup(force, string, place=.085, tuning=OPEN):
    """What the coil sees: place in metres from the bridge. .045 bridge, .15 neck."""
    lag = place / (2 * SCALE * 440 * 2 ** ((tuning[string] - 69) / 12)) * SR
    n = np.arange(len(force))
    return np.interp(n + lag, n, force) - np.interp(n - lag, n, force)


def tapped(n, notes, seed=0, who="tapped", place=(.05, .15), blend=.6, drive=5, cab="chime", worn=.7, tuning=OPEN, squeeze=3.2, space=.5):
    """blend: how much of the neck pickup. The two pickups together are the hollow, glassy sound of the middle position."""
    rng, lanes = np.random.default_rng(seed), [[] for _ in tuning]
    for t, m, long, hard, s, how in sorted(notes):
        ledger.note(who, t, m, long)
        lanes[s].append((max(.02, t), m, long, hard, how))

    def one(s):
        own, grips, touches, hits, stops = np.random.default_rng(seed * 10 + s), [(0., tuple(None for _ in tuning))], [], [], []
        for i, (t, m, long, hard, how) in enumerate(lanes[s]):
            fret = m - tuning[s]
            until = lanes[s][i + 1][0] if i + 1 < len(lanes[s]) else 1e9
            grips.append((t - (.0 if how in ("tap", "pull") else .03), tuple(m if q == s else None for q in range(len(tuning)))))
            short = 2 ** (-fret / 12)
            if how in ("tap", "pull"):
                hits.append((t, s))
                touches.append(Touch(s, t + .001, (3.4 if how == "tap" else 2.6) * hard, float(short * own.uniform(.86, .93)), .0007 * own.uniform(.8, 1.3), .006, .5 + own.normal(0, .15), .0025, .55, .08))
            else:
                touches.append(Touch(s, t, 3. * hard, .10 + own.normal(0, .012), .00022, .0022, .9 * own.choice((-1, 1)), .004, .9, .15))
            if t + long < until - .03:
                stops.append((t + long, min(until - .012, t + long + .4), (s,), 30.))
        if not touches:
            return None
        spans = left(s, grips, [(a, b, how) for a, b, _, how in stops], [t for t, _ in hits], tuning[s], n / SR)
        f = bend(n, s, spans, touches, None, tuning[s], worn, own, PLANK)[:, 0]
        y = (1 - blend) * pickup(f, s, place[0], tuning) + blend * pickup(f, s, place[1], tuning)
        return y.astype("f")
    with ThreadPoolExecutor(3) as crew:
        strings = [y for y in crew.map(one, range(len(tuning))) if y is not None]
    if not strings:
        return np.zeros((n, 2), "f")
    di = np.sum(strings, axis=0)
    # fingertips on the fingerboard, very little of them
    for t, m, _, hard, _, how in notes:
        i, k = round(t * SR), round(.02 * SR)
        if how == "tap" and 0 < i < n - k:
            di[i: i + k] += filtered_noise(rng, k, 300, 2600) * np.exp(-np.arange(k) / (.004 * SR)) * hard * .035 * np.abs(di).max()
    di = fx(both(di / (np.abs(di).max() + 1e-9) * .5), comp(-26, squeeze, 7, 140))[:, 0]
    y = both(amp(di, drive, cab, 110, 1.5, .35, seed + 3))
    y = fx(y, bell(240, -1.5), bell(3000, 1, .8), shelf(6500, 1.5))
    return y + space * band(room(y, .55, .5, 5200), 200, 7000)


@instrument("clean_guitar", 41, 84, ways=("tap", "pull"))
def clean_guitar(notes, seconds, seed=0, drive=5, blend=.6, space=.5):
    """An electric guitar in an open tuning (F A C G C E) with its strings let ring. "tap": a fingertip arriving at the fret; "pull": leaving it; otherwise a pick. blend: how much of the neck pickup."""
    return tapped(round(seconds * SR), [(at, key, long, hard, s, how or "pick") for (at, key, long, hard, how), s in fingering(notes, OPEN, 20)], seed, drive=drive, blend=blend, space=space)
