"""A piano with the lid open, in a room, and the hand that sings on it, or on the felt piano.

A note on a piano can't grow, so whoever sings on one does it with everything else. What the hand here does, and where it is from:

- **No note pokes out of the one before it.** The one before has been dying since it was struck; a little word is set down just above what is left of it, a leaned one well over. That is what "legato" is on a piano.
- **Weight goes with the line**: up is heavier, down is lighter, the end of a line lightest. In 55 slow pieces played by as many pianists (GiantMIDI-Piano) the tune went from one note to the next by a median of
  6 velocities of 127, and one time in ten by 18; a fall took 2 to 3 off, a rise put 1 to 3 on; the tune lay 11 over whatever was struck with it.
- **Consonants are gaps.** Before a t, a k, a b the finger is up early, a twentieth of a second of nothing. Into an l, an m or a vowel the two notes overlap, longer when the vowel is the same one going on.
- **The word the line is about** comes late, after a little silence; once in a while a grace note from below slips into it, where a voice would scoop.
- **The foot comes down after the finger** on a word that lasts, and every string that agrees with it answers: the only thing about a piano note that swells. Half way up between words, so that a line is not cut from itself.
- **When it opens up** the leaned words are octaves, the lower one a thumb, lighter."""
from functools import lru_cache

import numpy as np
from scipy import signal

from .. import SR
from ..recordings import index, read
from ..sound import add, db, fade, highpass, hz, passband, room, silence, tilt
from . import instrument
from .felt import let_up, pianist
from .keys import _align
from .playing import FULL, RANGE, STEP, smooth
from .sings import sings

OPEN = "piano_open"
KNIGHT = "../piano_open"  # a bank of its own, beside band and guests: soundings banks get piano_open


def finger(bank, rows, midi, want, seconds, rng):
    """(The nearest note as a string really sounds at this weight, seconds before it speaks). Between two recorded strengths both sound, laid wave on wave, so that the colour goes up with the weight in one line:
    with one or the other, soft notes were heard as another instrument."""
    near = min(rows, key=lambda r: abs(r["midi"] - midi))["midi"]
    those = sorted((r for r in rows if r["midi"] == near), key=lambda r: r["level"])
    under = [r["level"] - those[-1]["level"] for r in those]  # dB below the hardest
    want = want + rng.normal(0, .8)
    k = int(np.clip(np.searchsorted(under, want), 1, len(under) - 1)) if len(under) > 1 else 0
    y, lead = _one(bank, those[k], midi, seconds)
    if k and (w := float(np.clip((under[k] - want) / (under[k] - under[k - 1] + 1e-6), 0, 1))) > .02:
        x, _ = _one(bank, those[k - 1], midi, seconds)
        x = _align(y, x * np.float32(db(those[k]["level"] - those[k - 1]["level"])), midi)
        n = min(len(x), len(y))
        y = y[:n] * np.float32(1 - w) + x[:n] * np.float32(w)
    return y, lead


def _one(bank, row, midi, seconds):
    return read(bank, row, 2 ** ((midi - row["midi"] - row["cents"] / 100) / 12), seconds, .004)


@lru_cache(maxsize=2)
def _answering(seed=5):
    """What all the strings of a piano say back when the dampers are off them."""
    rng, n = np.random.default_rng(seed), int(3.2 * SR)
    t, out = np.arange(n) / SR, np.zeros((n, 2))
    for key in range(28, 91):
        for k in range(1, 6):
            f = hz(key + rng.normal(0, .02)) * k * (1 + .0002 * k * k)
            if f < 4500:
                y = np.exp(-t * (1.1 + f / 1500)) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.3)) / k ** .7
                side = np.clip((key - 60) / 60 + rng.normal(0, .15), -.6, .6)
                out[:, 0] += y * np.sqrt(1 - side)
                out[:, 1] += y * np.sqrt(1 + side)
    out[: int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]
    return (out / np.sqrt((out ** 2).sum() / 2)).astype("f")


def answered(y, foot, much):
    """foot: 0-1, a point every STEP samples, how far the dampers are off."""
    down = smooth(foot, len(y))
    wet = signal.oaconvolve(y * down, _answering(), axes=0)[: len(y)].astype("f")
    return y + wet * down * np.float32(much)


