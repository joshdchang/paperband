"""One page for a whole song: her words and her tune on top, every player under them, all in the same columns. What is written here is what plays.

It exists because parts written one player at a time never knew what she was singing, or each other. Five of them once came in on a bar line in the middle of a line about
lights going out one by one. On a page you see that before you hear it, and you write a phrase, not a player.

    bpm 148
    key Bb
    form v1 8, hook 8

    == hook 1-2
    chords   Ebmaj7          |Bb
    sing     3---2-1-5-------|--......3-2-1-3-      one character is a sixteenth: a note, - holds it, . is nothing
    words    SAY it a GAIN<            WA- ter's GET ting
    kick     9.....6...6.6...|9.....6...6.5...      1 to 9: how hard
    strum    D...d.u.D...d.u.|%                     % the bar before again; %2 the one before that
    cello    ........5-------|3-------1-------
    cello!   ........4       |                      how hard, over the notes that need it said
    strum~   0|-3                                   dB for that player in that bar, on top of the mix
    crowd    ................|........5-3-5-3-      anybody else who sings
    crowd:   a GAIN a GAIN                          what they sing
    == hook 3-4 like hook 1-2                       the same page again, except the rows written here; "chime off" takes a player out

Notes are steps of the key, 1 to 7: ' an octave up, , an octave down, # and b as usual, written after the note. They may sit on the dashes: 5'-- is as long as 5---.
A bar may also be written in 8 or 4 characters when nothing happens faster than that. "beats 4 4 5" at the top makes bars of those lengths in turn, four, two or one characters a beat; "middle 65" says which midi note her 1 is. Rows starting with # are remarks.
A rest of an eighth or more is a breath. A "/" among the words is a breath with no rest."""
import re
from dataclasses import dataclass

from .made import seen
from .score import Score
from .voice.mouth import SAID, word

STEPS = (0, 2, 4, 5, 7, 9, 11)
TONIC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
SMALL = {"clap": "clap_group", "dry": "clap_dry", "shaker": "shaker", "tamb": "tambourine", "low": "snare_low", "snap": "snap", "rim": "rim", "foot": "kick"}  # on the small kit; every other drum is on the big one
BIG = "kick snare crack edge hat hat_loose hat_half hat_open crash crash2 ride bell wash tom1 tom2 floor".split()
NOT_PLAYERS = {"chords", "sing", "words"}
HARD = dict(x=.6, X=.92, o=.3)


def need(ok, why):
    """A mistake on the page is told in one line, not as a crash."""
    if not ok:
        raise SystemExit(why())


@dataclass
class Event:
    bar: int
    beat: float
    what: str
    mods: str
    beats: float
    hard: float | None = None  # what the row under it says, 0-1


class Rows(dict):
    """{(row, bar): its characters}, and it says which rows somebody reads."""

    def get(self, at, other=None):
        seen("row", at[0])
        return super().get(at, other)

    def __getitem__(self, at):
        seen("row", at[0])
        return super().__getitem__(at)

    def __contains__(self, at):
        seen("row", at[0])
        return super().__contains__(at)

    def __iter__(self):
        seen("row", "*")
        return super().__iter__()

    def items(self):
        seen("row", "*")
        return super().items()

    def keys(self):
        seen("row", "*")
        return super().keys()


def blocks_of(path):
    """What is written, before anybody asks what it means: {what the top says}, [(title, line number, [(row, what is in it, line number)])]."""
    head, blocks = {}, []
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        row = raw.rstrip()
        if not row or row.lstrip().startswith("#"):
            continue
        if row.startswith("=="):
            blocks.append((row[2:].strip(), n, []))
        elif blocks:
            name, _, cells = row.partition(" ")
            blocks[-1][2].append((name, cells.strip(), n))
        else:
            k, _, v = row.strip().partition(" ")
            head[k] = head[k] + " " + v if k in head else v
    return head, blocks


def in_columns(name):
    """Whether a row is written in columns, a character for a moment. Chords and dB are a word a bar."""
    return name != "chords" and not name.endswith("~")


