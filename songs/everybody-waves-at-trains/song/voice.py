"""Who sings: a boat's steam whistle with a mouth (paperband/voice/whistle.py). Close and plain in the verses, two of her in the choruses, a platform full of people
on "so long" once the song is up to speed, and one, very near, in the field."""
from dataclasses import replace

import numpy as np

from paperband import SR, ledger
from paperband.sound import passband
from paperband.voice import choir
from paperband.measure import level
from paperband.sound import bell, comp, db, fx, put, room, trim
from paperband.voice.manner import breathed, mean, quiet_mouth
from paperband.voice.throat import performance
from paperband.voice.whistle import sing
from .score import REEL, REEL_TUNE, SCORE, TUNE

# section: how bright, how open, how soft at the edges, how much of a lower octave is in it, seconds behind the beat
HOW = dict(verse=(.42, .9, .3, .30, .008), pre=(.5, .93, .3, .28, .006), chorus=(.5, .97, .12, .30, .0), verse2=(.46, .9, .3, .30, .006), pre2=(.52, .93, .3, .28, .004), chorus2=(.54, .97, .1, .32, .0),
           field=(.3, .85, .55, .25, .012), chorus3=(.58, .98, .08, .36, -.002), last=(.58, .98, .1, .36, 0))


# how each line comes in and how it's let go (paperband/voice/manner.py)
WAYS = dict(
    verse=["lean fall", "clean fade", "sigh swell", "push cut", "sigh fade"], pre=["sigh fade", "lean fall", "lean swell"],
    chorus=["clean fall", "push cut", "lean fade", "sigh fade", "push swell", "sigh fade"],
    verse2=["push fall", "clean fall", "sigh swell", "clean cut", "lean lift"], pre2=["sigh swell", "clean fade", "lean swell"],
    chorus2=["push lift", "clean cut", "sigh fade", "clean swell", "lean swell", "sigh fade"], last=["push swell", "lean swell"],
    field=["sigh fade", "clean fall", "sigh fade", "lean swell", "sigh swell"],
    chorus3=["lean swell", "push cut", "push lift", "lean swell", "push swell", "sigh fade"])
SHUT = dict(verse=.3, pre=.3, verse2=.3, pre2=.3, field=.3)  # how much of the half-shut, rounder mouth is in it


# Heard blind, the open voice beat every hushed or darker one in the verses (22 Dec 2026). Only the slides between quick notes are tightened.
STILL = dict(verse=.35, verse2=.35, pre=.2, pre2=.2)
AIR = dict(verse=0, verse2=0, pre=.03, pre2=.03, field=.022)  # her breath, which should be felt more than heard


def she(name, rows, a, z, bright, wide, soft, low, late, ways, shut, seed=841):
    still = STILL.get(name, 0)
    b = performance(rows, a, z - a, seed, late, 2.5 if name == "field" else 1.2, soft=soft, plain=.85 if still or name == "field" else .6)
    b, air = mean(b, rows, a, ways)
    b = quiet_mouth(b, still)
    y = sing(b, 341, bright=bright, open_=wide, dark=.25 * soft, breath=.09 + .1 * soft, hum=shut)
    y = y / (y.std() + 1e-9)
    u = sing(replace(b, force=b.force ** .8), 77, octave=-1, size=.94, bright=.2, open_=.85, breath=.08, hum=shut)
    return y + low * u / (u.std() + 1e-9) + AIR.get(name, .02) * breathed(air, len(y), len(rows))


def across(y, off):
    """Somebody singing on the other side of a field: the top goes, the ground sends a little back, and the far trees send back a line's end. off: 0 near, 1 far, or a curve as long as y."""
    n = lambda sec: int(sec * SR)
    x = np.pad(y, ((0, n(3)), (0, 0)))
    off = np.pad(np.broadcast_to(np.asarray(off, "f"), len(y)), (0, n(3)), mode="edge")[:, None]
    near = x * (1 - off) + passband(x, 190, 3300, 1) * off
    trees = passband(x, 300, 1500, 1)
    late = lambda sec, side: np.roll(trees, n(sec), 0) * np.array([1 - side, 1 + side], "f")
    out = near + off * (.13 * late(.31, -.6) + .08 * late(.83, .6)) + off * .3 * room(passband(x, 250, 3000), 2.4, 1.0, 2600)
    return out[: len(y)]


