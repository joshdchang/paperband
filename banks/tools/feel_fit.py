"""Measure how drummers place and weight straight-sixteenth beats -> feel.json.

    PYTHONPATH=lab/band-deps:$PYTHONPATH python -m banks.tools.feel_fit <unzipped groove folder>

Groove MIDI Dataset, 4/4 beats, 70-125 bpm, rock / pop / soul / hiphop / country / funk.
For each drum and each sixteenth of the bar: how often it is struck, mean and spread of
timing against the click, mean and spread of velocity; and how much one hit's lateness
carries into the next (lag-1 correlation), because real drift is not independent noise.
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import mido
import numpy as np

STYLES = ("rock", "pop", "soul", "hiphop", "country", "funk")
DRUMS = {"kick": {36}, "snare": {38, 40}, "rim": {37}, "hat": {42, 22}, "hat_open": {46, 26}, "tom": {43, 58, 41}}
WHICH = {n: k for k, v in DRUMS.items() for n in v}


def onsets(path):
    mid = mido.MidiFile(path)
    now = 0.0
    for msg in mid:
        now += msg.time
        if msg.type == "note_on" and msg.velocity and msg.note in WHICH:
            yield now, WHICH[msg.note], msg.velocity / 127


def main(folder):
    cells, bars, used, carry, tight = defaultdict(list), 0, 0, [], []
    for row in csv.DictReader(open(folder / "info.csv")):
        bpm = float(row["bpm"])
        style = row["style"].split("/")
        if row["beat_type"] != "beat" or row["time_signature"] != "4-4" or not 70 <= bpm <= 125 or style[0] not in STYLES or "shuffle" in row["style"]:
            continue
        hits = list(onsets(folder / row["midi_filename"]))
        if len(hits) < 40:
            continue
        step = 60 / bpm / 4
        off = np.array([t / step - round(t / step) for t, *_ in hits]) * step
        if np.mean(np.abs(off) > 0.3 * step) > 0.05:  # swung or loose against the grid
            continue
        used += 1
        bars += hits[-1][0] / (16 * step)
        base = np.median(off)
        tight.append(np.std(off - base))
        # one offset per instant, so a kick and hat struck together count once
        when, late = [], []
        for (t, *_), o in zip(hits, off):
            if not when or t - when[-1] > 0.03:
                when.append(t)
                late.append(o - base)
        carry.append(np.corrcoef(late[:-1], late[1:])[0, 1])
        for (t, drum, v), o in zip(hits, off):
            cells[drum, round(t / step) % 16].append((o - base, v))
    out = {"performances": used, "bars": round(bars), "timing_sd_ms": round(1000 * float(np.median(tight)), 2), "carry": round(float(np.nanmedian(carry)), 3), "drums": {}}
    for drum in DRUMS:
        rows = []
        for s in range(16):
            c = np.array(cells.get((drum, s), np.zeros((0, 2))))
            if len(c) < 20:
                rows.append(None)
                continue
            o, v = c.T
            rows.append({"per_bar": round(len(c) / bars, 3), "late_ms": round(1000 * float(np.median(o)), 1), "late_sd": round(1000 * float(np.percentile(o, 84) - np.percentile(o, 16)) / 2, 1), "vel": round(float(np.mean(v)), 3), "vel_sd": round(float(np.std(v)), 3)})
        out["drums"][drum] = rows
    (Path(__file__).parent / "feel.json").write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k != "drums"})
    for d, r in out["drums"].items():
        print(d, "late", [x and x["late_ms"] for x in r], "vel", [x and x["vel"] for x in r])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
