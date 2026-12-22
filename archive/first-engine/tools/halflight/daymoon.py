"""Print the opening and its two aligned rehearsal parts."""

import json
import shutil
import sys
from pathlib import Path

import soundfile as sf

from soundings.dsp import band, trim
from tools.sketch.static_release import data_uri

from .daytakes import HIGH, backing, phrase, play, s
from .desk import SR

OUT = Path.home() / "Downloads/Daymoon"
DEST = Path.home() / "sapien-core/.local/t3-artifacts/soundings/daymoon.html"
NAMES = ["Daymoon", "Sing-along"]


def print_takes():
    music = backing()
    # A little more air round the first sustained vowel. Only the top
    # microphone on the backbeat steps back, the low pulse keeps moving.
    foot = s.part("Foot")
    quiet = band(foot, 139, 9130)
    for b in [34, 38, 42, 46, 50, 54, 58]:
        a = round(SR * s.at(b - 0.24))
        n = round(0.48 * SR)
        music[a : a + n] -= trim(quiet[a : a + n], 0.07, 0.14) * (0.43 if b == 34 else 0.24)
    lead = play(HIGH, 1)
    s.ride(
        lead,
        [
            (30, 0.79),
            (34, 0.81),
            (36, 1.26),
            (38, 1.29),
            (40, 0.72),
            (42, 0.38),
            (44, 0.15),
            (46, 0.49),
            (48, 0.13),
            (51, 0.34),
            (52, 0.37),
            (54, -0.12),
            (55, 0.21),
            (57, 0.79),
            (61, 0.08),
        ],
    )
    s.write("Vocal", lead)
    s.write("Backing", music)
    for k, y in enumerate([music + lead, music]):
        z = s.demo(
            NAMES[k],
            y,
            goal=-15.68 if k == 0 else -16.37,
            title="Daymoon" if not k else "Daymoon · Sing along",
            tail=1.23,
            store=OUT,
        )
        assert (abs(z) < 1).all()


def words(folder=OUT):
    lines = ["Daymoon", ""]
    cues = []
    for line, n in HIGH:
        pts = phrase(line, n)
        row = []
        for t, p, d, word in pts:
            if word:
                row.append([round(t - 0.036, 4), round(t + d - 0.036, 4), word])
            else:
                row[-1][1] = round(t + d - 0.036, 4)
        cues.append(row)
        lines.append(line.replace("- ", ""))
    lines += [
        "",
        "The melody enters just before 0:16. Let the vowels of “noon” and the first “dissolve” fall a step as you hold them.",
    ]
    (folder / "Lyrics.txt").write_text("\n".join(lines) + "\n")
    return cues


def player():
    text = Path(__file__).with_name("daymoon.html").read_text()
    for name in NAMES:
        for suffix in [".wav", ".mp3"]:
            info = sf.info(OUT / (name + suffix))
            assert info.samplerate == SR and info.channels == 2 and info.frames == round(SR * s.seconds)
    cues = words()
    tracks = [data_uri(OUT / (k + ".mp3")) for k in NAMES]
    page = text.replace("__WORDS__", json.dumps(cues, ensure_ascii=False)).replace(
        "__TRACKS__", json.dumps(tracks)
    )
    target = OUT / "Listen.html"
    target.write_text(page)
    tmp = DEST.with_suffix(".tmp")
    shutil.copyfile(target, tmp)
    assert tmp.read_bytes() == target.read_bytes()
    tmp.replace(DEST)
    print(DEST, DEST.stat().st_size, flush=True)


if __name__ == "__main__":
    if "mix" in sys.argv:
        print_takes()
    if "page" in sys.argv:
        player()
