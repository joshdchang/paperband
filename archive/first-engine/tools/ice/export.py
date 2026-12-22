"""Local session delivery. All tracks start at the first frame of the print."""

import argparse
from pathlib import Path
import subprocess
import zipfile
import struct
import numpy as np
import soundfile as sf
from soundings.midi import PPQ, _track, _meta
from .score import DIR, LAB, SR, BEAT, at, N, bars
from .words import lead
from .felt import notes
from .maple import part
from .foot import pattern

OUT = Path.home() / "Downloads/Cold-Enough"
CREDIT = """Piano calibration uses modal measurements of Salamander Grand Piano V3 by Alexander Holm, retuned by Markus Fiedler. The isolated notes were trimmed, downmixed and fitted to a synthesized string model. No sample playback.
https://github.com/sfzinstruments/SalamanderGrandPiano
Creative Commons Attribution 3.0  https://creativecommons.org/licenses/by/3.0/"""
CHANNELS = (
    "Acoustic",
    "Wire",
    "High steel",
    "Spring",
    "Ensemble",
    "Surface",
    "Low",
    "Kick",
    "Kit",
    "Room",
    "Amp",
    "Piano",
)


def listen():
    for key in ["Instrumental", "Melody"]:
        title = "Cold Enough • " + ("Band" if key == "Instrumental" else "Piano melody")
        src = LAB / (key + ".wav")
        for ext, opts in [
            ("mp3", ["-codec:a", "libmp3lame", "-b:a", "320k"]),
            ("flac", ["-codec:a", "flac", "-sample_fmt", "s32"]),
        ]:
            dest = OUT / (key + "." + ext)
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(src),
                    "-map_metadata",
                    "-1",
                    "-vn",
                    *opts,
                    "-metadata",
                    "title=" + title,
                    "-metadata",
                    "artist=Soundings",
                    "-metadata",
                    "comment=" + CREDIT,
                    str(dest),
                ],
                check=True,
                timeout=120,
            )
            info = sf.info(dest)
            assert (info.samplerate, info.channels, info.frames) == (SR, 2, N), info
            if ext == "flac":
                assert info.subtype == "PCM_24"
                with sf.SoundFile(src) as raw, sf.SoundFile(dest) as y:
                    for block in raw.blocks(48000, dtype="int32"):
                        assert np.array_equal(block, y.read(len(block), dtype="int32"))
            print(dest, flush=True)


def clock(t):
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def texts():
    ls = lead()
    txt = ["Cold Enough", ""]
    synced = ["[ti:Cold Enough]", "[ar:Soundings]"]
    for phrase in ls:
        if phrase.name in ("ja", "f1", "ka", "m1", "za", "ze"):
            txt.append("")
        txt.append(phrase.lyric)
        synced.append("[" + clock(phrase.onset) + "]" + phrase.lyric)
    (OUT / "Lyrics.txt").write_text("\n".join(txt) + "\n")
    (OUT / "Cold Enough.lrc").write_text("\n".join(synced) + "\n")
    chart = ["Bar,Time,Section,Chord,Fingering_capo_2,Push_in_beats"]
    from .score import SHAPES

    for b in bars:
        chord = {"Es": "Esus4", "D": "Dadd9", "D9": "Dadd9"}.get(b.chord, b.chord)
        chart.append(
            f"{b.index + 1},{clock(at(b.index * 4 + b.push))},{b.part},{chord},{SHAPES[b.chord]},{b.push}"
        )
    (OUT / "Chart.csv").write_text("\n".join(chart) + "\n")
    (OUT / "Session.txt").write_text(
        """Cold Enough
A major  •  126 BPM  •  4/4  •  Capo 2
The first downbeat is 165 ms after the files start. Import at zero with time stretching off. The CSV uses sounding chord names with capo-relative fingerings. An anticipated change is marked −0.5 and timed on the preceding eighth note.

The two masters have no voices. Instrumental leaves room for a singer. Melody adds the piano, one octave up for clarity. The lyrics follow the phrasing of this tune, with some repeated words sharing a note.

The archive has twelve post-fader stereo tracks at 48 kHz and 24 bits. Tracks 1–11 make up the band. Add track 12 for the guide. Room and Amp are shared returns, so mute them as well to hear a part completely dry of those effects. The stereo masters have separate bus compression, EQ, limiting and gain. Leave all stem faders at unity and allow headroom on your mix bus.

The MIDI file has the proposed singing pitches, the two acoustic parts, a kick outline, section labels and timed lyrics. It is an edit map. The actual instrument renders also include pitch motion, string release and acoustic interactions.

"""
        + CREDIT
        + "\n"
    )


