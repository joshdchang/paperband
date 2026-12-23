"""Who sings: nobody. Instruments have her line until Josh does, and they play the words and not only the notes (Josh, 23 Dec 2026: "use the real instruments to substitute for the voice, in a really refined
great way such that it does not sound too orchestral and i can sub out later for my own voice recording").

What is said to one person is said by a saxophone at a whisper: two blind listeners put it over a felt piano, a finished one and a muted trumpet (23 Dec 2026), and Josh the same hour: "i really like the whispered saxaphone
overall". What is said to everybody is said on a wooden guitar, picked, with a steel under it that nobody should notice, holding the vowel on. A steel by itself is a man taking a country solo, and is kept for the end, when
everybody who can pick a string has the tune and she answers over them.
What makes it speech: a word is started, not slid into, and one that begins on a T or a K is always picked, where a soft one may be slid to. Big words are come to late, small ones hurry after. A word that ends on
a T is over; one that ends open is let go of. A line that comes back is never bent in the same place."""
import numpy as np

from soundings import SR, instruments
from soundings.instruments import sings
from soundings.instruments.guitar import pedalsteel
from soundings.sound import bell, fx, silence
from soundings.voice.mouth import word
from .score import SCORE as s, SHEET as page, TUNE

SOFT = "saxophone"
CAST = dict(v1=SOFT, pre=SOFT, c1="wood", v2=SOFT, c2="wood", dawn=SOFT, c3="wood", out=SOFT)
HARD = tuple("ptkbdgcq")
ONE_WORD = {("weath", "er"), ("pri", "cots"), ("min", "ute"), ("buck", "et"), ("catch", "es"), ("match", "es"), ("ly", "ing"), ("to", "night")}


def chosen(rows, seed=29):
    """She lingers on some words and hurries past others: a big word is come to late and takes it from the one before; the small ones after it catch up. Never the same amount twice."""
    rng, out = np.random.default_rng(seed), []
    for r in rows:
        at = [q[0] for q in r]
        for j in range(1, len(r)):
            near = min(r[j - 1][2], r[j][2])
            at[j] += min(.05, .22 * near) * (rng.uniform(.35, 1) if r[j][4] else -rng.uniform(0, .7))
        ends = at[1:] + [r[-1][0] + r[-1][2]]
        out.append([(t, p, max(.06, min(d + (q[0] - t), e - t)), *rest) for q, t, e in zip(r, at, ends) for _, p, d, *rest in [q]])
    return out


def lets_go(w, d, last):
    """How it ends: (how much of the note is sounding, seconds to be gone)."""
    if w.endswith(("t", "ck", "ts", "p", "k", "d", "ch", "f")):
        return (.9 if d > .4 else .82), .05
    return (.8, .35) if last else (.97, .06)


def steel(rows, seed=6, bright=.8, bar=.11, reach=.35, hide=.55):
    """The hand talks: it leans on the big word, barely catches the small ones, and some of those it doesn't pick at all but slides to, on the string that is already sounding. A big word may ring on through
    what comes next. The high one of a line is reached for, once."""
    lanes, rng = [[], []], np.random.default_rng(seed)
    for r in rows:
        was, tops, reached, on = "", max(q[1] for q in r), False, None
        for i, (at, p, d, w, k) in enumerate(r):
            w = word(w)
            last = i == len(r) - 1
            part, _ = lets_go(w, d, last)
            hard = (rng.uniform(.82, 1) if d > .7 else rng.uniform(.68, .85)) if k else rng.uniform(.22, .5)
            near = on is not None and abs(p - on[1][-1][1]) <= (4 if (was, w) in ONE_WORD else 2) and at - on[0] < 1.7
            if near and ((was, w) in ONE_WORD or not k and not w.startswith(HARD) and p != on[1][-1][1] and rng.random() < .45):
                on[1].append((at - on[0], p))
                on[2] = at + d * part - on[0]
            else:
                path = [(0, p)]
                if k and d > .6 and i and not reached and rng.random() < (reach if p == tops else reach * .3):  # from under, and never twice the same way
                    path, reached = [(0, p - rng.uniform(.5, 1)), (rng.uniform(.03, .16), p)], True
                if d > .9 and not last and rng.random() < .3:  # one is let die early
                    part *= .7
                rings = .3 if last else .25 if k and d > .5 and i + 1 < len(r) and abs(r[i + 1][1] - p) in (3, 4, 5, 7, 8, 9) else 0
                lane = min(lanes, key=lambda q: q[-1][0] + q[-1][2] if q else -1)
                on = [at, path, d * part + rings, hard]
                lane.append(on)
            was = w
    for lane in lanes:
        for one_, after in zip(lane, lane[1:]):
            one_[2] = min(one_[2], after[0] - one_[0] - .02)
    return pedalsteel.play(s.N, [[tuple(q) for q in lane] for lane in lanes], seed, who="lead", rock=bar, slow=.2, hide=hide, bright=bright, drive=.25, scoop=1.0, treble=1, cone=3400, wet=.3, far=.15, loose=.8)


