"""Median time from an in-memory score to finished samples, then to audio files."""

import argparse
import json
import platform
import statistics
import tempfile
from pathlib import Path
from soundings.export import render


def bench():
    p = argparse.ArgumentParser()
    p.add_argument("score", type=Path)
    p.add_argument("--runs", type=int, default=5, choices=range(1, 13))
    p.add_argument("--workers", type=int, default=3, choices=range(1, 6))
    args = p.parse_args()
    source = json.loads(args.score.read_text())
    with tempfile.TemporaryDirectory() as path:
        trials = [render(source, path, workers=args.workers) for _ in range(args.runs)]
    stats = {
        k: round(statistics.median(trial["times_s"][k] for trial in trials), 5)
        for k in trials[0]["times_s"]
    }
    output = dict(
        system=platform.system(),
        architecture=platform.machine(),
        python=platform.python_version(),
        duration_s=trials[0]["seconds"],
        runs=args.runs,
        threads=args.workers,
        median_seconds=stats,
        speed=round(trials[0]["seconds"] / stats["render"], 1),
        trial_seconds=[x["times_s"]["render"] for x in trials],
        exported_seconds=[x["times_s"]["with_export"] for x in trials],
    )
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    bench()
