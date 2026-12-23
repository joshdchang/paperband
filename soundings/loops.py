"""Loops to hum over: a band playing one page round and round with nobody singing. What he hums over one becomes a song (voice/take.py).

soundings loops [NAME ...]     play and mix loops/NAME.txt, and put it on the humming page
soundings -s SONG loops over BAND.wav GUIDE.wav [FROM TO]     a song, or a passage of it, on the singing page a line at a time: /sing#SONG
soundings loops known loops/SONG.sing.json                    the same for a song from before the shared program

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


def over(band, guide, first=None, last=None):
    """The song in hand on the singing page, or a passage of it. Both files are the whole song long: the band with nobody singing, and somebody singing it."""
    from song import SLUG, TITLE, score
    from song.page import NAMES

    from .person.words import group
    s, keys = score.SCORE, list(score.SCORE.form)
    keys = keys[keys.index(first or keys[0]): keys.index(last or keys[-1]) + 1]
    parts = [[NAMES[k], [r for sec, r in score.TUNE if sec == k]] for k in keys]
    lines = [s.at(b) for b in range(s.total + 1)]
    return _song(SLUG, TITLE, [(n, [_said(r, group) for r in rows]) for n, rows in parts if rows], band, guide, lines, s.at(1) - s.at(0), 2 if s.meter(0) == 6 else s.meter(0))


def known(path):
    """A song from before the shared program: loops/NAME.sing.json says where its band, its singer and its tune are."""
    a = json.loads(Path(path).read_text())
    where = lambda f: str(Path(f).expanduser())
    lines = [[[round(t, 3), p, round(d, 3), w.replace("’", "'")] for t, p, d, w in row] for row in json.loads(Path(where(a["tune"])).read_text())]
    return _song(Path(path).name.split(".")[0], a["title"], [(n, lines[i:j]) for n, i, j in a["parts"]], where(a["band"]), where(a["guide"]), np.arange(a["first"], lines[-1][-1][0] + 9, a["bar"]), a["bar"], a["beats"], a["colour"])


def _said(row, group):
    """[[when, note, how long, syllable]], the pieces of a longer word ending in a hyphen."""
    plain = lambda w: {"ohn": "on", "i": "I"}.get(w.lower().strip("-"), w.lower().strip("-"))
    inside = {k for i, j in group([r[3] for r in row]) for k in range(i, j - 1)}
    return [[round(r[0], 3), r[1], round(r[2], 3), plain(r[3]) + "-" * (k in inside)] for k, r in enumerate(row)]


KEYS = (0, 3, 5, 7)  # semitones up from the song's own key. A tune written for a woman and sung an octave down is below most men: "I can't really sing this low"


def _raised(job):
    """The same music in another key and no faster, and on the same sample: Rubber Band, which pedalboard brings with it."""
    import pedalboard as pb
    y, up = job
    if not up:
        return y
    out = pb.time_stretch(y.T.astype("f"), SR, 1.0, float(up)).T
    return np.pad(out, ((0, max(0, len(y) - len(out))), (0, 0)))[: len(y)]


def _song(name, title, parts, band, guide, bars, bar, beats, colour="#e8a15b", most=5.6, ready=1.1):
    """What the singing page is given. A turn is one line, or two short ones that are one thought, and it is whole bars long so that the band never trips where it goes round.
    bars: when every bar begins. most: seconds of singing in a turn. ready: seconds of band before the first word when he is only listening, at least."""
    out = []
    for part, rows in parts:
        turns = []
        for row in rows:
            if turns and row[-1][0] + row[-1][2] - turns[-1][0][0][0] < most:
                turns[-1].append(row)
            else:
                turns.append([row])
        out.append([part, []])
        for lines in turns:
            a = max([t for t in bars if t <= lines[0][0][0] - ready], default=0)
            z = min(t for t in bars if t >= lines[-1][-1][0] + lines[-1][-1][2] + .3)
            out[-1][1].append({"from": round(float(a), 4), "len": round(float(z - a), 4), "lines": lines})
    # what leads into his turn is what leads into the line in the song: the line before it, sung to him, or one more bar of the band where nobody has been singing
    turns, before = [u for _, some in out for u in some], None
    for u in turns:
        first = u["lines"][0][0][0]
        near = before and first - before[-1][0] - before[-1][2] < 2.5
        a = max([t for t in bars if t <= (before[0][0] - .1 if near else u["from"] - .5 * bar)], default=u["from"])
        u |= {"lead": round(float(min(a, u["from"])), 4), "before": before if near else []}
        before = u["lines"][-1]
    OUT.mkdir(parents=True, exist_ok=True)
    y, g = (sf.read(f, dtype="float32", always_2d=True) for f in (band, guide))
    assert y[1] == g[1] == SR, "both files have to be at 48 kHz"
    g = g[0].mean(1)
    sung = np.concatenate([np.arange(round(n[0] * SR), round((n[0] + n[2]) * SR)) for _, turns in out for u in turns for row in u["lines"] for n in row])
    g *= 10 ** ((level(y[0][sung]) + 1 - level(np.stack([g[sung]] * 2, 1))) / 20)  # over the whole song the singer is a little louder than the band; the page turns them down from there
    top = max(1, np.abs(g).max() / .97)
    both = (y[0] / top, g[:, None] / top)
    with ProcessPoolExecutor(4) as crew:
        for (up, end), z in zip([(up, end) for up in KEYS for end in ("", "-guide")], crew.map(_raised, [(x, up) for up in KEYS for x in both])):
            sf.write(OUT / f"{name}{end}+{up}.flac", np.clip(z, -1, 1), SR, subtype="PCM_16")
    notes = [n[1] for _, turns in out for u in turns for row in u["lines"] for n in row]
    return dict(name=name, place=0, title=title, colour=colour, beat=bar / beats, low=min(notes), high=max(notes), seconds=len(y[0]) / SR, keys=KEYS, parts=out)


def d_load(d, y, k):
    y = d.tone[k](y) if k in d.tone else y
    if k in d.lifts:
        y = y * d.curve(10 ** (d.by_bar(d.lifts[k]) / 20))
    pan = d.pan.get(k, 0)
    return y * np.sqrt([1 - pan, 1 + pan]).astype("f") if pan else y.copy()


def main(names):
    if names[:1] in (["over"], ["known"]):
        about = (over if names[0] == "over" else known)(*names[1:])
        (HERE / "build" / f"{about['name']}.about.json").write_text(json.dumps(about))
        _list()
        return print(f"{LINK}/sing#{about['name']}")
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
