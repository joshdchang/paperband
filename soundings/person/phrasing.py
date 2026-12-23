"""How each word is sung: when, how long, how it bends, how hard, where he breathes, and which one word hangs.

Learnt by timing every word of four records he loves (person.md, "Phrasing"), and what was learnt is reasons, not averages. The main one: telling and singing are made of silence, not of
tone. On those records a verse is voice for 55 to 80% of a breath, with two holes in every second. The chorus of the same song is voice for 98% of it. So a line that is told leaves holes
in front of the words that matter, and a line that is sung is one sound that the words are cut into, and the mouth makes the only gaps.

Sung is not belted. Josh, of a chorus an octave up in a big voice: "he starts belting in like astupid opera kind of way", "think accoustic folk". So a chorus is somebody with a guitar in a room,
an octave under the page (as_written does that), at ease, words held into each other. He doesn't swell into a high note, lean on it or shake it, and a long word is let go of simply, a little early.

perform(lines, meant)          the page's Lines in, the way he sings them out"""
from dataclasses import dataclass, replace

import numpy as np
import soxr

from .. import SR
from ..voice import gesture
from . import change
from .words import WEAK, group, say, shut


@dataclass(frozen=True)
class Way:
    """What a singer is told about a line. Everything has an answer from the page if it is left out."""
    sung: float | None = None  # 0 he tells it to one person, 1 he sings it out
    hangs: str | None = None  # the one word that is left in the air. "" for none
    drops: str | None = None  # the word he loses interest in
    hard: float = 1.0
    manner: str = ""  # one of the singer's manners, if he has more than one


def perform(lines, meant=None, seed=1, moves=None, who=None, steps=16, **how):
    """meant: {("h1", 0): Way(...), "v1": Way(...)}: one line, or a whole section. Lines that a singer would join come back as one.
    who: the Singer. With him here, a line that is told is sung once by the model left alone, and then follows its own pitch: one listener, one verse, 8 of 10 against 7 without. how: spelt=, sounds=.
    moves: Gestures() lets every note move the way Josh moved on one like it when he hummed (soundings/voice/gesture.py), in place of _bends."""
    meant, out, sung_before = meant or {}, [], {}
    way = lambda q: meant.get((q.section, q.index)) or meant.get(q.section) or Way()
    open_ = {q.section: _open(lines, q.section) for q in lines}
    lines = [(q, w if w.sung is not None else replace(w, sung=open_[q.section])) for q in lines for w in [way(q)]]
    joined = _breaths(lines)
    lines = [(change(q, manner=w.manner or q.manner), w) for q, w in joined]
    for i, (line, w) in enumerate(lines):
        words = tuple(n.word.lower() for n in line.notes)
        again = sung_before[words] = sung_before.get(words, -1) + 1
        rng = np.random.default_rng([seed, i])
        w = _choose(line, w, again, last=i + 1 == len(lines) or lines[i + 1][0].section != line.section)
        line = _when(line, w, again, rng)
        line = _shuts(_how_long(line, w, again), how)
        if w.sung > .6:  # a line that is told is better left to the model, which talks well; one that is sung out it lets sag, and it loses the first word
            line = _his(line, w, moves, rng) if moves else _bends(line, w, again, rng)
        out.append(_how_hard(line, w, again))
    told = [q for q, (_, w) in zip(out, lines) if w.sung <= .6]
    if who and told:
        from . import engine
        alone = iter(followed(told, [row[0] for row in engine.takes(told, who, (seed,), steps, **how)]))
        out = [next(alone) if w.sung <= .6 else q for q, (_, w) in zip(out, lines)]
    return out


def _open(lines, section):
    """Whether a section is told or sung, if nobody says: the page has already decided, by writing it higher and with longer notes than the rest of the song."""
    much = {}
    for q in lines:
        much.setdefault(q.section, []).extend((n.pitch, n.end - n.start) for n in q.notes for _ in range(1 + (n.lean > 0)))
    score = {k: np.mean([p for p, _ in v]) / 4 + 3 * np.mean([d for _, d in v]) for k, v in much.items()}
    if max(score.values()) - min(score.values()) < .3:
        return .5
    return float((score[section] - min(score.values())) / (max(score.values()) - min(score.values())))


def _breaths(lines):
    """A page writes a rest wherever the tune has one. Somebody singing out goes straight over a short one, because stopping would let the line down; somebody talking stops at all of them."""
    out = []
    for line, w in lines:
        if out and out[-1][0].section == line.section and line.start - out[-1][0].end < .15 + .2 * w.sung and line.end - out[-1][0].start < 7:
            last, lw = out[-1]
            out[-1] = change(last, last.notes + line.notes), replace(lw, hangs=lw.hangs if lw.hangs is not None else w.hangs, drops=lw.drops if lw.drops is not None else w.drops)
        else:
            out.append((line, w))
    return out


def _small(n):
    """The words nobody listens to."""
    return not n.lean and n.end - n.start < .3 and n.word.lower() in WEAK | {"i", "i'm", "you", "we", "we're", "don't", "come"}


