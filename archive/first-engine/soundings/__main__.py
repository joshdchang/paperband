"""Command-line controls for the studio."""

import argparse
import sys
import json
from pathlib import Path
from .arrange import arrange
from .score import normalize
from .write import SCALES, complete
from .export import render


def main():
    args = argparse.ArgumentParser(
        prog="./studio",
        description="Write a hook or render an instrumental score locally.",
    )
    sub = args.add_subparsers(dest="cmd", required=True)
    new = sub.add_parser("new", help="Draft a score from 4 or 8 guitar shapes")
    new.add_argument("destination", type=Path)
    new.add_argument(
        "--chords", default="G D/F# Em7 Cadd9", help='e.g. "G D/F# Em7 Cadd9"'
    )
    new.add_argument("--tonic", default="G", help="Concert pitch of the home key")
    new.add_argument("--scale", choices=tuple(SCALES), default="major")
    new.add_argument("--capo", type=int, default=0)
    new.add_argument("--bpm", type=float, default=114)
    new.add_argument("--seed", type=int, default=24)
    new.add_argument("--feel", choices=("folk", "pop"), default="folk")
    new.add_argument("--title")
    new.add_argument(
        "--lead",
        choices=("wood", "natural", "finger", "pick", "piano", "electric", "plain"),
    )
    for op in ("render", "write", "check"):
        p = sub.add_parser(
            op,
            help={
                "render": "Create audio and MIDI",
                "write": "Expand the written motifs to editable notes",
                "check": "Validate and print the score summary",
            }[op],
        )
        p.add_argument("score", type=Path)
        if op == "render":
            p.add_argument("-o", "--out", type=Path, required=True)
            p.add_argument("--no-stems", action="store_true")
            p.add_argument("--wav-only", action="store_true")
            p.add_argument("--workers", type=int, choices=range(1, 6), default=3)
        elif op == "write":
            p.add_argument("destination", type=Path)
    a = args.parse_args()
    if a.cmd == "new":
        raw = arrange(
            a.chords.split(),
            a.tonic,
            a.bpm,
            a.feel,
            a.seed,
            scale=a.scale,
            capo=a.capo,
            title=a.title or a.destination.stem,
            lead=a.lead,
        )
    else:
        raw = json.loads(a.score.read_text())
    if a.cmd == "render":
        stats = render(
            raw, a.out, stems=not a.no_stems, mp3=not a.wav_only, workers=a.workers
        )
        print(
            f"{stats['title']}  {stats['seconds']:.2f}s of music in {stats['times_s']['render']:.2f}s, {stats['times_s']['with_export']:.2f}s with files"
        )
        print((a.out / "mix.wav").absolute())
        return
    song = normalize(complete(raw))
    if a.cmd in {"new", "write"}:
        obj = (
            raw
            if a.cmd == "new"
            else {k: v for k, v in complete(raw).items() if k != "write"}
        )
        a.destination.parent.mkdir(parents=True, exist_ok=True)
        with a.destination.open("x") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(a.destination.absolute())
    print(
        f"{song['title']}  {song['bpm']:g} BPM, {len(song['bars'])} bars, {len(song['melody'])} lead notes"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        sys.exit(f"Soundings could not finish. {exc}")
