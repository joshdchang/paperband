"""Rehearsal player and time-aligned full song handoff."""

import filecmp
import json
import shutil
import sys
from dataclasses import asdict
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import soundfile as sf

from soundings import SR

from . import static_release as release
from .afterglow_release import INFO
from .engine import STANDARD
from .full_phrasing import check, notes
from .full_singer import STRESSES, cues, write
from .full_song import BARS, FRAMES, PRINT, ROOT, SHORT, at
from .full_voice import answer
from .static_release import NAME, clock, txt

DEST = release.FOLDER / "Full"
SONG = "Stay Till the Static"
EXTRAS = ROOT / "compare"
TITLES = {
    0: "Verse 1",
    8: "Chorus 1",
    14: "The new name",
    17: "Verse 2",
    25: "Headlights",
    27: "Chorus 2",
    33: "Bridge",
    42: "Last chorus",
}


class LongTake(release.Edition):
    @property
    def parts(self):
        return {
            **{i: v for i, v in SHORT.parts.items() if i < 22},
            22: "Guitar answer",
            24: "Verse 2",
            32: "Headlights",
            36: "Chorus 2",
            44: "Wordless answer",
            52: "Bridge",
            56: "Three steps",
            62: "Last chorus",
            64: "Full band",
            70: "Coda",
            72: "Final answer",
        }

    def shapes(self):
        for i, *row in SHORT.shapes():
            if i < 22:
                yield i, *row
        for i, (name, _, s, *changes) in enumerate(BARS, 22):
            shape = s + "".join(f"    {t + 1:g}/12 {grip}" for t, grip in changes)
            strings = tuple(
                p + 1 + int(f, 16) if f != "x" else None for p, f in zip(STANDARD, s, strict=True)
            )
            yield i, name, shape, strings, 0.63 if 36 <= i < 52 else 0.38 if i >= 52 else 0.5
        for i, *row in SHORT.shapes():
            if i >= 22:
                yield i + 40, *row


ED = LongTake(
    **{
        **asdict(SHORT),
        "folder": DEST,
        "label": "Full song",
        "frames": FRAMES,
        "audio": PRINT,
        "instrumental_notes": answer(),
        "topline": notes(),
    }
)


def score():
    check()
    DEST.mkdir(exist_ok=True, parents=True)
    write(DEST)
    release.midi(ED)
    (DEST / "Score.json").write_text(
        json.dumps(
            [[[round(t, 5), p, round(d, 5), s] for t, p, d, s in g] for g in notes()],
            ensure_ascii=False,
            indent=1,
        )
        + "\n"
    )
    lrc = ["[ti:Stay Till the Static]", "[ar:Soundings]"]
    lyrics = [SONG]
    for i, row in enumerate(ED.notes()):
        if i in TITLES:
            lyrics += ["", TITLES[i].upper()]
        lyrics.append(txt(row))
        lrc.append(f"[{clock(row[0][0])}]" + txt(row))
        if i in (16, 32, 47):
            lrc.append(f"[{clock(row[-1][0] + row[-1][2])}]")
    for f, lines in [("Lyrics.txt", lyrics), ("Lyrics.lrc", lrc)]:
        (DEST / f).write_text("\n".join(lines) + "\n")
    chart = [
        SONG,
        "",
        "D♭ major    ·    6/8    ·    dotted quarter = 56    ·    DAW quarter = 84",
        "Standard tuning, first fret capo. Names and shapes relative to capo.",
        "Read from the lowest string to the highest. Skip x. Count from 1,",
        "so 7/12 means change a finger for the second big pulse of the bar.",
        "Five bars lead into the first strum. A second guitarist uses capo 6.",
    ]
    names = {"Fwide": "F", "C9": "Cadd9", "Gsus": "Gsus4"}
    for i, key, grip, _, _ in ED.shapes():
        if i in ED.parts:
            chart += ["", ED.parts[i].upper()]
        chart.append(f"{clock(at(i))}   {i + 5:02}    {names.get(key, key):9} {grip}")
    (DEST / "Chords.txt").write_text("\n".join(chart) + "\n")
    description = (
        INFO.replace("Afterglow", "Full song")
        .replace("Original production sketch", "Full production")
        .replace(
            "The first 15.4 seconds retain the earlier stereo master, crossfaded through 17.6.\nWithout-cello-and-vibraphone.mp3 is the same take without those two tracks.",
            "The opening and the last ringing chords fade into the Afterglow master.\nThe guide mix raises the hum against the band for singing practice.",
        )
        .replace(
            "After the last lyric the guide hums a wordless answer, included in the MIDI.",
            "Both wordless passages are included in the MIDI. The syllable cues start\nwith the consonants. Syllables.csv also gives vowel targets and releases.",
        )
    )
    (DEST / "Session.txt").write_text(description)
    print("Wrote", len(ED.notes()), "lyric lines and", len(list(ED.shapes())), "guitar bars.", flush=True)


