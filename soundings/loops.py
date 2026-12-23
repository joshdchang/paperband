"""Loops to hum over: a band playing one page round and round with nobody singing. What he hums over one becomes a song (voice/take.py).

soundings loops [NAME ...]     play and mix loops/NAME.txt, and put it on the humming page
soundings -s SONG loops over FROM TO BAND.wav GUIDE.wav      a passage of a song to sing over, its words lit as they come: /hum#SONG. Both files are the whole song long; the guide is somebody singing it, played softly

A loop is a page like a song's (sheet.py), and beside it a small file that says who its players are: NAME.py with CHORDS, a function players(s, page), a dict of levels, and PLACE, where it stands on the humming page.
It is played twice and the second time round is kept, so whatever rings over the end is already there at the beginning."""
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

from . import LINK, PAGES, ROOT, SR
from .desk import Desk
from .players import ensemble as p
from .sheet import Sheet
from .sound import level

HERE, OUT = ROOT / "loops", PAGES / "hum"


def load(name):
    """(its page, played twice; its own file; its title and what it is)"""
    spec = importlib.util.spec_from_file_location(f"loop_{name.replace('-', '_')}", HERE / f"{name}.py")
    own = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(own)
    text = (HERE / f"{name}.txt").read_text()
    form = next(r for r in text.splitlines() if r.startswith("form "))[5:]
    twice = form + ", " + ", ".join(f"{k}2 {n}" for k, n in (q.split() for q in form.split(",")))
    again = "".join(f"\n== {k}2 1-{n} like {k} 1-{n}\n" for k, n in (q.split() for q in form.split(",")))
    page = HERE / "build" / f"{name}.txt"
    page.parent.mkdir(exist_ok=True)
    whole = text.replace(f"form {form}", f"form {twice}") + again
    if not page.exists() or page.read_text() != whole:  # every player's process reads this page, so it may never be half written
        new = page.with_suffix(f".{os.getpid()}")
        new.write_text(whole)
        new.replace(page)
    return Sheet(page, own.CHORDS, lead=0.0, tail=3.0), own


def _play(job):
    name, who = job
    page, own = load(name)
    return who, own.players(page.score, page)[who]()


def make(name, crew):
    page, own = load(name)
    s = page.score
    parts = {}
    for who, y in crew.map(_play, [(name, k) for k in own.players(s, page)]):
        parts |= y if isinstance(y, dict) else {who: y}
    twice = lambda row: {k + q: v for k, v in row.items() for q in ("", "2")}
    bus = {b: v for b, v in own.BUS.items()}
    d = Desk(s, bus, {b: twice(v) for b, v in own.PLAN.items()}, fade=twice(getattr(own, "FADE", {})), lead=None, tone=p.DESK["tone"] | getattr(own, "TONE", {}), pan=getattr(own, "PAN", {}), hall=p.DESK["hall"] | getattr(own, "HALL", {}), near=p.DESK["near"],
             stops=[(s.S(k + q, b), beat, n) for k, b, beat, n in getattr(own, "STOPS", ()) for q in ("", "2")], loud=own.LOUD, asis=("drums",), sides=.25, wide_from=125, clear=dict(bass=6, wide=5, steel=4, keys=4, bows=2), duck=dict(bass=2.5, wide=1),
             wide=dict(strum=6, ring=6, over=4, hats=3, fingers=3, vibes=3, violin=4, piano=4, cello=3, strings=4), lifts=page.lifts(), throw=None, goal=-13, treat=getattr(own, "treat", None))
    d.memory = HERE / "build" / f"{name}.json"
    d.load = lambda k: d_load(d, parts[k], k)
    d.build()
    y = d.total()
    a = round(s.at(s.S(next(iter(own.FORM)) + "2")) * SR)
    y = d.master(y)
    z = a + round((s.at(s.total) - s.at(s.S(next(iter(own.FORM)) + "2"))) * SR)
    before, y = y[a - 960:a].copy(), y[a:z].copy()
    up = np.linspace(0, 1, 960, dtype="f")[:, None]
    y[-960:] = y[-960:] * (1 - up) + before * up  # its last instant leads into its first, so there is no click where it goes round
    OUT.mkdir(parents=True, exist_ok=True)
    sf.write(OUT / f"{name}.flac", y, SR, subtype="PCM_16")
    first = s.at(s.S(next(iter(own.FORM)) + "2"))
    form = [[own.FORM[k], round(s.at(s.S(k + "2")) - first, 2)] for k in own.FORM]
    print(f"{name:14s} {len(y) / SR:5.1f} s, {s.bpm:.0f} beats a minute, " + ", ".join(f"{k} {level(y[round(t * SR): round((form[i + 1][1] if i + 1 < len(form) else len(y) / SR) * SR)]):.1f}" for i, (k, t) in enumerate(form)) + f", over the join {20 * np.log10(np.abs(y[0] - y[-1]).max() + 1e-6):.0f} dB")
    return dict(name=name, place=own.PLACE, title=own.TITLE, about=own.ABOUT, key=page.tonic, bpm=s.bpm, seconds=len(y) / SR, form=form, colour=own.COLOUR)


