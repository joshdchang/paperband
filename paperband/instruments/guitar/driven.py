"""An electric guitar at the edge of breaking up: eighth notes that push a song along, and one that sings over them.

    eighths(s, play, seed)      # play(bar): [(beat, midi or [notes low to high], how hard 0-1, palm 0-1[, beats long])]; the same page as ensemble.mutes, which is the older guitar
    lead(s, line, seed)         # line: [(bar, beat, midi or [(beats in, midi), ...], beats long, how hard 0-1)]

What the player does and not the amplifier is what makes it one. The lead is one voice on two or three strings: it leans up into a long note from under it, a bend starts late and arrives a little
wrong, and a note that is held begins to rock after a quarter of a second. Eight bars of eighths need somebody to lean on some of them: vary how hard they are on the page and leave room under the lead."""
import numpy as np

from ... import SR, ledger
from ...sound import band, both, comp, fx, room, silence
from .. import instrument
from . import STANDARD, electric, fingering, solid


def _amp(di, drive, cab, seed, push=3, bite=.25, sag=.4, squeeze=1.6, tight=120):
    if not di.any():
        return di
    di = fx(both(di / np.abs(di).max() * .5), comp(-24, squeeze, 10, 150))[:, 0]
    return electric.amp(di, drive, cab, tight, push, bite, seed, sag)


def _pan(y, at):
    return both(y) * np.sqrt([1 - at, 1 + at]).astype("f")


def eighths(s, play, seed=5, pan=-.5, drive=13, cab="push", pickup="bridge", tuning=STANDARD, late=.007, uneven=.8, who="eighths"):
    """One guitarist. Two of them are two calls, with another seed, pickup and amplifier, a side each: that is how it gets wide. Give a chord two or three notes."""
    single, strokes = [], []
    for bar in range(s.total):
        for q, m, v, palm, *beats in play(bar) or ():
            t, long = s.at(bar, q), s.long(bar, q, beats[0]) if beats else .5 * s.U
            chord = solid.strings(m if np.ndim(m) else [m], tuning, 0 if np.ndim(m) else 3)
            for _, p in chord:
                ledger.note(who, t, p, long)
            if len(chord) == 1:
                single.append((t, chord[0][1], long, v, chord[0][0], "pick", palm))
            else:
                full = dict(chord)
                strokes.append(((t, bar, q, [full.get(k) for k in range(len(tuning))], v * 1.1, long, True), palm))
    notes = list(single)
    for palm in {p for _, p in strokes}:
        notes += [(*x, palm) for x in solid.strummed([r for r, p in strokes if p == palm], seed, .8)]
    di = solid.played(s.N, notes, seed, tuning, pickup, uneven=uneven, late=late, worn=1.) if notes else np.zeros(s.N, "f")
    return _pan(_amp(di, drive, cab, seed + 8, sag=.4, bite=.25), pan)


def sung(s, line, seed=4, deep=.28, tuning=STANDARD):
    """A line as notes for solid.played(): which string, what is picked and what the left hand does alone, and where every note is pushed from and to."""
    rng, out = np.random.default_rng(seed), []
    line = sorted((bar, q, m if np.ndim(m) else [(0, m)], beats, v) for bar, q, m, beats, v in line)
    end = [s.at(bar, q + beats) for bar, q, _, beats, _ in line]
    for i, (bar, q, path, beats, v) in enumerate(line):
        t, first = s.at(bar, q), path[0][1]
        k = solid.strings([first], tuning, 8)[0][0]
        tied = i + 1 < len(line) and s.at(*line[i + 1][:2]) - end[i] < .03
        long = (end[i] - t) * (.97 if tied else .9)
        if len(path) == 1:
            way = [(0, first)]
            if beats >= 1 and v > .68 and rng.random() < .5:  # leaned into, from under it
                way = [(0, first - (2 if rng.random() < .5 else 1)), (.03, first - 1), (.11, first)]
        else:
            way = [(0, first)]
            for (_, a), (x, b) in zip(path, path[1:]):  # late, and not quite there
                x = s.long(bar, q, x) * 1.05 + .02
                way += [(max(way[-1][0], x - .13), a), (x + .02, b + rng.normal(0, .06))]
        clock = np.arange(0, long + .3, .01)
        pitch, w = np.interp(clock, *np.array(way, float).T), np.hanning(9)
        pitch = np.convolve(np.pad(pitch, 4, "edge"), w / w.sum(), "valid")
        still = np.maximum(0, clock - way[-1][0] - .28)
        pitch += deep * np.clip(still / .4, 0, 1) * (.5 - .5 * np.cos(2 * np.pi * rng.uniform(5, 5.8) * still))  # a finger can only pull a string up
        how = "pick"
        if i and t - end[i - 1] < .02 and v < .72 and q % 1 and abs(first - line[i - 1][2][-1][1]) <= 2:
            how = "pull" if first < line[i - 1][2][-1][1] else "tap"
        out.append((t, list(zip(clock, pitch)), long, v, k, how))
    return out


def lead(s, line, seed=4, pan=0., drive=17, cab="sing", pickup="humbucker", deep=.28, tuning=STANDARD, wet=.25, who="lead"):
    """One guitar alone on top. deep: how wide a held note rocks, in semitones."""
    if not line:
        return silence(s.N)
    for bar, q, m, beats, _ in line:
        ledger.note(who, s.at(bar, q), m[-1][1] if np.ndim(m) else m, s.long(bar, q, beats))
    di = solid.played(s.N, sung(s, line, seed, deep, tuning), seed, tuning, pickup, uneven=.8, late=.009, worn=.9)
    y = _pan(_amp(di, drive, cab, seed, 3, .2), pan)
    return y + wet * band(room(y, .9, .8, 4500), 250, 5000)


@instrument("driven_guitar", 40, 86, ways=("tap", "pull", "flesh", "slide"))
def driven_guitar(notes, seconds, seed=0, drive=13, cab="push", pickup="bridge", palm=0., uneven=.8):
    """An electric guitar at the edge of breaking up. "tap" and "pull": the left hand alone; "flesh": a fingertip; "slide": the finger that is there already goes to this note; otherwise a pick. palm: 0 to 1, how much of the hand lies on the strings."""
    n = round(seconds * SR)
    di = solid.played(n, [(at, key, long, hard, s, how or "pick", palm) for (at, key, long, hard, how), s in fingering(notes, STANDARD, 22)], seed, STANDARD, pickup, uneven=uneven)
    return both(_amp(di, drive, cab, seed + 8))
