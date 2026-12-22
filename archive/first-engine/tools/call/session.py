"""Build the synchronized studio files, then pack just the distributable media."""

from pathlib import Path
import json
import sys
import numpy as np
import soundfile as sf
from soundings import ROOT, SR, score, __version__
from soundings.dsp import db
from tools.distribute import archive
from tools.package_rising import files
from .record import prepare, singer
from .line import OUT, chart


def stems():
    s = chart()
    at = score.clock(s)
    n = round(SR * (at(256) + s["tail"]))
    bed = prepare(s, at, n, False)
    ref = np.load(OUT / "pitched.npy") + np.load(OUT / "fixed.npy")
    diff = float(np.max(np.abs(sum(bed.values()) - ref)))
    if diff > 1.4e-6:
        raise ValueError(f"Different performance: {diff}")
    lead = singer(at, n)
    ratio = db(-6.0) / max(
        float(np.max(np.abs(y))) for y in [*bed.values(), ref, ref + lead, lead]
    )
    dest = OUT / "Stems"
    dest.mkdir(exist_ok=True)
    verify = np.zeros_like(ref)
    for i, k in enumerate(
        [
            "drums",
            "bass",
            "acoustic",
            "electric",
            "piano",
            "bows",
            "tide",
            "water",
            "shore",
            "reverse",
            "tape",
            "room",
            "guide",
        ],
        1,
    ):
        y = lead if k == "guide" else bed[k]
        f = dest / f"{i:02d} {k}.flac"
        sf.write(f, y * ratio, SR, subtype="PCM_24")
        check, r = sf.read(f, dtype="float32")
        assert (
            len(check) == n and r == SR and np.max(np.abs(check - y * ratio)) < 1.22e-7
        ), f
        if k != "guide":
            verify += check
    error = np.max(np.abs(verify - ref * ratio))
    if error > 1.5e-6:
        raise ValueError(f"Stem summing error: {error}")
    print(f"Stems match the premaster to {error:.7f}.", flush=True)
    data = {
        "title": s["title"],
        "bpm": s["bpm"],
        "sample_rate": SR,
        "length_samples": n,
        "stem_gain": float(ratio),
        "bars": [
            {"start_s": float(at(i * 4)), "chord": b["chord"], "section": b["section"]}
            for i, b in enumerate(s["bars"])
        ],
    }
    (dest / "Timing.json").write_text(json.dumps(data, indent=2))
    (
        dest / "Read me.txt"
    ).write_text("""CALL ME IN    /    D major    /    106 BPM    /    4-4

Import all 13 stereo FLAC tracks from zero with time stretching off.
Tracks 01 to 12 at unity sum to the mix before the stereo bus. All share
the same gain and leave headroom for the voice. Track 13 is the piano
guide. Mute it for the vocal mix. The MIDI carries the same melody at
the actual performance times, with words and section markers. Use 106
BPM and line its start up with the beginning of the files.

The first acoustic downbeat comes at 8.36 seconds. The opening is free
time. Timing.json lists each bar start and its harmony. The printed
backing has bus EQ, compression and peak control. Use the printed
backing or the 12 stems. Playing both together doubles the instruments.

Listen to the guide and sing one phrase at a time. Keep your unprocessed
takes separately. Leave the count-in silence so the timing can be matched.
""")


def pack():
    rel = Path("Call Me In")
    selected = [
        "Call-Me-In-Backing.wav",
        "Call-Me-In-Guide.mp3",
        "Call-Me-In-Melody.mid",
        "Call-Me-In-Cues.json",
        "Call-Me-In-Lyrics.pdf",
        "Find-your-key.mp3",
    ]
    studio = [(OUT / name, rel / name) for name in selected]
    tracks = list((OUT / "Stems").glob("*.flac"))
    if len(tracks) != 13:
        raise ValueError("Expected thirteen aligned stems")
    studio.extend(
        (f, rel / "Stems" / f.name)
        for f in [*tracks, OUT / "Stems/Timing.json", OUT / "Stems/Read me.txt"]
    )
    notices = [
        f
        for f in files(["assets"])
        if f.suffix in {".md", ".txt"} or f.name == "LICENSE"
    ]
    studio.extend(
        (f, rel / f.relative_to(ROOT)) for f in [*notices, ROOT / "CREDITS.md"]
    )
    archive(OUT / "Call-Me-In-Session.zip", studio)
    keep = [
        ROOT / f
        for f in (
            "studio",
            "CREDITS.md",
            "README.md",
            "requirements.txt",
            "requirements-tested.txt",
            "native/Cargo.toml",
            "native/Cargo.lock",
            "lab/front/sources.flac",
            "lab/groove/bass_5.wav",
            "lab/rhythm/raw.py",
            "lab/rhythm/prepare.py",
            "lab/edge/fetch.py",
            "lab/edge/pack.py",
        )
    ]
    keep.extend(
        files(
            ("assets", "docs", "tools", "examples", "soundings", "tests", "native/src")
        )
    )
    archive(
        OUT / f"Soundings-{__version__.rsplit('.', 1)[0]}.zip",
        [(f, Path("Soundings") / f.relative_to(ROOT)) for f in keep],
    )


if __name__ == "__main__":
    if "pack" not in sys.argv:
        stems()
    if "stems" not in sys.argv:
        pack()
