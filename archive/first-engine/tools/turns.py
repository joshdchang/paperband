"""Make two controlled changes to the score, heard in separate song excerpts."""

from copy import deepcopy
import json

from soundings import ROOT
from soundings.export import render
from soundings.score import shape


def continuous(source):
    """Let the rhythm section play through the response over A."""
    song = deepcopy(source)
    for i, acc in [(14, [0, 1.5, 3]), (15, [0, 2.5, 3.5])]:
        b = song["bars"][i]
        b.update(section="rise", energy=0.82, pattern="flow", accents=acc)
        b.pop("cut")
    return song


def home(source):
    """Take the conventional A to D cadence, preserving the lead on top."""
    song = deepcopy(source)
    song["bars"][24].update(chord="D", root=38, voicing=shape("D"))
    part = song["strings"]["cello"]
    for i, (q, p, d, db) in enumerate(part):
        if q == 95.72:
            part[i] = (q, "F#3", d, db)
    return song


def alternate(source):
    # Both changes are in a single scratch render. Audio excerpts are disjoint.
    compare = home(continuous(source))
    compare["title"] = "The Water Is Rising – transition study"
    return compare


if __name__ == "__main__":
    song = json.loads((ROOT / "examples" / "rising.json").read_text())
    out = ROOT / "build" / "rising" / "compare"
    print(render(alternate(song), out, stems=False, mp3=False)["seconds"])
