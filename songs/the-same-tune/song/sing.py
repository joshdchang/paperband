"""Leaves each of these singing the tune alone, and in the band: python -m song.sing FOLDER cello pedal_steel verse:piano_felt+lift:trumpet+end:cello

The band has to have been played once: soundings render pick strum bass drums. The files take no notice of build/parts/lead, so several can be tried at once."""
import sys
from pathlib import Path

import soundfile as sf

from soundings import SR
from soundings.measure import level
from soundings.mixer.desk import load
from soundings.sound import db, fx, limit, room
from soundings.voice.lead import sung_by
from .mix import DESK
from .score import SCORE as s, TUNE

HOW = dict(verse=.5, lift=.8, end=.35)
TOLD = dict(verse=dict(who="low", seed=5), lift=dict(who="open", seed=4), end=dict(who="still", seed=4))  # a seed is a take: these are the ones he was given


def who(text):
    return dict(part.split(":") for part in text.split("+")) if ":" in text else text


def main(folder, names):
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    band = {name: load(name, s) for name in DESK.names if name != "lead"}
    for name in names:
        y = sung_by("told", s, TUNE, TOLD) if name == "told" else sung_by(who(name), s, TUNE, HOW, seed=1)
        short = name.replace(":", "-")
        DESK.parts = band | dict(lead=y)
        DESK.build()
        for what, x in (("alone", y + db(-17) * room(y, 1.1)), ("band", DESK.master(DESK.total()))):
            sf.write(out / f"{short} {what}.wav", limit(x * db(-14 - level(x)), -1), SR)
        print(short)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
