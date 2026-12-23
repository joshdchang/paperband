"""A singer with words: a man who does not exist, singing any song's page. The plan and the rules are in skills/make-song/references/person.md.

This file is only the shapes the parts hand each other. Everything is on the song's own clock, in seconds, and in midi notes.

    as_written(TUNE)          the page, as Lines           (here)
    phrasing                  Lines in, Lines out          when, how long, how it bends, how hard, where he breathes
    who                       a Singer                     the same man in each of his manners
    engine                    Lines and a Singer in, Takes and finished stems out
    takes                     several Takes of the same Lines in, one out"""
from dataclasses import dataclass, field, replace
from pathlib import Path


@dataclass(frozen=True)
class Note:
    """One syllable on one note."""
    start: float  # when the vowel lands. The consonants before it go earlier by themselves; nobody else has to think of them
    end: float  # when his voice has let go, closing consonant and all. A gap before the next start is silence, or a breath if it is long enough for one
    pitch: float  # the written note, already in his octave
    word: str  # as the page spells it, marks and capitals too: "KITCH", then "en". "~" carries the last vowel on to a new note
    lean: int = 0  # 2 where the page has it in capitals
    hard: float = 1.0  # how hard: 1 is singing it, .5 is nearly saying it, 1.3 is as much as he has. The engine makes it louder or softer
    bend: tuple = ()  # how the pitch really goes: ((seconds after start, semitones off the written note), ...), straight lines between. Times under 0 are the way in


@dataclass(frozen=True)
class Line:
    """What he sings in one breath."""
    section: str
    index: int  # which line of its section, from 0
    notes: tuple  # of Note, in order
    manner: str = ""  # which of the singer's manners ("whisper", "talk", "full"); "" is the one he usually has

    # Where no note of a line has a bend, the model bends the line by itself. Where one has, the whole line follows the curve exactly, and notes without one go straight to their pitch.

    @property
    def start(self):
        return self.notes[0].start

    @property
    def end(self):
        return self.notes[-1].end


@dataclass(frozen=True)
class Example:
    """A recording the model takes the sound and the manner from: under ten seconds, one voice, dry."""
    wav: Path
    notes: Path  # what is sung in it, as SoulX-Singer writes it: a json list with one entry (phoneme, duration, note_pitch, note_type, f0)


@dataclass(frozen=True)
class Singer:
    name: str
    manners: dict = field(hash=False)  # {manner: Example}; the first one is the one he usually has

    def example(self, manner=""):
        assert not manner or manner in self.manners, f"{self.name} has no manner called {manner}: there is {' '.join(self.manners)}"
        return self.manners[manner or next(iter(self.manners))]


def as_written(tune, down=12):
    """A song's TUNE as Lines, sung exactly as the page says. down: how many semitones under the page; our pages are written for a woman, and 12 puts a man where he lives."""
    out, seen = [], {}
    for section, row in tune:
        k = seen[section] = seen.get(section, -1) + 1
        out.append(Line(section, k, tuple(Note(t, t + d, p - down, w, lean) for t, p, d, w, lean, *_ in row)))
    return out


def change(line, notes=None, **new):
    """The same line with other notes, or another manner."""
    return replace(line, notes=tuple(notes) if notes is not None else line.notes, **new)
