"""Scoring to picture: where a video cuts, which tempos make those cuts land on beats, and the finished score laid under it.

    paperband picture VIDEO          its cuts, and the tempos that fit them, with the seconds before bar 1 for each (Sheet(.., lead=)).
                                     Inside a song it also says which bar and beat of the song every cut falls on, and how far off
    paperband picture VIDEO lay      the finished mix under the picture instead of its own sound: build/print/SLUG-picture.mp4

A cut is found where a frame is much less like the one before it than its neighbours are. A slow dissolve isn't a cut and isn't found; a flash or somebody running past the lens can be taken for one, so look at the list."""
import importlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from . import BUILD, SONG

NEAR = .045  # seconds: about a frame. Nearer than this a cut and a beat are one event


def length(video):
    return float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)], capture_output=True, check=True).stdout)["format"]["duration"])


def peaks(t, change, least=.09, times=4., apart=.2):
    """The moments that stand out: change at least `least`, `times` as much as is usual within half a second, and the most within `apart` seconds."""
    t, change = np.asarray(t), np.asarray(change)
    out = []
    for i in np.flatnonzero(change > least):
        near, close = np.abs(t - t[i]) < .5, np.abs(t - t[i]) < apart
        usual = np.median(change[near & (np.arange(len(t)) != i)]) if near.sum() > 1 else 0
        if change[i] > times * usual and change[i] == change[close].max() and (not out or t[i] - out[-1] > apart):
            out.append(float(t[i]))
    return out


def cuts(video):
    """Seconds of every cut."""
    said = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-i", str(video), "-an", "-vf", "scale=192:-2:flags=fast_bilinear,select='gte(scene,0)',metadata=print:file=-", "-f", "null", "-"], capture_output=True, text=True, check=True).stdout
    t = [float(x) for x in re.findall(r"pts_time:([\d.]+)", said)]
    return peaks(t, [float(x) for x in re.findall(r"scene_score=([\d.]+)", said)])


def tempos(when, slow=60, fast=160, best=6):
    """[(bpm, cuts on a beat, how many would be by luck, cuts on a first beat, seconds before bar 1)], the least like luck first. Four beats in a bar."""
    when, rows = np.asarray(when), []
    shift = np.arange(0, 1, .02)
    for bpm in np.arange(slow, fast + .01, .02):
        b = bpm / 60
        off = np.abs((when[:, None] * b - shift + .5) % 1 - .5) / b < NEAR
        hits = off.sum(0)
        k = int(hits.argmax())
        luck = min(.95, 2 * NEAR * b)
        rows.append(((hits[k] - len(when) * luck) / np.sqrt(len(when) * luck * (1 - luck)), bpm, int(hits[k]), len(when) * luck, float(shift[k])))
    out = []
    for z, bpm, hits, luck, first in sorted(rows, reverse=True):
        if all(abs(bpm / o[0] - 1) > .015 for o in out):
            bpm, luck, first = min(((r[1], r[3], r[4]) for r in rows if abs(r[1] - bpm) < .15 and r[2] == hits), key=lambda r: abs(r[0] - round(r[0])))  # as many cuts at a whole number: that is what somebody typed
            b = bpm / 60
            beat = np.round(when * b - first)
            on = np.abs(when * b - first - beat) / b < NEAR
            bars = [int((on & (beat % 4 == q)).sum()) for q in range(4)]
            q = int(np.argmax(bars))
            out.append((round(float(bpm), 2), hits, luck, bars[q], round((first + q) / b, 2)))
        if len(out) == best:
            break
    return out


def show(video):
    found, whole = cuts(video), length(video)
    print(f"{Path(video).name}: {whole:.1f} s, {len(found)} cuts" + (f", one every {np.median(np.diff(found)):.1f} s in the middle case" if len(found) > 2 else ""))
    if len(found) >= 8:
        print("\ntempo    cuts on a beat   by luck   on beat 1   lead=")
        for bpm, hits, luck, bars, lead in tempos(found):
            print(f"{bpm:6.2f}   {hits:4d} of {len(found):<4d}    {luck:6.0f}   {bars:6d}     {lead:.2f}")
        print("Take the one that feels right, or half or twice of it. If none is far above luck the picture wasn't cut to a beat: choose by feel and let only the cuts that matter land.")
    else:
        print("Too few cuts to say anything about a tempo: choose it by how people move in the picture, and put lead= so that the cut that matters is the first beat of a bar.")
    if not (SONG / "song/score.py").is_file():
        print("\ncuts at", " ".join(f"{t:.2f}" for t in found))
        return
    s = importlib.import_module("song.score").SCORE
    print(f"\nin this score ({s.bpm:g} bpm, bar 1 at {s.at(0):.2f} s, the last bar over at {s.at(s.total):.1f} s of {whole:.1f}):")
    for t in found:
        if not s.at(0) - .2 < t < s.at(s.total):
            print(f"{t:8.2f} s   outside the score")
            continue
        bar, beat = s.where(t)
        whole_beat = round(beat)
        off = t - s.at(bar, whole_beat)
        if whole_beat >= s.meter(bar) and bar + 1 < s.total:
            bar, whole_beat = bar + 1, 0
        name, k = s.section(bar)
        print(f"{t:8.2f} s   {name} bar {k + 1} beat {whole_beat + 1}   " + ("on it" if abs(off) < NEAR else f"{1000 * off:+.0f} ms"))


def lay(video):
    from song import SLUG
    wav, out = BUILD / f"print/{SLUG}.wav", BUILD / f"print/{SLUG}-picture.mp4"
    if not wav.exists():
        sys.exit("no finished mix yet: paperband round")
    whole = length(video)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "320k", "-t", f"{whole:.3f}", "-movflags", "+faststart", str(out)], check=True)
    more = length(wav) - whole
    print(out, f"\nthe score is {abs(more):.1f} s {'longer than the picture and is cut off there' if more > .1 else 'shorter than the picture, which ends in silence'}" if abs(more) > .1 else "")


if __name__ == "__main__":
    video, *how = sys.argv[1:] or sys.exit(__doc__)
    lay(video) if "lay" in how else show(video)
