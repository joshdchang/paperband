"""Clean electric guitar with the strings let ring, tapped and picked: a plank with two pickups (solid.py) into a small amplifier at the edge of breaking up.

    y = tapped(score.N, notes, seed)      # notes: [(seconds, midi, seconds long, how hard 0-1, string 0-5 low to high, "tap" | "pull" | "pick" | "flesh" | "slide")]

A string is one string from the first bar to the last: a tap cuts the shape that was ringing on it, a pull lets it go again, a pick comes in on top. The amplifier is nearly out of it: what
separated four guitarists on records from a careful page was that no two of their notes were as loud as each other, 2 to 7 dB apart from one to the next, and that there is a finger landing under each."""
from functools import lru_cache

import numpy as np

from ... import SR, ledger
from ...sound import band, both, comp, fx, highpass, room
from .. import instrument
from . import fingering, solid
from .electric import amp

OPEN = solid.OPEN  # F A C G C E, low to high


def tapped(n, notes, seed=0, who="tapped", pickup="middle", blend=.5, drive=8, cab="twin", worn=.8, tuning=OPEN, uneven=1.6, thump=1.3, span=None, squeeze=1.2, space=.35):
    """pickup: a name in solid.PICKUPS; two guitars in one song want different ones. blend: with "both", how much of the neck. uneven: how much the notes differ, 0 is a machine. thump: the finger on the
    wood. span: a hand that covers this many frets and no more lets go of what it can't reach; None leaves that to the seconds written."""
    for t, m, long, *_ in notes:
        ledger.note(who, t, m[0][1] if np.ndim(m) else m, long)
    di = solid.played(n, notes, seed, tuning, pickup, blend, worn, uneven, thump, span=span)
    di = fx(both(di / (np.abs(di).max() + 1e-9) * .5), comp(-24, squeeze, 12, 140))[:, 0]
    y = both(amp(di, drive, cab, 90, 0, .2, seed + 3))
    return y + space * band(room(y, .6, .5, 4200), 200, 5000)


@lru_cache(None)
def speaks(string, key, how, pickup):
    """How loud this string at this fret comes out of the pickup when it is struck like any other, in dB. A pickup stands where some notes hardly move the string: up to 15 dB between neighbours."""
    di = solid.played(round(1.1 * SR), [(.1, key, .8, .6, string, how)], 1, OPEN, pickup, .5, .8, 0, 0, 0)
    return 20 * np.log10(np.sqrt((highpass(di, 90)[4800: 4800 + 19200] ** 2).mean()) + 1e-9)


def hears_itself(rows, pickup, even):
    """A player who hears that a note is weak leans on it. even: how much of the difference is made up for, 1 is all of it."""
    if not even or not rows:
        return rows
    loud = [speaks(s, int(round(m[0][1] if np.ndim(m) else m)), how if how in ("flesh", "pick") else "pick", pickup) for _, m, _, _, s, how in rows]
    usual = float(np.median(loud))
    return [(t, m, long, hard * 10 ** (even * (usual - own) / 20), s, how) for (t, m, long, hard, s, how), own in zip(rows, loud)]


@instrument("clean_guitar", 41, 84, ways=("tap", "pull", "flesh", "slide"))
def clean_guitar(notes, seconds, seed=0, drive=8, pickup="middle", uneven=1.6, space=.35, even=0.0):
    """An electric guitar in an open tuning (F A C G C E) with its strings let ring. "tap": a fingertip arriving at the fret; "pull": leaving it; "flesh": a fingertip instead of a pick; "slide": the finger that is there already goes to this note.
    uneven: how far each note strays from how hard it was asked for; 1.6 is up to 15 dB, .4 a careful player with a tune to carry. even: 1 leans on the notes this guitar has weak."""
    rows = hears_itself([(at, key, long, hard, s, how or "pick") for (at, key, long, hard, how), s in fingering(notes, OPEN, 20)], pickup, even)
    return tapped(round(seconds * SR), rows, seed, drive=drive, pickup=pickup, uneven=uneven, space=space)
