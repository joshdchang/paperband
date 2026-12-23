"""Does every song still sound the same after the program was changed?

paperband same OTHER [SONG ..] [player=NAME,..] [mixes] [fresh] [only]     OTHER is a second checkout of this repo, as it was before (git worktree add --detach ../before main)

Every player of every song is rendered in both, then mixed in both, and compared sample for sample: stems, the notes written down, and the finished file. What OTHER rendered is kept
and not made again. "mixes" checks only the mixing, on the stems
OTHER made. "only" compares what is already there. The table says how far apart the furthest sample is, in dB under full scale; "same" is no difference at all."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

from .. import ROOT

FIRST = ("stay-till-the-static-recut", "running-out-of-land", "before-the-lights-come-on")
CREW = int(os.environ.get("PAPERBAND_CREW", 3))


def ask(root, song, *cmd, out=None, timeout=3600):
    """Run a module of that checkout on that song: (worked, what it printed)."""
    home = root / "songs" / song
    env = os.environ | dict(PAPERBAND_SONG=str(home), PYTHONPATH=f"{home}:{root}", PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", NUMBA_CACHE_DIR=str(ROOT / "build/numba"),
                            PAPERBAND_CREW=str(CREW), MALLOC_ARENA_MAX="1", MALLOC_MMAP_MAX_="0", MALLOC_TRIM_THRESHOLD_="9000000000", MALLOC_TOP_PAD_="200000000", NUMPY_MADVISE_HUGEPAGE="0")
    got = subprocess.run(["nice", "-n", "10", sys.executable, "-m", *cmd], cwd=home, env=env, capture_output=True, text=True, timeout=timeout)
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(got.stdout + got.stderr)
    return got.returncode == 0, got.stdout


def make(job):
    """One player, or the mix. Leaves NAME.done with how long it took, or NAME.failed."""
    root, song, name = job
    logs = root / "songs" / song / "build/same"
    t = time.time()
    ok, _ = ask(root, song, *(("song.mix",) if name == "mix" else ("paperband.parts", name)), out=logs / f"{name}.txt")
    for end in ("done", "failed"):
        (logs / f"{name}.{end}").unlink(missing_ok=True)
    (logs / f"{name}.{'done' if ok else 'failed'}").write_text(f"{time.time() - t:.1f}")
    print(f"{time.strftime('%H:%M:%S')} {'  before' if root != ROOT else '  now   '} {song:28s} {name:12s} {time.time() - t:6.1f} s{'' if ok else '  FAILED'}", flush=True)


def everybody(song, just, fresh):
    """All players of a song here. Those whose stems would come out as they are, are left as they are (made.py), unless it has to be fresh."""
    t = time.time()
    ok, said = ask(ROOT, song, "paperband.parts", *(["fresh"] if fresh else []), *(just or []), out=ROOT / "songs" / song / "build/same/players.txt")
    print(f"{time.strftime('%H:%M:%S')}   now    {song:28s} everybody    {time.time() - t:6.1f} s{'' if ok else '  FAILED: ' + said.splitlines()[-1]}", flush=True)


def apart(a, b):
    """dB under full scale of the furthest sample; None if there is none."""
    x, y = (sf.read(p, dtype="float64", always_2d=True)[0] for p in (a, b))
    if x.shape != y.shape:
        return 99.
    d = np.abs(x - y).max(initial=0)
    return None if d == 0 else 20 * np.log10(d)


def compare(other, song):
    a, b = (r / "songs" / song / "build" for r in (other, ROOT))
    rows = {}
    for p in sorted([*(a / "parts").glob("*.wav"), *(a / "print").glob("*.wav")]):
        q = b / p.relative_to(a)
        rows[p.stem if p.parent.name == "parts" else "= " + p.stem] = apart(p, q) if q.exists() else "missing"
    for p in sorted((a / "notes").glob("*.json")):
        q, had = b / "notes" / p.name, sorted(json.loads(p.read_text()))
        if had and (not q.exists() or had != sorted(json.loads(q.read_text()))):  # an empty page there was a player that never wrote its notes down
            rows["notes of " + p.stem] = "differ" if q.exists() else "missing"
    moved = {k: v for k, v in rows.items() if v is not None}
    bad = sorted(p.stem for r in (a, b) for p in (r / "same").glob("*.failed"))
    print(f"{song:28s} {len(rows) - len(moved)} of {len(rows)} the same" + "".join(f"\n    {k:20s} {v if isinstance(v, str) else f'{v:.0f} dB'}" for k, v in moved.items()) + (f"\n    would not render: {' '.join(bad)}" if bad else ""), flush=True)
    return moved


def main(args):
    other = Path(args[0]).resolve()
    just = next((a[7:].split(",") for a in args if a.startswith("player=")), None)
    songs = [a for a in args[1:] if a not in ("only", "before", "mixes", "fresh") and not a.startswith("player=")] or sorted((p.parent.parent.name for p in other.glob("songs/*/song/band.py")), key=lambda n: (n not in FIRST, n))
    if "mixes" in args:
        for song in songs:
            for p in [*(other / "songs" / song / "build/parts").glob("*.wav"), *(other / "songs" / song / "build/notes").glob("*.json")]:
                mine = ROOT / "songs" / song / "build" / p.parent.name / p.name
                mine.parent.mkdir(parents=True, exist_ok=True)
                mine.unlink(missing_ok=True)
                mine.symlink_to(p)
    if "only" not in args:
        with ThreadPoolExecutor(CREW) as crew:
            for what in ("mix",) if "mixes" in args else ("players", "mix"):
                jobs = []
                for song in songs:
                    names = ask(other, song, "paperband.parts")[1].split() if what == "players" else ["mix"]
                    jobs += [(other, song, n) for n in names if (just is None or n in just or n == "mix") and not (other / "songs" / song / f"build/same/{n}.done").exists()]
                    if what == "mix" and "before" not in args:
                        jobs.append((ROOT, song, "mix"))
                list(crew.map(make, jobs))
                if what == "players" and "before" not in args:
                    for song in songs:
                        everybody(song, just, "fresh" in args)
    return bool([1 for song in songs if compare(other, song)])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
