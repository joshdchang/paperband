"""Every pitched player writes down what it played, so notes can be checked against each other without listening. See check/rub.py."""
import json
from contextlib import contextmanager

from . import BUILD

_rows = []
_quiet = [False]


def note(who, seconds, midi, long):
    if not _quiet[0]:
        _rows.append((who, round(float(seconds), 3), int(round(midi)), round(float(long), 3)))


@contextmanager
def quietly():
    """While somebody else has already written these notes down."""
    was, _quiet[0] = _quiet[0], True
    try:
        yield
    finally:
        _quiet[0] = was


def clear():
    _rows.clear()


def save(name):
    p = BUILD / "notes" / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.unlink(missing_ok=True)  # it may be a link into another copy of the song
    p.write_text(json.dumps(_rows))


def read(names=None):
    """names: only what these players wrote down. Whoever has left the band leaves their notes behind."""
    return [tuple(r) for p in sorted((BUILD / "notes").glob("*.json")) if names is None or p.stem in names for r in json.loads(p.read_text())]


def taken():
    """Everything noted so far, for a player that works in several processes: hand it back and note() it again in the parent."""
    return list(_rows)
