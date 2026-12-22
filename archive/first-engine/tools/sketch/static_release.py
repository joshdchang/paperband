"""Listening room and the aligned handoff for Stay Till the Static."""

import base64
from dataclasses import dataclass
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from zipfile import ZipFile, ZIP_STORED

import numpy as np
import soundfile as sf
from soundings import SR
from soundings.midi import _track, _meta, PPQ
from .engine import STANDARD, fretted
from .first_light import CHART, CHANGES, START, DEST, SIZE, U
from .first_light_space import tape
from .static import OUT, lines

NAME = "Stay-Till-the-Static"
FOLDER = Path.home() / "Downloads" / NAME
ART = Path.home() / "sapien-core/.local/t3-artifacts/soundings"
PRINT = DEST / "print"
TITLES = {0: "Verse", 8: "Chorus", 14: "The new name", 17: "Return"}
PARTS = {
    -3: "Radio",
    0: "Guitars",
    2: "Verse",
    10: "Chorus",
    18: "The new name",
    22: "Return",
    24: "Full band",
    30: "Coda",
}


@dataclass(frozen=True)
class Edition:
    label: str = "First Light"
    folder: Path = FOLDER
    audio: Path = PRINT
    earlier: Path = OUT / "print" / "mix"
    frames: int = SIZE
    shift: float = 0.0
    lead_bars: int = 0
    intro: str = "The opening plays three bars of the refrain through the radio."
    extra_sections: tuple = ()
    grips: tuple = ()
    topline: tuple = ()
    instrumental_notes: tuple = ()
    ending_chords: tuple = ()
    count: int = 13
    comparison: str = ""
    comparison_note: str = ""
    earlier_name: str = "Earlier-mix.mp3"

    def notes(self):
        if self.topline:
            return self.topline
        return [[(t + START + self.shift, p, d, w) for t, p, d, w in row] for row in lines(CHART)]

    def at(self, i):
        return tape(i) + self.shift

    @property
    def parts(self):
        return {k: v for k, v in sorted({**PARTS, **dict(self.extra_sections)}.items()) if v}

    def shapes(self):
        # First position of each bar, with the moving top line listed
        # separately on bars where a finger changes within the stroke.
        for i in range(-self.lead_bars, len(CHANGES)):
            j = i + self.lead_bars
            if j < len(self.grips):
                name, moves = self.grips[j]
                shape = moves[0][1]
                notes = tuple(
                    None if f == "x" else p + CHART.capo + int(f, 16)
                    for p, f in zip(STANDARD, shape, strict=True)
                )
                desc = shape + "".join(f"    {at + 1:g}/12 {grip}" for at, grip in moves[1:])
                yield i, name, desc, notes, 0.48 if i < 0 else CHANGES[i][2]
            else:
                key, _, v = CHANGES[i]
                yield i, key, CHART.shapes[key], fretted(CHART, key), v
        for j, (name, shape) in enumerate(self.ending_chords):
            pitches = tuple(
                None if k == "x" else p + CHART.capo + int(k, 16) for p, k in zip(STANDARD, shape, strict=True)
            )
            yield len(CHANGES) + j, name, shape, pitches, 0.35


FIRST = Edition()


def txt(g):
    return " ".join(w[3] for w in g).replace("- ", "").replace("'", "’")


def clock(sec):
    cs = round(sec * 100)
    return f"{cs // 6000:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def song_map(ed=FIRST):
    score = ed.notes()
    lyrics = ["Stay Till the Static", ed.label]
    synced = ["[ti:Stay Till the Static]", "[ar:Soundings]"]
    for i, group in enumerate(score):
        if i in TITLES:
            lyrics += ["", TITLES[i].upper()]
        lyrics.append(txt(group))
        synced.append(f"[{clock(group[0][0])}]" + txt(group))
    synced.append(f"[{clock(score[-1][-1][0] + score[-1][-1][2])}]")
    chart = [
        "Stay Till the Static  /  " + ed.label,
        "",
        "D♭ major  ·  6/8  ·  dotted quarter = 56  ·  DAW quarter = 84",
        "Standard tuning, capo 1. Chord names below are relative to the capo.",
        ed.intro,
        f"The first strum lands at {clock(ed.at(-ed.lead_bars))} on the audio clock.",
        "",
    ]
    names = {"Fwide": "F", "C9": "Cadd9", "Gsus": "Gsus4"}
    for i, chord, shape, _, _ in ed.shapes():
        if i in ed.parts:
            chart += ["", ed.parts[i].upper()]
        chart.append(f"{clock(ed.at(i))}   {i + ed.lead_bars + 1:02}    {names.get(chord, chord):9} {shape}")
    for name, rows in [("Lyrics.txt", lyrics), ("Lyrics.lrc", synced), ("Chords.txt", chart)]:
        (ed.folder / name).write_text("\n".join(rows) + "\n")
    data = [[[round(t, 5), p, round(d, 5), s] for t, p, d, s in g] for g in score]
    (ed.folder / "Score.json").write_text(json.dumps(data, indent=1) + "\n")


