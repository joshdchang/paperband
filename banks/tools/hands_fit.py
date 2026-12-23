"""Whole performances by real drummers -> paperband/instruments/hands.json: not averages, but bar after bar of what one person's hands and foot did, so that their habits come along.

    PYTHONPATH=<folder with mido> python -m banks.tools.hands_fit <unzipped groove folder>

Groove MIDI Dataset (Google Magenta, CC BY 4.0, credit in banks/README.md). Straight 4/4 beats with a backbeat, 32 bars at most of each. A bar is [[sixteenth, drum, ms late, 0-1], ..]."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from .feel_fit import onsets

STYLES = ("rock", "pop", "soul", "country", "funk", "punk", "highlife", "dance")


def fills(folder):
    """How hard and how early each stroke of a real fill was: [[strength over the fill's average, ms late], ..], for runs of five and more on the snare and toms."""
    out = []
    for row in csv.DictReader(open(folder / "info.csv")):
        bpm = float(row["bpm"])
        if row["beat_type"] != "fill" or row["time_signature"] != "4-4" or not 85 <= bpm <= 170:
            continue
        step, strokes = 60 / bpm / 4, []
        for t, drum, v in onsets(folder / row["midi_filename"]):
            if drum in ("snare", "rim") or drum.startswith(("tom", "floor")):
                if strokes and t - strokes[-1][0] < .045:
                    strokes[-1][1] = max(v, strokes[-1][1])
                else:
                    strokes.append([t, v])
        run = []
        for a, b in zip(strokes, strokes[1:] + [[1e9, 0]]):
            run.append(a)
            if not .6 < (b[0] - a[0]) / step < 1.5:
                if len(run) > 4:
                    t, v = np.array(run).T / [[step], [1]]
                    late = 1000 * step * (t - np.round(t))
                    if late.std() < 14:  # a run that kept to sixteenths
                        out.append([[round(float(x), 2), round(float(y))] for x, y in zip(v / v.mean(), late - np.median(late))])
                run = []
    print(len(out), "fills")
    return out


def main(folder):
    out = []
    for row in csv.DictReader(open(folder / "info.csv")):
        bpm, style = float(row["bpm"]), row["style"].split("/")[0]
        if row["beat_type"] != "beat" or row["time_signature"] != "4-4" or style not in STYLES or not 80 <= bpm <= 180:
            continue
        hits = list(onsets(folder / row["midi_filename"]))
        step = 60 / bpm / 4
        if len(hits) < 100 or hits[-1][0] < 16 * 16 * step:
            continue
        off = np.array([t / step - round(t / step) for t, *_ in hits])
        base = np.median(off)
        if np.mean(np.abs(off - base) > .3) > .05:
            continue
        bars = {}
        for (t, drum, v), o in zip(hits, off):
            q = round(t / step - base)
            bars.setdefault(q // 16, []).append([q % 16, drum, round(1000 * step * float(t / step - base - q), 1), round(v, 2)])
        bars = [bars.get(b, []) for b in range(1, max(bars))][:32]  # the first bar is finding its feet
        back = np.mean([any(d in ("snare", "rim") and q in (4, 12) and v > .4 for q, d, _, v in b) for b in bars])
        hat = np.mean([sum(d.startswith("hat") for _, d, _, _ in b) for b in bars])
        ghosts = np.mean([sum(d == "snare" and v < .4 for _, d, _, v in b) for b in bars])
        if back < .9 or hat < 5:
            continue
        spread = np.std([r[2] for b in bars for r in b])
        out.append(dict(who=row["drummer"], style=row["style"], bpm=bpm, spread=round(float(spread), 1), ghosts=round(float(ghosts), 1), hats=round(float(hat), 1), bars=bars))
    # the steadiest few of each drummer: a record keeps the good take
    keep = []
    for who in sorted({r["who"] for r in out}):
        keep += sorted((r for r in out if r["who"] == who), key=lambda r: r["spread"])[:5]
    for r in keep:
        print(r["who"], r["style"], r["bpm"], "ms", r["spread"], "ghosts", r["ghosts"], "hats", r["hats"], "bars", len(r["bars"]))
    (Path(__file__).parents[2] / "paperband/instruments/hands.json").write_text(json.dumps(dict(beats=keep, fills=fills(folder)), separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
