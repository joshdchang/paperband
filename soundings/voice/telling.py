"""How a line is said by somebody who means it: when each word comes, how it is reached and left, how hard, how open the mouth is. Nothing here makes a sound; onethroat.py does, for whichever instruments she is.

Read off three records, word by word (War, Paper Teeth and Feels Like, 350 words; only numbers were kept), and off what listeners said of our own tries:

- Most words begin on their note, within a fifth of a semitone, and every little one does. The slides are nearly all in one place: the long word that matters. There a half begin on the note; a quarter are a whole step or
  more away, usually still up or down where the last word was, and take a fifth of a second to come in, inside the vowel. So a slide is rare, wide and slow, and all the rest is quick. Every join a little bent is what
  was heard as sliding "too regularly".
- A word is loudest about a third of the way in, and is 4 to 10 dB down when it is left. The last one in a breath is 14 down, sometimes 25.
- Little words are 2 to 5 dB under the others. She hurries to the word that matters and is a few hundredths late on it.
- Little words and most others run on out of the word before; the one that matters is begun.
- Held notes shake 5 to 25 cents, hardly.

What can happen to a word is dealt out like cards, so that something doesn't happen twice running and everything happens some time. A mark on the page decides instead, and means what it has always meant to the hum:
/word slide into it   \\word the note above, touched on the way   *word turn it, once, in the middle   ^word the voice breaks into it   <word grow   _word droop as it goes   !word short   =word hold it out"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from .. import SR
from ..instruments.sings import words
from .mouth import SAID, VOWEL
from .onethroat import STEP

RATE = SR / STEP
PLAIN = (500, 1500, 2500)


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
    reach: str = ""  # from where it is come to: "" "last" "under" "over" "break"
    leave: str = ""  # how the line is let go: "" "fall" "sink" "lift"
    turn: bool = False
    held: int = -1  # which of the held notes in held.npz it moves like
    touch: float = 1.0  # how plainly it is begun: 0 it only goes on from the last one
    shape: tuple = ()


@dataclass
class Told:
    """What she does, a point every STEP samples."""
    lines: list
    key: np.ndarray  # midi
    loud: np.ndarray  # dB, 0 is as hard as she goes; -90 nothing
    shut: np.ndarray  # 0 open, 1 lips closed
    hum: np.ndarray  # how much goes on through the nose while they are
    air: np.ndarray  # 0-1: how much breath or hair there is in it
    vowel: np.ndarray  # [moments, 2]: where the mouth resonates, Hz


@lru_cache(1)
def held():
    """170 held notes of three singers as they moved inside them, 48 points each: hundredths of a semitone from the note, tenths of a dB from the loudest, how open the mouth is (hundredths). Numbers only, and no tune: a rule for what a
    held note does was the same rule every time, and that is what was heard."""
    z = np.load(Path(__file__).with_name("held.npz"))
    return {k: z[k].astype(float) for k in z.files}


class Cards:
    """Dealt, not thrown: each comes as often as it says, and the same one not twice running unless there is nothing else."""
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


class Teller:
    """One person. sung: 0 she says it to somebody beside her, 1 she sings it out. seed: another take."""
    def __init__(self, seed=1, sung=.5):
        self.rng, self.sung = np.random.default_rng([*np.atleast_1d(seed), 77]), sung
        self.reaches = Cards(self.rng, on=5, last=3, under=3, over=1)
        self.leaves = Cards(self.rng, away=3, fall=2, sink=2, lift=1)
        self.used = np.zeros(len(held()["long"]))
        self.shapes = Cards(self.rng, leans=4, given=2, grows=2, twice=1)

    # when, how long, how hard

    def said(self, rows, late=0.0):
        rng, out = self.rng, []
        for row, line in zip(rows, words(rows, 1.0, late)):
            weigh = [(w.lean, w.long * (1 + .05 * (w.key - np.mean([v.key for v in line])))) for w in line]
            top = max(range(len(line)), key=lambda i: weigh[i])
            got, hurry = [], rng.uniform(.6, 1.3)
            for i, (w, r) in enumerate(zip(line, row)):
                marks = "".join(c for c in r[3] if c in "*^!<_\\/=")
                big, last = i == top or "=" in marks, i == len(line) - 1
                weight = 1.0 if big else .8 if w.lean else .56 if w.long > .24 else .47
                if w.more:
                    weight = got[-1].hard * rng.uniform(.88, 1.0)
                else:
                    weight *= (1 - .03 * abs(i - top)) * rng.uniform(.9, 1.1)
                at = w.at + (rng.uniform(.02, .05) if big and i else rng.uniform(.004, .022) if w.lean else -.018 * hurry * rng.uniform(0, 1) if i else rng.uniform(-.03, .005))
                got.append(Said(at, w.key, w.long, float(np.clip(weight, .1, 1)), w, big, marks))
            for i, (q, w) in enumerate(zip(got, line)):
                on = got[i + 1] if i + 1 < len(got) else None
                if on and on.at - q.at - w.long < .14:  # one breath: it lasts until the next one shuts it
                    gap = closed(on.word)
                    q.long = on.at - q.at - (.012 + .05 * (gap > .8) * rng.uniform(.4, 1.2) if gap > .45 else 0)
                    if not w.lean and not w.more and w.stops and self.sung < .8:
                        q.long *= rng.uniform(.72, .92)
                elif w.long > .5:
                    q.long = w.long * rng.uniform(.84, .97)
                if "!" in q.marks:
                    q.long *= .5
                self._way(got, i)
                q.touch = self._touch(got, i)
            out.append(got)
        return out

    def _way(self, line, i):
        q, w = line[i], line[i].word
        last = i == len(line) - 1
        far = q.key - line[i - 1].key if i else 0
        joined = i and q.at - line[i - 1].at - line[i - 1].long < .1
        if "/" in q.marks:
            q.reach = "last" if joined and 0 < abs(far) <= 5 else "under"
        elif "^" in q.marks:
            q.reach = "break"
        elif "\\" in q.marks:
            q.reach = "over"
        elif not w.more and w.lean and w.long > .32 and closed(w) < .8:
            card = self.reaches.next(() if joined and 1 <= abs(far) <= 5 else ("last",))
            q.reach = "" if card == "on" else card
        if last:
            q.leave = "fall" if "_" in q.marks else self.leaves.next()
        if w.long > .55:
            q.shape = ("grows" if set("<=") & set(q.marks) else self.shapes.next(),)
        if w.long > .28:
            cost = 1.5 * np.abs(np.log(held()["long"] / q.long)) + self.used + self.rng.exponential(.3, len(self.used))
            q.held = int(cost.argmin())
            self.used *= .95
            self.used[q.held] += 3
        q.turn = "*" in q.marks or w.long > .85 and q.big and self.rng.random() < .5 and not w.more and not q.marks

    def _touch(self, line, i):
        """Two or three words run into one another, and then one arrives. Every note begun alike was the first thing two listeners asked to have mended."""
        q, w = line[i], line[i].word
        if w.more:
            return 0.0
        if not i or line[i].at - line[i - 1].at - line[i - 1].long > .1:
            return .45 if not w.lean else .85
        if q.big:
            return .5 if q.reach in ("last", "under") else 1.0
        return (.12 + .4 * closed(w) ** 2) * self.rng.uniform(.5, 1.3) * (1.35 if w.lean else 1)

    # what that is in curves

    def told(self, rows, seconds, late=0.0):
        rng, lines = self.rng, self.said(rows, late)
        n = int(seconds * RATE) + 2
        t = np.arange(n) / RATE
        slow = lambda every, wide: np.interp(t, (a := np.arange(0, t[-1] + 2 * every, every)), rng.normal(0, wide, len(a)))
        key, loud, shut, hum = np.zeros(n), np.full(n, -90.0), np.zeros(n), np.zeros(n)
        air, vowel = np.full(n, .35), np.tile(np.array(PLAIN[:2], float), (n, 1))
        for line in lines:
            a, z = line[0].at, line[-1].at + line[-1].long
            on = (t >= a - .25) & (t < z + .6)
            u = t[on]
            k, l = self._pitch(u, line), self._strength(u, line)
            key[on], loud[on] = k, np.maximum(loud[on], l)
            s, h, v = self._mouth(u, line)
            shut[on], hum[on], vowel[on] = s, h, v
            spent = np.clip((u - a) / max(z - a, .5), 0, 1)
            e = .3 + .55 * spent ** 2 + .5 * np.clip((-l - 7) / 14, 0, 1)
            for q in line:
                if q.big or q.word.lean and q.hard > .7:  # rough for a moment as it is begun
                    e += (.9 if q.big else .35) * np.clip((u - q.at + .03) / .02, 0, 1) * np.exp(-np.clip(u - q.at, 0, None) / .11)
            air[on] = e
        missing = key == 0
        key[missing] = np.interp(t[missing], t[~missing], key[~missing])
        return Told(lines, key + slow(.6, .04) + slow(.13, .02), loud + slow(.35, .5) + slow(.08, .3), shut, hum, np.clip(air, 0, 1.3), vowel)

    def _pitch(self, u, line):
        rng = self.rng
        out = np.full(len(u), float(line[0].key))
        for q, w in zip(line, line[1:]):  # from one to the next: quick, and mostly while the mouth is shut
            far, run = w.key - q.key, rng.uniform(.03, .05) + .004 * abs(w.key - q.key)
            if w.word.more:
                run, mid = rng.uniform(.06, .1), rng.uniform(-.01, .015)
            else:
                mid = -.35 * run - .01 * closed(w.word)
            if w.reach == "last":  # still on the old one when the word has begun
                run, mid = rng.uniform(.11, .2), rng.uniform(.055, .1)
            x = np.clip((u - w.at - mid) / run + .5, 0, 1)
            out += far * x ** 2 * (3 - 2 * x)
            if abs(far) > 2.5 and not w.reach and rng.random() < .4:  # a little too far, and back
                v = np.clip(u - w.at - mid - run * .4, 0, None) / .035
                out += np.sign(far) * rng.uniform(.1, .28) * v * np.exp(1 - v)
        for i, q in enumerate(line):
            v, inside = u - q.at, (u >= q.at - .02) & (u < q.at + q.long)
            if q.reach == "under":
                deep, slow = rng.uniform(.9, 2.2) * (1 if q.long > .5 else .7), rng.uniform(.045, .085)
                out -= deep * np.where(v < 0, np.clip(1 + v / .05, 0, 1) if i else 1, np.exp(-(np.clip(v, 0, None) / slow) ** 1.4)) * (v < q.long)
            elif q.reach == "over":  # the note above, touched on the way
                out += rng.choice([1, 2]) * np.exp(-((v - .03) / .032) ** 4) * inside
            elif q.reach == "break":
                out += rng.uniform(4, 6) * np.exp(-((v + .005) / .028) ** 4)
            elif q.word.lean and not q.word.more and rng.random() < .6:
                out -= rng.uniform(.1, .35) * np.exp(-np.clip(v, 0, None) / .04) * inside
            if q.held >= 0:
                x = np.clip(v / q.long, 0, 1)
                out += np.interp(x, np.linspace(0, 1, 48), held()["cents"][q.held]) / 100 * np.clip(x / .12, 0, 1) * np.clip((1 - x) / .1, 0, 1)
            if q.long > .75:
                come = np.clip((v - rng.uniform(.38, .62) * min(q.long, 1.4)) / .5, 0, 1) * np.clip((q.long - v) / .12, 0, 1)
                deep = rng.uniform(.08, .17)
                turns = rng.uniform(4.5, 5.3) * v + rng.uniform(.05, .25) * v ** 2 / q.long + .1 * np.sin(2 * np.pi * rng.uniform(.6, 1.1) * v)
                out += deep * come * np.sin(2 * np.pi * turns)
            if q.turn:  # a folk singer's turn: the note above and back, once, in the middle of it
                at = q.long * rng.uniform(.3, .45)
                out += 1.9 * np.exp(-np.abs((v - at) / .05) ** 2.4)
        q = line[-1]
        v = np.clip((u - q.at - q.long * .74) / (q.long * .26 + .12), 0, 1.5)
        out += {"fall": -rng.uniform(1.2, 2.6), "sink": -rng.uniform(.25, .6), "lift": rng.uniform(.4, .9)}.get(q.leave, -.1) * v ** (2.4 if q.leave == "fall" else 1.8)
        return out

    def _strength(self, u, line):
        rng = self.rng
        out = np.full(len(u), -90.0)
        for i, q in enumerate(line):
            v, w, last = u - q.at, q.word, i == len(line) - 1
            x = np.clip(v / q.long, 0, 1)
            goes = line[i + 1] if not last and line[i + 1].at - q.at - q.long < .1 else None
            shape = {"leans": ([0, .08, .3, .45, .75, 1], [-6, -3, 0, -.4, -5, -11]), "given": ([0, .12, .35, .7, 1], [-1.5, 0, -.8, -4, -7]), "grows": ([0, .1, .45, .72, 1], [-6, -5, -1.6, 0, -4.5]),
                     "twice": ([0, .1, .32, .62, 1], [-.5, 0, -4, -.8, -6])}[q.shape[0]] if q.shape else ([0, .3, 1], [-1.2, 0, -3.5])
            if q.held >= 0:  # the shape she means to give it, and what a breath really does with that
                path = np.interp(x, np.linspace(0, 1, 48), held()["loud"][q.held]) / 10
                shape = (np.linspace(0, 1, 60), np.interp(np.linspace(0, 1, 60), *shape) * .8)
                level = .5 * np.maximum(path, -12) * np.clip(x / .1, 0, 1)
            else:
                level = 0
            level = level + 20 * np.log10(q.hard) * .95 + np.interp(x, *shape) + (0 if goes else np.interp(x, [.5, 1], [0, -5 if q.leave != "lift" else -2]))
            begins = .05 if closed(w) < .3 and not i else .022
            level += np.interp(v, [-begins * .6, -begins * .3, begins * .5], [-60, -14, 0]) if not (i and self._joined(line, i)) else np.interp(v, [-.02, 0], [-60, 0])
            end = .16 if last and not w.stops else .11 if w.hums and not goes else .03 if w.stops else .05
            level -= np.clip(v - q.long, 0, None) / end * 26
            out = np.maximum(out, level)
            if i and self._joined(line, i) and not w.more:  # the mouth shuts before it
                c, deep = closed(w), 0
                deep = 3 + 25 * c ** 1.6 if c > .3 else 1.5
                wide = .012 + .022 * c
                out -= deep * np.exp(-((v + wide * .9) / wide) ** 2 * 1.2)
        return out

    @staticmethod
    def _joined(line, i):
        return line[i].at - line[i - 1].at - line[i - 1].long < .1

    def _mouth(self, u, line):
        shut, hum, vowel = np.zeros(len(u)), np.zeros(len(u)), np.tile(np.array(PLAIN[:2], float), (len(u), 1))
        for i, q in enumerate(line):
            v, w = u - q.at, q.word
            on = v >= -.03
            path = VOWEL.get(SAID.get(w.word, ""), [PLAIN]) if not w.more else None
            if path:
                first, then = np.array(path[0][:2], float), np.array(path[-1][:2], float)
                x = np.clip((v / max(q.long, .1) - .5) / .4, 0, 1)[:, None]
                opens = np.sin(np.pi * np.clip(v / max(q.long, .1), 0, 1) ** .7)[:, None] * min(1, q.long / .5)
                vowel[on] = ((first + (then - first) * x) * (1 + self.rng.uniform(.03, .2) * opens))[on]
            if q.held >= 0:
                x = np.clip(v / q.long, 0, 1)
                shut += np.clip(.18 - .5 * np.interp(x, np.linspace(0, 1, 48), held()["open"][q.held]) / 100, 0, .5) * (v > 0) * (x < 1)
            if not w.more:
                shut = np.maximum(shut, np.exp(-(np.clip(v + .02, None, 0) / .02) ** 2) * np.exp(-np.clip(v + .02, 0, None) / (.02 + .05 * w.lips)) * closed(w))
                hum = np.maximum(hum, w.lips * (v < .05) * (v > -.08))
            if w.hums:
                x = np.clip((v - q.long * .72) / (q.long * .22 + .02), 0, 1) * (v < q.long + .15)
                shut, hum = np.maximum(shut, .8 * x), np.maximum(hum, x)
            elif i == len(line) - 1:
                shut = np.maximum(shut, .5 * np.clip((v - q.long * .7) / (q.long * .3 + .1), 0, 1))
        k = np.hanning(37)
        k /= k.sum()
        blur = lambda x: np.convolve(np.pad(x, 18, "edge"), k, "valid")
        return blur(np.minimum(shut, 1)), blur(hum), np.stack([blur(vowel[:, 0]), blur(vowel[:, 1])], 1)
