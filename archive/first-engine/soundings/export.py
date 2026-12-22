"""Local-only exports. MIDI is the score sketch. Audio stems carry the articulations."""

import json
import subprocess
import shutil
from pathlib import Path
import soundfile as sf
import numpy as np
from . import SR
from .engine import sessions, produce
from .midi import sketch
from time import perf_counter

ATTRIBUTION = (
    "Soundings instrumental. Includes processed samples of Salamander Grand Piano v3, Alexander Holm, retuned version by Markus Fiedler, "
    "https://github.com/sfzinstruments/SalamanderGrandPiano CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ . "
    "Harbor recordings by monotraum and richwise. Includes Meta Open Sound, Karoryfer, VSCO 2 CE, Virtuosity Drums, eqavox and deadrobotmusic samples. See project credits."
)


BEND_CREDIT = (
    ' "Electric Guitar1" by 18hiltc (https://freesound.org/s/201110/) '
    "CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). "
    "Excerpt edited, filtered, repitched and mixed. Slides by marvman. Emilyguitar by Karoryfer Samples."
)


LIVE_CREDIT = (
    " Rigging and wind from Shipyard 1, 4 and 6 by timsc (Freesound 179900, 179906, 179904, CC0)."
    " Slides by marvman. Emilyguitar by Karoryfer Samples."
)


def attribution(song):
    return (
        ATTRIBUTION
        + (BEND_CREDIT if any(n["touch"] == "cry" for n in song["melody"]) else "")
        + (LIVE_CREDIT if song.get("performance") == "live" else "")
    )


def audio(path, y, title, credit=ATTRIBUTION):
    if not np.isfinite(y).all() or np.max(abs(y)) > 1.0:
        raise ValueError(f"{path.name} is either clipped or contains non-finite values")
    with sf.SoundFile(path, "w", samplerate=SR, channels=2, subtype="PCM_24") as out:
        out.title = title
        out.comment = credit
        out.write(y)
    info = sf.info(path)
    if info.frames != len(y) or info.channels != 2 or info.subtype != "PCM_24":
        raise IOError(f"Bad export {path}")


def compress(wav, dst, rate=320):
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("FFmpeg required for MP3. Use --wav-only to skip MP3.")
    subprocess.run(
        [
            exe,
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-i",
            str(wav),
            "-map_metadata",
            "0",
            "-c:a",
            "libmp3lame",
            "-b:a",
            str(rate) + "k",
            "-id3v2_version",
            "3",
            str(dst),
        ],
        check=True,
        timeout=100,
    )


def render(score, directory, *, stems=True, mp3=True, workers=3):
    start = perf_counter()
    dest = Path(directory)
    dest.mkdir(exist_ok=True, parents=True)
    s = sessions(score, workers=workers)
    y, parts = produce(s)
    timing = dict(s.timings)
    timing["render"] = perf_counter() - start
    title = s.song["title"]
    credit = attribution(s.song)
    (dest / "score.json").write_text(
        json.dumps(s.song, indent=2, ensure_ascii=False) + "\n"
    )
    (dest / "sketch.mid").write_bytes(sketch(s.song))
    if stems:
        folder = dest / "stems"
        folder.mkdir(exist_ok=True)
        for k, v in parts.items():
            audio(folder / f"{k}.flac", v, f"{title} – {k}", credit)
        (folder / "Read me.txt").write_text(
            "All tracks are stereo, 48 kHz, 24-bit. Line up the files at zero and use unity gain without time stretching. The room track contains shared returns. Their sum is the mix before final EQ, compression, saturation, gain and fades.\n\n"
            + credit
            + "\n"
        )
    audio(dest / "mix.wav", y, title, credit)
    if mp3:
        compress(dest / "mix.wav", dest / "mix.mp3")
    timing["with_export"] = perf_counter() - start
    secs = len(y) / SR
    stats = {
        "title": title,
        "seconds": round(secs, 5),
        "frames": len(y),
        "times_s": {k: round(v, 5) for k, v in timing.items()},
        "realtime_factor": round(secs / timing["render"], 2),
        "bars_s": [round(s.at(i * 4), 6) for i in range(len(s.song["bars"]) + 1)],
    }
    (dest / "render.json").write_text(json.dumps(stats, indent=2) + "\n")
    return stats
