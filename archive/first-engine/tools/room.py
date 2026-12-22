"""Print the self-contained listening room from a master and its transition study."""

from pathlib import Path
import base64
import json
import tempfile

import numpy as np
import soundfile as sf

from soundings import SR, ROOT
from soundings.dsp import trim, db
from soundings.export import audio, compress, attribution
from soundings.engine import loudness

SESSION = ROOT / "build" / "rising"
ORDER = [
    ("lead", "Melody"),
    ("guitar", "Open D"),
    ("edge", "Driven guitars"),
    ("distance", "Water & calls"),
    ("bass", "Bass"),
    ("drums", "Drums"),
    ("strings", "Bowed strings"),
    ("reverse", "Reversed tails"),
    ("room", "Room & delay"),
]


def read(path):
    x, r = sf.read(path, dtype="float32")
    if r != SR or x.ndim != 2 or x.shape[1] != 2:
        raise ValueError("Unaligned listening source")
    return x


def wave(x):
    step = len(x) // 440
    blocks = x[: 440 * step].reshape(440, -1)
    peak = np.max(abs(blocks), axis=1)
    return np.rint(255 * (peak / max(peak.max(), 0.0001)) ** 0.69).astype(int).tolist()


def main():
    folder = SESSION / "print"
    credit = attribution(json.loads((folder / "score.json").read_text()))
    master = read(folder / "mix.wav")
    alt = read(SESSION / "compare" / "mix.wav")
    if master.shape != alt.shape:
        raise ValueError("Cut lengths differ")
    clips = {}
    sets = []

    def encode(path):
        clips[path.stem] = base64.b64encode(path.read_bytes()).decode("ascii")

    def clip(folder, key, x):
        wav = folder / (key + ".wav")
        audio(wav, x, "The Water Is Rising – " + key, credit)
        out = wav.with_suffix(".mp3")
        compress(wav, out, 192)
        encode(out)

    def page(
        tab, title, tag, intro, label, blurb, tracks, sound, pick=0, chapters=None
    ):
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
                d=min(len(x) for x in sound) / SR,
                wave=[wave(x) for x in sound],
            )
        )

    page(
        "The band",
        "The Water Is Rising",
        "Session 02   /   D major   /   117 BPM",
        "A harbor call becomes a guitar line. The band leaves twice, and the same three notes bring us back to shore.",
        "Inside the mix",
        "M mutes a track. S lets you hear a group on its own. Try Melody with Water & calls at the first break, then add the drums.",
        ORDER,
        [master],
        chapters=[
            (0, "Harbor"),
            (8.36, "Open D"),
            (16.05, "Melody"),
            (28.86, "Build"),
            (37.05, "Break"),
            (41.18, "Drop"),
            (57.03, "Bridge"),
            (61.45, "Bend"),
            (69.26, "Release"),
        ],
    )

    with tempfile.TemporaryDirectory() as d:
        folder2 = Path(d)
        for key, _ in ORDER:
            stem = read(folder / "stems" / (key + ".flac"))
            if len(stem) != len(master):
                raise ValueError(key)
            clip(folder2, key, stem)

        def pair(key, start, end, after, tail):
            # Account for small differences in master gain. Match a common
            # anchor, preserving the change in contrast caused by the pause.
            anchor = slice(round(after * SR), round(tail * SR))
            gain = db(loudness(master[anchor]) - loudness(alt[anchor]))
            region = slice(round(start * SR), round(end * SR))
            xy = [trim(x, 0.043, 0.154) for x in (alt[region] * gain, master[region])]
            scale = 0.78 / max(np.max(abs(x)) for x in xy)
            for k, x in zip(("a", "b"), xy, strict=True):
                x *= scale
                clip(folder2, key + k, x)
            return xy

        page(
            "The drop",
            "How long can we leave it?",
            "Study 01   /   0:33–0:47",
            "The lead starts its next phrase before the band lands. Both versions reach the same downbeat at 0:41.",
            "Follow the slide",
            "Switch takes while the loop plays. The first beat of the chorus is about eight seconds into the loop.",
            [
                ("onea", "Keep playing", "The band keeps moving through the pickup."),
                (
                    "oneb",
                    "Leave the space",
                    "The low end cuts out. A distant call answers before the guitar slides up into the downbeat.",
                ),
            ],
            pair("one", 33.0, 47.33, 42.0, 46.5),
            pick=1,
        )
        page(
            "The bridge",
            "What does that D mean?",
            "Study 02   /   0:53–1:04",
            "The guitar plays D just before the band comes in. Listen to the bass underneath it, about four seconds into this loop.",
            "Hear the chord change",
            "Both versions keep the same high melody and move through C to D. The first chord changes.",
            [
                ("twoa", "D major", "D is the root. The band comes straight home."),
                (
                    "twob",
                    "B♭ major 7",
                    "D is the third. The bass steps up a semitone from A to B♭, then climbs through C to D.",
                ),
            ],
            pair("two", 53.47, 64.36, 53.52, 56.78),
            pick=1,
        )
        window = slice(round(56.55 * SR), round(70.84 * SR))
        single = read(folder / "stems" / "lead.flac")[window]
        answers = (
            read(folder / "stems" / "distance.flac")[window]
            + read(folder / "stems" / "edge.flac")[window]
        )
        parts = [single, single + answers, master[window]]
        for key, x in zip(["alone", "duet", "together"], parts, strict=True):
            level = min(db(-17.1 - loudness(x)), 0.81 / np.max(abs(x)))
            clip(folder2, key, trim(x * level, 0.025, 0.21))
        page(
            "The guitar",
            "A note under pressure",
            "Guitar close-up   /   0:56–1:11",
            "Start with the lead. At the sustained bend, the pick comes through first and the pitch takes a moment to settle.",
            "Pull the band apart",
            "Switch without restarting. The bend comes about five seconds into the loop.",
            [
                (
                    "alone",
                    "Lead alone",
                    "The picked melody and the recorded bend, with their amp sound.",
                ),
                (
                    "duet",
                    "Guitars & calls",
                    "Add the two driven parts and the high, distant answer.",
                ),
                (
                    "together",
                    "Full recording",
                    "Hear the note over the whole band, then follow the guitar across the cut.",
                ),
            ],
            parts,
        )

    html = (ROOT / "tools" / "deck.html").read_text()
    html = (
        html.replace("Soundings · Listening room", "The Water Is Rising · Soundings")
        .replace("01 &nbsp; Listening room", "02 &nbsp; Listening room")
        .replace("Session 01", "Session 02")
    )
    a = html.index("<details>")
    b = html.index("</details>") + len("</details>")
    html = (
        html[:a]
        + """<details><summary>Recordings and credits</summary><p>The band tab plays the nine synchronized stems before mastering. The studies use compressed previews. Takes B in both transition studies are from the record. The other takes were rendered from alternate scores.</p>
    <p>Includes edited, filtered and repitched excerpts of <a href="https://freesound.org/s/201110/">Electric Guitar1 by 18hiltc</a> and edited <a href="https://github.com/sfzinstruments/SalamanderGrandPiano">Salamander Grand Piano v3</a> by Alexander Holm, retuned by Markus Fiedler, both under <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>. Slides by marvman. Field recordings by monotraum and richwise. Additional instruments by Karoryfer Samples, Meta Open Sound, VSCO 2 CE, Virtuosity Drums, deadrobotmusic and eqavox. See the session credits for individual sources.</p></details>"""
        + html[b:]
    )
    html = html.replace("__SETS__", json.dumps(sets, ensure_ascii=False)).replace(
        "__AUDIO__", json.dumps(clips)
    )
    dest = SESSION / "Listening-room.html"
    dest.write_text(html)
    print(dest, len(clips), dest.stat().st_size)


if __name__ == "__main__":
    main()