def midi(ed=FIRST):
    def tick(t):
        return round(t * PPQ / (U * 2))

    end = tick(ed.frames / SR)
    tempo = round(2 * U * 1e6).to_bytes(3, "big")
    head = [
        (0, 0, _meta(3, CHART.title)),
        (0, 1, b"\xff\x51\x03" + tempo),
        (0, 2, b"\xff\x58\x04\x06\x03\x24\x08"),
        (0, 3, b"\xff\x59\x02\xfb\x00"),
    ]
    for i, part in ed.parts.items():
        head.append((tick(ed.at(i)), 4, _meta(6, part)))
    voice = [(0, 0, _meta(3, "Guide and lyrics")), (0, 1, bytes([192, 53]))]
    chords = [(0, 0, _meta(3, "Guitar shapes at concert pitch")), (0, 1, bytes([193, 25]))]
    for group in [*ed.notes(), *ed.instrumental_notes]:
        for t, note, d, word in group:
            voice.extend(
                [
                    (tick(t), 1, _meta(5, word)),
                    (tick(t), 3, bytes([144, note, 79])),
                    (tick(t + d), 2, bytes([128, note, 0])),
                ]
            )
    for b, _, _, notes, level in ed.shapes():
        for p in notes:
            if p is not None:
                chords.extend(
                    [
                        (tick(ed.at(b)), 3, bytes([145, p, round(level * 98)])),
                        (tick(ed.at(b + 1)), 2, bytes([129, p, 0])),
                    ]
                )
    data = struct.pack(">4sIHHH", b"MThd", 6, 1, 3, PPQ) + b"".join(
        _track(t, end) for t in [head, voice, chords]
    )
    (ed.folder / "Melody-and-chords.mid").write_bytes(data)


INFO = """Stay Till the Static  /  First Light
Original production sketch  ·  Soundings

The lead is a wordless hum with an electric swell. The words are in Lyrics.txt.
Lyrics.lrc follows each line. Score.json groups the syllables of each line
as [start in seconds, MIDI pitch, duration in seconds, text].

Import all 13 tracks starting at 0. They are stereo 48 kHz floating-point WAVs
with their levels, panning, effects and rides printed before the master bus.
Keep the faders at unity. Mute Guide and Voices for the instrumental arrangement.
The stereo masters also run through EQ, compression, saturation and limiting.

Guide carries the tune. Voices holds the radio reflections and octave doubles.
Acoustic and High play the low and upper guitar grips. Electric is the high bend.
Drums and Pulse are the kit layers. Wood is cut from the same outdoor sound
heard in Radio. Air and Reverse come from the band and the ringing guitars.
Bass and Strings include the passage into the minor chord under “now.”

Melody-and-chords.mid follows the audio clock, including the opening pickup.
Set the project to 6/8 at 84 quarter notes per minute. The first downbeat
is at 00:00.35. The chord track gives the held voicings at concert pitch.
Refer to Chords.txt for the corresponding frets above the first-fret capo.

Sources
The acoustic guitars and electric bends, radio signal and melody were synthesized.
No audio from the reference songs or GuitarSet plays in these tracks.
Timing, string choice and dynamics use statistics derived from GuitarSet,
Q. Xi, R. Bittner, J. Pauwels, X. Ye and J. P. Bello, ISMIR 2018.
https://zenodo.org/records/3371780  ·  https://creativecommons.org/licenses/by/4.0/

Recorded one-shots and string sections, edited, repitched, arranged and mixed
under CC0 1.0. https://creativecommons.org/publicdomain/zero/1.0/
Virtuosity Drums, Karoryfer Swirly Drums, Frankensnare and Pastabass,
Body Percussion, Versilian Community Sample Library and VSCO 2 Community Edition.
Outdoor sounds by timsc. Fragments of Shipyard 1, 4 and 6, filtered,
stretched and cut to the song. Also CC0 1.0.
https://freesound.org/s/179900/  https://freesound.org/s/179906/  https://freesound.org/s/179904/
"""


