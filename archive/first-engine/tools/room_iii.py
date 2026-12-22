"""An offline eight-fader mix and two matched comparisons of Takes II and III."""

import tempfile
import base64
import json
from pathlib import Path

from soundings import ROOT, SR
from soundings.export import audio, compress, attribution
from tools.room import read, wave
from tools.room_ii import matched

SESSION = ROOT / "build/surge"
GROUPS = [
    ("Piano", ["piano"]),
    ("Bowed melody", ["bowed", "strings"]),
    ("Electric pair", ["lead", "harmony"]),
    ("Acoustic", ["guitar"]),
    ("Driven guitars", ["edge"]),
    ("Bass", ["bass"]),
    ("Drums & rigging", ["drums", "shore"]),
    ("Water & space", ["distance", "horizon", "reverse", "room"]),
]
ORDER = [(k, title) for title, keys in GROUPS for k in keys]


def main():
    folder = SESSION / "print"
    credit = attribution(json.loads((folder / "score.json").read_text()))
    previous = read(ROOT / "build/take2/print/mix.wav")
    master = read(folder / "mix.wav")
    bars = json.loads((folder / "render.json").read_text())["bars_s"]
    sets = []
    clips = {}
    with tempfile.TemporaryDirectory() as tmp:

        def encode(key, y, bitrate):
            wav = Path(tmp) / (key + ".wav")
            audio(wav, y, "The Water Is Rising · " + key, credit)
            out = wav.with_suffix(".mp3")
            compress(wav, out, bitrate)
            clips[key] = base64.b64encode(out.read_bytes()).decode("ascii")

        faders = []
        for j, (title, parts) in enumerate(GROUPS):
            bus = sum(read(folder / "stems" / (k + ".flac")) for k in parts)
            if bus.shape != master.shape:
                raise ValueError(title)
            key = f"group{j + 1}"
            encode(key, bus, 160)
            faders.append([key, title])
        chapters = [[0, "Harbor"]] + [
            [bars[i] - 0.081, title]
            for i, title in [
                (0, "Open D"),
                (4, "Verse"),
                (12, "Lift"),
                (16, "Chorus"),
                (24, "Guitar"),
                (28, "Verse 2"),
                (38, "Chorus 2"),
                (46, "Bridge"),
                (52, "Final chorus"),
                (60, "Return"),
            ]
        ]
        sets.append(
            dict(
                tab="The band",
                title="The Water Is Rising",
                tag="Take III   /   D major   /   117 BPM",
                intro="The piano starts the tune. The strings hold the high notes and two guitars take the next line.",
                label="Inside the mix",
                blurb="M mutes a group. S lets you solo several together. Try Piano with Bowed melody at the chorus, then bring in the Electric pair.",
                tracks=faders,
                pick=0,
                mixer=True,
                chapters=chapters,
                loop=False,
                d=len(master) / SR,
                wave=[wave(master)],
            )
        )

        def study(
            key, tab, title, tag, intro, label, blurb, first, second, a, b, match
        ):
            segment = slice(round(a * SR), round(b * SR))
            tracks = matched([previous[segment], master[segment]], match - a)
            names = []
            for i, (y, desc) in enumerate(zip(tracks, [first, second], strict=True)):
                id_ = key + str(i)
                encode(id_, y, 224)
                names.append([id_, ("Take II", "Take III")[i], desc])
            sets.append(
                dict(
                    tab=tab,
                    title=title,
                    tag=tag,
                    intro=intro,
                    label=label,
                    blurb=blurb,
                    tracks=names,
                    pick=1,
                    mixer=False,
                    chapters=None,
                    loop=True,
                    d=len(tracks[0]) / SR,
                    wave=list(map(wave, tracks)),
                )
            )

        study(
            "open",
            "Opening",
            "The first string",
            "01   /   0:03–0:16",
            "Listen to the last fraction of a second before the acoustic guitar comes in.",
            "Across the downbeat",
            "Switch while the loop plays. Both versions are matched on the opening guitar passage.",
            "The horn cuts away and another low string doubles the first stroke.",
            "The horn rings through the pick. The creak of the mast sits further away.",
            3.3,
            15.94,
            8.52,
        )
        study(
            "verse",
            "Verse",
            "Who carries the tune?",
            "02   /   0:15–0:32",
            "Follow the first notes of the verse. The two bands share a tempo and take very different steps.",
            "The first line",
            "The later take leaves room between bass notes. Listen for the guitar answering the piano.",
            "Electric melody over a steady four-beat kick.",
            "Piano, a half-time snare and a moving bass line.",
            14.78,
            32.13,
            16.67,
        )
        study(
            "hook",
            "Chorus",
            "The high note",
            "03   /   0:37–0:56",
            "The lead enters just before the band. The new tune climbs, drops a fourth and reaches up a sixth.",
            "Two ways into the chorus",
            "Switch on the same beat. The choruses are matched in loudness from the first downbeat onward.",
            "The guitar slides into a major chord that changes to minor.",
            "Piano and strings take the high line. The electric pair answers in a lower register.",
            37.16,
            56.36,
            41.21,
        )
    html = (
        (ROOT / "tools/deck.html")
        .read_text()
        .replace("Session 01", "Session 04")
        .replace("01 &nbsp; Listening room", "04 &nbsp; Listening room")
    )
    html = html.replace(
        "Soundings · Listening room", "The Water Is Rising · Take III"
    ).replace(
        "Field recordings by monotraum and richwise.",
        'Field recordings by monotraum, richwise and <a href="https://freesound.org/s/179900/">timsc</a>. Slides by marvman. The mixer groups the fourteen tracks into eight faders. The comparisons use the two stereo masters.',
    )
    html = html.replace("__SETS__", json.dumps(sets, ensure_ascii=False)).replace(
        "__AUDIO__", json.dumps(clips)
    )
    dest = SESSION / "Listening-room.html"
    dest.write_text(html)
    print(dest, len(clips), dest.stat().st_size)


if __name__ == "__main__":
    main()
