"""Deliver the four aligned renders, lyric rehearsal player, and the session."""

import json
import shutil
import sys
import zipfile
from pathlib import Path

import soundfile as sf

from tools.sketch.static_release import data_uri, waveform

from .book import commit, score
from .chart import BUILD, FILE, OUT, SECONDS, SONG, SR, TRACKS, N, at
from .mix import BAND, VOX

HERE = Path(__file__).parent
RENDERS = {"mix": FILE, "sing": "Sing-along", "band": "Instrumental", "guitars": "Guitars"}
PAGES = Path.home() / "sapien-core/.local/t3-artifacts/soundings"
LIVE = PAGES / "come-on-thunder.html"
DOCS = [
    "Lyrics.txt",
    "Lyrics.lrc",
    "Chords.txt",
    "Score.json",
    "Singing-notes.txt",
    "Syllables.csv",
    "Melody-and-chords.mid",
    "Session.txt",
]

NOTES = """Come On, Thunder
Written and arranged in Soundings

A half-hour break at a town pool, the summer before one of the guards leaves.
The clock starts at 0.320 seconds. D major, 4/4, 104 quarter notes per minute.
The lead spans F sharp 3 through B4. You can sing it an octave lower.

Open Listen.html with a browser. The audio and lyrics are embedded for offline
use. In the full song, the synthetic hum models the melody and phrasing.
The words are there for you to sing. Sing along keeps the group answers,
including both wordless interludes. Instrumental removes all three voice tracks.
Guitars plays the five guitar parts by themselves.

Open the 16 stereo tracks at time zero, with no time stretch. They are 48 kHz
floating point WAV files, with levels, panning and individual effects printed.
The full mix also has bus EQ, compression, soft saturation and limiting.
The four stereo prints are mastered separately. Use the stems for remixing.

Guide       Hummed line, quiet octave and phrase echoes
Harmony     Supporting parts tied to the lead
Ohs         Open vowel group, short answers and both featured vocal breaks
Skip        The recurring picked melody
Strum       Drop D acoustic in the left channel
Capo        Second acoustic, capo 2, on the right
Palm        Short, muted guitar chords
Electric    Bent and sustained replies
Bass        Electric bass and low reinforcement
Kick        Foot pulse
Hands       Handclaps, rim and short snare
Roll        Low floor tom
Bows        Separate cello and violin lines
Ripples     Vibraphone, reversed chord swells and the guitar delay
Chimes      A few high pairs of harmonics
Room        Shared instrumental room

Lyrics.lrc gives line entries. Score.json holds each line as a list of
[entry in seconds, MIDI pitch, length in seconds, syllable]. A trailing
hyphen joins syllables. A dot holds the previous vowel on a different pitch.
Syllables.csv separates the consonant lead-in from the intended vowel,
release and stress. Consonant timings are estimates for a human singer.
The MIDI has a conductor, lyric melody, wordless top line, drop D voicings
and bass roots. It gives the pitches and harmonic rhythm for arranging.
The recorded guitar and bass parts have their own picking and passing notes.

Sources
The acoustic guitars, hum, open vowels, chimes and low reinforcement were
synthesized. There is no audio from any of the listening references in the song.
Guitar performance statistics derived from GuitarSet, Q. Xi, R. Bittner,
J. Pauwels, X. Ye and J. P. Bello, ISMIR 2018.
https://zenodo.org/records/3371780  ·  https://creativecommons.org/licenses/by/4.0/

Recorded single notes and percussion, edited, repitched, arranged and mixed
under CC0 1.0. https://creativecommons.org/publicdomain/zero/1.0/
Virtuosity Drums, Karoryfer Swirly Drums, Frankensnare, Shinyguitar and
Pastabass, Body Percussion, Versilian Community Sample Library and VSCO 2
Community Edition. Electric swells use the Shinyguitar single-note bank.
"""