def over(first, last, band, guide):
    """A passage of the song in hand, with nobody on the band. It goes round; two bars of what comes before it are kept in front, to get ready in."""
    from song import SLUG, TITLE, score
    from song.page import NAMES

    from .person.words import group
    s, page, name = score.SCORE, score.SHEET, SLUG
    a, z = s.at(s.S(first) - 2), s.at(s.S(last) + s.form[last][1])
    turn = lambda f: _round(sf.read(f, dtype="float32", always_2d=True, start=round(a * SR), stop=round(z * SR))[0])
    OUT.mkdir(parents=True, exist_ok=True)
    for end, f in (("", band), ("-guide", guide)):
        y = turn(f)
        sf.write(OUT / f"{name}{end}.flac", y, SR, subtype="PCM_16")
    lines, keys = [], list(s.form)
    for sec, row in score.TUNE:
        if keys.index(first) <= keys.index(sec) <= keys.index(last):
            if lines and row[0][0] - a - lines[-1]["end"] < .45 and row[-1][0] + row[-1][2] - a - lines[-1]["words"][0][0] < 5 and lines[-1]["in"] == sec:
                lines[-1]["words"] += _said(row, a, group)
                lines[-1]["end"] = round(row[-1][0] + row[-1][2] - a, 3)
            else:
                lines.append(dict({"in": sec}, end=round(row[-1][0] + row[-1][2] - a, 3), words=_said(row, a, group)))
    form = [[" ", 0]] + [[NAMES[k], round(s.at(s.S(k)) - a, 2)] for k in keys[keys.index(first): keys.index(last) + 1]]
    return dict(name=name, place=0, title=TITLE, about="Sing this one.", key=page.tonic, bpm=s.bpm, seconds=round((z - a) * SR) / SR, form=form, colour="#e8a15b", start=round(a, 4), lines=lines)


def _said(row, a, group):
    """[[when, the whole word]]: the page's pieces put back together."""
    plain = lambda w: {"ohn": "on", "i": "I"}.get(w.lower().strip("-"), w.lower().strip("-"))
    return [[round(row[i][0] - a, 3), plain("".join(r[3] for r in row[i:j]))] for i, j in group([r[3] for r in row])]


def _round(y):
    n = 960
    up = np.linspace(0, 1, n, dtype="f")[:, None]
    y = y.copy()
    y[:n] *= up
    y[-n:] *= 1 - up
    return y


def d_load(d, y, k):
    y = d.tone[k](y) if k in d.tone else y
    if k in d.lifts:
        y = y * d.curve(10 ** (d.by_bar(d.lifts[k]) / 20))
    pan = d.pan.get(k, 0)
    return y * np.sqrt([1 - pan, 1 + pan]).astype("f") if pan else y.copy()


def main(names):
    if names[:1] == ["over"]:
        about = over(*names[1:])
        (HERE / "build" / f"{about['name']}.about.json").write_text(json.dumps(about))
        _list()
        return print(f"{LINK}/hum#{about['name']}")
    every = [f.stem for f in sorted(HERE.glob("*.txt"))]
    with ProcessPoolExecutor(4) as crew:
        for name in names or every:
            (HERE / "build" / f"{name}.about.json").write_text(json.dumps(make(name, crew)))
    _list()
    print(f"{LINK}/hum")


def _list():
    done = [json.loads(f.read_text()) for f in (HERE / "build").glob("*.about.json")]
    (OUT / "loops.json").write_text(json.dumps(sorted(done, key=lambda r: r["place"]), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
