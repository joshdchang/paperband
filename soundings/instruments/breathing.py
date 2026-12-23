"""The synthesiser as a singer: one plain oscillator or two, a filter that is her mouth, and a small amplifier in the room.

The breath, the steps from note to note and the late, small vibrato are the ones the hum in Stay Till the Static has (voice/singer.py): a consonant shuts the filter, an m closes it and lets the note
hum on, a dark vowel is a darker sound than an open one, a leaned word opens it. So the hand on the knob follows the words and nothing goes round by itself.

What it is kept from being: a whistle from a film about space (a bare sine that slides everywhere: here there are always overtones, and a step is a step), a saxophone (a saw with a hard edge and a growl: here
the filter opens at the word and falls for as long as the note is held, and the top is gone by 4 kHz), a talking robot (no formants, only darker and lighter), and a visitor (it comes out of a loudspeaker, dry, in the room the others are in)."""
import numpy as np

from .. import SR
from ..measure import level
from ..sound import bell, both, db, fade, fx, highpass, lowpass, room
from ..voice import singer
from ..voice.throat import RATE, blur
from .playing import wander
from .synth import HOP, TICK, _slower, _voice, chorus, tables, warm

#       shape, semitones, dB, how wide a pulse (0 is not one)
PLAIN = (("saw", 0, -4, 0), ("tri", .05, -1, 0), ("saw", -.06, -9, 0), ("tri", -12, -9, 0))
FULLER = (("saw", 0, -4, 0), ("tri", .06, -1, 0), ("saw", -.08, -6, 0), ("tri", -12, -7, 0))


def performed(lines, seconds, seed, his=False, vary=.4, reach=.05, shake="little"):
    """What she does with the words. his: how Josh bends and lets go when he hums, if his takes are on this machine (voice/gesture.py)."""
    rows = [[(w.at, w.key, w.long, "~" if w.more else w.word, 2 if w.lean else 0) for w in line] for line in lines]
    how = dict(vary=vary, reach=reach, shake=shake, clean=1.0)
    if his:
        from ..voice.gesture import Gestures
        return Gestures().perform(rows, 0, seconds, seed, **how)
    return singer.performance(rows, 0, seconds, seed, **how)


def breathing(lines, seconds, seed=0, osc=None, cutoff=None, his=False, mouth=.45, mumble=1.2, press=.8, pluck=1.3, drive=.35, res=.12, air=-60.0, sink=.3, even=1.1, wide=None, near=.2, **how):
    """cutoff: Hz of the filter on a middle C sung plainly. press: octaves a full breath opens it. mouth: how much a dark vowel darkens it, 0-1. mumble: octaves an m closes it. pluck: octaves it stands open where a word begins, gone in a fifth of a second. sink: octaves it has closed again after a long note's first second. even: under 1, the loudness leans less on the breath and the filter says more. wide: how much of a chorus, 0-1."""
    rng = np.random.default_rng([seed, 9])
    hard = float(np.median([w.hard for line in lines for w in line]))
    big = np.clip((hard - .45) / .25, 0, 1)  # how far this section opens up
    osc = osc or (FULLER if big > .5 else PLAIN)
    cutoff = cutoff or 720 * 2 ** (.75 * big)
    wide = .35 + .25 * big if wide is None else wide
    b = performed(lines, seconds, seed, his, **how)
    m = int(seconds / TICK)
    at = np.arange(m + 2) * TICK * RATE
    follow = lambda x, slow=0: np.interp(at, np.arange(len(x)), blur(x, slow) if slow else x)
    pitch, force, lips, dark = follow(b.pitch), follow(b.force, .004), follow(b.lips, .012), follow(np.log2(b.shape[:, 0] / 560), .02)
    roam = lambda s: wander(rng, m + 2, s / TICK * 240 / SR)
    pitch = pitch + .02 * roam(.8)
    hz = np.stack([440 * 2 ** ((pitch + semi + .012 * roam(2.0) - 69) / 12) for _, semi, _, _ in osc])
    wid = np.stack([np.full(m + 2, w) + (.03 * roam(1.5) if w else 0) for *_, w in osc])
    g = np.array([db(q) for _, _, q, _ in osc]) * (1.0 if len(osc) < 5 else .8)
    cut = cutoff * 2 ** (.55 * (pitch - 60) / 12 + press * (force - .62) + mouth * dark - mumble * lips + .06 * roam(1.0))
    begun, less, held = spoken(lines, m + 2)
    cut = cut * 2 ** (pluck * begun - sink * held)
    amp = np.clip(force, 0, 1.2) ** even * (1 - .25 * lips) * less * (1 + .25 * begun)
    kind = np.array([dict(saw=0, pulse=0, tri=1)[k] for k, *_ in osc])
    y = _voice(np.stack([tables("saw"), tables("tri"), tables("sine")]), kind, hz, wid, g, g, rng.uniform(size=len(osc)), db(air), np.clip(cut, 60, 9000), res, .3 + 1.1 * drive, amp, True, m * HOP, False)
    y = _slower(y)[: round(seconds * SR)].astype("f")
    return amplified(np.pad(y, ((0, round(seconds * SR) - len(y)), (0, 0))), seed, wide, near)


def spoken(lines, n):
    """What the hand does that breath doesn't. A key goes down for every new word and the filter falls shut behind it, as under a finger: a sound that instead opens slowly each time it gets louder is a trombone low
    down and a saxophone higher up, whatever it is made of (two listeners). And a line that begins like one before it is begun more quietly; a last word that is held is let go of long before it ends."""
    begun, less, held, before = np.zeros(n), np.ones(n), np.zeros(n), set()
    u = np.arange(n) * TICK
    for line in lines:
        opening = tuple(w.key for w in line[:3])
        for i, w in enumerate(line):
            if not w.more:
                since = u - w.at + .01
                begun = np.where(since >= 0, np.minimum(1, since / .006) * np.exp(-np.maximum(0, since) / (.09 + .08 * w.lean)) * (.55 + .45 * w.lean) * (1.1 - .5 * w.lips), begun)
                gone = 1 - np.exp(-np.maximum(0, since - .15) / .6)
                held = np.where((since >= 0) & (since < w.long + .3), gone, held)
        if opening in before and len(line) > 3:
            less *= np.interp(u, [line[0].at - .1, line[0].at - .05, line[2].at, line[2].at + .25], [1, .72, .78, 1], 1, 1)
        before.add(opening)
        w = line[-1]
        if w.long > .8:
            less *= np.interp(u, [w.at + .35, w.at + w.long, w.at + w.long + .2], [1, .3, 1], 1, 1)
    return begun, less, blur(held, 4)


def amplified(y, seed, wide, near):
    """A small valve amplifier with one twelve-inch loudspeaker, a microphone near it, and the wooden room it stands in."""
    y = warm(highpass(y, 75), .28)
    y = fx(lowpass(lowpass(y, 4200, 2), 5200, 2), bell(180, 1.5, .8), bell(420, -1.5, .9), bell(1500, -1.5, .8))
    y = y / (10 ** (level(y) / 20) + 1e-9) * .1
    side = chorus(y, "juno", seed) - y
    return y + wide * side + near * room(both(y.mean(1)), .5, .35, 4500)


def singing(lines, seconds, seed=0, **how):
    return fade(breathing(lines, seconds, seed, **how).astype("f"), .005, .02)
