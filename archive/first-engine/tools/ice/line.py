"""Score data for lyrics, melody and timed cues."""

from dataclasses import dataclass
from .score import at


@dataclass
class Line:
    name: str
    lyric: str
    mode: str
    start: float
    syllables: str
    notes: str
    pitch: str
    attitude: float = 0.0
    breath: float = 0.22
    color: float = 0.0

    @property
    def hits(self):
        return [float(x) for x in self.notes.split()]

    @property
    def onset(self):
        return at(self.start + self.hits[0])

    @property
    def end(self):
        return at(self.start + self.hits[-1])
