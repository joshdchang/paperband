"""Print private listening copies, the singer comparison and aligned stems."""

import io
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
import numpy as np
import soundfile as sf
import soxr
import pyloudnorm as pyln
from .edit import LAB, SR, path
from . import answer, mix
from tools.tide.model import trim, db


def comparison():
    meter = pyln.Meter(SR)

    def dry(p, t1, t2):
        x, s = sf.read(p)
        x = soxr.resample(x[round(t1 * s) : round(t2 * s)], s, SR)
        if x.ndim == 2:
            x = x.mean(axis=1)
        x *= db(-19 - meter.integrated_loudness(x))
        return trim(x, 0.025, 0.069)

    pause = np.zeros(round(SR * 0.55))
    a = dry(path(31), 0.518, 3.925)
    b = dry(LAB / "hiswar.wav", 0.383, 11.08)
    c = dry(LAB / "Bare.wav", 0.133, 5.588)
    joined = np.hstack([a, pause, b, pause, c])
    joined *= min(1, 0.835 / np.max(abs(joined)))
    sf.write(LAB / "Comparison.wav", joined, SR, "PCM_24")


def groups(z, folder, parts):
    g = 0.77 / max(
        0.77,
        np.max(abs(sum(parts.values()))),
        *(np.max(abs(x)) for x in parts.values()),
    )
    n = len(next(iter(parts.values())))
    for k, x in parts.items():
        assert np.isfinite(x).all() and x.shape == (n, 2)
        data = io.BytesIO()
        sf.write(data, g * x, SR, subtype="PCM_24", format="FLAC")
        z.writestr(folder + "/" + k + ".flac", data.getvalue())
    return g


def release(dest):
    dest.mkdir(parents=True, exist_ok=True)
    alt = answer.build()
    b, v = mix.build()
    comparison()
    for source, name in [
        ("Answer", "On-the-word"),
        ("White", "Full-mix"),
        ("Bare", "Vocals"),
        ("Comparison", "Same-singer"),
    ]:
        file = LAB / (source + ".wav")
        if source in ["Answer", "White"]:
            shutil.copyfile(file, dest / (name + ".wav"))
        mp3 = dest / (name + ".mp3")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(file),
                "-map_metadata",
                "-1",
                "-codec:a",
                "libmp3lame",
                "-b:a",
                "320k",
                "-metadata",
                "title=" + name.replace("-", " "),
                "-metadata",
                "album=All the Birds Go White",
                str(mp3),
            ],
            check=True,
            timeout=18,
        )
        x, s = sf.read(mp3)
        tp = 20 * np.log10(np.max(abs(soxr.resample(x, s, s * 4))))
        print(
            name,
            round(len(x) / s, 2),
            round(pyln.Meter(s).integrated_loudness(x), 2),
            round(tp, 2),
            flush=True,
        )
        assert (
            s == SR
            and abs(sf.info(file).duration - len(x) / s) < 0.03
            and np.isfinite(x).all()
            and tp < -0.1
        )
    bundle = dest / "Two-mixes-stems.zip"
    with zipfile.ZipFile(bundle, "w") as z:
        g1 = groups(z, "On the word", alt)
        g2 = groups(z, "Full mix", b | v)
        z.writestr(
            "Notes.txt",
            f"""All the Birds Go White   /   C   /   106 BPM
These are two separate arrangements of the same short passage.
Use one folder at a time. Each stereo FLAC starts at zero, 48 kHz and 24 bit.
Set all faders to unity. The shared print gain is {g1:.5f} for On the word and {g2:.5f} for Full mix.
These tracks sum before final bus processing. The listening copies include that processing.

On the word
The first two words are from the original take 28 sung in F. The rest of that line is take 31
sung in C. The lead on the return is take 8 from the longer count-in session.
Takes 29 and 32 support the first line, then 9 and 10 from the new session join on the return.
The high harmony comes from 26 and 28. A lower part is derived from 24.
The performance keeps the little step down to C at the end of the second line.

Full mix
Original takes 31 and 35 lead. Original 29, 32, 30, 22 and 33 are the doubles.
The harmony uses 26, 28, 24 and 32, including pitched parts. 10 and 23 supply the vocal tails.
Both arrangements use breaths from 24 and 35, timing edits, gentle lead tuning,
noise reduction, EQ, compression and de-essing. All instruments are synthesized.
No reference recording is in either arrangement.
""",
        )
    with zipfile.ZipFile(bundle) as z:
        assert z.testzip() is None and len(z.namelist()) == 23
        print("Stems verified", len(z.namelist()) - 1)


if __name__ == "__main__":
    release(Path(sys.argv[1]))
