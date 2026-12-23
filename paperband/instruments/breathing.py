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
PLAIN = (("saw", -12.05, -3, 0), ("tri", .04, -2, 0), ("saw", -.05, -9, 0), ("tri", -11.95, -3, 0))  # the tune and its octave under it: one line alone in the middle was a saxophone to every listener, whatever the filter did


def performed(lines, seconds, seed, his=False, vary=.25, reach=.02, shake="little"):
    """What she does with the words. his: how Josh bends and lets go when he hums, if his takes are on this machine (voice/gesture.py)."""
    rows = [[(w.at, w.key, w.long, "~" if w.more else w.word, 2 if w.lean else 0) for w in line] for line in lines]
    how = dict(vary=vary, reach=reach, shake=shake, clean=1.0)
    if his:
        from ..voice.gesture import Gestures
        return Gestures().perform(rows, 0, seconds, seed, **how)
    return singer.performance(rows, 0, seconds, seed, **how)


def breathing(lines, seconds, seed=0, osc=None, cutoff=None, his=False, mouth=.45, mumble=1.2, press=.35, pluck=1.6, drive=.7, res=.05, air=-60.0, sink=.3, even=1.1, wide=None, near=.2, **how):
    """cutoff: Hz of the filter on a middle C sung plainly. press: octaves a full breath opens it. mouth: how much a dark vowel darkens it, 0-1. mumble: octaves an m closes it. pluck: octaves it stands open where a word begins, gone in a fifth of a second. sink: octaves it has closed again after a long note's first second. even: under 1, the loudness leans less on the breath and the filter says more. wide: how much of a chorus, 0-1."""
    rng = np.random.default_rng([seed, 9])
    hard = float(np.median([w.hard for line in lines for w in line]))
    big = np.clip((hard - .45) / .25, 0, 1)  # how far this section opens up
    osc = osc or PLAIN
    cutoff = cutoff or 900
    wide = .3 if wide is None else wide
    b = performed(lines, seconds, seed, his, **how)
    m = int(seconds / TICK)
    at = np.arange(m + 2) * TICK * RATE
    follow = lambda x, slow=0: np.interp(at, np.arange(len(x)), blur(x, slow) if slow else x)
    pitch, force, lips, dark = follow(b.pitch), follow(b.force, .004), follow(b.lips, .012), follow(np.log2(b.shape[:, 0] / 560), .02)
    roam = lambda s: wander(rng, m + 2, s / TICK * 240 / SR)
    begun, less, held, more = spoken(lines, m + 2, rng)
    pitch = pitch + .02 * roam(.8) + .3 * np.clip(held - .5, 0, 1) * np.sin(2 * np.pi * np.cumsum(4.7 + .35 * roam(.7)) * TICK)  # the finger rocks only once a note has been held a while
    hz = np.stack([440 * 2 ** ((pitch + semi + .012 * roam(2.0) - 69) / 12) for _, semi, _, _ in osc])
    wid = np.stack([np.full(m + 2, w) + (.03 * roam(1.5) if w else 0) for *_, w in osc])
    g = np.array([db(q) for _, _, q, _ in osc]) * (1.0 if len(osc) < 5 else .8)
    cut = cutoff * 2 ** (.35 * (pitch - 60) / 12 + press * (force - .62) + mouth * dark - mumble * lips + .06 * roam(1.0))
    cut = cut * 2 ** (pluck * begun - sink * held + more)
    amp = np.clip(force, 0, 1.2) ** even * (1 - .25 * lips) * less * (1 + .25 * begun)
    kind = np.array([dict(saw=0, pulse=0, tri=1)[k] for k, *_ in osc])
    y = _voice(np.stack([tables("saw"), tables("tri"), tables("sine")]), kind, hz, wid, g, g, rng.uniform(size=len(osc)), db(air), np.clip(cut, 60, 9000), res, .3 + 1.1 * drive, amp, True, m * HOP, False)
    y = _slower(y)[: round(seconds * SR)].astype("f")
    return amplified(np.pad(y, ((0, round(seconds * SR) - len(y)), (0, 0))), seed, wide, near)


