"""Everything you can play notes on.

    from paperband import instruments
    y = instruments.play("piano_soft", [(0.0, 60, 1.5, .5), (0.0, 64, 1.5, .4)], seconds=4)      (samples, 2), or {stem: sound} from a kit

A note is (when in seconds, which key as a midi number, how many seconds, how hard 0-1), and may say in a fifth place how it is played: "palm", "up". What you hit has no length: (when, "snare", how hard).
Every instrument also takes a seed, and its own settings by name: `paperband instruments` lists them all with what they reach, what they take and how their notes can be played.
No notes is silence, and an instrument that makes one channel comes back as two. ensemble.py is how people play them; this is only what they are.

A new one is a function and a line over it, in a file here or in a song:

    @instrument("comb", 60, 96)
    def comb(notes, seconds, seed=0, wear=.3):
        '''The steel comb of a music box. wear: how unlike each other its teeth are.'''
        out = silence(round(seconds * SR))
        for when, key, long, hard in notes:
            add(out, tooth(key, wear), when, hard)
        return out

and it can be played, listed, checked against the voice and mixed like the others. playing.py has what hands and lungs do, recordings.py reads and holds recorded notes."""
import inspect
from dataclasses import dataclass
from importlib import import_module
from typing import Callable, NamedTuple

from .. import SR, ledger
from ..sound import both, silence

HOMES = "keys small_kit big_kit reeds felt piano tonewheel wurlitzer strips blown horns harp bassist synth drummer skins shimmer bowed marching bells orchestra trapdoor guitar.electric guitar.clean guitar.driven guitar.folk guitar.pedalsteel guitar.dobro musicbox".split()  # looked through in this order the first time a name is asked for
KNOWN = {}


class Note(NamedTuple):
    at: float
    key: int | float | str  # a midi number, or the name of what is hit
    long: float
    hard: float
    how: str = ""  # any of the instrument's ways, with spaces between

    @classmethod
    def written(cls, row):
        return cls(row[0], row[1], 0.0, *row[2:]) if isinstance(row[1], str) else cls(*row)


@dataclass(frozen=True)
class Instrument:
    name: str
    call: Callable  # call(notes, seconds, seed, **settings)
    low: int = 0
    high: int = 127
    struck: tuple = ()  # what can be hit on it, for a kit
    ways: tuple = ()  # what a note's fifth place may say

    @property
    def about(self):
        return inspect.getdoc(getattr(self.call, "func", self.call)) or ""

    @property
    def settings(self):
        """{what it can be told besides the notes: what it does when nobody says}"""
        return {k: v.default for k, v in inspect.signature(self.call).parameters.items() if v.default is not v.empty and k != "seed"}

    def play(self, notes, seconds, seed=0, **settings):
        notes = [Note.written(n) for n in notes]
        for n in notes:
            if self.struck and n.key not in self.struck:
                raise KeyError(f"{self.name} has no {n.key!r}; it has {' '.join(self.struck)}")
            if not self.struck and not self.low <= n.key <= self.high:
                raise ValueError(f"{self.name} covers midi {self.low}-{self.high}, not {n.key}")
            if odd := set(n.how.split()) - set(self.ways):
                raise ValueError(f"nobody can play {self.name} {' '.join(odd)!r}" + (f"; there is {' '.join(self.ways)}" if self.ways else ""))
        if self.struck:
            return self.call([(n.at, n.key, n.hard) for n in notes], seconds, seed, **settings)
        if not notes:
            return silence(round(seconds * SR))
        y = self.call(notes if self.ways else [n[:4] for n in notes], seconds, seed, **settings)
        return y if y.ndim == 2 else both(y)


def instrument(name, low=0, high=127, struck=(), ways=()):
    """Over a function(notes, seconds, seed, ...): from now on it can be played by name."""
    def known(call):
        KNOWN[name] = Instrument(name, call, low, high, tuple(struck), tuple(ways))
        return call
    return known


def find(name):
    for home in HOMES:
        if name in KNOWN:
            break
        import_module(f".{home}", __name__)
    if name not in KNOWN:
        raise KeyError(f"no instrument called {name!r}; there is {' '.join(sorted(KNOWN))}")
    return KNOWN[name]


def names():
    for home in HOMES:
        import_module(f".{home}", __name__)
    return sorted(KNOWN)


def play(name, notes, seconds, seed=0, who=None, **settings):
    """The same seed gives the same sound. who: what to call it in the list of everything played (ledger.py), if not by its own name."""
    one = find(name)
    if not one.struck:
        for at, key, long, *_ in notes:
            ledger.note(who or name, at, key, long)
    with ledger.quietly():
        return one.play(notes, seconds, seed, **settings)
