"""How a line is said by somebody who means it: when each word comes, how hard, how it is reached and how it is let go. Nothing here makes a sound; told.py has it played, and bends what was played.

Read off records, word by word (War, Paper Teeth and Feels Like, 350 words, and one plain low singer near a microphone; only numbers were kept), and off what listeners said of our own tries:

- Most words begin on their note, and every little one does. The slides are nearly all in one place: the long word that matters. Half of those begin on the note; a quarter are a whole step or more away, usually still where the
  last word was, and take a fifth of a second to come in, inside the vowel. So a slide is rare, wide and slow, and all the rest is quick.
- The high word of a line may be climbed into from a fifth to an octave under it, in about a quarter of a second, and it is already loud on the way.
- A leaned word is not one note: he says it, and speech falls. It is lower before it ends, and the last one goes on falling as the breath does. A long one is never a ruled line: it sags and is caught, or comes up from under, or shakes late.
- Little words are 2 to 5 dB under the others, and one of them nearly isn't there. She hurries to the word that matters and is a few hundredths late on it.
- Three lines that begin alike are not begun alike: "the way it gets into the tune at 0:01, 0:05 and 0:10" was what stood between a good take and a person.

- When every slide is as wide as the last one, three listeners out of three stop hearing her and hear how it is done. The word the line is for is reached for; another is half reached for, or plain.

What can happen to a word is dealt out like cards, so that something doesn't happen twice running and everything happens some time. A mark on the page decides instead:
/word slide into it   \\word the note above, touched on the way   *word turn it, once, in the middle   ^WORD climb into it from far below   ^word the voice breaks into it   <word grow   _word droop as it goes   !word short   =word hold it out"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from ..instruments.sings import words
from .mouth import SAID, VOWEL

PLAIN = (500, 1500)


@dataclass
class Said:
    """One word, or one more note of it."""
    at: float
    key: float
    long: float
    hard: float  # 0-1
    word: object  # sings.Word
    big: bool  # the one the line is for
    marks: str
    reach: str = ""  # from where it is come to: "" "last" "under" "over" "climb" "break"
    wide: float = 1.0  # how much of that there is: only the word the line is for has all of it
    leave: str = ""  # how the line is let go: "" "fall" "sink" "lift"
    turn: bool = False
    inside: str = ""  # what a long one does: "" "sags" "creeps" "shakes" "gives"
    held: int = -1  # which of the held notes in held.npz it lives like
    touch: float = 1.0  # how plainly it is begun: 0 it only goes on from the last one


@lru_cache(1)
def held():
    """170 held notes of three singers as they moved inside them, 48 points each: hundredths of a semitone from the note, tenths of a dB from the loudest. Numbers only, and no tune: a rule for what a held note does was
    the same rule every time, and that is what was heard."""
    z = np.load(Path(__file__).with_name("held.npz"))
    return {k: z[k].astype(float) for k in ("long", "cents", "loud")}


class Cards:
    """Dealt, not thrown: each comes as often as it says, and the same one not twice running unless there is nothing else. "on" is nothing, and may."""
    def __init__(self, rng, **many):
        self.rng, self.pack, self.hand, self.last = rng, [k for k, n in many.items() for _ in range(n)], [], None

    def next(self, but=()):
        for _ in range(12):
            if not self.hand:
                self.hand = list(self.rng.permutation(self.pack))
            card = str(self.hand.pop())
            if card not in but and (card != self.last or card == "on"):
                break
        else:
            card = "on"
        self.last = card
        return card


def closed(w):
    """How far the breath shuts before a word: nearly all the way for a t, hardly for a vowel."""
    return 0.0 if w.more else 1 - w.shut


def step(t, at, run):
    x = np.clip((t - at) / run + .5, 0, 1)
    return x * x * (3 - 2 * x)


class Teller:
    """One person. sung: 0 she says it to somebody beside her, 1 she sings it out. life: how much of what real singers do inside a long note. seed: another take."""
    def __init__(self, seed=1, sung=.5, life=1.0):
        self.rng, self.sung, self.life = np.random.default_rng([*np.atleast_1d(seed), 77]), sung, life
        self.lives = np.random.default_rng([*np.atleast_1d(seed), 78])  # for what goes on inside a held note, so that the rest of the take stays as it is
        self.reaches = dict(big=Cards(self.rng, last=3, on=1, under=3, over=1, climb=2), other=Cards(self.rng, on=4, last=2, under=3, over=1))
        self.leaves = Cards(self.rng, away=2, fall=1, sink=3, lift=1)  # a line that drops away is lovely once; every other time it is "a device"
        self.insides = Cards(self.lives, sags=3, creeps=2, shakes=2, gives=2)
        self.used = np.zeros(len(held()["long"]))
        self.opened = False
        self.starts = Cards(self.rng, plain=2, holds_back=2, steps_in=2)

    def said(self, rows, late=0.0):
        """Every line as she says it: [[Said]]."""
        return [self._line(row, line) for row, line in zip(rows, words(rows, 1.0, late))]

    def _line(self, row, line):
        rng = self.rng
        weigh = [(w.lean, w.long * (1 + .05 * (w.key - np.mean([v.key for v in line])))) for w in line]
        top = max(range(len(line)), key=lambda i: weigh[i])
        start, hurry, got = self.starts.next(), rng.uniform(.6, 1.3), []
        for i, (w, r) in enumerate(zip(line, row)):
            marks = "".join(c for c in r[3] if c in "*^!<_\\/=")
            big = i == top or "=" in marks
            weight = 1.0 if big else .8 if w.lean else .56 if w.long > .24 else .47
            if w.more:
                weight = got[-1].hard * rng.uniform(.88, 1.0)
            else:
                weight *= (1 - .03 * abs(i - top)) * rng.uniform(.9, 1.1)
            at = w.at + (rng.uniform(.02, .05) if big and i else rng.uniform(.004, .022) if w.lean else -.018 * hurry * rng.uniform(0, 1) if i else rng.uniform(-.03, .005))
            if i == 0 and not big:  # not sure of it yet, or already knowing
                weight, at = weight * dict(plain=1, holds_back=.72, steps_in=1.15)[start], at + dict(plain=0, holds_back=.035, steps_in=-.02)[start]
            got.append(Said(at, w.key, w.long, float(np.clip(weight, .1, 1)), w, big, marks))
        little = [q for q in got[1:] if not q.word.lean and not q.word.more]
        if len(little) > 1:
            little[rng.integers(len(little))].hard *= .7
        for i, (q, w) in enumerate(zip(got, line)):
            on = got[i + 1] if i + 1 < len(got) else None
            if on and on.at - q.at - w.long < .14:  # one breath: it lasts until the next one
                q.long = max(.05, on.at - q.at)
            elif w.long > .5 and "=" not in q.marks:
                q.long = w.long * rng.uniform(.84, .97)
            if "!" in q.marks:
                q.long *= .5
            self._way(got, i)
            q.touch = self._touch(got, i)
        return got

    def _way(self, line, i):
        q, w = line[i], line[i].word
        last = i == len(line) - 1
        far = q.key - line[i - 1].key if i else 0
        near = joined(line, i) and 1 <= abs(far) <= 5
        if "/" in q.marks:
            q.reach = "last" if near else "under"
        elif "^" in q.marks:
            q.reach = "climb" if w.lean else "break"
        elif "\\" in q.marks:
            q.reach = "over"
        elif not w.more and w.lean and w.long > .32 and closed(w) < .8:
            high = i and far >= 2 and q.key == max(p.key for p in line)
            card = self.reaches["big" if q.big else "other"].next([k for k, can in (("last", near), ("climb", high), ("over", i > 1)) if not can])
            q.reach = "" if card == "on" else card
            if not q.big:
                q.wide = 0.0 if any(p.reach and p.wide for p in line[:i]) or i == 0 and self.opened else .5
            if i == 0:
                self.opened = bool(q.reach and q.wide)  # and the next line begins straight on its note
        if last:
            q.leave = "fall" if "_" in q.marks else self.leaves.next(("fall",) if len(line) < 4 else ())  # three notes that end in a swoop are "a familiar gesture"
        if q.long > .5:
            cost = 1.5 * np.abs(np.log(held()["long"] / q.long)) + self.used + self.lives.exponential(.3, len(self.used))
            q.held = int(cost.argmin())
            self.used *= .95
            self.used[q.held] += 3
            q.inside = self.insides.next()
        q.turn = "*" in q.marks or w.long > .85 and q.big and self.rng.random() < .4 and not w.more and not q.marks

    def _touch(self, line, i):
        """Two or three words run into one another, and then one arrives. Every note begun alike was the first thing two listeners asked to have mended."""
        q, w = line[i], line[i].word
        if w.more:
            return 0.0
        if not joined(line, i):
            return .45 if not w.lean else .85
        if q.big:
            return .5 if q.reach in ("last", "under", "climb") else 1.0
        return (.12 + .4 * closed(w) ** 2) * self.rng.uniform(.5, 1.3) * (1.35 if w.lean else 1)

    def bends(self, line, t):
        """How far from the note she is at every moment t, in semitones, beyond what any player's finger does by itself."""
        rng, out = self.rng, np.zeros(len(t))
        for i, q in enumerate(line):
            v = t - q.at
            inside = (v > -.02) & (v < q.long)
            was = q.key - line[i - 1].key if joined(line, i) else 0
            if q.reach == "last" and was:  # still on the old one when the word has begun
                out += q.wide * was * (step(t, q.at + rng.uniform(.05, .09), rng.uniform(.13, .2)) - step(t, q.at - .012, .034))
            elif q.reach in ("under", "last"):
                deep, slow = rng.uniform(1.0, 2.6) * (1 if q.long > .5 else .7), rng.uniform(.05, .1)
                out -= q.wide * deep * np.where(v < 0, np.clip(1 + v / .05, 0, 1) if i else 1, np.exp(-(np.clip(v, 0, None) / slow) ** 1.4)) * (v < q.long)
            elif q.reach == "over":
                out += q.wide * rng.choice([1, 2]) * np.exp(-((v - .03) / .032) ** 4) * inside
            elif q.reach == "climb":  # out of the word before, down, and all the way up
                deep, takes = rng.uniform(3, 5) + 3 * self.sung * rng.random(), rng.uniform(.17, .25)
                out -= q.wide * deep * (step(v, -.09, .07) if was else v < q.long) * (1 - step(v, takes / 2 - .03, takes))
            elif q.reach == "break":
                out += rng.uniform(4, 6) * np.exp(-((v + .005) / .028) ** 4)
            if q.word.lean and .4 < q.long <= .5 and i < len(line) - 1 and not line[i + 1].word.more and not q.turn:  # said, not held
                out -= rng.uniform(.15, .5) * np.clip((v - .5 * q.long) / (.5 * q.long), 0, 1) ** 2 * (v < q.long)
            if q.held >= 0:
                x = np.clip(v / q.long, 0, 1)
                live = .7 * np.interp(x, np.linspace(0, 1, 48), held()["cents"][q.held]) / 100
                far, mid = self.lives.uniform(.35, .8), self.lives.uniform(.4, .6)
                if q.inside == "sags":  # lets go of it, and catches it again
                    live = live - far * np.exp(-((x - mid) / .17) ** 2)
                elif q.inside == "creeps":
                    live = live - .7 * far * (1 - np.clip(x / mid, 0, 1)) ** 1.5
                elif q.inside == "shakes":
                    late = np.clip((v - .35 * q.long) / .35, 0, 1)
                    live = live + self.lives.uniform(.14, .26) * late * np.sin(2 * np.pi * (self.lives.uniform(4.4, 5.4) * v + .2 * np.sin(2 * np.pi * self.lives.uniform(.5, 1) * v)))
                elif q.inside == "gives":
                    live = live - far * np.clip((x - mid) / (1 - mid), 0, 1) ** 1.6
                out += self.life * live * np.clip(x / .08, 0, 1) * (np.clip((1 - x) / .1, 0, 1) if i + 1 < len(line) else 1) * (v < q.long + (0 if i + 1 < len(line) else 9))
            if q.turn:  # a folk singer's: the note above and back, once, in the middle of it
                out += 1.9 * np.exp(-np.abs((v - q.long * rng.uniform(.3, .45)) / .05) ** 2.4)
        q = line[-1]
        v = np.clip(t - q.at - q.long * .76, 0, None) / (q.long * .24 + .1)  # quicker as it lets go, and still going when it can't be heard any more
        return out + {"fall": -rng.uniform(.8, 1.8), "sink": -rng.uniform(.35, .8), "lift": rng.uniform(.25, .6)}.get(q.leave, -.1) * 3 * (np.sqrt(1 + v ** 2 / 1.5) - 1)

    def leans(self, line, t):
        """dB over what the player's arm does by itself: a long note has the shape of a word. She comes to it not quite sure, leans on one moment of it and lets it go."""
        out = np.zeros(len(t))
        for i, q in enumerate(line):
            x = np.clip((t - q.at) / q.long, 0, 1) * (t < q.at + q.long + (.05 if i + 1 < len(line) else 9))
            if q.held >= 0:
                really = np.maximum(np.interp(x, np.linspace(0, 1, 48), held()["loud"][q.held]) / 10, -10)
                lean, last, on = self.lives.uniform(.25, .5), i + 1 == len(line), i + 1 < len(line) and joined(line, i + 1)
                shape = np.interp(x, [0, lean, .7, 1], [0 if joined(line, i) else -1.5, 1, 0 if on else -1, -4 if last else 0 if on else -1.5])  # in the middle of a breath it is a ripple; only its ends sink
                ripple = np.clip(x / .06, 0, 1) * (1 if last else np.clip((1 - x) / (.25 if on else .08), 0, 1))
                out += self.life * (.45 * really * (.6 if on else 1) * ripple + shape * (1 if last else np.clip((1 - x) / .08, 0, 1)) * np.clip(x / .06, 0, 1))
            if "<" in q.marks:
                out += np.interp(x, [0, .05, .75, 1], [0, -5, 2, 0])
        return out

    def hair(self, line, t):
        """How much more of the bow's hair there is than there was: for a moment, as a word that matters begins, and as a breath runs out."""
        out = np.zeros(len(t))
        for q in line:
            if q.word.lean and not q.word.more:
                u = t - q.at
                out += (1 if q.big else .5) * np.clip((u + .04) / .03, 0, 1) * np.exp(-np.clip(u, 0, None) / .09)
        q = line[-1]
        return out + .6 * np.clip((t - q.at - .5 * q.long) / (.5 * q.long), 0, 1)

    def air(self, line, t):
        """How much breath there is in it, 1 on the whole: most as a long word lets go, some as one that matters begins, and hardly any while she holds it."""
        out = np.full(len(t), .5)
        for i, q in enumerate(line):
            v = t - q.at
            if q.word.lean and not q.word.more:
                out += np.clip((v + .05) / .05, 0, 1) * np.exp(-np.clip(v, 0, None) / .12)
            if q.long > .45 or i == len(line) - 1:
                out += 1.6 * np.clip((v / q.long - .5) / .5, 0, 1) * (v < q.long + (.02 if i + 1 < len(line) else 9))
        k = np.hanning(33)
        return np.convolve(np.pad(out, 16, "edge"), k / k.sum(), "valid")

    def vowels(self, line, t):
        """Where the mouth resonates: [moments, 2], Hz."""
        out = np.tile(np.array(PLAIN, float), (len(t), 1))
        for q in line:
            path, v = None if q.word.more else VOWEL.get(SAID.get(q.word.word, ""), [PLAIN]), t - q.at
            if path:
                first, then = np.array(path[0][:2], float), np.array(path[-1][:2], float)
                x = np.clip((v / max(q.long, .1) - .5) / .4, 0, 1)[:, None]
                opens = np.sin(np.pi * np.clip(v / max(q.long, .1), 0, 1) ** .7)[:, None] * min(1, q.long / .5)
                out[v >= -.03] = ((first + (then - first) * x) * (1 + .12 * opens))[v >= -.03]
        k = np.hanning(37)
        return np.stack([np.convolve(np.pad(c, 18, "edge"), k / k.sum(), "valid") for c in out.T], 1)


def joined(line, i):
    return i > 0 and line[i].at - line[i - 1].at - line[i - 1].long < .1
