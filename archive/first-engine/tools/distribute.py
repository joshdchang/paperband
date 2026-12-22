"""Ship a source archive and the lossless Breakwater session. No interpreter or private paths."""

from pathlib import Path
from zipfile import ZIP_STORED, ZIP_DEFLATED, ZipFile
import shutil
from soundings import ROOT
from tools.output import OUT

DEST = ROOT / "build" / "Deliverables"


def copy(src, dest):
    shutil.copy2(src, dest)
    if dest.read_bytes() != src.read_bytes():
        raise IOError(dest)


def archive(path, files):
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=5) as z:
        for f, relative in sorted(files):
            if f.is_symlink():
                raise ValueError(f)
            z.write(
                f,
                relative,
                compress_type=ZIP_STORED
                if f.suffix in (".flac", ".ogg", ".mp3")
                else ZIP_DEFLATED,
            )
    with ZipFile(path) as z:
        if z.testzip() is not None:
            raise IOError(path)
        print(path.name, len(z.filelist), path.stat().st_size)


def run():
    DEST.mkdir(exist_ok=True, parents=True)
    main = OUT / "Breakwater"
    copy(ROOT / "build" / "Listening room.html", DEST / "Soundings.html")
    for name in ["Breakwater", "Side Street", "From the Steps"]:
        for fmt in ["mp3", "wav"]:
            copy(
                OUT / name / ("mix." + fmt),
                DEST / (name.lower().replace(" ", "-") + "." + fmt),
            )
    for name, out in [
        ("Strum natural", "steel"),
        ("High guitar", "bends"),
        ("Melody wood", "nylon"),
        ("Melody electric", "electric"),
    ]:
        copy(ROOT / "build" / "web" / (name + ".mp3"), DEST / (out + ".mp3"))
    archive(
        DEST / "breakwater-session.zip",
        [
            (f, Path("Breakwater") / f.relative_to(main))
            for f in main.rglob("*")
            if f.is_file()
        ]
        + [(ROOT / "CREDITS.md", "Breakwater/CREDITS.md")]
        + [
            (f, Path("Breakwater") / f.relative_to(ROOT))
            for f in (ROOT / "assets").rglob("*.md")
        ],
    )
    keep = [
        "studio",
        "CREDITS.md",
        "README.md",
        "requirements.txt",
        "requirements-tested.txt",
        "native/Cargo.toml",
        "native/Cargo.lock",
        "lab/front/sources.flac",
        "lab/groove/bass_5.wav",
    ]
    keep.extend(
        str(f.relative_to(ROOT))
        for group in (
            "assets",
            "docs",
            "tools",
            "examples",
            "soundings",
            "tests",
            "native/src",
        )
        for f in (ROOT / group).rglob("*")
        if f.is_file()
        and "__pycache__" not in f.parts
        and f.name not in ["distribute.py"]
        and not f.name.startswith(".")
    )
    archive(
        DEST / "soundings-engine.zip", [(ROOT / k, Path("Soundings") / k) for k in keep]
    )


if __name__ == "__main__":
    run()
