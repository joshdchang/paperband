"""Offline listening room with two synchronous comparisons."""

from pathlib import Path
import tempfile
import base64
import json
import numpy as np
from soundings import ROOT, SR
from soundings.dsp import db, trim
from soundings.export import audio, compress, attribution
from soundings.engine import loudness
from tools.room import read, wave

SESSION = ROOT / "build/take2"
ORDER = [
    ("lead", "Electric melody"),
    ("guitar", "Open D"),
    ("edge", "Driven guitars"),
    ("distance", "Water & calls"),
    ("horizon", "Horns & resonance"),
    ("shore", "Rigging"),
    ("bass", "Bass"),
    ("drums", "Drums"),
    ("strings", "Strings"),
    ("reverse", "Reversed tails"),
    ("room", "Room & delay"),
]


def matched(parts, anchor=0.0):
    """Preserve the lead-in and use a common peak ceiling after matching."""
    parts = [trim(x, 0.034, 0.133) for x in parts]
    for x in parts:
        x *= db(-17 - loudness(x[round(anchor * SR) :]))
    scale = 0.75 / max(np.max(abs(x)) for x in parts)
    return [x * scale for x in parts]


def main():
    folder = SESSION / "print"
    prev = ROOT / "build/rising/print"
    score = json.loads((folder / "score.json").read_text())
    master = read(folder / "mix.wav")
    sections = json.loads((folder / "render.json").read_text())["bars_s"]
    clips = {}
    sets = []

    def add(tab, title, tag, intro, label, blurb, tracks, sound, pick=0, chapters=None):
        sets.append(
            dict(
                tab=tab,
                title=title,
                tag=tag,
                intro=intro,
                label=label,
                blurb=blurb,
                tracks=tracks,
                pick=pick,
                mixer=bool(chapters),
                chapters=chapters,
                loop=not chapters,
                d=min(map(len, sound)) / SR,
                wave=[wave(x) for x in sound],
            )
        )

    def region(a, b):
        return slice(round(SR * a), round(SR * b))

    with tempfile.TemporaryDirectory() as tmp:

        def encode(key, x, rate=160):
            wav = Path(tmp) / (key + ".wav")
            audio(wav, x, "The Water Is Rising · " + key, attribution(score))
            mp3 = wav.with_suffix(".mp3")
            compress(wav, mp3, rate)
            clips[key] = base64.b64encode(mp3.read_bytes()).decode("ascii")

        add(
            "The band",
            "The Water Is Rising",
            "Take II   /   D major   /   117 BPM",
            "A call across the water. A guitar answers, and the clatter of a mast turns into the backbeat.",
            "Inside the mix",
            "M mutes a track. S lets you solo several together. Try Water & calls with Horns & resonance, then bring the electric melody back in.",
            ORDER,
            [master],
            chapters=[(0, "Harbor")]
            + [
                (sections[i] - 0.072, label)
                for i, label in [
                    (0, "Open D"),
                    (4, "Verse"),
                    (14, "Break"),
                    (16, "Drop"),
                    (24, "Verse 2"),
                    (36, "Refrain"),
                    (44, "Bridge"),
                    (52, "Finale"),
                    (60, "Shore"),
                ]
            ],
        )
        scene = region(95.76, 119.67)
        near = np.zeros_like(master[scene])
        far = np.zeros_like(near)
        for key, _ in ORDER:
            stem = read(folder / "stems" / (key + ".flac"))
            if stem.shape != master.shape:
                raise ValueError(key)
            encode(key, stem, 128)
            if key in ("shore", "distance", "horizon", "reverse"):
                far += stem[scene]
            else:
                near += stem[scene]
        hook = region(36.54, 54.86)
        ab = matched([read(prev / "mix.wav")[hook], master[hook]], anchor=5.1)
        for key, part in zip(("old", "new"), ab, strict=True):
            encode(key, part, 224)
        add(
            "The drop",
            "Into the refrain",
            "01   /   0:36–0:55",
            "Both bands land at 0:41. The guitar begins the phrase in the space just before that beat.",
            "Two takes, one downbeat",
            "Switch while the loop plays. The choruses are matched in loudness so you can hear what changed in the impact.",
            [
                (
                    "old",
                    "First take",
                    "The original guitar phrase and half-time backbeat.",
                ),
                (
                    "new",
                    "Take II",
                    "A longer slide into the beat, with the bass pressing forward under it.",
                ),
            ],
            ab,
            1,
        )

        layers = matched([near, far, near + far])
        for key, part in zip(("close", "harbor", "together"), layers, strict=True):
            encode(key, part, 192)
        add(
            "The bridge",
            "The harbor returns",
            "02   /   1:36–2:00",
            "When the drums fall away, the same two notes from the opening drift back three semitones higher.",
            "Through the bridge",
            "Start with the distant sounds. Switch to the band as the strings climb, then bring both together before the last refrain.",
            [
                (
                    "close",
                    "The band",
                    "Guitars, strings, bass, drums and their room sound.",
                ),
                (
                    "harbor",
                    "In the distance",
                    "Water, rigging, bowed notes, reversed piano and the pitched horn.",
                ),
                ("together", "Together", "All eleven tracks, just before mastering."),
            ],
            layers,
            2,
        )
    html = (
        (ROOT / "tools/deck.html")
        .read_text()
        .replace("01 &nbsp; Listening room", "03 &nbsp; Listening room")
        .replace("Session 01", "Session 03")
    )
    html = html.replace(
        "Soundings · Listening room", "The Water Is Rising · Take II"
    ).replace(
        "Field recordings by monotraum and richwise.",
        'Field recordings by monotraum, richwise and <a href="https://freesound.org/s/179900/">timsc</a>. Slide recordings by marvman. The drop compares two mastered performances. The bridge compares groups of tracks matched in loudness.',
    )
    html = html.replace("__SETS__", json.dumps(sets, ensure_ascii=False)).replace(
        "__AUDIO__", json.dumps(clips)
    )
    dest = SESSION / "Listening-room.html"
    dest.write_text(html)
    print(dest, len(clips), dest.stat().st_size)


if __name__ == "__main__":
    main()