def struck(rows, name="piano_felt", by=0, soft=1.0, seed=6, **how):
    """Fingers: they lean, or only brush the key, and a big word is let ring on under the next where the two agree."""
    rng, out = np.random.default_rng(seed), []
    for r in rows:
        for i, (at, p, d, w, k) in enumerate(r):
            part, last = lets_go(word(w), d, i == len(r) - 1)[0], i == len(r) - 1
            hard = rng.uniform(.66, 1) if k else rng.uniform(.16, .46)
            if not k and d < .4 and rng.random() < .35:  # swallowed
                part *= .55
            over = .4 if last else .3 if k and d > .4 and abs(r[i + 1][1] - p) in (3, 4, 5, 7, 8, 9) else .06
            out.append((at, p + by, d * part + over, hard * soft))
    return instruments.play(name, out, s.N / SR, seed=seed, who="lead", **how)[: s.N]


def even(y, rows, to=.05):
    """As loud as whoever had it before, and silent where nobody has it."""
    hold = np.zeros(s.N + SR, "f")
    for r in rows:
        hold[max(0, round((r[0][0] - .06) * SR)): round((r[-1][0] + r[-1][2] + .45) * SR)] = 1
    k = np.hanning(2401)
    hold = np.convolve(hold, k / k.sum(), "same")[: s.N, None]
    on = y[(hold[:, 0] > .5) & (np.abs(y).max(1) > .04 * np.abs(y).max())]
    return (y * hold * to / (np.sqrt((on ** 2).mean()) + 1e-9)).astype("f")


def one(y):
    """One person, in one place."""
    return .8 * y.mean(1, keepdims=True) + .2 * y


def has(who, rows):
    if not rows:
        return silence(s.N)
    if who == "felt":
        return even(one(even(struck(rows, close=.7), rows) + .16 * even(struck(rows, by=12, soft=.7, seed=8, close=.35), rows)), rows)
    if who == "wood":  # one voice made of two: fingers start the word, and a bar holds the vowel on, underneath
        front = struck(rows, "guitar", seed=5)
        held = [[q for q in r if q[2] > .45] for r in rows]
        under = steel([r for r in held if r], bright=.6, bar=.06, reach=0, hide=.8)
        over = struck(rows, "guitar", by=12, soft=.8, seed=15)  # and the same line over it, because he sings a fifth lower than she did and the hands are now above him
        return even(one(even(front, rows) + .38 * even(over, rows) + .28 * even(fx(under, bell(900, -4, .7)), rows)), rows)
    if who == "saxophone":  # at a whisper, at the pitch he sings. It knows how to say a word, and comes to them late or early by itself
        return even(one(sings.lead(s, [("told", r) for r in rows], dict(told=.55), who)), rows)
    if who == "steel":
        return even(one(.55 * even(steel(rows, bright=.6, bar=.07, reach=.12), rows) + even(struck(rows, "guitar", seed=5), rows) + .45 * even(struck(rows, "guitar", by=12, soft=.8, seed=15), rows)), rows)
    raise ValueError(who)


def lead():
    out, said = silence(s.N), chosen([r for _, r in TUNE])
    small, over = s.at(s.S("c2") + 4) - 1, s.at(s.S("c3") + 8) - .5  # until the band comes in she is still talking to one person; and once the valley has the tune, she is a steel
    parts = {}
    for (section, plain), row in zip(TUNE, said):
        who = SOFT if section == "c2" and row[0][0] < small else "steel" if section == "c3" and row[0][0] > over else CAST[section]
        parts.setdefault((section, who), []).append(plain if who == SOFT else row)
    for (_, who), rows in parts.items():
        out += has(who, rows)
    return out


def valley():
    """Everybody in the rows has the tune, and she answers: three people with strings, down the hill first, and then right here."""
    rows = chosen(page.sings("crowd"), 31)
    lit, out = s.edges("c3")[0], silence(s.N)
    for some, far in (([r for r in rows if r[0][0] < lit], .6), ([r for r in rows if r[0][0] >= lit], 1)):
        for seed, late, where, name, by in ((12, 0, -.7, "guitar", 0), (21, .016, .7, "guitar", 0), (33, .008, .1, "mandolin", 12)):
            y = struck([[(at + late, p, d, w, k) for at, p, d, w, k in r] for r in some], name, by, 1.15 * far, seed)
            out += far * even(y.mean(1, keepdims=True) * np.sqrt([1 - where, 1 + where]).astype("f"), some, .02 if by else .05)
    return out


PLAYERS = dict(lead=lead, valley=valley)
