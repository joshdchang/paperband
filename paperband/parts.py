"""paperband render [fresh] [NAME ..]: each named player in song/band.py, song/voice.py or song/world.py plays, and leaves its stems in build/parts. No names is everybody.

The program and the song are read once, and every player then gets a clean copy of that process to itself, a few at a time. Whoever would play exactly what is already there is left out (made.py)."""
import filecmp
import importlib
import importlib.util
import os
import sys
import time
import traceback

import numpy as np
import soundfile as sf

from . import BUILD, SR, ledger, made


def players():
    out = {}
    for m in ("band", "voice", "world"):
        if importlib.util.find_spec(f"song.{m}"):  # a song may have no world, or nobody singing
            out |= getattr(importlib.import_module(f"song.{m}"), "PLAYERS", {})
    return out


def pages():
    """The song's page, if it is written as one (sheet.py)."""
    return [v for v in vars(importlib.import_module("song.score")).values() if hasattr(v, "asked_for") and not isinstance(v, type)]


def stem(part, y, n):
    """One finished stem, in one step: never half a file, and never through a link into another copy of the song."""
    y = np.asarray(y, "f")
    y = np.repeat(y[:, None], 2, 1) if y.ndim == 1 else y
    y = np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n]
    assert np.isfinite(y).all(), f"{part} has holes in it"
    new = BUILD / f"parts/{part}.{os.getpid()}"
    sf.write(new, y, SR, subtype="FLOAT", format="WAV")
    old = BUILD / f"parts/{part}.wav"
    if old.exists() and filecmp.cmp(new, old, shallow=False):  # nothing that was made from it has to be made again
        new.unlink()
    else:
        new.replace(old)
    return f"{part:10s} peak {abs(y).max():6.3f}  average {20 * np.log10(y.std() + 1e-9):6.1f} dB"


def listening(name, process):
    """Where that process writes down what a player used."""
    return BUILD / f"made/{name}.{process}.log"


def play(name, who, n):
    """One player from beginning to end, in a process of its own. NAME.unfinished stays if it fails, and the mix says so instead of using the last stem it made."""
    began, log, unfinished = time.time(), listening(name, os.getpid()), BUILD / f"parts/{name}.unfinished"
    unfinished.touch()
    made.listen(log)
    ledger.clear()
    got = who()
    got = got if isinstance(got, dict) else {name: got}
    ledger.save(name)
    says = [stem(part, y, n) for part, y in got.items()]
    log.with_suffix(".stems").write_text("\n".join(got))
    unfinished.unlink(missing_ok=True)  # somebody else may be rendering the same player
    print("\n".join(f"{row}  {time.time() - began:4.0f} s" for row in says), flush=True)


def room():
    """How many at once: what the machine has left over, but always a few."""
    return int(os.environ.get("PAPERBAND_CREW", 0)) or int(np.clip(os.cpu_count() - os.getloadavg()[0], 3, 8))


def render(names, fresh=False):
    from song.score import SCORE
    who = players()
    assert not (odd := set(names) - set(who)), f"nobody called {' '.join(odd)}; there is {' '.join(who)}"
    for d in ("parts", "made", "notes"):
        (BUILD / d).mkdir(parents=True, exist_ok=True)
    names, sheet = names or list(who), pages()
    kept = [] if fresh else [n for n in names if made.still(n, who[n], sheet)]
    if kept:
        print("as they were:", " ".join(kept), flush=True)
    waiting, busy, failed = sorted(set(names) - set(kept), key=made.took), {}, []  # the longest is last, and is taken first
    while waiting or busy:
        while waiting and len(busy) < room():
            name = waiting.pop()
            sys.stdout.flush()
            if not (child := os.fork()):
                code = 1
                try:
                    play(name, who[name], SCORE.N)
                    code = 0
                except BaseException:
                    print(f"{name} did not finish\n{traceback.format_exc()}", flush=True)
                os._exit(code)
            busy[child] = name, time.time()
        child, code, used = os.wait4(-1, 0)
        name, began = busy.pop(child)
        log = listening(name, child)
        if code:
            failed.append(name)
        else:
            made.write(name, who[name], log, log.with_suffix(".stems").read_text().split(), used.ru_utime + used.ru_stime, began, sheet)
            log.with_suffix(".stems").unlink()
        log.unlink(missing_ok=True)
    if failed:
        print("did not finish:", " ".join(failed))
    return bool(failed)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["names"]:
        print(" ".join(players()))
    else:
        sys.exit(render([a for a in args if a != "fresh"], "fresh" in args))
