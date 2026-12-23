"""A steel-string guitar as a physical model: six strings over one bridge. players/acoustic.py plays it."""
from dataclasses import dataclass

STANDARD = (40, 45, 50, 55, 59, 64)


@dataclass(frozen=True)
class Pluck:
    string: int
    note: int
    down: bool
    force: float
    start: float
    stop: float
    release: float
    mute: float
    legato: bool = False
    slid: int = 0  # semitones the finger slides in from, on a note that is already ringing
