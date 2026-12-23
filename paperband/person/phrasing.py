"""How each word is sung: when it lands, how long it is held, how hard, and where he breathes. What his voice does inside a note is left to the model.

It used to do more: holes in front of the words that matter, a last word dropped, one word left hanging, and a bend drawn for every note, from rules or from the way Josh hums. All of it was read off
records he loves, and all of it was what a listener heard as a machine: "words stopped early", "assembled", "slippery", 2 and 3 out of 10 for a living man where the page's own notes got 4 and a real
person's timing 7. The records' reasons are right (person.md, "Phrasing"). A singer has them, and a list of rules doesn't.

Sung is not belted. Josh, of a chorus an octave up in a big voice: "he starts belting in like astupid opera kind of way", "think accoustic folk". So nobody is asked for more than singing it.

perform(lines, meant)          the page's Lines in, the way he sings them out"""
from dataclasses import dataclass, replace

import numpy as np

from . import change
from .words import group, say, shut


@dataclass(frozen=True)
class Way:
    """What a singer is told about a line. Everything has an answer from the page if it is left out."""
    sung: float | None = None  # 0 he tells it to one person, 1 he sings it out
    hard: float = 1.0
    manner: str = ""  # one of the singer's manners, if he has more than one


def perform(lines, meant=None, seed=1, **how):
    """meant: {("h1", 0): Way(...), "v1": Way(...)}: one line, or a whole section. Lines that a singer would join come back as one. how: spelt=, sounds=."""
    meant, out, sung_before = meant or {}, [], {}
    way = lambda q: meant.get((q.section, q.index)) or meant.get(q.section) or Way()
    open_ = {q.section: _open(lines, q.section) for q in lines}
    lines = [(q, w if w.sung is not None else replace(w, sung=open_[q.section])) for q in lines for w in [way(q)]]
    for i, (line, w) in enumerate(_breaths(lines)):
        words = tuple(n.word.lower() for n in line.notes)
        again = sung_before[words] = sung_before.get(words, -1) + 1
        line = change(line, manner=w.manner or line.manner)
        line = _when(line, w, again, np.random.default_rng([seed, i]))
        out.append(_how_hard(_shuts(_held(line), how), w, again))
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
            out[-1] = change(last, last.notes + line.notes), lw
        else:
            out.append((line, w))
    return out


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


def _held(line, most=.35):
    """One breath is one sound: a word is held until the next word's mouth closes it."""
    return change(line, [replace(n, end=b.start) if b and b.start - n.end < most else n for n, b in zip(line.notes, [*line.notes[1:], None])])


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


def _how_hard(line, w, again):
    """What he leans on. On the records a little word is 4 to 8 dB under the one it leads to, and the end of a line 5 to 10 under its beginning, less where it is sung out. The desk puts this back last (vocal.weigh),
    because everything a finish does to a voice evens it out. A high note is no louder than the line it is in."""
    a, z, out, twice = line.start, line.end, [], _asked_again(line, again)
    inside = {i for b, e in group([n.word for n in line.notes]) for i in range(b + 1, e)}
    for i, n in enumerate(line.notes):
        h = w.hard * (1 - (.28 - .16 * w.sung) * (n.start - a) / max(z - a, .5))
        h *= 1 if n.lean else .74 if i in inside else .62 + .1 * w.sung
        h *= {0: .85}.get(twice.get(i), 1)
        out.append(replace(n, hard=round(float(h), 3)))
    return change(line, out)
