"""A single-file player, synchronized masters, and the importable session."""

import json
import shutil
import sys
import zipfile
from pathlib import Path

import soundfile as sf

from tools.sketch.static_release import data_uri, waveform

from .book import phrases, save, score
from .chart import OUT, SR, TITLE, s
from .mix import BAND, FILE, RENDERS, TRACKS

HERE = Path(__file__).parent
ART = Path.home() / "sapien-core/.local/t3-artifacts/soundings"
PAGE = ART / (FILE.lower() + ".html")
MASTER = round(s.seconds * SR)
DOCS = [
    "Singing-notes.txt",
    "Lyrics.lrc",
    "Lyrics.txt",
    "Melody-and-chords.mid",
    "Score.json",
    "Syllables.csv",
    "Chords.txt",
    "Session.txt",
]
NOTES = """What Did You Tell the Crows?
Soundings

F sharp minor, 4/4, 152 bpm. The first downbeat is 0.116 s into every file.
The lead spans F sharp 3 to G sharp 4. The song runs 2 minutes 27 seconds.

Open Listen.html in a browser. The music, timed words and practice loops are
all in the file. A synthesized voice hums the lead. The lyrics are for you to
sing. Sing along leaves the supporting voices in. Instrumental takes out all
voices and keeps the whistle. Guitars isolates the seven guitar tracks.

Import all 15 stereo WAV tracks at zero with no time stretch. They are 48 kHz
float with individual levels, automation, panning and effects printed. The
stereo masters add bus processing and limiting. They are 24-bit PCM.

Guide      Hummed melody, quiet octave, moving vowels and vocal echoes
Ohs        Group answers and the high part in the final chorus
Whistle    Two falling notes and the last call
Guitar     Low acoustic, capo 2
High       High acoustic, capo 4
Dirty      Short electric octave part, little descending runs
Upbeats    Clipped triads on the offbeats
Highwire   Bent electric doubles of the whistle
Scatter    The two laughs and the fast figure after the clap
Swing      Electric chords pulsing on alternating sides
Bass       Electric bass with low reinforcement
Kick       Kick, low thump and short kit fills through some stops
Backbeat   Rim, handclaps, snare and toms
Knocks     Five taps, the exposed clap and snaps
Room       Shared reflections of the instruments

The MIDI gives the lead, lyrics, chord changes of the lower hand and bass
roots. The tracks have their own playing rhythms. The MIDI and Score.json use
the start of each syllable. Each score entry gives time in seconds, pitch,
duration and text. A hyphen joins syllables. Syllables.csv also gives vowel
targets and intended accents. Consonant leads are estimates for a singer.

The acoustic guitars, voices, whistle, pitched taps and sub were synthesized.
No audio from the listening references plays in the song.
Guitar performance statistics derived from GuitarSet by Q. Xi, R. Bittner,
J. Pauwels, X. Ye and J. P. Bello, ISMIR 2018.
https://zenodo.org/records/3371780  ·  https://creativecommons.org/licenses/by/4.0/

Edited and repitched single notes and percussion under CC0 1.0 from
Karoryfer Samples' Emilyguitar, Shinyguitar, Pastabass, Frankensnare and
Swirly Drums, Virtuosity Drums and sfzinstruments Body Percussion.
https://creativecommons.org/publicdomain/zero/1.0/
"""


def sounds():
    for label in RENDERS.values():
        for ext in [".wav", ".mp3"]:
            path = OUT / (label + ext)
            i = sf.info(path)
            assert (i.samplerate, i.frames, i.channels) == (SR, MASTER, 2), i
            assert ext == ".mp3" or i.subtype == "PCM_24"
    print("All four arrangements", MASTER, SR, flush=True)


