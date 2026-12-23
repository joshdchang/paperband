"""Somebody sings the song once, and the man who doesn't exist sings it the way they did.

    for lines, takes in tries(paths, about):       everything recorded on the singing page, line by line
    f = Followed(take, lines)      take: takes.Take of a person singing these lines, on the song's clock. lines: the page's, as_written
    f.lines                        the same words and notes, landing when theirs did, held as long, bending as they bent. For engine.takes
    f.carry(y, start)              what the engine sang, as loud and as hard from moment to moment as they were

What is taken is how it was done: when, how long, the way a note moves, how strong, how bright. None of the person's sound is in the result, and their recording is only read here.
The model is good at words and has nobody to sing them to. A person has, and a phone in a bedroom is enough to hear it."""
from dataclasses import dataclass, replace

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfiltfilt

from .. import SR
from . import change
from .engine import before
from .takes import hear, loud, pitch
from .words import say

GRID = 200


def _filled(p):
    ok = np.isfinite(p)
    return np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok]) if ok.sum() > 1 else np.zeros(len(p))


def _power(y, a, b, smooth):
    x = sosfiltfilt(butter(3, [a, b], fs=SR, btype="bandpass", output="sos"), y)
    n = SR // GRID
    return 10 * np.log10(gaussian_filter1d((x[: len(x) // n * n].reshape(-1, n) ** 2).mean(1), smooth * GRID) + 1e-12)


@dataclass
class Followed:
    take: object
    page: list
    true: float = .8  # how much of a note that is off is put right. The way into it, the shake and the fall stay
    tune: str = "page"  # "his": where they plainly sang another note of the scale, that is the note now
    late: float | None = None  # seconds a phone adds. Left out, it is the middle of how late every word is, less the .015 that a person is
    say: object = print
    how: dict | None = None  # spelt=, sounds=, as the engine gets them

    def __post_init__(self):
        self.how = self.how or {}
        self.heard = hear(self.take, self.page)
        p, e = pitch(self.take.y), loud(self.take.y, 5)
        size = min(len(p), len(e))
        p, e = p[:size], e[:size]
        self.p, self.e = p, e
        said, k = self.heard.said, 0
        vowels = []
        for line in self.page:
            for n, q in zip(line.notes, say([n.word for n in line.notes], [n.lean for n in line.notes], **self.how)):
                vowels.append(said[k].start + before(q.onset))
                k += 1
        off = np.array([v - s.note.start for v, s in zip(vowels, said)])
        sure = np.array([s.clear > .02 for s in said])
        self.sure = float(sure.mean())
        self.late = float(np.median(off[sure] if sure.sum() > 3 else off)) - .015 if self.late is None else self.late
        self.first = float(np.median([q.start - q.note.start for q in said])) - self.late  # where a reader puts the start of a word against where the vowel is
        own = np.where(sure & (np.abs(off - self.late) < .4), off - self.late, .015)  # a word nobody could find lands where the page has it
        clock = self.take.start - self.late + np.arange(len(p)) / GRID
        at = [clock[(clock >= s.note.start) & (clock < s.note.end)] for s in said]
        gaps = [np.nanmedian(p[np.searchsorted(clock, a[0]): np.searchsorted(clock, a[-1])]) - s.note.pitch for a, s in zip(at, said) if len(a) > 8 and np.isfinite(p[np.searchsorted(clock, a[0]): np.searchsorted(clock, a[-1])]).any()]
        self.octave = 12 * round(float(np.median(gaps)) / 12) if gaps else 0
        self.clock, full = clock, _filled(p) - self.octave
        full = gaussian_filter1d(full, 2)
        out, k, self.moved = [], 0, []
        for line in self.page:
            notes = []
            for i, n in enumerate(line.notes):
                start = n.start + own[k]
                nxt = line.notes[i + 1].start + own[k + 1] if i + 1 < len(line.notes) else None
                end = max(start + .09, said[k].end - self.late if sure[k] else n.end + own[k])
                if nxt is None:  # a last word goes on for as long as there is a voice, whatever the reader makes of it
                    j = np.searchsorted(clock, start + .08)
                    while j < len(p) - 6 and np.isfinite(p[j:j + 6]).any() and clock[j] < n.end + .8:
                        j += 1
                    end = max(end, clock[min(j, len(p) - 1)])
                else:
                    end = nxt if nxt - end < .08 else min(end, nxt)
                t = np.arange(-.06 if i else 0, end - start, .015)
                v = np.interp(start + t, clock, full)
                body = np.interp(start + np.arange(min(.06, .3 * (end - start)), end - start, .01), clock, full)
                d = float(np.median(body)) - n.pitch
                note = n.pitch
                if abs(d) > 1.4:
                    self.moved.append((line.section, n.word, round(d, 1)))
                    if self.tune == "his":
                        note += round(d)
                b = v - n.pitch - self.true * d if self.tune == "page" else v - note - self.true * (d - round(d) if abs(d) > 1.4 else d)
                b = np.clip(b, -4, 4)
                notes.append(replace(n, start=float(start), end=float(end), pitch=note, bend=tuple((round(float(x), 3), round(float(y), 2)) for x, y in zip(t, b))))
                k += 1
            out.append(change(line, notes))
        self.lines = out
        self.say(f"found {self.sure:.0%} of the words; {1000 * self.late:.0f} ms late, taken out; {self.octave:+d} semitones to where he sings" + (f"; other notes than the page's: {self.moved}" if self.moved else ""))

    def carry(self, y, start, much=.85, bright=.6):
        """The strength of every moment, and how hard the voice is pushed, which is heard as brightness and not as volume."""
        n = len(y) // (SR // GRID)
        t = start + np.arange(n) / GRID
        ours, on = gaussian_filter1d(loud(y, 5)[:n].astype(float), 6), np.isfinite(pitch(y))[:n]
        n = min(n, len(ours), len(on))
        t, ours, on = t[:n], ours[:n], on[:n]
        has = np.isfinite(self.p).astype(float)
        their = np.interp(t, self.clock, gaussian_filter1d(self.e.astype(float), 6))
        both = on & (np.interp(t, self.clock, has, 0, 0) > .9)
        if both.sum() < 40:
            return y
        up = lambda g: np.interp(np.arange(len(y)), np.arange(n) * (SR // GRID) + SR // GRID / 2, g)
        gain = np.where(both, (their - np.median(their[both])) - (ours - np.median(ours[both])), np.nan)
        gain = gaussian_filter1d(np.clip(much * _filled(gain), -16, 9), 5)
        x = self.take.y
        ring = lambda z: _power(z, 1800, 5000, .03) - _power(z, 120, 1000, .03)
        theirs = ring(x)
        size = min(len(theirs), len(self.clock))
        a, b = ring(y)[:n], np.interp(t, self.clock[:size], theirs[:size])
        edge = np.where(both, (b - np.median(b[both])) - (a - np.median(a[both])), np.nan)
        edge = gaussian_filter1d(np.clip(bright * _filled(edge), -8, 8), 8)
        hi = sosfiltfilt(butter(2, 1700, fs=SR, btype="highpass", output="sos"), y)
        return ((y + hi * (10 ** (up(edge) / 20) - 1)) * 10 ** (up(gain) / 20)).astype("f")


def lines_of(about, down=12):
    """The lines of a song on the singing page, as the engine and the reader want them, an octave under where the guide hums unless told otherwise."""
    from . import as_written
    return as_written([(part, [(t, m, d, w.strip("-,.").lower().replace("i'", "I'"), d > .35) for t, m, d, w in row]) for part, some in about["parts"] for u in some for row in u["lines"]], down)


def tries(paths, about, up=0, page=None):
    """What came from the singing page (page/sing.html), which has him sing a line several times and says when each try began: [(the page's lines, [Take, ...]), ...] in the song's order.
    about: the song in loops.json. up: which key, in semitones over the song's own; what was sung in another is left out. page: the lines wanted, if not all of them."""
    import json
    from pathlib import Path

    from .clicks import mended
    from .takes import Take
    page = page or lines_of(about, 12 - up)
    units, found = [u for _, some in about["parts"] for u in some], {}
    for path in map(Path, sorted(paths, key=str)):
        note = json.loads(path.with_suffix(".json").read_text())
        if note.get("up", 0) != up:
            continue
        u = units[note["unit"]]
        lines = [l for l in page if u["lines"][0][0][0] - .05 <= l.notes[0].start <= u["lines"][-1][0][0] + .05]
        whole = mended(Take.read(path, 0).y)
        for i, (at, where, long) in enumerate(note["turns"]):  # what he sings on the song's clock arrives late by what the phone adds; Followed finds the rest
            a, z = round((at + note["late"]) * SR), round((at + note["late"] + long + (.8 if note["late"] < .3 else .3)) * SR)  # a last word arrives late too, and is still his
            if lines and np.abs(whole[a:z]).max(initial=0) > .003:
                found.setdefault(note["unit"], (lines, []))[1].append(Take(f"{path.stem}-{i + 1}", whole[a:z], where))
    return [found[k] for k in sorted(found)]
