"""Fetch recordings into found/, each with its title, page and licence written to found/SOURCES.json. Only public-domain (CC0) ones are let in.

soundings gather key=ia:Item_Name:regex key=fsd:12345 ...
ia  = archive.org items (the Red Library and the Sunset Editorial library: Hollywood effects given away as CC0 by the USC film archive)
fsd = FSD50K on Hugging Face, whose clips each carry their own licence"""
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from .. import SONG

FOUND, NOTES = SONG / "found", SONG / "private"
AGENT = {"User-Agent": "song-sample-fetch/1.0"}


def pull(url, top=60_000_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=80) as r:
        return r.read(top)


def one(ask):
    key, what = ask.split("=", 1)
    kind, rest = what.split(":", 1)
    if kind == "ia":
        item, rx = rest.split(":", 1)
        row = INDEX[item]
        assert "publicdomain/zero" in (row["lic"] or ""), f"{item} is not CC0"
        names = sorted({f["n"] for f in row["files"] if re.search(rx, f["n"], re.I)}, key=lambda n: (not n.endswith(".flac"), not n.endswith(".mp3"), n))
        assert names, f"nothing in {item} matches {rx}"
        size = {f["n"]: int(f["s"] or 0) for f in row["files"]}
        name = next((n for n in names if size[n] < 45e6), names[0])
        url, page, title = f"https://archive.org/download/{item}/{urllib.parse.quote(name)}", f"https://archive.org/details/{item}", name.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        who = "USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith"
    else:
        split, number = ("dev", rest) if rest in CLIPS["dev"] else ("eval", rest)
        info = CLIPS[split][number]
        assert "publicdomain/zero" in info["license"], f"{number} is not CC0"
        url, page, title, who = f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split}/{number}.wav", f"https://freesound.org/s/{number}/ (via FSD50K)", info["title"], info["uploader"]
        name = number + ".wav"
    data = pull(url)
    path = FOUND / f"{key}.{name.rsplit('.', 1)[-1]}"
    path.write_bytes(data)
    return key, dict(title=title, by=who, page=page, licence="CC0 1.0", file=path.name)


if __name__ == "__main__":
    INDEX = json.loads((NOTES / "ia/files.json").read_text())
    CLIPS = {s: json.loads((NOTES / f"fsd/{s}.json").read_text()) for s in ("dev", "eval")}
    FOUND.mkdir(exist_ok=True)
    book = FOUND / "SOURCES.json"
    have = json.loads(book.read_text()) if book.exists() else {}

    def safe(a):
        try:
            return one(a)
        except Exception as e:
            print("MISSED", a[:80], type(e).__name__, str(e)[:90])
    with ThreadPoolExecutor(7) as crew:
        got = dict(x for x in crew.map(safe, sys.argv[1:]) if x)
    book.write_text(json.dumps(have | got, indent=1, sort_keys=True))
    print(len(got), "fetched:", " ".join(got))
