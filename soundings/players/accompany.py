"""Somebody listening while they play. A guitar part made from the chords, the singer's lines and how big the section is; or a part the song already has, played as somebody listening would play it.

    part = accompany.Part(s, page.tune, dict(v1=.35, c1=.8))      how big each section is, 0 to 1; one left out is silent
    ensemble.strum(s, SHAPE, part.strum(), body="wood")           strummed acoustic
    ensemble.pick(s, SHAPE, part.pick(LOW), body="measured")      picked acoustic
    driven.eighths(s, part.eighths(NEAR))                         driving eighths, down strokes
    clean.tapped(s.N, part.answer(notes))                         a line of single notes the song wrote
    Part(..., page=page.strum("strum"))                           the song's own strokes, breathing
    Part(..., but={(bar, beat): None, (bar, beat): {"what": "F"}})  the song has the last word: None is silence, anything else changes that stroke or puts one there
    print(part.why(bar, bars))                                    what was changed, and the reason

Nothing here is random. 180 accompaniments by six guitarists (GuitarSet) and the guitars under singers on seven records say what a part does that a loop does not. It is hardly ever thinner: the hand keeps going
under the singer. But a bar is only the same as the one before it in one bar of six; it is most like the one two before; a third of strokes are one string; two and four are the fullest strokes and one is
often the bass alone; the last stroke comes early in the eighth bar; and the guitar steps up a decibel or two in the second after a line ends and down two or three as the next begins."""
from dataclasses import dataclass, replace

import numpy as np

# One hand's two bars, a question and an answer to it. b the bass string alone, m two or three strings, F all of them, . nothing. A stroke on the beat goes down and one off it comes up.
STRUM = {.5: (("b.mm.mm.", "b.m.mmmm"), ("F.mmFmmm", "bmF.mmmm"), ("F.FmFmFm", "FmF.mmFm")),
         .25: (("b...m...m..mm.m.", "b...m.m...m.m.m."), ("F...m.mFb.m.m.mm", "b.m.F...m.m.m.m."), ("F.m.F.mFF.m.F.mF", "F.m.F.mm.mF.FmFm"))}
EIGHTHS = (("bbmbbbmb", "bbmbbmbb"), ("bbFbbbFb", "bbFbbFbm"), ("FmFmFmFm", "FmFmmFmF"))
ROLL = {.5: (("l.2.3.2.", "l.23..2."), ("l3243.2.", "l324.32."), ("p3243l23", "p324l323")),
        .25: (("l.2.3.2.4.2.3...", "l.2.3.2.4...3..."), ("l.2.3.2.4.2.3.2.", "l.2.3.2.l.2.3.4."), ("p.2.3.2.p.2.3.23", "p.2.3.2.p.234.2."))}



@dataclass(frozen=True)
class Stroke:
    beat: float
    what: str
    hard: float
    open: float = 0.0  # how far the palm is off the strings
    rings: float = 0.0  # beats, when it is left alone; 0 until the next one
    ahead: bool = False  # already the next bar's chord
    down: bool = True
    why: str = ""

    def but(self, why, **k):
        return replace(self, why=f"{self.why}; {why}" if self.why else why, **k)


class Ear:
    """What the guitarist hears of the singer: rows of (seconds, midi, seconds long, ...), as page.tune has them."""

    def __init__(self, tune, hole=.45):
        rows = [r[1] if len(r) == 2 and isinstance(r[0], str) else r for r in tune]
        self.notes = sorted((n[0], n[1], n[2]) for row in rows for n in row)
        self.lines = []  # (from, to): what is sung without room for anybody else
        for t, _, d in self.notes:
            if self.lines and t - self.lines[-1][1] < hole:
                self.lines[-1][1] = max(self.lines[-1][1], t + d)
            else:
                self.lines.append([t, t + d])

    def now(self, t):
        """The note being sung, or None."""
        return next((m for a, m, d in self.notes if a - .03 <= t < a + d), None)

    def under(self, t):
        return any(a - .03 <= t < b - .03 for a, b in self.lines)

    def since(self, t):
        """Seconds since a line ended, while nobody sings."""
        return 1e9 if self.under(t) else min((t - b for _, b in self.lines if b - .03 <= t), default=1e9)

    def until(self, t):
        """Seconds until the next line begins."""
        return min((a - t for a, _ in self.lines if a > t + .01), default=1e9)

    def speaks(self, t, near=.05):
        """Does a syllable start here?"""
        return any(abs(a - t) < near for a, *_ in self.notes)


