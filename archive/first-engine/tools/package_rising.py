"""Assemble a lossless studio session and a separate portable source archive."""

from pathlib import Path
import json
from soundings import ROOT
from tools.distribute import copy, archive
from tools.room import SESSION

DEST = ROOT / "build" / "Tide"
NAME = "The-Water-Is-Rising"


def files(folders):
    for directory in folders:
        for f in (ROOT / directory).rglob("*"):
            if f.is_file() and not any(
                p == "__pycache__" or p.startswith(".")
                for p in f.relative_to(ROOT).parts
            ):
                yield f


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    src = SESSION / "print"
    for fmt in ("wav", "mp3"):
        copy(src / ("mix." + fmt), DEST / (NAME + "." + fmt))
    copy(SESSION / "Listening-room.html", DEST / "Listening-room.html")
    copy(ROOT / "examples/rising.json", DEST / "Rising.json")
    copy(ROOT / "CREDITS.md", DEST / "CREDITS.md")
    rel = Path(NAME)
    stats = json.loads((src / "render.json").read_text())
    if len(list((src / "stems").glob("*.flac"))) != 9 or len(stats["bars_s"]) != 35:
        raise ValueError("Expected the complete performance")
    studio = [(p, rel / p.relative_to(src)) for p in src.rglob("*") if p.is_file()]
    studio += [
        (p, rel / p.relative_to(ROOT))
        for p in files(["assets"])
        if p.suffix in (".md", ".txt") or p.name == "LICENSE"
    ]
    studio += [
        (ROOT / "CREDITS.md", rel / "CREDITS.md"),
        (ROOT / "examples/rising.json", rel / "examples/rising.json"),
        (ROOT / "docs/Tide.md", rel / "docs/Tide.md"),
        (ROOT / "docs/Score.md", rel / "docs/Score.md"),
        (ROOT / "tools/turns.py", rel / "tools/turns.py"),
        (ROOT / "tools/rising.py", rel / "tools/rising.py"),
        (SESSION / "compare/score.json", rel / "studies/alternate.json"),
    ]
    archive(DEST / "Rising-session.zip", studio)
    keep = [
        ROOT / k
        for k in (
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
        DEST / "Soundings-0.2.zip",
        [(p, Path("Soundings") / p.relative_to(ROOT)) for p in keep],
    )


if __name__ == "__main__":
    main()