def session(ed=FIRST, description=INFO):
    ed.folder.mkdir(exist_ok=True, parents=True)
    song_map(ed)
    midi(ed)
    (ed.folder / "Session.txt").write_text(description)
    for ext in ("mp3", "wav"):
        shutil.copyfile(ed.audio / ("mix." + ext), ed.folder / (NAME + "." + ext))
        shutil.copyfile(ed.audio / ("band." + ext), ed.folder / ("Instrumental." + ext))
    shutil.copyfile(ed.earlier.with_suffix(".mp3"), ed.folder / ed.earlier_name)
    fields = [
        "Lyrics.txt",
        "Lyrics.lrc",
        "Score.json",
        "Chords.txt",
        "Melody-and-chords.mid",
        "Session.txt",
        NAME + ".wav",
        "Instrumental.wav",
        NAME + ".mp3",
        "Instrumental.mp3",
    ]
    if ed.comparison:
        fields.append(ed.earlier_name)
    stems = sorted((ed.audio / "Tracks").glob("*.wav"))
    assert len(stems) == ed.count
    with ZipFile(ed.folder / (NAME + "-session.zip"), "w", compression=ZIP_STORED) as z:
        for f in fields:
            z.write(ed.folder / f, f)
        for path in stems:
            info = sf.info(path)
            assert (info.samplerate, info.frames, info.channels) == (SR, ed.frames, 2)
            z.write(path, "Tracks/" + path.name)
    print("Session", ed.folder, flush=True)


PAIRS = ["static-sung", "a-thing-that-size", "changed-the-door"]
EXTRAS = DEST / "compare"


def encode(ed=FIRST, extras=EXTRAS, pairs=PAIRS):
    # Use the full performances to preserve the original gain matching.
    import pyloudnorm
    from soundings.dsp import db, limit

    extras.mkdir(exist_ok=True)
    guitar = sum(sf.read(ed.audio / "Tracks" / f"{s}.wav", dtype="float32")[0] for s in ["Acoustic", "High"])
    y = limit(guitar * db(-17 - pyloudnorm.Meter(SR).integrated_loudness(guitar.astype(float))), -1.35)
    sf.write(extras / "guitars.wav", y, SR, subtype="PCM_24")
    sources = [extras / "guitars.wav"] + [
        OUT / "isolated" / f"{p}-{v}.wav" for p in pairs for v in ["old", "new"]
    ]
    for path in sources:
        dest = extras / (path.stem + ".mp3")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(path), "-b:a", "192k", str(dest)], check=True, timeout=35
        )
        print(dest.name, dest.stat().st_size, flush=True)


def data_uri(p):
    return "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def waveform(path):
    x, s = sf.read(path, dtype="float32")
    return [int(v) for v in np.rint(np.array([np.mean(y**2) ** 0.29 for y in np.array_split(x, 144)]) * 150)]


def player(ed=FIRST, extras=EXTRAS, clips=None):
    group = {
        "mix": ed.audio / "mix",
        "band": ed.audio / "band",
        "early": ed.earlier,
        "guitars": extras / "guitars",
    }
    to_play = {k: data_uri(v.with_suffix(".mp3")) for k, v in group.items()}
    waves = {k: waveform(v.with_suffix(".wav")) for k, v in group.items()}
    for name in clips or PAIRS:
        for v in ["new", "old"]:
            key = name + "-" + v
            to_play[key] = data_uri(extras / (key + ".mp3"))
    score = json.loads((ed.folder / "Score.json").read_text())
    sections = [["Start", 0], ["Drop", ed.at(-ed.lead_bars)]]
    for label, i in [("Chorus", 8), ("New name", 14), ("Return", 17), ("Full band", 19)]:
        sections.append([label, score[i][0][0] - 0.105])
    if ed.ending_chords:
        sections[-1] = ["Outro", ed.at(30) - 0.64]
    old = sf.info(ed.earlier.with_suffix(".wav")).frames
    opts = dict(
        duration=ed.frames / SR,
        previous=old / SR,
        offset=(ed.frames - old) / SR,
        drop=ed.at(-ed.lead_bars),
        oldDrop=ed.at(-ed.lead_bars) if old == ed.frames else (tape(0) if clips else tape(0) - START),
        solo=2.12 if clips else 6.4,
        sections=sections,
        coda=ed.at(30),
    )
    if clips:
        opts["excerpts"] = {k: v[0] for k, v in clips.items()}
        if ed.comparison_note:
            opts["compareNote"] = ed.comparison_note
        opts["notes"] = dict(
            mix="A hum carries the melody. Tap a lyric to play from it.",
            early=ed.comparison_note or "The previous mix. Switch takes to compare the same lyric.",
            band="The full arrangement without the hum and backing voices.",
            guitars="The opening notes and both acoustic parts on their own.",
        )
    doc = Path(__file__).with_name("static_player.html").read_text()
    m, s = divmod(round(ed.frames / SR), 60)
    for k, v in dict(
        LABEL=ed.label,
        PREVIOUS=ed.comparison or ("First Light" if clips else "Earlier mix"),
        SECONDS=str(ed.frames / SR),
        TIME=f"{m}:{s:02d}",
        SCORE=json.dumps(score),
        WAVE=json.dumps(waves),
        EDITION=json.dumps(opts),
        FILES=json.dumps(to_play),
    ).items():
        doc = doc.replace("__" + k + "__", v)
    (ed.folder / "Listen.html").write_text(doc)
    print("Player", len(doc))


if __name__ == "__main__":
    for task in sys.argv[1:]:
        {"audio": encode, "session": session, "player": player}[task]()
