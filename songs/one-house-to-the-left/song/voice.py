"""Who sings: one person, close, who starts by telling you and ends by shouting it down the street. Only vowels until somebody real sings it.

Mostly the hum, low and dark, with a mouth in front of it that says which vowel: the way it is in Stay Till the Static, which every listener here believed sooner than ours. High, ours was an owl; an octave
under that and pushed, a muted trombone. No swoops: a note starts where it is."""
from dataclasses import replace

import numpy as np

from soundings import SR, ledger
from soundings.sound import band, bell, comp, fx, put, room, silence
from soundings.voice import close, hum, people, singer
from soundings.voice.throat import RATE, blur
from .method import HEART
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.18, .88, 2.8, .14, .01), c1=(.3, .92, 2.1, .16, .002), v2=(.2, .88, 2.7, .14, .008), c2=(.36, .94, 1.8, .18, 0), cross=(.16, .86, 2.9, .13, .014), days=(.18, .88, 2.8, .14, .01), dodge=(.16, .86, 2.9, .13, .012), c3=(.2, .88, 2.6, .14, .01), unpack=(.5, .96, 1.5, .22, 0), still=(.42, .95, 1.7, .22, .004), coat=(.52, .97, 1.4, .24, .002), yours=(.3, .92, 2., .2, .006), you=(.55, .98, 1.3, .24, 0), again=(.56, .98, 1.3, .24, 0), hold=(.56, .98, 1.3, .24, 0), there=(.5, .97, 1.4, .24, 0), home=(.24, .9, 2.4, .15, .006), last=(.12, .84, 3.0, .13, .02))
HARD = dict(v1=(.8, .7, .8, .85, .8, .85, .75), c1=(.95, .85, .9, .9, 1, .6), v2=(.75, .8, 1, .7, .8, .75), c2=(1, .85, .95, .9, 1.05, .6), cross=(.7, .6, .7, .65), days=(.6, .75), dodge=(.75, .8, .9, .7, .55), c3=(.7, .6), unpack=(1.1,), still=(1.05,), coat=(1.12,), yours=(.9,), you=(1.2,), again=(1.25,), hold=(1.25,), there=(1.15,), home=(.75, .6), last=(.42,))


# Nearly every note starts where it is. These are the ones she means, and how: / slid up into, _ let fall, = barely said and then opened. Which one of its kind in the section, from 0.
MEANT = {("v1", "fits", 0): "/", ("c1", "you", 0): "=", ("v2", "night", 0): "/", ("cross", "name", 0): "=", ("dodge", "bath", 0): "_", ("last", "this", 0): "_"}
LATE = {("c1", "you", 0): .07, ("v1", "good", 0): .06, ("v2", "enough", 0): .08, ("cross", "name", 0): .1}  # seconds after everybody expects it


def meant(name, rows):
    seen, out = {}, []
    for r in rows:
        row = []
        for j, (t, p, d, w, k) in enumerate(r):
            word = "".join(c for c in w.lower() if c.isalpha())
            n = seen[word] = seen.get(word, -1) + 1
            late = LATE.get((name, word, n), 0)
            row.append((t + late, p, d - late, w + MEANT.get((name, word, n), ""), k))
        out.append(row)
    return out


def person(name, rows, seed=841, mouth=1.05, wet=0):
    """One section, sung: (seconds it begins, (n, 2))."""
    bright, wide, low, chest, late = HOW[name]
    rows = meant(name, rows)
    a, z = close.span(rows)
    a = max(0, a)
    b = singer.performance(rows, a, z - a, seed, late, mouth=mouth, clean=1.0, vary=.45, reach=.012)
    t, hard = np.arange(len(b.force)) / RATE + a, np.ones(len(b.force))
    for j, r in enumerate(rows):
        hard[(t >= r[0][0] - .12) & (t < r[-1][0] + r[-1][2] + .15)] = HARD[name][j % len(HARD[name])]
    b = replace(b, force=b.force * blur(hard, .05))
    y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.15, fat=.3, air=.7)
    h = hum.close(b, low=chest, wide=.55, clear=.18, edge=.05, air=.4)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    return a, close.even(np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std(), -22)


def lead():
    out, by = silence(s.N), {}
    for k, r in TUNE:
        by.setdefault(k, []).append(r)
        for t, p, d, *_ in r:
            ledger.note("lead", t, p, d)
    for k, rows in by.items():
        a, y = person(k, rows)
        put(out, y, a)
    return out


def other():
    """The one next door, who only ever says her own words back. The first time there is a wall in between: what a wall lets through is under 700 Hz. Once, when they are side by side,
    the two of them sing the same thing at the same time, and are as near as each other."""
    by = {}
    for r in page.sings("other"):
        by.setdefault(s.section(s.where(r[-1][0] + .05)[0])[0], []).append(r)
    one = [(88, .35, .012, 1.1, 0)]
    wall = band(close.many(s, by["c2"], one, .4, 1.6), 120, 950)
    beside = [r for k in HEART for r in by.get(k, [])]
    return .9 * wall + .6 * room(wall, .5, .5, 1500) + 1.9 * close.many(s, beside, [(88, .3, .004, 1.1, 0), (90, .42, .016, 1.05, 0)], .5, 1.2)


def shout():
    """Somebody at the back of the room who knows the words and has stopped caring how it comes out."""
    b, notes = s.S("you"), []
    say = lambda bar, q, top, hard=1.15: notes.extend([(s.at(b + bar, q), 67, .3, "doh", hard), (s.at(b + bar, q + 1.25), 64, .12, "ah", .9), (s.at(b + bar, q + 1.5) if q < 2.5 else s.at(b + bar + 1, q + 1.5 - 4), top, .75, "ba", hard)])
    for bar, q, top in ((0, 1, 69), (1, 0, 72), (1, 2.5, 69), (2, 1.5, 72), (3, .5, 69), (4, 0, 72), (5, 0, 69), (6, 1, 72)):
        say(bar, q, top)
    who = people.crew([("all", "tenor", .97, .5, .8, 0), ("all", "uncle", 1.0, -.6, .95, -2)])
    y = people.sing(s.N, dict(all=notes), who, "square", wet=-6, seed=9)
    return fx(np.tanh(3 * y / (np.abs(y).max() + 1e-9)) * .3, bell(1800, 4, .7), comp(-20, 3, 4, 90))


def street():
    """The other four people in the row, holding what is under the two of them. Only then."""
    chords, notes = dict(unpack=((53, 57, 64, 69), (55, 59, 62, 67)), still=((52, 57, 64, 69), (52, 55, 64, 67)), coat=((52, 57, 64, 69), (53, 57, 65, 69)), yours=((55, 59, 62, 67), (52, 55, 64, 67)), you=((53, 57, 65, 69), (52, 55, 64, 67)), again=((55, 59, 62, 67), (53, 57, 65, 69)), hold=((52, 57, 64, 69), (53, 57, 65, 69)), there=((52, 55, 64, 67), (55, 59, 62, 67))), {k: [] for k in "abcd"}
    for k, two in chords.items():
        for b, four in enumerate(two):
            for part, n in zip("abcd", four):
                notes[part].append((s.at(s.S(k, b), 0), n, 1.25, "ah", 1.05))
    return people.sing(s.N, notes, people.crew([("a", "deep", 1., -.7, .4, 0), ("b", "uncle", 1., .7, .4, 0), ("c", "tenor", 1., -.45, .5, 0), ("d", "treble", 1., .5, .55, -1)]), "square", wet=-8, seed=5)


PLAYERS = dict(lead=lead, other=other, shout=shout, four=street)
