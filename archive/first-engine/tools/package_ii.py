"""Bundle the second performance without copying development or reference audio."""

from pathlib import Path
import json
from soundings import ROOT, __version__
from tools.distribute import archive, copy
from tools.package_rising import files
from tools.room_ii import SESSION, ORDER


def package(folder, order, edition, extra=()):
    dest = ROOT / "build" / ("Release-" + edition)
    name = "The-Water-Is-Rising-" + edition
    chart = "examples/rising-" + edition.lower() + ".json"
    dest.mkdir(parents=True, exist_ok=True)
    src = folder / "print"
    stats = json.loads((src / "render.json").read_text())
    stems = list((src / "stems").glob("*.flac"))
    if {f.stem for f in stems} != {k for k, _ in order} or len(stats["bars_s"]) != 65:
        raise ValueError("Incomplete performance")
    for fmt in ("wav", "mp3"):
        copy(src / ("mix." + fmt), dest / (name + "." + fmt))
    copy(folder / "Listening-room.html", dest / "Listening-room.html")
    copy(ROOT / chart, dest / f"Rising-{edition}.json")
    studio = stems + [
        src / key
        for key in (
            "mix.wav",
            "mix.mp3",
            "render.json",
            "score.json",
            "sketch.mid",
            "stems/Read me.txt",
        )
    ]
    rel = Path(name)
    session = [(p, rel / p.relative_to(src)) for p in studio]
    notes = [
        f
        for f in files(["assets"])
        if f.suffix in (".md", ".txt") or f.name == "LICENSE"
    ]
    notes.extend(
        ROOT / key
        for key in (
            "CREDITS.md",
            chart,
            f"docs/Take-{edition}.md",
            "docs/Score.md",
            "tools/rising.py",
            "tools/longplay.py",
            *extra,
        )
    )
    session.extend((p, rel / p.relative_to(ROOT)) for p in notes)
    archive(dest / f"Rising-{edition}-session.zip", session)
    keep = [
        ROOT / key
        for key in (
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
        dest / f"Soundings-{__version__.rsplit('.', 1)[0]}.zip",
        [(p, Path("Soundings") / p.relative_to(ROOT)) for p in keep],
    )


def main():
    package(SESSION, ORDER, "II")


if __name__ == "__main__":
    main()
