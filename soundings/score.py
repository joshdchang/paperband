"""Bars and beats to seconds, and back. A Score knows the form, the chords and the words; it knows nothing about sound."""
import numpy as np


from . import SR
from .voice import mouth


def L(*row):
    """One breath: (beat, midi, "syl"), ..., and last the beat where she lets go.

    CAPITALS are leaned on, small letters are said lightly, "~" carries the last vowel on to a new note.
    Beats count from the start of the section and may be negative (a pickup)."""
    return row


def moved(beats, row):
    """The same line later (or earlier)."""
    return tuple((q[0] + beats, *q[1:]) if isinstance(q, tuple) else q + beats for q in row)


class Score:
    def __init__(self, bpm, form, bars, chords, meter=4, lead=.4, tail=2.5, swing=0.0, pace=None):
        """form: [(section, bars)]. bars: one chord name per bar. chords: name -> (bass midi, [chord tones, low to high]).
        meter: beats in a bar, one number (3) or {section: beats} for a song that changes, where sections left out are in 4. Beats may be a round, [4, 4, 5], which starts again with each section.
        swing: 0 straight, .33 full triplet swing. pace: {section: speed}, .5 is half speed, and
        (1, .5) slows down through the section, a step each bar (give it short bars, meter 2, to hear a slope and not stairs). [1, 1, .9, .8] says it bar by bar. lead, tail: seconds before the first bar and after the last."""
        self.bpm, self.U, self.lead, self.swing, self.chords, self.bars = bpm, 60 / bpm, lead, swing, chords, bars
        self.form, first = {}, 0
        for name, n in form:
            assert name not in self.form, f"section names must differ: {name}"
            self.form[name] = (first, n)
            first += n
        self.total = first
        assert len(bars) == first, f"{len(bars)} chords for {first} bars"
        assert not (gone := {b for b in bars if b not in chords}), f"no notes given for {gone}"
        names = [self.section(b)[0] for b in range(first)]
        for given in (pace or {}, meter if isinstance(meter, dict) else {}):
            assert not (odd := set(given) - set(self.form)), f"no such section: {odd}"
        of = [meter.get(k, 4) if isinstance(meter, dict) else meter for k in names]
        self._m = [m if not isinstance(m, (list, tuple)) else m[self.section(b)[1] % len(m)] for b, m in enumerate(of)]  # beats in each bar
        self._b = np.concatenate([[0], np.cumsum(self._m)])  # beats before each bar
        def speed(b):
            k, i = self.section(b)
            v = (pace or {}).get(k, 1)
            if isinstance(v, list):
                return v[min(i, len(v) - 1)]
            return v if not isinstance(v, tuple) else v[0] * (v[1] / v[0]) ** ((i + .5) / self.form[k][1])
        long = [m * self.U / speed(b) for b, m in enumerate(self._m)]
        self._t = np.concatenate([[lead], lead + np.cumsum(long)])
        self.N = round((self._t[-1] + tail) * SR)

    # where things are
    def S(self, name, bar=0):
        return self.form[name][0] + bar

    def section(self, bar):
        return next(((k, bar - a) for k, (a, n) in self.form.items() if a <= bar < a + n), ("end", 0))

    def meter(self, bar):
        """Beats in this bar."""
        return self._m[max(0, min(self.total - 1, bar))]

    def at(self, bar, beat=0.0):
        """Seconds. The only clock in the song: everybody asks this."""
        whole = np.floor(beat + 1e-9)
        part = beat - whole
        if self.swing and part > 1e-6:
            part = part * (1 + self.swing) if part <= .5 else (1 + self.swing) / 2 + (part - .5) * (1 - self.swing)
        n = self.total
        x = (bar * self._m[0] if bar < 0 else self._b[-1] + (bar - n) * self._m[-1] if bar > n else self._b[int(bar)] + bar % 1 * self.meter(int(bar))) + whole + part
        i = int(np.clip(np.searchsorted(self._b, x + 1e-9) - 1, 0, self.total - 1))
        return float(self._t[i] + (x - self._b[i]) / self._m[i] * (self._t[i + 1] - self._t[i]))

    def long(self, bar, beat, beats):
        """How many seconds something lasts that starts there and lasts that many beats."""
        return self.at(bar, beat + beats) - self.at(bar, beat)

    def where(self, t):
        """(bar, beat) of a time in seconds."""
        i = int(np.clip(np.searchsorted(self._t, t + 1e-6) - 1, 0, self.total - 1))
        return i, (t - self._t[i]) / (self._t[i + 1] - self._t[i]) * self._m[i]

    def edges(self, name):
        a, n = self.form[name]
        return self.at(a), self.at(a + n)

    # what is underneath
    def chord(self, bar):
        return self.chords[self.bars[max(0, min(self.total - 1, bar))]]

    def tones(self, bar):
        low, mid = self.chord(bar)
        return {low % 12, *(m % 12 for m in mid)}

    def above(self, midi, t, need=3):
        """The next chord note at least a third over the tune: the harmony that never rubs."""
        have = self.tones(self.where(t + .1)[0])
        return next(midi + d for d in range(need, 13) if (midi + d) % 12 in have)

    # what is sung
    def tune(self, how):
        """how: {section: [lines]} -> [(section, [(seconds, midi, seconds long, syllable, stress 0 or 2)])] in the order sung."""
        out = []
        for name, rows in how.items():
            b = self.S(name)
            for *row, stop in rows:
                line = []
                for (q, p, w), end in zip(row, [*(r[0] for r in row[1:]), stop]):
                    bare = mouth.word(w)
                    lean = 2 if w.strip(".,!?").isupper() and bare not in ("i", "a", "o") else 0
                    line.append((self.at(b, q), p, self.at(b, end) - self.at(b, q), w, lean))
                out.append((name, line))
        return sorted(out, key=lambda r: r[1][0][0])


class Leaning(Score):
    """A score whose bars may change chord inside, ("Eb/G", 2, "Fm9"), and whose in-between sixteenths can come a little late.

    drag: how late, in beats; only at(bar, beat, True) hears it. bars keeps the first chord of each bar, for everything that wants one."""
    def __init__(self, bpm, form, bars, chords, drag=0.0, tail=2.5, **how):
        super().__init__(bpm, form, [b if isinstance(b, str) else b[0] for b in bars], chords, tail=tail, **how)
        self.changes, self.drag = bars, drag
        self.N = round((self.at(self.total) + tail) * SR)

    def at(self, bar, beat=0.0, late=False):
        t = self.lead + (bar * 4 + beat) * self.U
        return t + self.drag * self.U if late and round(beat * 4) % 2 else t

    def inside(self, bar):
        """[(beat, chord name, beats)] for one bar."""
        c = self.changes[bar]
        return [(0, c, 4)] if isinstance(c, str) else [(0, c[0], c[1]), (c[1], c[2], 4 - c[1])]

    def chord_at(self, bar, beat=0.0):
        return self.chords[[n for b, n, _ in self.inside(bar) if b <= beat + .01][-1]]

    def under(self, t):
        """The chord sounding at a time in seconds."""
        q = max(0, (t - self.lead) / self.U)
        return self.chord_at(min(self.total - 1, int(q // 4)), q % 4)

    def above(self, midi, t, need=3):
        low, mid = self.under(t + .2)
        have = {low % 12, *(m % 12 for m in mid)}
        return next(midi + d for d in range(need, 13) if (midi + d) % 12 in have)