def spoken(lines, n, rng):
    """What the hand does that breath doesn't. A key goes down for every new word and the filter falls shut behind it, as under a finger: a sound that instead opens slowly each time it gets louder is a trombone low
    down and a saxophone higher up, whatever it is made of (two listeners). And a line that begins like one before it is begun more quietly; a last word that is held is let go of long before it ends."""
    begun, less, held, more, before = np.zeros(n), np.ones(n), np.zeros(n), np.zeros(n), set()
    gathers = rng.uniform() < .5
    u = np.arange(n) * TICK
    for line in lines:
        opening = tuple(w.key for w in line[:3])
        about = max(range(len(line)), key=lambda i: line[i].lean * (line[i].long + .06 * (line[i].key - line[0].key)))
        for i, w in enumerate(line):
            much = 1.0 if i == about else .84 if w.lean else .9 if w.long > .4 else .7  # one word of a line is what it is about; four leaned alike were "somebody pressing out the tune"
            less *= np.interp(u, [w.at - .03, w.at + .02, w.at + w.long - .03, w.at + w.long + .02], [1, much, much, 1], 1, 1)
            if not w.more:
                since = u - w.at + .01
                begun = np.where(since >= 0, np.minimum(1, since / .006) * np.exp(-np.maximum(0, since) / (.09 + .08 * w.lean)) * (.55 + .45 * w.lean) * (1.1 - .5 * w.lips), begun)
                gone = 1 - np.exp(-np.maximum(0, since - .15) / .6)
                held = np.where((since >= 0) & (since < w.long + .3), gone, held)
            if w.long > .5 and i < len(line) - 1:  # no two held notes in a row have one shape: this one comes in small and gathers, the next is given at once and gives way
                a, z, q = w.at, w.at + w.long, rng.uniform(.8, 1.2)
                if gathers:
                    less *= np.interp(u, [a - .02, a, a + .55 * w.long, z, z + .05], [1, 1 - .45 * q, 1, .8, 1], 1, 1)
                    more += np.interp(u, [a, a + .1, a + .6 * w.long, z], [-.8 * q, -.8 * q, .3 * q, -.2], 0, 0)
                    begun = np.where((u >= a - .01) & (u < z), begun * .35, begun)
                else:
                    less *= np.interp(u, [a, a + .12, a + .6 * w.long, z, z + .05], [1, 1, 1 - .45 * q, 1 - .6 * q, 1], 1, 1)
                    more += np.interp(u, [a, a + .15, z], [.25 * q, .1, -1.0 * q], 0, 0)
                gathers = not gathers
        if opening in before and len(line) > 3:
            less *= np.interp(u, [line[0].at - .1, line[0].at - .05, line[2].at, line[2].at + .25], [1, .6, .7, 1], 1, 1)
        before.add(opening)
        w = line[-1]
        if w.long > .55:
            less *= np.interp(u, [w.at + .2 * w.long, w.at + .55 * w.long, w.at + .85 * w.long, w.at + w.long + .2], [1, .5, .03, 1], 1, 1)
    return begun, less, blur(held, 4), more


def amplified(y, seed, wide, near):
    """A small valve amplifier with one twelve-inch loudspeaker, a microphone near it, and the wooden room it stands in."""
    y = warm(highpass(y, 75), .28)
    y = fx(lowpass(lowpass(y, 4200, 2), 5200, 2), bell(180, 1.5, .8), bell(420, -1.5, .9), bell(1500, -2.5, .8))
    y = y / (10 ** (level(y) / 20) + 1e-9) * .1
    side = chorus(y, "juno", seed) - y
    return y + wide * side + near * room(both(y.mean(1)), .5, .35, 4500)


def singing(lines, seconds, seed=0, **how):
    return fade(breathing(lines, seconds, seed, **how).astype("f"), .005, .02)