def _choose(line, w, again, last):
    """Which word hangs and which is thrown away. In a verse only its last line may hang one: "an awful lot of feeling on socks, almost as much as on love". A word hangs because there is something after it to hang over; the last word of a line that has already hung one is where he has stopped caring.
    When the line comes back it is the other way round: on the records it is lengths that change the second time (the same word 1.4 s, then .8), and hardly ever the moment a word lands."""
    long = sorted((n for n in line.notes if n.lean and n.end - n.start > .55), key=lambda n: n.start)
    end, names = line.notes[-1].word, [n.word for n in long]
    if w.sung <= .6:
        names = names[-1:] if last else []
    hangs = w.hangs if w.hangs is not None else (names[again % len(names)] if names else "")
    drops = w.drops if w.drops is not None else (end if end != hangs and not again % 2 else "")
    return replace(w, hangs=hangs, drops=drops)


def _is(line, i, name):
    """The last time that word comes in the line, so that "come ON, come ON" can mean one of them."""
    return bool(name) and line.notes[i].word == name and all(n.word != name for n in line.notes[i + 1:])


def _asked_again(line, again):
    """{note: 0 or 1} where the same words come twice in one breath, "come ON, come ON". Nobody says a thing twice the same way: the first is tossed off, the second wants an answer. When the
    whole line comes back he has stopped waiting for one, and goes straight through."""
    if again % 2:
        return {}
    words, out = [n.word.lower() for n in line.notes], {}
    for size in range(1, len(words) // 2 + 1):
        for i in range(len(words) - 2 * size + 1):
            if words[i: i + size] == words[i + size: i + 2 * size]:
                out |= {j: int(j >= i + size) for j in range(i, i + 2 * size)}
    return out


def _when(line, w, again, rng):
    """Words that matter land a little behind the beat, 10 to 50 ms on the records and no more: later than that is a mistake. Higher is later, because he has to get up there.
    Little words don't lag: they are what is left over in front of the word that does, so the lag is heard as his and not as the band's."""
    out, twice = [], _asked_again(line, again)
    for i, n in enumerate(line.notes):
        up = max(0, n.pitch - line.notes[i - 1].pitch) if i else 0
        late = .012 + .022 * (1 - w.sung) + .003 * min(up, 7) + .015 * twice.get(i, 0) if n.lean else -.004
        out.append(replace(n, start=n.start + late + .006 * rng.normal(), end=n.end + late))
    return change(line, out)


def _how_long(line, w, again):
    """Where he lets each word go. Never inside one: a hole in the middle of "talking" was the first thing a listener heard as broken."""
    inside = {i for a, z in group([n.word for n in line.notes]) for i in range(a, z - 1)}
    out, twice = [], _asked_again(line, again)
    for i, n in enumerate(line.notes):
        nxt = line.notes[i + 1] if i + 1 < len(line.notes) else None
        long = n.end - n.start
        if nxt is None:  # the end of a breath
            if _is(line, i, w.hangs):
                end = n.end - .1  # the guitar has the rest of it. Held on into the hole, "socks" had no k and no s and "love" got sappy
            elif _is(line, i, w.drops):
                end = n.start + max(.24, long * (.5 + .2 * w.sung))
            else:  # and when a chorus comes back, he stays on the word he dropped last time
                end = n.end - .06 if w.sung > .6 else n.start + min(long, .45 + .35 * long)
        elif twice.get(i) == 0 and twice.get(i + 1) == 1:  # tossed off, and a moment to see if it worked
            end = n.start + .62 * (nxt.start - n.start)
        elif i in inside or w.sung > .6 or _is(line, i, w.hangs) or not nxt.start - n.start > .16:
            end = nxt.start  # held until the next word's mouth closes it
        elif _small(n) and nxt.lean:
            end = n.start + .62 * (nxt.start - n.start)  # a hole in front of the word that matters
        else:
            end = min(nxt.start, n.start + (.8 + .2 * w.sung) * (nxt.start - n.start)) if n.lean or nxt.lean else nxt.start
        out.append(replace(n, end=max(end, n.start + .09)))
    return change(line, out)


def _shuts(line, how):
    """A word that ends on two shut sounds needs a moment to say them before the next word: held right up to "come", "lights" lost its ts in five takes of six.
    Counted from where the mouth starts on the next word, not from its vowel, or the engine takes the gap for a join and closes it."""
    from .engine import before
    said, out = say([n.word for n in line.notes], [n.lean for n in line.notes], **how), list(line.notes)
    for i, (q, nxt) in enumerate(zip(said, line.notes[1:])):
        if len(q.coda) > 1 and all(map(shut, q.coda[-2:])) and not said[i + 1].held:
            n = out[i]
            out[i] = replace(n, end=max(n.start + .6 * (n.end - n.start), min(n.end, nxt.start - before(said[i + 1].onset) - .12)))
    return change(line, out)


def _bends(line, w, again, rng):
    """Up to a note he goes quickly, mostly while the consonant is being made, and stops there: going past it and settling back is how a stage singer lands.
    Down to one he takes his time: a word that matters often starts on the note before and comes down inside its own vowel, which is half of what makes the man on Paper Teeth sound as if he has only just decided. Held notes stay nearly still, with no vibrato."""
    out = []
    for i, n in enumerate(line.notes):
        before = line.notes[i - 1] if i and n.start - line.notes[i - 1].end < .12 else None
        long, step = n.end - n.start, n.pitch - before.pitch if before else 0
        if step >= 1.5:
            wide = .05 + .009 * step
            b = [(-.07, -step), (wide * .35 - .02, -.1), (wide + .05, 0)]
        elif step <= -1.5 and n.lean and long > .4 and (again + i) % 2 == 0:
            late = .1 + .04 * rng.random()
            b = [(-.03, -step), (late, -step + .1), (late + .11, -.15), (late + .22, 0)]
        elif step <= -1.5:
            b = [(-.09, -step), (.0, -.1), (.1, 0)]
        elif before is None and n.lean:
            b = [(0, -.7), (.07, 0)]
        elif before is None:
            b = [(0, -.35), (.05, 0)]
        else:  # the same note again: a small dip as it is struck
            b = [(-.03, 0), (.02, -.3), (.08, .05)]
        b = [q for q in b if q[0] < long]
        t = b[-1][0]
        if long > .7:  # a held note is never quite still, and it is never a wobble either
            b += [(t + (long - t) * x, y) for x, y in ((.35, .1 * rng.normal()), (.7, .1 * rng.normal() - .06))]
        if _is(line, i, w.drops) and i + 1 == len(line.notes):  # he lets it fall, too late and too quietly for it to be a sigh
            b = [q for q in b if q[0] < long - .12] + [(long - .11, 0), (long, -1.4 + .6 * w.sung)]
        out.append(replace(n, bend=tuple((round(float(x), 3), round(float(y), 2)) for x, y in b)))
    return change(line, out)


def followed(lines, sung):
    """The same lines, with the pitch the model gave them when it was left alone (sung: engine.takes(...) of them, one take each) written down as bends. Then one word can be changed and the rest kept."""
    from ..voice import take
    out = []
    for line in lines:
        s = next(s for s in sung if s.start <= line.start and line.end <= s.end)
        h = take.hear(soxr.resample(s.y, SR, take.FS).astype("f"))
        t, on = h.clock + s.start, np.isfinite(h.pitch)
        notes = []
        for n in line.notes:
            k = on & (t > n.start - .06) & (t < n.end) & (np.abs(h.pitch - n.pitch) < 8)
            u = np.arange(-.06, n.end - n.start, .02)
            y = np.interp(n.start + u, t[k], h.pitch[k] - n.pitch) if k.sum() > 4 else 0 * u
            notes.append(replace(n, bend=tuple((round(float(a), 3), round(float(b), 2)) for a, b in zip(u, y))))
        out.append(change(line, notes))
    return out


def _his(line, w, moves, rng):
    """What Josh's own voice did, a moment of it for every note, neighbours from neighbours, bent to fit this one's length and the steps on either side of it."""
    row = [(n.start, n.pitch, n.end - n.start, n.word, n.lean) for n in line.notes]
    out = []
    for i, (n, k) in enumerate(zip(line.notes, moves.choose(row, rng))):
        away, long, his = moves.curves[k][0], n.end - n.start, moves.long[k]
        come = n.pitch - line.notes[i - 1].pitch if i else np.nan
        go = line.notes[i + 1].pitch - n.pitch if i + 1 < len(row) else np.nan
        u = np.arange(-.04 if i else 0, long, .02)
        v = gesture._warp(u, long, his)
        bend = np.interp(np.clip(v * gesture.FINE + gesture.PRE, 0, len(away) - 1), np.arange(len(away)), away)
        bend = gesture._near(bend * gesture._scale(come, moves.come[k], v, 0) * gesture._scale(go, moves.go[k], his - v, 1), v, his - v, come, go)
        out.append(replace(n, bend=tuple((round(float(x), 3), round(float(y), 2)) for x, y in zip(u, bend))))
    return change(line, out)


def _how_hard(line, w, again):
    """A breath is fullest where it starts. By the end of a line the records are 5 to 10 dB down, more in a verse. Little words are 4 to 8 dB under the word they lead to.
    A high note is no louder than the line it is in, and the word that hangs gets nothing extra: the soft voices round him carry it."""
    a, z, out, twice = line.start, line.end, [], _asked_again(line, again)
    for i, n in enumerate(line.notes):
        gone = (n.start - a) / max(z - a, .5)
        h = (.72 + .2 * w.sung) * w.hard * (1 - (.28 - .16 * w.sung) * gone)
        h *= 1.04 if n.lean else .84 + .12 * w.sung
        h *= .85 if _is(line, i, w.drops) else 1
        h *= {0: .85, 1: 1.03}.get(twice.get(i), 1)
        out.append(replace(n, hard=round(float(h), 3)))
    return change(line, out)
