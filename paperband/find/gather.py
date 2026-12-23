"""Recordings anybody may use, found by name and fetched into found/ with their maker, page and licence. Everything listed is public domain (CC0).

paperband gather find "lapping water"        what there is: 19,873 clips of FSD50K and the two Hollywood effects libraries the USC film archive gave away
paperband gather fsd:195876 pier=fsd:212143  fetch by the name find printed; pier= is what to call it here
The list is open.json.gz beside this file, so finding needs no network."""
import gzip
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .. import SONG

FOUND = SONG / "found"
AGENT = {"User-Agent": "song-sample-fetch/1.0"}


def listed():
    with gzip.open(Path(__file__).with_name("open.json.gz"), "rt") as f:
        return {k: rest for k, *rest in json.load(f)}


def find(words, top=60):
    """Every word has to be there; a hit in the title comes before one in the tags."""
    words = [re.compile(r"(?<![a-z])" + re.escape(w.lower())) for w in words.split()]
    hits = [(sum(bool(w.search(title.lower())) for w in words), k, title, tags) for k, (title, tags, *_) in listed().items() if all(w.search(f"{title} {tags}".lower()) for w in words)]
    hits.sort(key=lambda r: -r[0])
    for _, k, title, tags in hits[:top]:
        print(f"{k:14s} {title[:70]:70s} {tags[:80]}")
    print(len(hits), "found" + (f", {top} shown; add a word" if len(hits) > top else ""))


def one(ask, rows):
    name, _, key = ask.rpartition("=")
    title, _, who, split, size = rows[key]
    kind, rest = key.split(":", 1)
    if kind == "fsd":
        url, page = f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split}/{rest}.wav", f"FSD50K, clip {rest}"
    else:
        item = rest.split("/")[0]
        url, page, who = "https://archive.org/download/" + urllib.parse.quote(rest), f"https://archive.org/details/{item}", "USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith"
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=80) as r:
        data = r.read(60_000_000)
    name = name or (rest if kind == "fsd" else title.replace(" ", "-"))
    path = FOUND / f"{name}.{url.rsplit('.', 1)[-1]}"
    path.write_bytes(data)
    return name, dict(title=title, by=who, page=page, licence="CC0 1.0", file=path.name)


def get(asks):
    rows = listed()
    FOUND.mkdir(exist_ok=True)
    book = FOUND / "SOURCES.json"
    have = json.loads(book.read_text()) if book.exists() else {}

    def safe(ask):
        try:
            return one(ask, rows)
        except (KeyError, OSError) as e:
            print("MISSED", ask[:80], type(e).__name__, str(e)[:90])
    with ThreadPoolExecutor(6) as crew:
        got = dict(x for x in crew.map(safe, asks) if x)
    book.write_text(json.dumps(have | got, indent=1, sort_keys=True))
    print(len(got), "fetched:", " ".join(got))


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["help"]
    if what == "find" and rest:
        find(" ".join(rest))
    elif what == "help":
        print(__doc__)
    else:
        get([what, *rest])
