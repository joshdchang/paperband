"""Who sings: a harmonica that talks. A real reed follows the tune, and only the vowels are put on it, so the stand-in voice is a sample like everything else.

Verses: one person, close, a little out of breath. Choruses: the same person out loud, with friends either side who arrive as "yet" is let go.
Third chorus and the climb: somebody above, somebody an octave under, the whole street. The ball: twelve neighbours, each from their own front door."""
from functools import lru_cache

import numpy as np

from soundings.voice import throat
from soundings.instruments.sampler import take
from soundings import SR
from soundings.measure import level
from soundings.sound import bell, comp, db, fx, put, room, trim
from soundings.voice.talk import talk
from .score import SCORE, TUNE

REEDS = [(1, 60.0), (2, 72.0), (5, 64.0), (6, 76.0), (8, 79.0)]
SOFT = [(10, 60.0), (11, 72.0), (14, 64.0), (15, 76.0), (17, 67.0), (18, 79.0)]


@lru_cache(None)
def reeds(which):
    return [take(f"vharp{i:02d}", .15, 3.6, r, hold=(.25, 3.3), level=-20) for i, r in (SOFT if which == "soft" else REEDS)]


def say(line, seed, *, late=.004, loose=1.0, soft=0.0, which="soft", engine="reed", chest=.15, colour=1.0, jaw=.016, **how):
    """One breath -> (samples, second it starts)."""
    a = line[0][0] - .35
    long_ = line[-1][0] + line[-1][2] + .6 - a
    b = throat.performance([line], a, long_, seed, late, loose, soft=soft, colour=colour, jaw=jaw, manner="spoken")
    if engine == "kit":
        y = throat.sing(b, seed, **how)
    else:
        y = talk(b, reeds(which), seed, **how)
    if chest:
        low = how | dict(octave=how.get("octave", 0) - 1, bright=.25, size=how.get("size", 1) * .95)
        y = y + chest * (throat.sing(b, seed + 7, **low) if engine == "kit" else talk(b, reeds(which), seed + 7, **low))[: len(y)]
    return y, a


# section: brightness 0-1.2, how open 0-1, dark, soft, dB
HOW = dict(verse=(.4, .8, .4, .55, -22.8), pre=(.6, .92, .22, .4, -22.5), chorus=(.85, 1, .08, .2, -21.5), climb=(.7, 1, .14, .3, -21), home=(.2, .65, .6, .9, -25))


def theirs(name, line):
    """The second house in the climb: this time it is the others who say it."""
    return name == "climb" and 1.9 < line[0][0] - SCORE.at(SCORE.S("climb")) < 3.5


def lead(engine="reed"):
    out = np.zeros((SCORE.N, 2), "f")
    for i, (name, line) in enumerate(TUNE):
        if name == "ball" or theirs(name, line):
            continue
        bright, wide, dark, soft, vol = HOW[name.rstrip("23")]
        rng = np.random.default_rng(900 + i)  # no two lines are said in quite the same mood
        top = max(q[1] for q in line)
        bright, dark, vol = bright + rng.uniform(-.15, .12) - .25 * (top > 67), dark + rng.uniform(-.05, .12) + .15 * (top > 67), vol + rng.uniform(-1.2, .8)
        y, a = say(line, 300 + i, late=rng.uniform(-.006, .02), soft=soft * rng.uniform(.6, 1.5), bright=bright, open_=wide, dark=dark, engine=engine, loose=1.3, colour=dict(verse=.5, pre=.7)[name.rstrip("23")] if name.rstrip("23") in ("verse", "pre") else .85, jaw=.05 if name.rstrip("23") in ("verse", "pre") else .028, chest=dict(verse=.5, pre=.42, chorus=.3, climb=.3, home=.4)[name.rstrip("23")])
        y = fx(np.stack([y, y], 1), bell(300, 1.5, .8), comp(-24, 3, 5, 85))
        put(out, trim(y * db(vol - level(y)), .02, .2).astype("f"), a)
    return out


def crowd(who, plan, move=None, want=None):
    """who: [(seed, pan, seconds late, throat size, semitones, reeds)]."""
    out = np.zeros((SCORE.N, 2), "f")
    for i, (name, line) in enumerate(TUNE):
        if name not in plan or (want and not want(name, line)):
            continue
        for seed, pan, late, size, shift, which in who:
            up = 12 if name == "climb" and max(q[1] for q in line) < 62 and shift == 0 and not move else 0  # somebody has to go on up the hill
            part = [(t, (move(p, t) if move else p) + up, d, w, k) for t, p, d, w, k in line]
            y, a = say(part, seed + i, late=late, loose=1.8, which=which, size=size, octave=shift, bright=.8, chest=0)
            put(out, trim(y * db(plan[name] + (4 if theirs(name, line) else 0) - 24 - level(np.stack([y, y], 1))), .02, .2).astype("f"), a, 0, pan)
    return fx(out, comp(-28, 3, 6, 100))


def twins():
    return crowd([(611, .85, .014, .96, 0, "soft"), (977, -.85, .022, 1.05, 0, "hard")], dict(chorus=-4, chorus2=-2, chorus3=-1, climb=-1))


def above():
    """The harmony: next chord note up. Only on "not yet" in the second chorus, everywhere in the third."""
    return crowd([(433, .5, .018, 1.08, 0, "soft"), (257, -.5, .026, 1.0, 0, "soft")], dict(chorus2=-3, chorus3=-2, climb=-3), move=SCORE.above,
                 want=lambda name, line: name != "chorus2" or len(line) == 6 or line[0][0] > SCORE.at(SCORE.S("chorus2"), 39))


def street():
    """An octave under: barely there at first, like somebody singing along without noticing. By the end it is the grown-ups, remembering."""
    return crowd([(71, .7, .02, .9, -1, "soft"), (72, -.7, .008, .95, -1, "soft"), (73, .3, .03, .86, -1, "soft")], dict(verse2=-9, chorus=-9, chorus2=-7, chorus3=-3, climb=-1))


def callers():
    """Twelve front doors. Mothers, fathers, a grandmother; left and right, near and far, each with the length of the street behind it."""
    out, rows = np.zeros((SCORE.N, 2), "f"), [line for name, line in TUNE if name == "ball"]
    for i, line in enumerate(rows):
        man = i % 3 == 1
        pan, far = (-.7, .65, -.25, .8, -.85, .3)[i % 6], (.55, .8, .35, .7, .5, .3)[i % 6]
        y, a = say(line, 800 + 13 * i, soft=.4, which=("soft", "hard")[i % 2], octave=-1 if man else 0, size=(.88 if man else (1.0, 1.06, .97, 1.1)[i % 4]), bright=.75, open_=1, dark=.1, chest=.1)
        y = trim(np.stack([y, y], 1) * db(-22 - level(np.stack([y, y], 1))), .02, .2).astype("f")
        put(out, y, a, 20 * np.log10(1 - .55 * far), pan)
        for j, gap in enumerate((.19, .41)):  # it comes back off the houses across the road
            put(out, fx(y, bell(3500, -8, .8)), a + gap, -11 - 5 * j + 5 * far, -pan * (.9 - .3 * j))
        wet = np.zeros((len(y) + 3 * SR, 2), "f")
        put(wet, y, 0, 0, pan * .5)
        put(out, room(wet, 2.6, 1.6, 4200), a, -5 + 6 * far)
    return out


PLAYERS = dict(lead=lead, twins=twins, above=above, street=street, callers=callers)
