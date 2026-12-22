"""Every pitched player writes down what it played, so notes can be checked against each other without listening. See check/rub.py."""
import json

from . import BUILD

_rows = []


def note(who, seconds, midi, long):
    _rows.append((who, round(float(seconds), 3), int(round(midi)), round(float(long), 3)))


def clear():
    _rows.clear()


def save(name):
    p = BUILD / "notes" / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(_rows))


def read():
    return [tuple(r) for p in sorted((BUILD / "notes").glob("*.json")) for r in json.loads(p.read_text())]


def taken():
    """Everything noted so far, for a player that works in several processes: hand it back and note() it again in the parent."""
    return list(_rows)