def lead():
    out = np.zeros((SCORE.N, 2), "f")
    for name in dict.fromkeys(k for k, _ in TUNE):
        rows = [r for k, r in TUNE if k == name]
        a, z = choir.span(rows)
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note("lead", t, p, d)
        y = she(name, rows, a, z, *HOW[name], WAYS[name], SHUT.get(name, .4))
        y = fx(np.stack([y, y], 1), comp(-24, 3, 5, 85))
        if name == "field":  # heard blind, far off beat close in every pairing. She comes nearer as the rails begin to hum
            t = np.arange(len(y)) / SR + a
            y = across(y, np.interp(t, [SCORE.at(SCORE.S("field"), 29.5), SCORE.at(SCORE.S("field"), 37)], [1, .35]))
        put(out, trim(y * db(-22 - level(y)), .02, .3).astype("f"), a)
    return fx(out, bell(300, -1.5, .9), bell(2600, 1.5, .8))


def people(score, tune, plan, crew, move=None, want=None, bright=.6, breath=.14):
    """plan: {section: dB}. The same whistle, other throats: each reads a different part of the tape."""
    out = np.zeros((score.N, 2), "f")
    for name, vol in plan.items():
        rows = [r for k, r in tune if k == name and (want is None or want(r))]
        if not rows:
            continue
        a, z = choir.span(rows)
        a = max(a, 0)
        for seed, pan, late, size, shift in crew:
            part = [[(t, (move(p, t) if move else p) + shift, d, w, k) for t, p, d, w, k in r] for r in rows]
            y = sing(performance(part, a, z - a, seed, late, 1.6), seed, size=size, bright=bright, open_=.95, breath=breath)
            put(out, trim(y * db(vol - 24 - level(np.stack([y, y], 1))), .02, .25).astype("f"), a, 0, pan)
    return fx(out, comp(-28, 3, 6, 100))


hook = lambda r: [w.strip(".,").upper() for *_, w, _ in r][:4] == ["SO", "LONG", "SO", "LONG"]


def twins():
    return people(SCORE, TUNE, dict(chorus=-3, chorus2=-1, chorus3=-1, pre2=-6, last=-2), choir.TWINS)


def above():
    """Somebody a third or so over her, from the second chorus on, only on the hook."""
    return people(SCORE, TUNE, dict(chorus2=-1, chorus3=0), choir.PAIR, move=SCORE.above, want=hook)


PLATFORM = [(71, .75, .016, .92, 0), (72, -.75, -.006, 1.05, 0), (73, .4, .030, 1.12, -12), (74, -.4, .010, .9, -12), (75, .95, .022, 1.0, 0), (76, -.95, .002, .95, -12)]


def crowd():
    """The platform: everybody, on the hook in the last chorus, and on the wordless part after it."""
    from .score import OH, moved
    last = [r for r in SCORE.tune(dict(last=OH, post=OH, turn=OH[:0]))] + SCORE.tune(dict(last=[moved(16, OH[0]), moved(16, [*OH[1][:3], (11.5, 64, "OH."), 15])]))
    y = people(SCORE, TUNE, dict(chorus3=0), PLATFORM, want=hook)
    return y + people(SCORE, last, dict(post=-1, last=0), PLATFORM, bright=.75)


def reel():
    """The people on the train, heard from outside."""
    return people(REEL, REEL_TUNE, {k: 0 for k in REEL.form if any(n == k for n, _ in REEL_TUNE)}, PLATFORM, bright=.8)


PLAYERS = dict(lead=lead, twins=twins, above=above, crowd=crowd)