class Part:
    def __init__(self, s, tune, energy, page=None, but=None, phrase=4):
        self.s, self.ear, self.energy, self.page, self.but, self.phrase = s, Ear(tune, min(.45, .95 * s.U)), energy, page, but or {}, phrase
        self.step = .5 if s.U <= .65 else .25  # what a wrist does five to eight times a second

    # where we are
    def big(self, bar):
        """How big this bar is, 0 to 1, or None where the guitar is not playing. A section may grow: (from, to)."""
        if not 0 <= bar < self.s.total:
            return None
        name, k = self.s.section(bar)[:2]
        e = self.energy.get(name)
        return e if e is None or not np.ndim(e) else e[0] + (e[1] - e[0]) * k / max(1, self.s.form[name][1] - 1)

    def _place(self, bar):
        name, k = self.s.section(bar)[:2]
        n = self.s.form[name][1]
        return k, n, k == n - 1, k % self.phrase == self.phrase - 1

    def bar(self, bar, pages, early=True):
        """This bar as [Stroke]. early: may this hand be on the next chord before the bar is?"""
        e = self.big(bar)
        if e is None:
            return []
        s, ear, step = self.s, self.ear, self.step
        k, n, last, fourth = self._place(bar)
        meter, at = s.meter(bar), lambda q: s.at(bar, q)
        level = 0 if e < .45 else 1 if e < .72 else 2
        if self.page:
            way = {"D": "F", "H": "F", "U": "F", "d": "m", "p": "p", "l": "l"}
            got = [Stroke(q / 4, w if w[0] == "x" or w.isdigit() else way.get(w[0] if w not in way else w, "m"), v / 46 if v > 2 else v, .5, down=w[0] in "DdH") for q, v, w, *_ in self.page(bar) or ()]
        else:
            two = (pages[step] if isinstance(pages, dict) else pages)[level]
            row = (two[k % 2] * 2)[:round(meter / step)]
            got = [Stroke(i * step, c, 0, .15 + .75 * max(0, e - .4) / .6, down=i % 2 == 0) for i, c in enumerate(row) if c != "."]
            back = lambda q: q in (1, 3)
            got = [replace(x, hard=(.5 + .4 * e) * (1.12 if back(x.beat) else 1.04 if x.beat == 0 else .92 if x.beat % 1 == 0 else .76)) for x in got]
            if self.brushed:  # a strum is one big stroke among small ones; with all of them the same size the up strokes were heard as somebody else picking the top strings
                got = [replace(x, hard=x.hard * dict(F=1.05, b=.8, m=.62)[x.what]) for x in got]
        nxt = self.big(bar + 1)
        out = {x.beat: x for x in got}

        def drop(test, why):
            for q in [q for q in out if test(q)]:
                out.pop(q)
                self.said.append((bar, q, "left out", why))

        def hush(test, why):
            if not self.brushed:
                return drop(test, why)
            for q in [q for q in out if test(q) and out[q].what[0] != "x"]:  # a wrist that is strumming keeps going, and barely touches
                out[q] = out[q].but(why, hard=out[q].hard * .6, what="m")
                self.said.append((bar, q, "barely touched", why))

        def change(q, why, **k):
            if q in out:
                out[q] = out[q].but(why, **k)
                self.said.append((bar, q, ", ".join(f"{a} {v:.2g}" if isinstance(v, float) else f"{a} {v}" for a, v in k.items()), why))
        # who is singing: the hand is lighter under words, lighter still as they begin, and steps up into the room they leave
        for q in list(out):
            t = at(q)
            much = 1.08 if k % (2 * self.phrase) >= self.phrase else 1.  # said a second time it is said a little more
            if ear.under(t):
                begun = t - max(a for a, _ in ear.lines if a <= t + .04)
                much *= .7 if begun < 1.2 * s.U else .86
                if self.fingers and out[q].what in "123":  # the fingers step back and the thumb goes on
                    much *= .7
            elif ear.since(t) < 1.5:
                much *= 1.2
            much = min(much, 1.) if self.brushed else much  # an acoustic hit harder than its page splinters ("a hard, almost splintery edge"): it makes room by going down
            out[q] = replace(out[q], hard=out[q].hard * much)
        # a section arrives: the first chord is let ring and the hand comes in after it
        if k == 0 and e >= .3 and 0 in out:
            hold = 1.5 if step == .5 else 1.
            change(0, "the section lands here: struck once and left to ring", what="p" if self.fingers else "F", hard=min(1., out[0].hard * (1. if self.brushed else 1.2)), open=1., rings=hold)
            hush(lambda q: 0 < q < hold - .01, "the first chord is still ringing")
        for a, b in ear.lines:
            # before a line: one stroke is missing, the breath
            if at(0) - .02 <= a < at(meter) + .02:
                before = [q for q in out if 0 < q and at(q) < a - .04 and a - at(q) < 1.05 * step * s.U + .02 and not out[q].rings]
                drop(lambda q: q in before, "a breath before the line starts")
            # after a line: the answer, on the first stroke that is clear of it
            room = min((x - b for x, _ in ear.lines if x > b), default=1e9)
            if at(0) - .02 <= b < at(meter) - .02 and room > (1.5 if self.fingers else .9) * s.U:
                free = [q for q in sorted(out) if b - .05 <= at(q) < b + min(room - .1, 1.2 * s.U)]
                if free:
                    q = next((q for q in free if q % 1), free[0]) if step == .5 else free[0]
                    if not out[q].rings:
                        change(q, "answers the line that just ended", what="t" if self.fingers else "F", hard=min(1., out[q].hard * (1.05 if self.brushed else 1.25)), open=max(.8, out[q].open), rings=1.)
                        hush(lambda x: q < x < q + .99, "lets the answer ring")
        if last and nxt is not None and nxt > e + .12:
            # louder is coming: all down strokes, the palm coming up, no holes
            for q in np.arange(meter - 2, meter - .01, step if step == .5 else .5):
                x = (q - meter + 2) / 2
                out[float(q)] = Stroke(float(q), "F" if q >= meter - 1 else "m", (.55 + .4 * x) * (.75 + .3 * nxt), .3 + .7 * x, why="digs in: the next section is bigger")
                self.said.append((bar, float(q), "down", "digs in: the next section is bigger"))
        elif last or k % 8 == 7:
            q = next((q for q in out if q >= meter - 2 and out[q].rings), None) or max((q for q in out if q <= meter - 1.4 and q % 1 == 0), default=None)  # an answer is a stop too
            if q:
                change(q, "eight bars are over: the hand stops and lets it ring", rings=meter - q, open=1., what="p" if self.fingers else "F")
                drop(lambda x: x > q, "eight bars are over")
        elif fourth:
            hush(lambda q: q >= meter - .51 and not out[q].rings, "half way: the last stroke is left out, so the next bar is a start")
        elif early and nxt is not None and level and k % self.phrase == 1 and s.bars[bar + 1] != s.bars[bar] and not ear.under(at(meter - step)) and ear.until(at(meter - step)) > .8 * s.U:
            q = meter - .5
            out[q] = Stroke(q, "F", .6 + .35 * e, 1., 1.5, True, why="nobody is singing: gets to the next chord early")
            self.said.append((bar, q, "next chord", out[q].why))
        if early and bar and self.big(bar - 1) is not None and self._pushed(bar - 1, pages):
            drop(lambda q: q < 1, "the chord is already ringing")
        for (b, q), k_ in self.but.items():
            if b == bar:
                if k_ is None:
                    out.pop(q, None)
                else:
                    out[q] = replace(out.get(q, Stroke(q, "m", .6, .5, down=round(q / step) % 2 == 0)), **k_, why="the song says so")
        return [out[q] for q in sorted(out)]

    def _pushed(self, bar, pages):
        keep, self.said = self.said, []
        got = any(x.ahead for x in self.bar(bar, pages)) if self._place(bar)[0] % self.phrase == 1 else False
        self.said = keep
        return got

    def bars(self, pages, early=True):
        self.said, self.brushed, self.fingers = [], pages is STRUM, pages is ROLL
        return {b: self.bar(b, pages, early) for b in range(self.s.total)}

    # the four hands
    def strum(self):
        """For ensemble.strum and acoustic.strum(body="wood")."""
        got = self.bars(STRUM, early=False)

        def way(x):
            if x.what[0] == "x":
                return "x"
            if x.what == "b":
                return "b3"  # never the bass string alone: under a pick it was heard as "hollow", beside the strum and not in it
            return ("D" if x.what == "F" else "d") if x.down else "u4" if x.what == "F" else "u3"
        return lambda bar: [(round(x.beat * 4), min(1., x.hard), way(x), 1) for x in got[bar]]

    def pick(self, low=None):
        """For ensemble.pick and acoustic.picked. low: the bass string of each chord, as page.pick takes it."""
        got, low = self.bars(ROLL, early=False), low or {}

        def play(bar):
            l = low.get(self.s.bars[bar], "5")
            return [(round(x.beat * 4), 46 * min(1., x.hard) * (.8 if x.what.isdigit() and not self.page else 1), {"l": l, "t": "21", "p": l + "1", "m": "32", "F": l + "21"}.get(x.what, x.what), 0) for x in got[bar]]
        return play

    def eighths(self, notes, high=None):
        """For driven.eighths. notes: {chord: [low, high]}, two or three to a chord. The big strokes have all of them and the small ones the lowest two;
        never one: the low string picked alone, eight to a bar, was heard as "rubbery and detached"."""
        got = self.bars(EIGHTHS)

        def play(bar):
            out = []
            for x, y in zip(got[bar], [*got[bar][1:], None]):
                chord = notes[self.s.bars[min(self.s.total - 1, bar + x.ahead)]]
                room = (y.beat if y else self.s.meter(bar)) - x.beat
                # on the beat the palm gives a little and the note is left to the next one; off it the note is cut short, and shortest before a chord, when the hand is already on its way up
                on, away = x.beat % 1 == 0, y is not None and y.what != "b" and x.what == "b"
                palm = (.85 * (1 - x.open) + .05) * (.62 if on else .9)
                out.append((x.beat, chord if x.what == "F" else chord[:2], min(1.15, x.hard), palm, x.rings or room * (.98 if on else .5 if away else .75 + .2 * x.open)))
            return out
        return play

    def answer(self, notes, soft=.72):
        """A line of single notes the song wrote, [(seconds, midi, long, hard, ...)], played by somebody who hears her: a breath before a line, only the first of
        the bar under her first words, then light where a syllable starts and up again between them, never on the note she is singing, and in the holes a swell with its top note leaned on. Most notes stay: a
        version that kept only the ones between her words lost to the plain one, because what a listener liked was the two guitars talking to each other."""
        ear, s, out = self.ear, self.s, []
        self.said = []
        tops = {}
        for t, m, *_ in notes:
            if not ear.under(t) and ear.since(t) < 8:
                key = round(t - ear.since(t), 2)
                tops[key] = max(tops.get(key, 0), m)
        for row in sorted(notes, key=lambda r: r[0]):
            t, m, long, v, *rest = row
            bar, beat = s.where(t)
            first, why = abs(beat) < .12 or beat > s.meter(bar) - .12, None
            if self.big(bar) is not None and not first:
                if (sung := ear.now(t)) and abs(sung - m) <= 1:
                    why = "that is the note she is on"
                elif ear.under(t) and t - max(a for a, _ in ear.lines if a <= t + .04) < 2 * s.U:
                    why = "her first words are left alone"
                elif ear.until(t) < .6 * s.U and not ear.under(t):
                    why = "a breath before the line starts"
            if why:
                self.said.append((bar, beat, "left out", why))
                continue
            if ear.under(t):
                v *= soft * (.8 if ear.speaks(t) else 1.12)
            else:
                since, free = ear.since(t), min(ear.since(t) + ear.until(t), 4.)
                if m == tops.get(round(t - since, 2)):
                    v *= 1.35
                    self.said.append((bar, beat, "leaned on", "the top of the answer"))
                else:  # up into the hole and away again before she is back
                    v *= .95 + .3 * float(np.sin(np.pi * np.clip((since + .2) / (free + .2), 0, 1)))
            out.append((t, m, long, v, *rest))
        return out

    def why(self, bar=0, bars=None):
        return "\n".join(f"{self.s.section(b)[0]} {self.s.section(b)[1] + 1}, beat {q + 1:g}: {what}: {why}" for b, q, what, why in self.said if b >= bar and (bars is None or b < bar + bars))
