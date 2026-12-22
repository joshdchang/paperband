"""Print the measurements in README.md as tables.

python -m tools.players.report
"""

import warnings
import numpy as np
from .fit import STROKE, lean, process, push, rows, scatter, straight, strings, strummed
from .guitarset import FRAME


def line(name, parts, takes):
    flat = [r for p in parts for r in p]
    quick = [r for p in parts if strummed(p) for r in p if r["kind"] != "pluck"]
    many = [r for r in flat if len(r["strings"]) >= 3]
    time = process(parts, "late", lambda r: STROKE[len(r["strings"]) > 1])
    loud = [np.nanstd([r["force"] for r in p]) for p in parts]
    pace = [np.median([abs(r["slope"]) for r in quick if r["kind"] == k]) for k in ("down", "up")]
    ring, past = [], []
    for t in takes:
        for a, b in zip(t.strokes, t.strokes[1:]):
            for n in a.notes:
                ring.append(n.duration)
                past.append(n.onset + n.duration > b.time + 0.02)
    cells = [np.median([t.lag * 1e3 for t in takes]), time["drift"], time["back"], time["new"], np.hypot(time["bar"], time["pair"]), *pace, np.mean(loud)]
    share = np.mean([r["kind"] != "pluck" for r in many])
    print(f"| {name} | {len(flat)} | " + " | ".join(f"{c:.1f}" for c in cells) + f" | {share:.0%} | {np.median(ring):.2f} | {np.mean(past):.0%} |")


def main():
    warnings.filterwarnings("ignore", "Mean of empty|Degrees of freedom")
    takes = straight()
    data = rows(takes)
    lean(data)
    tilt, noise, own = strings(data)
    push(data, tilt, noise, own)
    print(
        "| | strokes | lag ms | drift ms | back s | new ms | with the bar ms | down ms/string | up ms/string | level sd dB | chords swept | note length s | rings on |"
    )
    print("| --- |" + " ---: |" * 12)
    groups = [(f"player {p}", lambda t, p=p: t.player == p) for p in ("00", "01", "02", "03", "04", "05")]
    groups += [(n, lambda t, s=s: t.style == s) for n, s in (("songwriter", "SS"), ("rock", "Rock"), ("funk", "Funk"), ("bossa", "BN"))]
    groups += [(f"{a}-{b} bpm", lambda t, a=a, b=b: a <= t.bpm < b) for a, b in ((85, 105), (105, 125), (125, 167))]
    for name, pick in groups:
        i = [i for i, t in enumerate(takes) if pick(t)]
        line(name, [data[j] for j in i], [takes[j] for j in i])
    print("\n| place in the bar | down dB | up dB | down ms | up ms |\n| --- | ---: | ---: | ---: | ---: |")
    for q in np.arange(0, 4, 0.5):
        cells = []
        for value in ("loud", "offset"):
            for kind in ("down", "up"):
                x = [r[value] for p in data for r in p if r["kind"] == kind and r["slot"] == q and np.isfinite(r[value])]
                cells.append(f"{np.mean(x):+.1f}" if len(x) >= 40 else "")
        print(f"| {q + 1:g} | " + " | ".join(cells) + " |")
    e = [x for p in data for r in p if r["kind"] != "pluck" and len(r["strings"]) >= 4 for x in scatter(r)]
    print(f"\nframe {FRAME * 1e3:.1f} ms, uneven sweep sd {np.std(e):.1f} ms, one string's own level sd {own**0.5:.1f} dB, level error sd {noise**0.5:.1f} dB")


if __name__ == "__main__":
    main()