def player():
    chart, stress, _ = score()
    groups = phrases(chart)

    def t(row):
        return round(chart[row][0][0] - 0.32, 4)

    sections = [
        ["Start", 0],
        ["Verse 1", t(0)],
        ["Count to five", t(8)],
        ["Tap tap", t(14)],
        ["Chorus 1", t(15)],
        ["Two notes", t(17)],
        ["They know", t(21)],
        ["Black sun", t(28)],
        ["Clap", t(30)],
        ["Last name", t(36)],
        ["Chorus 2", t(43)],
        ["Cross the road", t(51)],
        ["Can you?", t(56)],
        ["Blue", t(60)],
        ["Last chorus", t(63)],
        ["Last call", t(69)],
    ]
    links = {
        key: next(j for j, c in enumerate(groups) if c["a"] == idx)
        for key, idx in {
            "#chorus": 15,
            "#whistle": 17,
            "#sun": 28,
            "#clap": 30,
            "#bridge": 56,
            "#last": 63,
        }.items()
    }
    common = (HERE.parent / "sketch/static_player.html").read_text().split('<section class="cover">')[0]
    for old, new in [
        ("Stay Till the Static", TITLE),
        ("__LABEL__", "Lyrics &amp; practice"),
        ("#101c28", "#1d1821"),
        ("#ffbf82", "#ffa174"),
        ("#fff4df", "#fff4e3"),
        ("#b4c6d4", "#dbc5c5"),
        ("#87a1b5", "#c4a5a8"),
        ("#273e52", "#3e2936"),
        ("#0d1926a6", "#1c1321ba"),
        ("#afc5d2", "#ddc5c0"),
        ("#839dad", "#b7989d"),
        ("#4b6677", "#82535c"),
        ("#c6d3de", "#dbcaca"),
        ("#dfebef", "#f8e9e5"),
        ("#afc8dd38", "#f9bfad33"),
        ("#142737", "#33252f"),
    ]:
        common = common.replace(old, new)
    css, body = (HERE / "player.html").read_text().split("<!-- content -->")
    html = common.replace("</style>", css + "</style>") + (HERE / "cover.html").read_text() + body
    data = dict(
        duration=MASTER / SR,
        score=chart,
        stress=stress,
        phrases=groups,
        sections=sections,
        links=links,
        waves={k: waveform(OUT / (name + ".wav")) for k, name in RENDERS.items()},
    )
    files = {k: data_uri(OUT / (name + ".mp3")) for k, name in RENDERS.items()}
    html = (
        html.replace("__DURATION__", str(data["duration"]))
        .replace("__SONG__", json.dumps(data, ensure_ascii=False))
        .replace("__FILES__", json.dumps(files))
    )
    assert all(
        old not in html
        for old in ["Stay Till", "Thunder", "__SONG__", "__FILES__", "__DURATION__", "#glitter", "__LABEL__"]
    )
    (OUT / "Listen.html").write_text(html)
    print("Player", len(html), flush=True)


def publish():
    assert ART.is_dir()
    target = PAGE.with_suffix(".tmp")
    src = OUT / "Listen.html"
    shutil.copyfile(src, target)
    assert src.read_bytes() == target.read_bytes()
    target.replace(PAGE)
    print(PAGE, PAGE.stat().st_size, flush=True)


def archive():
    (OUT / "Session.txt").write_text(NOTES)
    target = OUT / (FILE + "-session.zip")
    tmp = target.with_suffix(".partial")
    paths = [*DOCS, "Listen.html", *[name + ext for name in RENDERS.values() for ext in [".wav", ".mp3"]]]
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for p in paths:
            z.write(OUT / p, FILE + "/" + p)
        for name in BAND + ["Guide", "Ohs"]:
            p = TRACKS / (name + ".wav")
            i = sf.info(p)
            assert (i.frames, i.channels, i.samplerate, i.subtype) == (MASTER, 2, SR, "FLOAT")
            z.write(p, FILE + "/Tracks/" + p.name)
    with zipfile.ZipFile(tmp) as z:
        assert len(z.namelist()) == len(paths) + 15 and z.testzip() is None
    tmp.replace(target)
    print(target, target.stat().st_size, flush=True)


if __name__ == "__main__":
    sounds()
    if "score" in sys.argv:
        save()
    if "player" in sys.argv:
        player()
    if "publish" in sys.argv:
        publish()
    if "archive" in sys.argv:
        archive()