def sounded(notes, seconds, rng, bank=KNIGHT, foot=None, bright=0.0, near=.16, answer=.05, hands=1.0, apart=.45):
    """notes: (when, midi, until, how hard, seconds to die in once it is let go)."""
    n = round(seconds * SR)
    out, rows, noise = silence(n), index(bank), index("piano_noise")
    kept = {k: [r for r in noise if r["part"] == k] for k in ("on", "off", "key")}

    def hear(row, when, level, speed=1.0, long=.6):
        y, lead = read("piano_noise", row, speed, long, .02)
        y = passband(y, 60, 5000)
        add(out, fade(y * np.float32(hands * db(level + rng.normal(0, 1.5)) / (np.abs(y).max() + 1e-9)), 0, .15), when - lead)
    for when, midi, until, v, fall in notes:
        want = RANGE * np.log10(max(.03, v))
        y, lead = finger(bank, rows, midi, want, min(until - when + 1.3 * fall + .1, 14), rng)
        y = highpass(y, max(30, .5 * hz(midi)))
        ref = 10 * np.log10(np.mean(y[int(lead * SR): int((lead + .4) * SR)] ** 2) + 1e-12)
        y *= np.float32(db(FULL + want - 2.5 * max(0, (midi - 72) / 12) - ref + rng.normal(0, .5)))
        off = int((lead + until - when) * SR)
        if off < len(y):
            env = db(-60 * np.arange(len(y) - off) / SR / fall).astype("f")
            m = min(len(env), int(.03 * SR))
            env[:m] = 1 + (env[:m] - 1) * np.sin(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2
            y[off:] *= env[:, None]
        add(out, fade(y, 0, .04), when - lead)
        if hands:
            row, speed = let_up(kept["key"], midi, rng)
            hear(row, until + .008, -35 + 6 * (v - .5), speed, .3)
            knock = passband(rng.standard_normal((1400, 2)).astype("f"), 90, 1100) * np.exp(-np.arange(1400) / 330)[:, None].astype("f")  # the finger, and the key landing on its felt
            add(out, knock * np.float32(hands * db(-34 + .6 * want)), when - .004)
    if hands and foot is not None:
        down = foot > .7
        for k in np.flatnonzero(np.diff(down.astype(int))):
            hear(kept["on" if down[k + 1] else "off"][int(rng.integers(4))], k * STEP / SR, -37)
    out = tilt(out, bright, 1500)
    out = (1 - apart) * out.mean(1, keepdims=True) + apart * out  # one pair of ears, not one at each end of the keyboard
    if foot is not None and answer:
        out = answered(out, foot, answer)
    return out + near * room(out, .45, .32, 5200)


@instrument(OPEN, 33, 96)
def play(notes, seconds, seed=0, pedal=None, bright=0.0, near=.16, bank=KNIGHT):
    """A piano with its lid open in a wooden room: for a chorus, where the felt piano runs out. pedal: [(down, up), ..] in seconds, [] never; without it the foot follows the left hand.
    bright: dB over 1500 Hz. near: how much of the room."""
    rng = np.random.default_rng(seed)
    notes = pianist(notes, np.random.default_rng([seed, 88]))
    if pedal is None:
        pedal = following(notes, rng)
    rows, foot = [], np.zeros(int(seconds * SR) // STEP + 4)
    for a, b in pedal:
        foot[int(a * SR / STEP): int(b * SR / STEP)] = 1
    for when, midi, long, v in notes:
        until = max([when + long] + [b for a, b in pedal if a <= when + long < b or a <= when < b])
        rows.append((when, midi, until, v, .3 if midi < 88 else 3))
    return fade(sounded(rows, seconds, rng, bank, eased(foot), bright, near), 0, .02)


def following(notes, rng):
    """Up as the harmony moves, which is when the left hand does, and down again just behind it."""
    from .playing import chords
    left = [t for t, m, *_ in notes if m < 57]
    moves = [t for i, t in enumerate(left) if i == 0 or t - left[i - 1] > .55] or [t for t, *_ in chords(notes)][::2]
    end = max((t + d for t, _, d, _ in notes), default=0) + .6
    return [(a + rng.uniform(.05, .12), b + rng.uniform(-.01, .03)) for a, b in zip(moves, [*moves[1:], end])]


def eased(foot, points=9):
    k = np.hanning(points + 2)[1:-1]
    return np.convolve(foot, k / k.sum(), "same")


# the hand that sings

def dying(midi):
    """dB a second a held note loses, once the first moment is over."""
    return 5.5 * 2 ** ((midi - 60) / 14)


def said(line, rng, opens, octave, graces, weight=1.0, again=False, first=False):
    """again: it begins as another line did before it, and nobody says a thing twice the same way: the first words are nearly to oneself and a little late, and its top opens more.
    One line of words as one hand plays it: [(when, midi, until, how hard, fall)], and where the foot goes down and up: [(down, up, how far)]."""
    out, foot = [], []
    size = [w.long * (1.6 if w.lean else 1) * (1 + .04 * (w.key - line[0].key)) for w in line]
    about = max((i for i in range(len(line)) if line[i].lean), key=lambda i: size[i], default=len(line) - 1)
    was, here, slow = None, 0.0, 0.0
    for i, w in enumerate(line):
        after = line[i + 1] if i + 1 < len(line) else None
        # weight
        step = w.key - line[i - 1].key if i else 0
        here = .5 * here + (.35 * np.sign(step) * min(5, abs(step)) ** .6 if step > 0 else -.55 * min(5, abs(step)) ** .5 if step else -.6 * (i > 0))
        place = -1.6 * max(0, (i - about) / max(1, len(line) - 1 - about)) + 1.0 * min(1, i / max(1, about)) if len(line) > 2 else 0
        loud = RANGE * np.log10(w.hard) + here + place + (1.4 if i == about else 0) + rng.normal(0, .9)
        if was and not w.lean:  # just over what is left of the last one
            left = was[1] - 2.5 - dying(was[2]) * (w.at - was[0])
            loud = min(loud, max(left + 5.0, loud - 5)) if w.at - was[0] < .7 else loud
        if w.more:
            loud -= 2.5
        loud += .3 * max(0, 54 - w.key)  # low down, beside a bass and a guitar, the tune was lost at the weight that carries it higher up (three listeners)
        if not w.lean and w.long < .3 and after is not None:
            loud -= rng.uniform(.5, 3.0)  # a little word on the way to a big one is hardly said, and never twice the same
        if first and i == next((k for k, x in enumerate(line) if x.lean), 0):
            loud -= 3.5  # the door opens before anybody shouts through it
        if again:
            loud += -4.0 if i < 3 else .8 if w.key == max(x.key for x in line) else -1.5
        # time
        slow = .6 * slow + rng.normal(0, .004)
        at = w.at + slow + (.03 if after is None and w.long > .8 and i else 0) + (.004 if w.lean else -.006) + (.022 if i == about and i else 0) + (.018 if again and i < 2 else .03 if again and i == about else 0)
        # how it is joined to the next
        if after is None or w.rest > .1:
            until = at + w.long * (.75 if w.stops else .88 if w.long > 1.2 else 1.0) + (.12 if w.hums else 0)
            fall = .3 if w.stops else 1.5 if w.hums else 1.1
        elif after.more:
            until, fall = after.at + .11, .3
        else:
            shut = 1 - after.shut
            until = after.at + (.07 - .15 * shut if shut > .5 else (.12 if opens else .08) - .1 * shut) * min(1, w.long / .35)
            until, fall = max(at + .09, until - (.03 if w.stops else 0) - (.035 if i + 1 == about else 0)), .2 if shut > .6 else .3
        v = weight * 10 ** (loud / RANGE)
        low = octave and w.lean and w.long > .4 and opens
        out.append((at, w.key, until, float(np.clip(v, .04, 1)), fall))
        if low:
            other = w.key + octave
            out.append((at - rng.uniform(.002, .012) * (1 if octave < 0 else -1), other, until - .02, float(np.clip(v * rng.uniform(.5, .62), .04, 1)), fall))
        if graces and i == about and w.lips > .5 and w.long > .4 and not w.more:
            g = rng.uniform(.055, .075)
            under = 2 if (w.key - 2) % 12 in {x.key % 12 for x in line} | {(w.key + 12 - 5) % 12} else 1 if (w.key - 1) % 12 in {x.key % 12 for x in line} else 2
            out.append((at - g, w.key - under, at + .02, float(np.clip(v * .5, .04, 1)), .12))
        # the foot
        if w.long > .5 or after is None:
            foot.append((at + rng.uniform(.09, .16), until + (.05 if after and w.rest < .1 else .1 if w.stops else min(.9, max(.1, w.rest - .15))), 1.0))
        elif after and not w.stops and after.shut > .3:
            foot.append((at + .08, until, .55 if opens else .4))
        was = (at, loud, w.key)
    return out, foot


def sung(lines, rng, opens, octave=12, graces=2, weight=1.0):
    rows, feet, before = [], [], set()
    for j, line in enumerate(lines):
        opening = tuple(w.key for w in line[:3])
        a, b = said(line, rng, opens, octave, bool(graces) and j % graces == graces - 1, weight, opening in before, j == 0)
        before.add(opening)
        rows += a
        feet += b
    return sorted(rows), sorted(feet)


def pressed(feet, seconds):
    foot = np.zeros(int(seconds * SR) // STEP + 4)
    for a, b, far in feet:
        i, j = int(a * SR / STEP), max(int(a * SR / STEP), int(b * SR / STEP))
        foot[i:j] = np.maximum(foot[i:j], far)
    return eased(foot, 13)


@sings(OPEN)
def open_(lines, seconds, seed=0, octave=12, graces=2, bright=4.0, near=.22, bank=KNIGHT, weight=.8, apart=.15):
    """At the pitch on the page: an octave up it was heard as another instrument walking in, glassy at the top; here it is the felt piano's own hand with the lid opened. octave: a leaned word that lasts has the note this far away too, lighter; 0 never. apart: how far across the room the keyboard reaches; the tune stands where one man will. graces: a grace note into the word that matters, every so many lines; 0 never."""
    rng = np.random.default_rng([seed, 3])
    rows, feet = sung(lines, rng, True, octave, graces, weight)
    return fade(sounded(rows, seconds, rng, bank, pressed(feet, seconds), bright, near, apart=apart), 0, .02)
