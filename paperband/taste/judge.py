"""A listener that has read what he likes and says how he would rank some songs. It is only worth asking if it would have been right before.

A trial gives it a batch he has already judged, without names, and counts the pairs it puts the same way round he did. A coin gets half. The card it reads
was written from the same remarks, so trials flatter it: what counts in the end is what it said about new songs before he heard them, which `guess` keeps."""
import json
import random
import re
import sys
import time
from itertools import combinations
from pathlib import Path

from .. import ROOT
from ..listen import blind
from . import ledger

RECORD = ledger.HOME / "judge.jsonl"
KEYS = ROOT / "private/taste/trials"
BRIEF = blind.LISTEN + """{card}

---

Now the files. {what} Listen to every one before deciding anything.

""" + blind.VOICE + """
For each: two sentences on how this person would take it, naming the moment that decides it and a word they might use. Then a number from 1 (nothing) to 5 (chills); use the range.
Then rank them as this person would, best first. If two would land the same, put = between them. The last line of your answer must be exactly this, with the letters:
RANK: c > a = d > b
"""


def pieces(path, begin, end, spots):
    """[(seconds in, sound)]: the part he judged, or the opening and a passage from later on."""
    x = blind.hear(path)
    if begin is not None or end is not None:
        x = x[int((begin or 0) * blind.SR): int(end * blind.SR) if end else None]
    x = blind.even(x)
    long = len(x) / blind.SR
    if long <= blind.LONG + 14 or spots == 1:
        return [(0, x[: blind.LONG * blind.SR])]
    return [(a, x[int(a * blind.SR): int((a + blind.LONG) * blind.SR)]) for a in [0, long * .36, long * .7][:spots]]


def prepare(name, items, spots, what):
    """items: [(label, path, from, to, his number or None)] -> the folder, the brief and a key only we have."""
    d = blind.OUT / f"{random.choice(blind.WORDS)}-{random.randrange(1000, 9999)}"
    d.mkdir(parents=True)
    letters = "abcdefghijklmnop"[: len(items)]
    key = {}
    for letter, (label, path, a, z, his) in zip(letters, random.sample(items, len(items))):
        for t, x in pieces(path, a, z, spots):
            blind.write(d / f"{letter}-{blind.clock(t)}.wav", x)
        key[letter] = dict(label=label, audio=str(path), his=his)
    card = (ledger.HOME / "card.md").read_text()
    (d / "brief.txt").write_text(BRIEF.format(files=blind.listed(d), card=card, what=what))
    KEYS.mkdir(parents=True, exist_ok=True)
    (KEYS / f"{d.name}.json").write_text(json.dumps(dict(name=name, when=time.strftime("%Y-%m-%d"), key=key), indent=1))
    print(f"{d.name}: {name}, {len(items)} things, {sum(p.stat().st_size for p in d.iterdir()) / 1e6:.0f} MB\n  title:  Listen to {d.name}\n  task:   Read {d / 'brief.txt'} and do exactly what it says. Your final message is the report.")
    return d


def trial(batch):
    rows = ledger.batches().get(batch) or sys.exit(f"no batch called {batch}; there is: {' '.join(ledger.batches())}")
    seen, items = set(), []
    for r in rows:
        if r["audio"] not in seen and Path(r["audio"]).exists():
            seen.add(r["audio"])
            items.append((r["id"], r["audio"], r["from"], r["to"], ledger.worth(r)))
    return prepare("trial " + batch, items, 1, "They are versions of one passage, or short passages of different songs. A letter is one version.")


def songs(names):
    """Whole songs against each other: what he said of each song as a whole decides the right answer."""
    items = []
    for name in names:
        rows = [r for r in ledger.rows() if r["slug"] == name and r["audio"] and r["liked"] is not None and r["what"].startswith("whole")]
        rows or sys.exit(f"he has not judged {name} as a whole")
        r = rows[-1]
        items.append((name, r["audio"], None, None, r["liked"]))
    return prepare("songs " + " ".join(names), items, 2, "A letter is one song; the rest of the name is where in the song the piece begins.")


def guess(paths):
    """New songs, before he hears them. Put one or two he has judged in as well: otherwise nobody can tell what a 4 means."""
    known = {r["audio"]: ledger.worth(r) for r in ledger.rows() if r["what"].startswith("whole") and r["audio"]}
    return prepare("guess", [(Path(p).stem, p, None, None, known.get(p)) for p in paths], 2, "A letter is one song; the rest of the name is where in the song the piece begins.")


def heard(folder, rank):
    """What the listener answered: folder, 'c > a = d > b'. Kept, and counted if we know what he said."""
    told = json.loads((KEYS / f"{folder}.json").read_text())
    key = told["key"]
    order = [re.findall(r"[a-p]", g) for g in rank.replace("RANK:", "").split(">")]
    place = {k: i for i, g in enumerate(order) for k in g}
    assert set(place) == set(key), f"it ranked {sorted(place)}, there were {sorted(key)}"
    right = wrong = level = 0
    for a, b in combinations(key, 2):
        his = [key[k]["his"] for k in (a, b)]
        if None in his or his[0] == his[1]:
            continue
        if place[a] == place[b]:
            level += 1
        elif (place[a] < place[b]) == (his[0] > his[1]):
            right += 1
        else:
            wrong += 1
    row = dict(name=told["name"], when=told["when"], folder=folder, order=[[key[k]["label"] for k in g] for g in order], right=right, wrong=wrong, level=level)
    with RECORD.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"{told['name']}: {right} pairs the way he had them, {wrong} the other way, {level} it could not tell apart")
    for g in order:
        print("  ", " = ".join(f"{key[k]['label']} (he: {key[k]['his']})" for k in g))
    record()


def record():
    rows = [json.loads(r) for r in RECORD.read_text().splitlines()] if RECORD.exists() else []
    r, w, e = (sum(x[k] for x in rows) for k in ("right", "wrong", "level"))
    if not r + w + e:
        return print("it has not been tried yet")
    p = (r + e / 2) / (r + w + e)
    print(f"so far: {r + e / 2:.0f} of {r + w + e} pairs, {100 * p:.0f}% (a coin gets 50, and pairs from one batch are not independent, so read this loosely)")
