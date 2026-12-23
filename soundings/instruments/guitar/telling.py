"""How a string under a bar sings words. The pedal steel, the lap steel, the slide and the dobro have different metal and one hand, and this is the hand.

What a man does with a tune that an instrument playing its notes doesn't (measured on a low, plain, close singer, 23 Dec 2026):
  up      the high word of a line is come up into from a fifth to an octave under it, in .2 to .3 s, and it is already loud on the way
  sag     a leaned word is not one note. It starts at the top and is a tone lower before it ends: he says it, and speech falls
  flat    the notes he ends on are 20 to 40 cents under, and the last one goes on falling as the breath does
  little  the words between are quick, a third as loud, and hardly pitched
  still   no vibrato at all. A bar that rocks on every note is a player showing the bar"""
import numpy as np

from ... import SR
from ...sound import band, silence
from .. import play
from . import pedalsteel


def rows_of(lines, rng, sag=1.0, up=7.0, join=.45):
    """join: how often a small word close by is reached on the same pick, the bar going there. The lines as picks on two strings: [[(seconds, [(seconds in, midi) ..], seconds long, how hard)]], and the words that are struck, [(seconds, midi, long, hard)]."""
    lanes, struck, climbed = [[], []], [], 0
    for line in lines:
        on = None
        for i, w in enumerate(line):
            last = i == len(line) - 1
            after = None if last else line[i + 1]
            if w.more and on:  # the same word going on: the bar takes it there
                on[1].append((w.at - on[0] - .05, w.key))
                on[2] = w.at + w.long - on[0]
            elif on and not w.lean and not w.climbs and line[i - 1].rest < .06 and w.shut > .3 and .5 < abs(w.key - on[1][-1][1]) < 4.5 and rng.random() < join:
                on[1].append((w.at - on[0] - .04, w.key + rng.normal(0, .06), rng.uniform(.05, .11)))
                on[2] = w.at + w.long - on[0]
            else:
                hard = w.hard * (1 if w.lean else .62) * np.exp(rng.normal(0, .14))
                path, at = [(0, w.key + rng.normal(-.08, .1)), (.03, w.key, rng.uniform(.06, .2))], w.at  # it is found, not hit
                if w.climbs:
                    # the whole way once, then from close under it: the same climb twice is a joke
                    far = up * rng.uniform(.8, 1.1) if climbed % 3 == 0 else rng.uniform(1, 2.4)
                    climbed += 1
                    at = w.at - (.16 if far > 3 else rng.uniform(.05, .1))
                    path = [(0, w.key - far), (.02, w.key + .1)]
                elif w.lean and i and rng.random() < .3:
                    path = [(0, w.key - rng.uniform(.4, .9)), (.01, w.key)]
                on = [at, path, w.at + w.long - at, hard]
                lane = lanes[0] if not lanes[0] or lanes[0][-1][0] + lanes[0][-1][2] <= at + .02 else min(lanes, key=lambda q: q[-1][0] + q[-1][2] if q else -1)
                lane.append(on)
                struck.append((w.at if w.climbs else at, w.key - (2 if w.climbs else 0), min(w.long, .5), hard * (.55 + .6 * (1 - w.shut))))
            falls = w.lean and w.long > .3 and not (after and after.more)
            if falls or last:  # he lets it down as the breath goes
                down = sag * (rng.uniform(.5, 1.0) if last else rng.uniform(.3, .8))
                on[1].append((w.at - on[0] + w.long * (.45 if last else .35), w.key - down))
            if not last and not after.more and w.rest < .05:
                on[2] -= .03 + .05 * (1 - after.shut)  # shut for a consonant
            elif last:
                on[2] += .18
    for lane in lanes:
        for one, nxt in zip(lane, lane[1:]):
            one[2] = min(one[2], nxt[0] - one[0] - .01)
    return [[tuple(q) for q in lane] for lane in lanes], struck


def said(lines, seconds, y, much=1.):
    """much: how far this instrument can be led by a breath; a plucked one only a little. The breath under it: up into each word, down through a long one, shut between two words, by as much as the consonant is shut."""
    n = round(seconds * SR)
    e = np.zeros(n + SR, "f")
    for line in lines:
        for i, w in enumerate(line):
            a, b = round((w.at - (.16 if w.climbs else .03)) * SR), round((w.at + w.long) * SR)
            last = i == len(line) - 1
            top = .35 + .75 * w.hard if w.lean or w.more else .3 + .5 * w.hard
            u = np.linspace(0, 1, max(8, b - a))
            g = top * np.interp(u, [0, .1, .4, 1], [.55, 1, .95, .35 if last else .7])
            e[max(0, a): max(0, a) + len(g)] = np.maximum(e[max(0, a): max(0, a) + len(g)], g[: len(e) - max(0, a)])
            if last:
                k = round(.3 * SR)
                e[b: b + k] = np.maximum(e[b: b + k], (g[-1] * np.linspace(1, 0, k) ** 1.6)[: len(e[b: b + k])])
            elif w.rest < .08 and not line[i + 1].more:
                nx = line[i + 1]
                c, k = round((nx.at - .02) * SR), round((.03 + .05 * (1 - nx.shut)) * SR)
                dip = 1 - (.25 + .7 * (1 - nx.shut)) * np.hanning(2 * k)
                e[max(0, c - k): c + k] *= dip[: len(e[max(0, c - k): c + k])]
    k = np.hanning(1201)
    return y * np.maximum(np.convolve(e, k / k.sum(), "same")[:n, None], 0).astype("f") ** np.float32(much)


def steel(lines, seconds, seed=0, sag=1.0, up=7.0, touch=.55, bright=.8, cone=3400, wet=.1, far=.05):
    """touch: how much of a fingertip starts each word."""
    rng, n = np.random.default_rng(seed + 40), round(seconds * SR)
    lanes, struck = rows_of(lines, rng, sag, up)
    y = pedalsteel.play(n + SR // 2, lanes, seed, rock=.03, slow=.26, hide=.8, bright=bright, drive=.3, scoop=1.5, treble=2, cone=cone, wet=wet, far=far, loose=.6, hold=8)[:n]
    y = y / (y.std() + 1e-9)
    tip = play("clean_guitar", [(t, m, d, v, "flesh") for t, m, d, v in struck], seconds, seed=seed + 1, drive=5, space=.1)[:n]
    tip = tip / (tip.std() + 1e-9)
    y = y.mean(1, keepdims=True) * .85 + .15 * y
    return said(lines, seconds, y + touch * band(tip, 120, 5000)).astype("f")