def midi():
    def tick(t):
        return int(round(t / BEAT * PPQ))

    end = tick(N / SR)
    master = [
        (0, 0, _meta(3, "Cold Enough")),
        (0, 1, b"\xff\x51\x03" + round(1e6 * BEAT).to_bytes(3, "big")),
        (0, 1, b"\xff\x58\x04\x04\x02\x18\x08"),
        (0, 2, b"\xff\x59\x02\x03\x00"),
    ]
    for b in bars:
        if not b.index or bars[b.index - 1].part != b.part:
            master.append((tick(at(b.index * 4)), 1, _meta(6, b.part)))
    for phrase in lead():
        master.append((tick(phrase.onset), 2, _meta(5, phrase.lyric)))
    tracks = [_track(master, end)]

    def line(name, ch, program, events):
        data = [(0, 0, _meta(3, name)), (0, 1, bytes([192 + ch, program]))]
        for a, b, p, v in events:
            data.extend(
                [
                    (
                        tick(a),
                        3,
                        bytes([144 + ch, p, int(np.clip(round(109 * v), 1, 126))]),
                    ),
                    (tick(b), 2, bytes([128 + ch, p, 0])),
                ]
            )
        return _track(data, end)

    tracks.append(
        line(
            "Sing here",
            0,
            0,
            [(at(q), at(q + d * 0.96), p, v) for q, p, d, v in notes()],
        )
    )
    for hand in (0, 1):
        seq, _ = part(hand, len(bars))
        tracks.append(
            line(
                "Guitar " + str(hand + 1),
                1 + hand,
                25,
                [(e.start, e.stop, e.note, e.force) for e in seq],
            )
        )
    tracks.append(
        line(
            "Kick outline",
            9,
            0,
            [
                (at(b.index * 4 + q), at(b.index * 4 + q) + 0.097, 36, 0.94)
                for b in bars
                for q in pattern(b)
            ],
        )
    )
    (OUT / "Cold Enough.mid").write_bytes(
        b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks)
    )


def session():
    scratch = LAB / "tracks"
    scratch.mkdir(exist_ok=True)
    archive = OUT / "Cold-Enough-session.zip"
    with zipfile.ZipFile(archive, "w") as z:
        for f in [
            "Session.txt",
            "Lyrics.txt",
            "Cold Enough.lrc",
            "Cold Enough.mid",
            "Chart.csv",
        ]:
            z.write(OUT / f, f)
        for i, key in enumerate(CHANNELS):
            src = np.load(DIR / "prints" / (key + ".npy"), mmap_mode="r")
            assert src.shape == (N, 2) and np.isfinite(src).all()
            peak = np.abs(src).max()
            assert peak < 1, (key, peak)
            name = f"{i + 1:02d} {key}.flac"
            file = scratch / name
            sf.write(file, src, SR, "PCM_24")
            info = sf.info(file)
            assert (
                info.frames == N and info.subtype == "PCM_24" and info.samplerate == SR
            )
            with sf.SoundFile(file) as y:
                for off in range(0, N, SR * 5):
                    a = src[off : off + SR * 5]
                    assert np.max(np.abs(y.read(len(a), dtype="float32") - a)) <= 2**-22
            z.write(file, "Tracks/" + name)
            print(name, peak, flush=True)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist()) == 17


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--masters-only", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    listen()
    texts()
    midi()
    if not args.masters_only:
        session()
