"""Everything he has heard and what he said, in taste/heard.jsonl: one line for each thing he judged, with his exact words and the sound he was hearing.
taste/profile.md is what it adds up to, for people. taste/card.md is the short version a listener gets."""
import json
import time
from collections import defaultdict

from .. import ROOT

HOME = ROOT / "taste"
BOOK = HOME / "heard.jsonl"


def rows():
    return [json.loads(r) for r in BOOK.read_text().splitlines() if r.strip()] if BOOK.exists() else []


def by_song():
    """{slug: rows with words in them, oldest first}. A recut or an early mix counts as its song."""
    out = defaultdict(list)
    for r in sorted(rows(), key=lambda r: r["when"]):
        if r["words"] and r["slug"]:
            out[r["slug"]].append(r)
    return out


def batches():
    """{name: [rows]} he scored or compared side by side, best first. Only what has a sound and a reading."""
    out = defaultdict(list)
    for r in rows():
        if r["batch"] and r["audio"] and worth(r) is not None:
            out[r["batch"]].append(r)
    return {k: sorted(v, key=worth, reverse=True) for k, v in out.items() if len({worth(r) for r in v}) > 1}


def worth(r):
    """One number: his score out of 5 if he gave one, else the reading of his words, -2 to 2."""
    return r["score"] if r["score"] is not None else r["liked"]


def add(slug, words, *, song=None, score=None, liked=None, begin=None, end=None, what="whole song", audio=None):
    """Write down what he said, the day he says it, before anything is changed."""
    when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    row = dict(id=f"{slug}-{when[:10]}-{sum(r['slug'] == slug for r in rows()) + 1}", when=when, thread=None, song=song or slug, slug=slug, what=what, kind="ours", audio=audio, sure="certain", words=words, score=score, scale=5 if score else None, liked=liked,
               against=None, batch=None, asked=None) | {"from": begin, "to": end}
    with BOOK.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row