def audio():
    OUT.mkdir(exist_ok=True, parents=True)
    for k, title in RENDERS.items():
        for ext in (".mp3", ".wav"):
            path = BUILD / (k + ext)
            inf = sf.info(path)
            assert inf.channels == 2 and inf.samplerate == SR and inf.frames == N, (k, inf)
            if ext == ".wav":
                assert inf.subtype == "PCM_24"
            dest = OUT / (title + ext)
            shutil.copyfile(path, dest)
            assert dest.stat().st_size == path.stat().st_size
        print(title, inf.frames, inf.samplerate, inf.subtype, flush=True)


def player():
    common = (HERE.parent / "sketch/static_player.html").read_text().split('<section class="cover">')[0]
    for a, b in [
        ("Stay Till the Static", SONG),
        ("__LABEL__", "Lyrics &amp; practice"),
        ("#101c28", "#0b232a"),
        ("#ffbf82", "#ffca87"),
        ("#b4c6d4", "#b6cecd"),
        ("#87a1b5", "#94b8b9"),
        ("#273e52", "#235058"),
        ("#0d1926a6", "#071d22bd"),
        ("#afc5d2", "#b0cacb"),
        ("#839dad", "#96b3b4"),
        ("#4b6677", "#456f72"),
    ]:
        common = common.replace(a, b)
    css, body = (HERE / "player.html").read_text().split("<!-- content -->")
    page = common.replace("</style>", css + "</style>") + (HERE / "cover.html").read_text() + body
    chart, stress, phrases, _ = score()
    sections = [
        ["Start", 0],
        ["Strum", at(4) - 0.22],
        ["Verse 1", at(8, -0.94)],
        ["On break", at(16, -0.43)],
        ["Chorus 1", at(20, -1.71)],
        ["First ohs", at(27, 2.69)],
        ["Verse 2", at(30, -1.49)],
        ["The map", at(38, -1.57)],
        ["Chorus 2", at(42, -1.75)],
        ["Big ohs", at(49, 2.23)],
        ["Bridge", at(54, -1.25)],
        ["Last chorus", at(62, -1.9)],
        ["Lift", at(64, -1.69)],
        ["One more", at(70, -1.64)],
        ["Coda", at(72, -1.14)],
        ["Last chord", at(75, -1.63)],
    ]
    obj = dict(
        duration=SECONDS,
        score=chart,
        stress=stress,
        phrases=phrases,
        sections=sections,
        waves={k: waveform(OUT / (v + ".wav")) for k, v in RENDERS.items()},
    )
    files = {k: data_uri(OUT / (v + ".mp3")) for k, v in RENDERS.items()}
    page = page.replace("__SONG__", json.dumps(obj, ensure_ascii=False)).replace(
        "__FILES__", json.dumps(files)
    )
    assert all(s not in page for s in ["Stay Till", "A beat behind", "__SONG__", "__FILES__", "__LABEL__"])
    (OUT / "Listen.html").write_text(page)
    print("Player", len(page), flush=True)


def publish():
    assert PAGES.is_dir()
    src = OUT / "Listen.html"
    target = LIVE.with_suffix(".tmp")
    shutil.copyfile(src, target)
    assert src.read_bytes() == target.read_bytes()
    target.replace(LIVE)
    print(LIVE, LIVE.stat().st_size)


def session():
    (OUT / "Session.txt").write_text(NOTES)
    target = OUT / (FILE + "-session.zip")
    stage = target.with_suffix(".partial")
    with zipfile.ZipFile(stage, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
        paths = DOCS + ["Listen.html"] + [v + s for v in RENDERS.values() for s in [".mp3", ".wav"]]
        for path in paths:
            archive.write(OUT / path, f"{FILE}/{path}")
        for name in BAND + VOX:
            file = TRACKS / (name + ".wav")
            inf = sf.info(file)
            assert inf.frames == N and inf.channels == 2 and inf.samplerate == SR and inf.subtype == "FLOAT"
            archive.write(file, f"{FILE}/Tracks/{name}.wav")
    with zipfile.ZipFile(stage) as archive:
        assert len(archive.namelist()) == len(paths) + len(BAND) + len(VOX)
        assert archive.testzip() is None
    stage.replace(target)
    print("Archive verified", len(paths), len(BAND) + len(VOX), target.stat().st_size, flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        {"score": commit, "audio": audio, "player": player, "publish": publish, "session": session}[arg]()
