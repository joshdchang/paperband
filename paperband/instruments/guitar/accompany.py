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


class Bar:
    """One bar while it is being made up: the strokes that are on the page, and then what listening does to them, one reason after another. Whatever is changed is said in part.said."""

    def __init__(self, part, bar):
        self.part, self.bar, self.s, self.ear, self.step = part, bar, part.s, part.ear, part.step
        self.big, self.next = part.big(bar), part.big(bar + 1)
        self.k, self.last, self.fourth = part.place(bar)
        self.meter, self.brushed, self.fingers = self.s.meter(bar), part.brushed, part.fingers
        self.out = {}  # {beat: Stroke}

    def played(self, pages, early):
        self.out = {x.beat: x for x in (self.given() if self.part.page else self.made_up(pages))}
        self.under_her()
        self.lands()
        for a, b in self.ear.lines:
            self.breath(a)
            self.answers(a, b)
        self.ends(early)
        if early and self.bar and self.part.big(self.bar - 1) is not None and self.part.pushed(self.bar - 1, pages):
            self.drop(lambda q: q < 1, "the chord is already ringing")
        self.the_songs_word()
        return [self.out[q] for q in sorted(self.out)]

    def at(self, q):
        return self.s.at(self.bar, q)

    # what can be done to a stroke
    def say(self, q, what, why):
        self.part.said.append((self.bar, q, what, why))

    def drop(self, test, why):
        for q in [q for q in self.out if test(q)]:
            self.out.pop(q)
            self.say(q, "left out", why)

    def hush(self, test, why):
        if not self.brushed:
            return self.drop(test, why)
        for q in [q for q in self.out if test(q) and self.out[q].what[0] != "x"]:  # a wrist that is strumming keeps going, and barely touches
            self.out[q] = self.out[q].but(why, hard=self.out[q].hard * .6, what="m")
            self.say(q, "barely touched", why)

    def change(self, q, why, **k):
        self.out[q] = self.out[q].but(why, **k)
        self.say(q, ", ".join(f"{a} {v:.2g}" if isinstance(v, float) else f"{a} {v}" for a, v in k.items()), why)

    # where the strokes come from
    def given(self):
        """The song's own."""
        way = {"D": "F", "H": "F", "U": "F", "d": "m", "p": "p", "l": "l"}
        return [Stroke(q / 4, w if w[0] == "x" or w.isdigit() else way.get(w[0] if w not in way else w, "m"), v / 46 if v > 2 else v, .5, down=w[0] in "DdH") for q, v, w, *_ in self.part.page(self.bar) or ()]

    def made_up(self, pages):
        """One hand's two bars, as full as this bar is big."""
        e, step = self.big, self.step
        two = (pages[step] if isinstance(pages, dict) else pages)[0 if e < .45 else 1 if e < .72 else 2]
        got = []
        for i, what in enumerate((two[self.k % 2] * 2)[:round(self.meter / step)]):
            if what == ".":
                continue
            q = i * step
            hard = (.5 + .4 * e) * (1.12 if q in (1, 3) else 1.04 if q == 0 else .92 if q % 1 == 0 else .76)
            if self.brushed:  # a strum is one big stroke among small ones; with all of them the same size the up strokes were heard as somebody else picking the top strings
                hard = hard * dict(F=1.05, b=.8, m=.62)[what]
            got.append(Stroke(q, what, hard, .15 + .75 * max(0, e - .4) / .6, down=i % 2 == 0))
        return got

    # what listening does to them
    def under_her(self):
        """The hand is lighter under words, lighter still as they begin, and steps up into the room they leave."""
        for q, x in self.out.items():
            t = self.at(q)
            much = 1.08 if self.k % (2 * self.part.phrase) >= self.part.phrase else 1.  # said a second time it is said a little more
            if self.ear.under(t):
                begun = t - max(a for a, _ in self.ear.lines if a <= t + .04)
                much *= .7 if begun < 1.2 * self.s.U else .86
                if self.fingers and x.what in "123":  # the fingers step back and the thumb goes on
                    much *= .7
            elif self.ear.since(t) < 1.5:
                much *= 1.2
            much = min(much, 1.) if self.brushed else much  # an acoustic hit harder than its page splinters ("a hard, almost splintery edge"): it makes room by going down
            self.out[q] = replace(x, hard=x.hard * much)

    def lands(self):
        """A section arrives: the first chord is let ring and the hand comes in after it."""
        if self.k == 0 and self.big >= .3 and 0 in self.out:
            hold = 1.5 if self.step == .5 else 1.
            self.change(0, "the section lands here: struck once and left to ring", what="p" if self.fingers else "F", hard=min(1., self.out[0].hard * (1. if self.brushed else 1.2)), open=1., rings=hold)
            self.hush(lambda q: 0 < q < hold - .01, "the first chord is still ringing")

    def breath(self, a):
        """Before a line that starts at a: one stroke is missing."""
        if self.at(0) - .02 <= a < self.at(self.meter) + .02:
            before = [q for q in self.out if 0 < q and self.at(q) < a - .04 and a - self.at(q) < 1.05 * self.step * self.s.U + .02 and not self.out[q].rings]
            self.drop(lambda q: q in before, "a breath before the line starts")

    def answers(self, a, b):
        """After a line that ends at b: the answer, on the first stroke that is clear of it."""
        room = min((x - b for x, _ in self.ear.lines if x > b), default=1e9)
        if not (self.at(0) - .02 <= b < self.at(self.meter) - .02 and room > (1.5 if self.fingers else .9) * self.s.U):
            return
        free = [q for q in sorted(self.out) if b - .05 <= self.at(q) < b + min(room - .1, 1.2 * self.s.U)]
        q = next((q for q in free if q % 1 or self.step != .5), free[0] if free else None)
        if q is not None and not self.out[q].rings:
            x = self.out[q]
            self.change(q, "answers the line that just ended", what="t" if self.fingers else "F", hard=min(1., x.hard * (1.05 if self.brushed else 1.25)), open=max(.8, x.open), rings=1.)
            self.hush(lambda other: q < other < q + .99, "lets the answer ring")

    def ends(self, early):
        """How this bar leads into the next one."""
        s, ear, out, meter, nxt = self.s, self.ear, self.out, self.meter, self.next
        if self.last and nxt is not None and nxt > self.big + .12:  # louder is coming: all down strokes, the palm coming up, no holes
            why = "digs in: the next section is bigger"
            for q in np.arange(meter - 2, meter - .01, max(self.step, .5)):
                x = (q - meter + 2) / 2
                out[float(q)] = Stroke(float(q), "F" if q >= meter - 1 else "m", (.55 + .4 * x) * (.75 + .3 * nxt), .3 + .7 * x, why=why)
                self.say(float(q), "down", why)
        elif self.last or self.k % 8 == 7:
            q = next((q for q in out if q >= meter - 2 and out[q].rings), None) or max((q for q in out if q <= meter - 1.4 and q % 1 == 0), default=None)  # an answer is a stop too
            if q:
                self.change(q, "eight bars are over: the hand stops and lets it ring", rings=meter - q, open=1., what="p" if self.fingers else "F")
                self.drop(lambda x: x > q, "eight bars are over")
        elif self.fourth:
            self.hush(lambda q: q >= meter - .51 and not out[q].rings, "half way: the last stroke is left out, so the next bar is a start")
        elif early and nxt is not None and self.big >= .45 and self.k % self.part.phrase == 1 and s.bars[self.bar + 1] != s.bars[self.bar]:
            t = self.at(meter - self.step)
            if not ear.under(t) and ear.until(t) > .8 * s.U:
                q, why = meter - .5, "nobody is singing: gets to the next chord early"
                out[q] = Stroke(q, "F", .6 + .35 * self.big, 1., 1.5, True, why=why)
                self.say(q, "next chord", why)

    def the_songs_word(self):
        """It is the last one."""
        for (b, q), told in self.part.but.items():
            if b == self.bar and told is None:
                self.out.pop(q, None)
            elif b == self.bar:
                self.out[q] = replace(self.out.get(q, Stroke(q, "m", .6, .5, down=round(q / self.step) % 2 == 0)), **told, why="the song says so")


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

    def place(self, bar):
        """(how far into its section, is it the last bar of it, is it the last of a phrase)"""
        name, k = self.s.section(bar)[:2]
        return k, k == self.s.form[name][1] - 1, k % self.phrase == self.phrase - 1

    def bar(self, bar, pages, early=True):
        """This bar as [Stroke]. early: may this hand be on the next chord before the bar is?"""
        return [] if self.big(bar) is None else Bar(self, bar).played(pages, early)

    def pushed(self, bar, pages):
        """Does the hand get to the next chord before this bar is over?"""
        keep, self.said = self.said, []
        got = any(x.ahead for x in self.bar(bar, pages)) if self.place(bar)[0] % self.phrase == 1 else False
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
