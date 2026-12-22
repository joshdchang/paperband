"""Listening session for the second melody and natural accompaniment."""

import sys
from dataclasses import replace

from . import reprise_release
from . import static_release as release
from .afterglow import ED as REPRISE
from .afterglow import END, FOLDER, PRINT, hum_score, score

ED = replace(
    REPRISE,
    label="Afterglow",
    folder=release.FOLDER / "Afterglow",
    audio=PRINT,
    earlier=FOLDER / "clean",
    earlier_name="Without-cello-and-vibraphone.mp3",
    frames=END,
    count=15,
    comparison="Without",
    comparison_note="Without removes the cello and vibraphone. The voice, timing and other instruments stay the same.",
    topline=tuple(score()),
    instrumental_notes=tuple(hum_score()),
    ending_chords=(("Fmaj7", "1x3210"), ("C", "x32010")),
    extra_sections=REPRISE.extra_sections + ((32, "Final answer"),),
)
EXTRAS = FOLDER / "compare"
CLIPS = {
    k: (name, ED.at(i), ED.at(i), lead, duration)
    for k, name, i, lead, duration in [
        ("chorus", "The first chorus", 10, 0.98, 14.21),
        ("turn", "The new name", 18, 0.87, 8.91),
        ("outro", "The last hum", 30, 3.91, 16.22),
        ("verse", "For the snow", 5, 2.7, 9.04),
    ]
}
INFO = (
    reprise_release.INFO.replace("Reprise", "Afterglow")
    .replace("a wordless hum with an electric swell", "a wordless hum with a soft lower octave")
    .replace("all 13 tracks", "all 15 tracks")
    .replace(
        "Voices holds the radio reflections and octave doubles.",
        "Voices holds the radio reflections and harmony.\nCello carries the inner line. Mallet is a soft vibraphone.\nThe street and radio textures are confined to the opening.",
    )
    .replace(
        "The stereo masters also run through EQ, compression, saturation and limiting.",
        "The stereo masters also run through EQ, compression, saturation and limiting.\nThe first 15.4 seconds retain the earlier stereo master, crossfaded through 17.6.\nWithout-cello-and-vibraphone.mp3 is the same take without those two tracks.",
    )
    .replace(
        "Set the project",
        "After the last lyric the guide hums a wordless answer, included in the MIDI.\nSet the project",
    )
)
if __name__ == "__main__":
    for step in sys.argv[1:]:
        if step == "session":
            release.session(ED, INFO)
        elif step == "audio":
            reprise_release.audio(ED, EXTRAS, CLIPS)
        elif step == "player":
            release.player(ED, EXTRAS, CLIPS)
        else:
            raise ValueError(step)