def guitars():
    release.encode(ED, EXTRAS, [])


def audio():
    for src, label in [
        (PRINT / "mix", NAME),
        (PRINT / "band", "Instrumental"),
        (PRINT / "practice", "Vocal-guide"),
        (EXTRAS / "guitars", "Guitars"),
    ]:
        for suffix in (".mp3", ".wav"):
            path = src.with_suffix(suffix)
            info = sf.info(path)
            assert info.frames == FRAMES and info.channels == 2 and info.samplerate == SR, (path, info)
            final = DEST / (label + suffix)
            if not final.exists() or not filecmp.cmp(path, final, shallow=False):
                shutil.copyfile(path, final)
    shutil.copyfile(ROOT / "beat.mp3", DEST / "A-beat-behind.mp3")


def session():
    files = [
        "Lyrics.txt",
        "Lyrics.lrc",
        "Score.json",
        "Chords.txt",
        "Session.txt",
        "Melody-and-chords.mid",
        "Singing-notes.txt",
        "Syllables.csv",
        NAME + ".mp3",
        NAME + ".wav",
        "Instrumental.mp3",
        "Instrumental.wav",
        "Guitars.mp3",
        "Vocal-guide.mp3",
        "A-beat-behind.mp3",
    ]
    work = ROOT / "session.zip"
    paths = sorted((PRINT / "Tracks").glob("*.wav"))
    assert len(paths) == ED.count
    with ZipFile(work, "w", compression=ZIP_STORED) as z:
        for name in files:
            z.write(DEST / name, name)
        for f in paths:
            info = sf.info(f)
            assert (info.frames, info.channels, info.samplerate, info.subtype) == (FRAMES, 2, SR, "FLOAT")
            z.write(f, "Tracks/" + f.name)
            print(f.stem, flush=True)
    with ZipFile(work) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files) + ED.count
    work.replace(DEST / (NAME + "-session.zip"))
    print("Session checked", flush=True)


def player():
    orig = Path(__file__).with_name("static_player.html").read_text()
    top = orig.split('<div class="panel">')[0]
    template = Path(__file__).with_name("full_player.html").read_text()
    css, content = template.split("<!-- content -->")
    page = top.replace("</style>", css + "</style>") + content
    groups = {
        "mix": PRINT / "mix",
        "guide": PRINT / "practice",
        "band": PRINT / "band",
        "guitars": EXTRAS / "guitars",
    }
    files = {key: release.data_uri(f.with_suffix(".mp3")) for key, f in groups.items()}
    waves = {key: release.waveform(f.with_suffix(".wav")) for key, f in groups.items()}
    starts = [
        ["Start", 0],
        ["Drop", at(-4) - 0.45],
        ["Verse 1", 22.76],
        ["Chorus 1", 40.28],
        ["New name", 57.48],
        ["Verse 2", 70.03],
        ["Lights", 87.13],
        ["Chorus 2", 96.15],
        ["Strings", 113.16],
        ["Bridge", 129.87],
        ["Last chorus", 151.83],
        ["Outro", 168.96],
    ]
    obj = dict(
        duration=FRAMES / SR,
        sections=starts,
        score=json.loads((DEST / "Score.json").read_text()),
        stress=STRESSES,
        phrases=cues(),
        waves=waves,
    )
    page = (
        page.replace("__LABEL__", "Full song")
        .replace("__SONG__", json.dumps(obj, ensure_ascii=False))
        .replace("__FILES__", json.dumps(files))
    )
    (DEST / "Listen.html").write_text(page)
    print("Player", len(page), flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        {"score": score, "guitars": guitars, "audio": audio, "session": session, "player": player}[arg]()
