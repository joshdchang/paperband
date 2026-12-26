"""Fetch the orchestra: single notes from two free libraries (CC0), into a cache folder. Then run orchestra.py, which cuts the bank.

python banks/tools/orchestra_fetch.py
"""
import json
import os
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path.home() / ".cache/soundings-fetch/raw/orchestra"
VSCO, VCSL = ("sgossner/VSCO-2-CE", "master"), ("sgossner/VCSL", "master")
WANT = {  # our name -> (library, folder, which files)
    "violins": (VSCO, "Strings/Violin Section/susVib", ""), "violins_short": (VSCO, "Strings/Violin Section/Spic", ""), "violins_pluck": (VSCO, "Strings/Violin Section/Pizz", ""),
    "violins_tremble": (VSCO, "Strings/Violin Section/Trem", ""), "violin": (VSCO, "Strings/Solo Violin/Arco Vib", ""),
    "violas": (VSCO, "Strings/Viola Section/susvib", ""), "violas_short": (VSCO, "Strings/Viola Section/spic", ""), "violas_pluck": (VSCO, "Strings/Viola Section/pizz", ""),
    "cellos": (VSCO, "Strings/Cello Section/susvib", ""), "cellos_short": (VSCO, "Strings/Cello Section/spic", ""), "cellos_pluck": (VSCO, "Strings/Cello Section/pizzT", ""),
    "basses": (VSCO, "Strings/Solo Contrabass/SusVib", ""), "basses_short": (VSCO, "Strings/Solo Contrabass/Spic", ""), "basses_pluck": (VSCO, "Strings/Solo Contrabass/Pizz", ""),
    "flute": (VSCO, "Woodwinds/Flute/susvib", ""), "flute_plain": (VSCO, "Woodwinds/Flute/susNV", ""), "flute_short": (VSCO, "Woodwinds/Flute/stac", ""),
    "clarinet": (VSCO, "Woodwinds/Clarinet/susLong", ""), "clarinet_short": (VSCO, "Woodwinds/Clarinet/stac", ""),
    "bassoon": (VSCO, "Woodwinds/Bassoon/sus", ""), "bassoon_short": (VSCO, "Woodwinds/Bassoon/stac", ""),
    "horns": (VSCO, "Brass/F Horn/sus", ""), "horns_short": (VSCO, "Brass/F Horn/stac", ""),
    "harp": (VCSL, "Chordophones/Composite Chordophones/Concert Harp", ""),
    "grand": (VCSL, "Chordophones/Zithers/Grand Piano, Steinway B/Sus", ("vl2", "vl3", "vl4")),
    "bass_drum": (VCSL, "Membranophones/Struck Membranophones/Bass Drum 2", ("hit_p", "hit_m", "hit_f")),
    "cymbal": (VCSL, "Idiophones/Struck Idiophones/Suspended Cymbal 1", ("cresc", "hit_pp", "hit_mp", "roll_mp")),
    "timpani": (VCSL, "Membranophones/Struck Membranophones/Timpani 2/Hit", ("v2", "v3")),
}


def tree(repo, branch):
    with urllib.request.urlopen(f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1", timeout=60) as r:
        return [x["path"] for x in json.load(r)["tree"] if x["type"] == "blob"]


def one(job):
    url, to = job
    if to.exists():
        return 0
    half = to.with_suffix(".part")
    for turn in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                half.write_bytes(r.read())
            half.rename(to)
            return to.stat().st_size
        except OSError as wrong:
            last = wrong
    print("missing", url, last)
    return 0


if __name__ == "__main__":
    lists = {lib: tree(*lib) for lib in (VSCO, VCSL)}
    jobs = []
    for name, (lib, folder, which) in WANT.items():
        files = [p for p in lists[lib] if os.path.dirname(p) == folder and p.endswith(".wav") and (not which or any(w in os.path.basename(p) for w in which))]
        (RAW / name).mkdir(parents=True, exist_ok=True)
        jobs += [(f"https://raw.githubusercontent.com/{lib[0]}/{lib[1]}/{urllib.parse.quote(p)}", RAW / name / os.path.basename(p)) for p in files]
        print(name, len(files), flush=True)
    with ThreadPoolExecutor(12) as pool:
        print(sum(pool.map(one, jobs)) >> 20, "MB")
