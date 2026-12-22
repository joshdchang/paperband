"""Daymoon • Low Tide. The rehearsal part and the first mix share the same clock."""

import json
import shutil
import sys
from pathlib import Path

import soundfile as sf

from soundings import SR
from soundings.dsp import auto, put
from tools.halflight import daymoon
from tools.sketch.static_release import data_uri
from tools.tide.model import bell, fx, shelf

from .strings import s

OUT = daymoon.OUT / "Low-Tide"
DEST = daymoon.DEST.with_name("daymoon-low-tide.html")


def parts():
    music = s.part("Backing")
    # Ease the upper strings back after the downstroke and give the
    # opening figure a little more distance till the singer comes in.
    dip = fx(music, bell(923, -1.66, 1.4)) - music
    auto(dip, [(0, -80), (7.97, -80), (8.87, -2), (9.57, 0), (11, -4), (13.27, 0), (14.75, -6), (15.51, -80)])
    music += dip
    lead = s.part("Melody")
    double = s.part("Round")
    # A second singer opens up on the way down. Let the closed hum
    # carry the attacks and the crest of the high notes on its own.
    auto(
        double,
        [
            (15, -21),
            (16.31, -18),
            (16.68, -22),
            (17.08, -22),
            (17.72, -15.7),
            (18.88, -16.9),
            (20.09, -20.6),
            (21.71, -17.9),
            (22.68, -22.1),
            (23.83, -18.5),
            (24.7, -17.6),
            (25.92, -20.2),
            (26.51, -23),
            (27.2, -16.8),
            (27.82, -17.5),
            (29.49, -20.8),
            (31, -23),
        ],
    )
    put(lead, fx(double, shelf(1350, -2.7)), 0.018, 0, 0.29)
    lead = fx(lead, bell(813, -1.66, 1.32), bell(1273, -1.07, 1.55))
    auto(
        lead,
        [
            (15, 0.28),
            (16.38, 0.14),
            (16.83, -0.44),
            (17.44, 0.26),
            (18.25, 0.67),
            (20.16, 0.27),
            (21.57, 0.22),
            (24.55, -0.21),
            (25.43, 0.28),
            (26.41, -0.24),
            (27.17, 0.37),
            (28.12, 0.16),
            (29.46, -0.54),
            (30.6, -1.1),
        ],
    )
    return music, lead


def masters():
    music, lead = parts()
    for key, x, goal, name in [
        ("Daymoon", music + lead, -15.68, "Daymoon · Low Tide"),
        ("Sing-along", music, -16.37, "Daymoon · Low Tide · Sing along"),
    ]:
        y = s.demo(key, x, goal=goal, title=name, store=OUT, tail=1.14)
        assert (abs(y) < 1).all()


NOTES = """Daymoon  ·  Low Tide

Opening in E major, 36.78 s. Open D tuning, capo 2.
The first voice enters just before 0:16. The new opening keeps the original tempo changes and vocal cues.
Daymoon includes the wordless melody guide. Sing-along leaves it out. Both WAVs are stereo, 24 bit, 48 kHz.
Open Listen.html offline to switch takes or jump to a line.

Shore water from “Fog horn as heard from shore” by richwise, slowed by three semitones. The recording also excites the resonances of the opening chord.
https://freesound.org/people/richwise/sounds/795709/

The acoustic and voices are synthesized. The acoustic includes overtone envelopes measured from individual notes of Meta Steel Guitar. The electric guitar, bass, drums, bowed strings and vibraphone use edited notes from Karoryfer Samples' Shinyguitar, Pastabass, Swirly Drums and Frankensnare, sfzinstruments Body Percussion, VSCO 2 Community Edition and the Versilian Community Sample Library.
These sources use CC0 1.0. https://creativecommons.org/publicdomain/zero/1.0/

Guitar performance statistics derived from GuitarSet by Q. Xi, R. Bittner, J. Pauwels, X. Ye and J. P. Bello, ISMIR 2018.
https://zenodo.org/records/3371780  ·  https://creativecommons.org/licenses/by/4.0/
No recording from GuitarSet or the song references plays in the mixes.
"""


def player():
    takes = [OUT / "Daymoon", OUT / "Sing-along", daymoon.OUT / "Daymoon"]
    for take in takes:
        for ext in (".wav", ".mp3"):
            info = sf.info(take.with_suffix(ext))
            assert (info.samplerate, info.frames, info.channels) == (SR, round(s.seconds * SR), 2), info
            assert ext == ".mp3" or info.subtype == "PCM_24"

    cues = daymoon.words(OUT)
    assert (OUT / "Lyrics.txt").read_bytes() == (daymoon.OUT / "Lyrics.txt").read_bytes()
    tracks = [data_uri(p.with_suffix(".mp3")) for p in takes]
    text = Path(daymoon.__file__).with_suffix(".html").read_text()
    page = text.replace("__WORDS__", json.dumps(cues, ensure_ascii=False)).replace(
        "__TRACKS__", json.dumps(tracks)
    )
    (OUT / "Session.txt").write_text(NOTES)
    local = OUT / "Listen.html"
    local.write_text(page)
    tmp = DEST.with_suffix(".tmp")
    shutil.copyfile(local, tmp)
    assert tmp.read_bytes() == local.read_bytes()
    tmp.replace(DEST)
    print(DEST, DEST.stat().st_size, flush=True)


if __name__ == "__main__":
    if "mix" in sys.argv:
        masters()
    if "player" in sys.argv:
        player()