class Sheet:
    def __init__(self, path, chords, lead=.3, tail=5.0, middle=None, **how):
        """chords: name -> (bass midi, [chord tones]). middle: the midi note that 1 is when she sings it."""
        self.path = path
        head, blocks = blocks_of(path)
        self.key, self.uneven = head["key"].strip(), "beats" in head
        self.sizes = sorted({4, 8, 12, 16, 24, 32} | {int(q) * k for q in head.get("beats", "4").split() for k in (1, 2, 4)})  # how many characters a bar may be
        self.tonic = TONIC[self.key[0]] + self.key.count("#") - self.key[1:].count("b")
        middle = middle if middle is not None else int(head["middle"]) if "middle" in head else None
        self.middle = middle if middle is not None else 48 + self.tonic + (12 if self.tonic < 4 else 0)
        self.form = [(k, int(v)) for k, v in (q.split() for q in head["form"].split(","))]
        self.total, self.first, self.cells, self.others = 0, {}, Rows(), {}
        for k, v in self.form:
            self.first[k], self.total = self.total, self.total + v
        self.blocks, words = [], []
        for title, n, rows in blocks:
            here, _, like = title.partition(" like ")
            bars = self.where(here, n)
            self.blocks.append((title, bars))
            said = self.copy(bars, self.where(like, n), rows, words, n) if like else None
            for name, text, m in rows:
                if name == "words":
                    said = text
                elif name.endswith(":"):
                    self.others.setdefault(name[:-1], []).append((bars, text, m))
                elif text == "off":
                    [self.cells.pop((name + q, b), None) for b in bars for q in ("", "!", "~")]
                    said = None if name == "sing" else said
                else:
                    self.fill(name, text, bars, here, m)
            if said is not None and (like or any(k == "sing" and c for k, c, _ in rows)):
                words.append((bars, said, n))
        bars = [self.cells.get(("chords", b)) for b in range(self.total)]
        need(all(bars), lambda: f"no chord for bar {next(self.name(b) for b in range(self.total) if not bars[b])}")
        need(not (gone := [b for b in range(self.total) if bars[b] not in chords]), lambda: f"{path.name}: {self.name(gone[0])} is {bars[gone[0]]!r}, and song/score.py has no chord of that name")
        if "beats" in head:
            how["meter"] = [int(q) for q in head["beats"].split()]
        self.score = Score(float(head["bpm"]), self.form, bars, chords, lead=lead, tail=tail, **how)
        self._tune, self._said = self._sung(words)

    # writing the page down
    def where(self, text, n):
        """The bars that "hook 3-4" is, counted from the start of the song."""
        m, length = re.fullmatch(r"(.+?)\s+(\d+)(?:-(\d+))?", text.strip()), dict(self.form)
        need(m and m[1] in length, lambda: f"{self.path.name}:{n}: '== {text}' should be a section and its bars; there is {', '.join(length)}")
        a, z = int(m[2]), int(m[3] or m[2])
        need(1 <= a <= z <= length[m[1]], lambda: f"{self.path.name}:{n}: {m[1]} has {length[m[1]]} bars")
        return [self.first[m[1]] + b - 1 for b in range(a, z + 1)]

    def copy(self, bars, old, rows, words, n):
        """"like": everything that was in the old bars, round and round if there are more new ones, and what everybody but the players of these rows sang there. Returns her words."""
        for name in {k for k, _ in self.cells}:
            for i, b in enumerate(bars):
                if (name, old[i % len(old)]) in self.cells:
                    self.cells[name, b] = self.cells[name, old[i % len(old)]]
        last = lambda sung: next((w for b, w, _ in reversed(sung) if b[0] == old[0]), None)
        mine = {name[:-1] for name, *_ in rows if name.endswith(":")} | {name for name, text, _ in rows if text == "off"}
        for who, sung in self.others.items():
            if who not in mine and (said := last(sung)) is not None:
                sung.append((bars, said, n))
        return last(words)

    def fill(self, name, text, bars, here, m):
        """One row into its bars. here: what the page calls them. m: the line it is on."""
        cells = [c.rstrip() if in_columns(name) else c.strip() for c in text.split("|")]
        if cells and not cells[-1] and len(cells) > len(bars):
            cells.pop()
        need(len(cells) <= len(bars), lambda: f"{self.path.name}:{m}: {name} has {len(cells)} bars where {here} has {len(bars)}")
        for i, (bar, c) in enumerate(zip(bars, cells), 1):
            if c.startswith("%"):
                c = self.cells.get((name, bar - int(c[1:] or 1)), "")
            if c and in_columns(name) and len(c) not in self.sizes:
                need(name.endswith("!") and len(c) <= self.sizes[-1], lambda: f"{self.path.name}:{m}: bar {i} of {name} in {here} is {len(c)} characters, not 16, 8 or 4: {c!r}")
                under = len(self.cells.get((name[:-1], bar), "")) or 16  # how hard: always in the columns of the notes above it, however short the row was left
                c = c.ljust(under if len(c) <= under else next(w for w in self.sizes if len(c) <= w))
            self.cells[name, bar] = c

    def name(self, bar):
        k = max((k for k in self.first if self.first[k] <= bar), key=lambda k: self.first[k])
        return f"{k} {bar - self.first[k] + 1}"

    # reading the page. What is read is noted, so that a player is only asked to play again when one of its own rows has changed (made.py)
    asked_for = True

    def row(self, name):
        """Every character of one row, for telling whether it has changed. The words and the tune are one."""
        if name == "sing":
            return repr((self._tune, self._said))
        if name == "others":
            return repr(self.others)
        return repr(sorted((bar, c) for (k, bar), c in dict.items(self.cells) if name in (k, "*")))

    @property
    def tune(self):
        seen("row", "sing")
        return self._tune

    @property
    def said(self):
        seen("row", "sing")
        return self._said

    def beats(self, bar):
        return self.score.meter(bar) if self.uneven else 4

    def events(self, name):
        """Everything one row says, in order. A note held over the bar line is one event."""
        out, now = [], None
        for bar in range(self.total):
            c = self.cells.get((name, bar), "")
            if not c:
                now = None
                continue
            hard, step = self.cells.get((name + "!", bar), "").ljust(len(c)), self.beats(bar) / len(c)
            for i, ch in enumerate(c):
                if ch in "-',#b" and (ch != "b" or now):
                    if now:
                        now.beats += step
                        now.mods += ch if ch != "-" else ""
                elif ch in ". ":
                    now = None
                else:
                    v = hard[i * len(hard) // len(c)]
                    now = Event(bar, i * step, ch, "", step, None if v in ". " else HARD.get(v) or int(v) / 9)
                    out.append(now)
        return out

    def by_bar(self, name):
        out = {}
        for e in self.events(name):
            out.setdefault(e.bar, []).append(e)
        return out

    def pitch(self, e, one):
        """A step of the key as a midi note; one is the midi note of 1."""
        return one + STEPS[int(e.what) - 1] + 12 * (e.mods.count("'") - e.mods.count(",")) + e.mods.count("#") - e.mods.count("b")

    def players(self):
        out = []
        for k, _ in self.cells:
            k = k.rstrip("!~")
            if k not in NOT_PLAYERS and k not in out:
                out.append(k)
        return out

    # what each kind of player in ensemble.py wants to be handed
    def drums(self, turned=1.0):
        rows = {k: self.by_bar(k) for k in (*BIG, *SMALL) if any((k, b) in self.cells for b in range(self.total))}

        def play(bar, H, X):
            for k, got in rows.items():
                for e in got.get(bar, ()):
                    v = (HARD.get(e.what) or int(e.what) / 9) * turned
                    (X if k in SMALL else H)(e.beat, SMALL.get(k, k), v)
        return play

    def notes(self, name, one, hard=.6):
        """[(bar, beat, midi, beats, how hard)] from a row and any rows called name.2, name.3."""
        rows = [k for k in self.players() if k == name or re.fullmatch(re.escape(name) + r"\.\d", k)]
        return sorted((e.bar, e.beat, self.pitch(e, one), e.beats, e.hard or hard) for k in rows for e in self.events(k))

    def bass(self, name="bass", one=None, hard=.75):
        """r the root of this bar's chord, o its octave, f its fifth, 1 to 7 a step of the key."""
        got, one = self.by_bar(name), one if one is not None else 24 + self.tonic + (12 if self.tonic < 4 else 0)

        def play(bar):
            r = self.score.chord(bar)[0]
            own = dict(r=r, o=r + 12, f=r + 7)
            return [(e.beat, own[e.what] if e.what in own else self.pitch(e, one), e.beats * (.94 if e.beats < 2 else .98), e.hard or hard) for e in got.get(bar, ())]
        return play

    def strum(self, name="strum"):
        """D d down, U u up (capitals dig in), x hands flat on the strings, H one stroke left to ring."""
        got, how = self.by_bar(name), dict(D=.92, d=.6, U=.82, u=.54, H=.95, x=.5)
        return lambda bar: [(round(e.beat * 4), e.hard or how[e.what], {"H": "D", "U": "u"}.get(e.what, e.what), 1) for e in got.get(bar, ())]

    def pick(self, name="fingers", low=None, hard=.62):
        """1 to 6 the string, l the bass string of the chord, p bass and top together."""
        got, low = self.by_bar(name), low or {}

        def play(bar):
            l = low.get(self.score.bars[bar], "5")
            return [(round(e.beat * 4), 46 * (e.hard or (hard if e.what in "lp" else hard * .8)), {"l": l, "p": l + "1"}.get(e.what, e.what), 0) for e in got.get(bar, ())]
        return play

    def ring(self, name="ring"):
        """1 to 9 how hard, held as long as its dashes. A row called ring.2 is the other guitarist; without one both play the same."""
        two = [self.by_bar(name), self.by_bar(name + ".2") or self.by_bar(name)]
        return lambda bar, which: [(e.beat, HARD.get(e.what) or int(e.what) / 9, e.beats * .97) for e in two[which].get(bar, ())]

    def lifts(self):
        """{player: [(bar, dB)]} from the rows ending in ~."""
        out = {}
        for (k, b), c in sorted(self.cells.items(), key=lambda r: r[0][1]):
            if k.endswith("~") and c:
                out.setdefault(k[:-1], []).append((b, float(c)))
        return out

    def chords(self, name, one, hard=.6, roll=.02):
        """For keys: C the whole chord of the bar with its bass an octave up, c its middle notes, r its bass, and steps of the key. Rolled, not stamped."""
        out, rows = [], [k for k in self.players() if k == name or re.fullmatch(re.escape(name) + r"\.\d", k)]
        for k in rows:
            for e in self.events(k):
                low, mid = self.score.chord(e.bar)
                have = dict(C=(low + 12, *mid[:3]), c=tuple(mid[1:3]), r=(low + 12,)).get(e.what) or (self.pitch(e, one),)
                out += [(e.bar, e.beat + roll * j, n, e.beats * .97, (e.hard or hard) * (1 - .06 * j)) for j, n in enumerate(have)]
        return sorted(out)

    def sings(self, name, one=None):
        """Lines for anybody but her, as close.many wants them: [[(seconds, midi, seconds long, syllable, leaned on)]]."""
        keep, self.middle = self.middle, one or self.middle
        seen("row", "others")
        rows = [r for _, r in self._sung(self.others.get(name, []), name)[0]]
        self.middle = keep
        return rows

    # her
    def _sung(self, words, who="sing"):
        got = self.events(who)
        mine = {}
        for bars, text, n in words:
            here = [e for e in got if e.bar in bars]
            say = text.split()
            real = [w for w in say if w != "/"]
            need(len(real) == len(here), lambda: f"{self.path.name}:{n}: {len(here)} notes and {len(real)} words in {self.name(bars[0])}-{bars[-1] - bars[0] + self.first_in(bars[0])}\n   notes {' '.join(e.what + e.mods for e in here)}\n   words {' '.join(real)}")
            it, cut = iter(here), False
            for w in say:
                if w == "/":
                    cut = True
                    continue
                mine[id(next(it))] = (w, cut)
                cut = False
        need(not (lost := [e for e in got if id(e) not in mine]), lambda: f"notes with no words at {self.name(lost[0].bar)}")
        if new := sorted({word(w).rstrip("-") for w, _ in mine.values()} - {"~", *SAID}):
            raise SystemExit(f"{self.path.name}: she doesn't know how to say {' '.join(new)}. Give each a vowel in song/score.py, mouth.SAID.update({{...}}): ah ae eh ee ih oh oo uh uu aw er ai ei au oy")
        lines, now, end = [], [], None
        for e in got:
            w, cut = mine[id(e)]
            q = (float(self.score._b[e.bar]) if self.uneven else e.bar * 4) + e.beat
            if now and (cut or q - end >= .5 - 1e-6):
                lines.append(now)
                now = []
            now.append((e, w))
            end = q + e.beats
        lines += [now] if now else []
        s, tune, said = self.score, [], []
        for line in lines:
            row = []
            for j, (e, w) in enumerate(line):
                t = s.at(e.bar, e.beat)
                stop = s.at(line[j + 1][0].bar, line[j + 1][0].beat) if j + 1 < len(line) else s.at(e.bar, e.beat + e.beats)
                bare = word(w)
                lean = 2 if w.strip(".,!?-").strip("*^<_\\/=!").rstrip("-").isupper() and bare not in ("i", "a", "o") else 0
                row.append((t, self.pitch(e, self.middle), stop - t, w.rstrip("-") if len(w) > 1 else w, lean))
                said.append((e, w))
            where = {}
            for e, _ in line:
                where[s.section(e.bar)[0]] = where.get(s.section(e.bar)[0], 0) + e.beats
            tune.append((max(where, key=where.get), row))
        return tune, said

    def first_in(self, bar):
        return bar - self.first[self.score.section(bar)[0]] + 1 if hasattr(self, "score") else bar

    def when(self, said, n=0, section=None):
        """Where she sings a word, for a mix that wants to do something there: (bar, beat, beats long). n: which time, -1 the last."""
        found = [(e.bar, e.beat, e.beats) for e, w in self.said if word(w).rstrip("-") == said.lower() and (section is None or self.score.section(e.bar)[0] == section)]
        need(found, lambda: f"she never sings {said!r}" + (f" in {section}" if section else ""))
        return found[n]

    # looking at it
    def page(self, section, a=1, z=None, wide=4):
        """The page as it plays, every bar written out: her words over her notes over everybody."""
        first, n = self.score.form[section]
        z, out, col = z or n, [], 4 * max(self.beats(b) for b in range(first, first + n))
        for b0 in range(first + a - 1, first + z, wide):
            bars = range(b0, min(b0 + wide, first + z))
            rows = [("", "|".join("1...2...3...4...5...6...7...8..."[:4 * self.beats(b)].ljust(col) for b in bars)), ("chords", "|".join(self.score.bars[b].ljust(col) for b in bars))]
            line, at = [" "] * ((col + 1) * len(bars) + 60), -1
            for e, w in self.said:
                if e.bar in bars:
                    i = max((e.bar - b0) * (col + 1) + round(e.beat * 4), at + 1)
                    line[i: i + len(w)] = w
                    at = i + len(w)
            rows += [("words", "".join(line).rstrip())]
            for k in ("sing", *self.players()):
                if any(self.cells.get((k + q, b), "").strip(". ") for b in bars for q in ("", "~")):
                    for q in ("", "!", "~"):
                        if any((k + q, b) in self.cells and self.cells[k + q, b].strip(". ") for b in bars):
                            rows.append((k + q, "|".join(stretch(self.cells.get((k + q, b), ""), q, self.beats(b)).ljust(col) for b in bars)))
            out.append(f"== {section} {b0 - first + 1}-{bars[-1] - first + 1}   {self.score.at(b0):.1f} s\n" + "\n".join(f"{k:9s}{v}" for k, v in rows))
        return "\n\n".join(out)


def stretch(c, kind="", beats=4):
    """Any bar as four characters a beat, so everything lines up."""
    full = 4 * beats
    if kind == "~":
        return c.ljust(full)
    if len(c) in (beats, 2 * beats):
        k = full // len(c)
        return "".join(ch + ("-" if ch not in ". " else ch) * (k - 1) for ch in c)
    return (c or "." * full).ljust(full, ".")


if __name__ == "__main__":  # paperband read SECTION [first-last]
    import sys

    from song import score
    sheet = getattr(score, "SHEET", None)
    if sheet is None:
        sys.exit("this song has no page: its parts are functions in song/band.py")
    names = sys.argv[1:] or list(sheet.score.form)
    pairs = []
    for q in names:
        if re.fullmatch(r"\d+(-\d+)?", q) and pairs:
            a, _, z = q.partition("-")
            pairs[-1] = (pairs[-1][0], int(a), int(z or a))
        else:
            pairs.append((q, 1, None))
    print("\n\n".join(sheet.page(*p) for p in pairs))
