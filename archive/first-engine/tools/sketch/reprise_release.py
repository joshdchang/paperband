"""Assemble the Reprise masters, comparison clips, session and listening room."""

import shutil
import sys

import pyloudnorm
import soundfile as sf

from soundings import SR
from soundings.dsp import db, limit, trim

from . import static_release as release
from .opening import LANDING, LEAD
from .static_mix import export
from .strum import EXTRA, FOLDER, LENGTH, OPENING, VERSE

EXTRAS = FOLDER / "compare"
LABELS = [
    "Fmaj7",
    "Fadd9",
    "Am7",
    "Gsus4",
    "Fmaj7",
    "C/E",
    "Am7",
    "G6",
    "Fmaj7",
    "C/E",
    "Dm7",
    "Am7",
    "Gsus4",
    "G",
]
ED = release.Edition(
    label="Reprise",
    folder=release.FOLDER / "Reprise",
    audio=FOLDER / "master",
    earlier=release.PRINT / "mix",
    frames=LENGTH + LEAD,
    shift=(LEAD + EXTRA) / SR,
    lead_bars=len(OPENING),
    intro=(
        "Five bars lead into the strum. The upper notes appear in the second bar.\n"
        "For the opening and verse, a second grip on a line gives a finger change.\n"
        "Count the twelve sixteenths starting at one, so 7/12 is the second big beat."
    ),
    extra_sections=(
        (-9, "Air"),
        (-8, "Harmonics"),
        (-7, "Radio"),
        (-4, "First strum"),
        (-3, None),
        (0, "Guitar answer"),
    ),
    grips=tuple((name, changes) for name, (_, changes) in zip(LABELS, OPENING + VERSE, strict=True)),
)
INFO = (
    release.INFO.replace("First Light", ED.label)
    .replace(
        "Acoustic and High play the low and upper guitar grips. Electric is the high bend.\n"
        "Drums and Pulse are the kit layers. Wood is cut from the same outdoor sound\n"
        "heard in Radio. Air and Reverse come from the band and the ringing guitars.",
        "Acoustic carries the strum. High holds the opening notes and answering guitar.\n"
        "Electric is the high bend. Drums and Pulse are the kit and snare layers.\n"
        "Body is a synthesized tap on the guitar. Air holds the room, Radio the field\n"
        "recording and the distant signal. Reverse anticipates the ringing chords.",
    )
    .replace("Shipyard 1, 4 and 6", "Shipyard 1 and 6")
    .replace("https://freesound.org/s/179906/  ", "")
)
CLIPS = {
    "drop": ("The guitar entrance", 6.7785625, LANDING, 0.55, 9.38),
    "beat": ("The new name", release.tape(18), ED.at(18), 0.83, 8.82),
    "chorus": ("First chorus", release.tape(10), ED.at(10), 1.21, 10.3),
}


def audio(ed=ED, extras=EXTRAS, clips=CLIPS):
    release.encode(ed, extras, [])
    for suffix in ["wav", "mp3"]:
        shutil.copyfile(extras / ("guitars." + suffix), ed.folder / ("Guitars." + suffix))
    meter = pyloudnorm.Meter(SR)
    for name, (_, old, new, lead, duration) in clips.items():
        for version, f, at in [("old", ed.earlier, old), ("new", ed.audio / "mix", new)]:
            y, s = sf.read(
                f.with_suffix(".wav"),
                start=round(SR * (at - lead)),
                frames=round(SR * duration),
                dtype="float32",
            )
            assert s == SR
            y = trim(y, 0.02, 0.34)
            y = limit(y * db(-18 - meter.integrated_loudness(y)), -1.4)
            export(extras / f"{name}-{version}", y, "Stay Till the Static · " + name + " · " + version)


if __name__ == "__main__":
    for task in sys.argv[1:]:
        if task == "session":
            release.session(ED, INFO)
        elif task == "audio":
            audio()
        elif task == "player":
            release.player(ED, EXTRAS, CLIPS)
        else:
            raise ValueError(task)
