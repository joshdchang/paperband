"""Many hooks in one file, all sung by the same person over the same small band, so the only thing that differs is the tune.

soundings hooks [FILE] [NAME ...]     song/hooks.txt if no file is given. Written like a song's page (sheet.py): every hook is a section
soundings hooks [FILE] his            the way he moves when he hums (voice/gesture.py), not the way the rules do
soundings hooks [FILE] ask            the same, and then clips and a brief for somebody who can hear: which one is still in your head?

Any row a hook doesn't write (kick, snare, bass, strum ...) is played by the usual band. The numbers beside each are for looking at, not for choosing: ours have wandered,
where the hooks he loves stay on two notes for half their length, say one note again a quarter of the time, and are silent for a third of it."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

from . import BUILD, SR
from .desk import Desk
from .players import ensemble as p
from .sheet import Sheet
from .voice import close
from .voice.gesture import Gestures

# four hooks from records he loves, transcribed by the same program from their split voices (Feels Like, Wildest Dreams, Watch, War)
LOVED = dict(again="17-36", two="46-71", quiet="19-43", spread="7-14", leaps="7-18", speed="2.0-4.1")
USUAL = dict(kick="9.....6...6.....", snare="........8.......", clap="........7.......", hat="4.2.4.2.4.2.4.2.", bass="r-----r---r---r-", strum="D...d.u.D...d.u.")


def numbers(rows):
    """What a tune does with its notes."""
    n = [q for r in rows for q in r]
    m = [round(q[1]) for q in n]
    span = rows[-1][-1][0] + rows[-1][-1][2] - rows[0][0][0]
    held = {}
    for _, pitch, d, *_ in n:
        held[pitch] = held.get(pitch, 0) + d
    sung = sum(held.values())
    step = np.abs(np.diff(m))
    return dict(again=round(100 * np.mean(step == 0)), two=round(100 * sum(sorted(held.values())[-2:]) / sung), quiet=round(100 * (1 - sung / span)), spread=max(m) - min(m), leaps=round(100 * np.mean(step > 4)), speed=round(len(n) / span, 1))


def _play(job):
    """One player of the fair band. The page is read again in each process: functions can't be sent."""
    who, path, how = job
    from song import band
    from song.score import CHORDS
    s = page(path, CHORDS)
    if who == "lead":
        return who, close.lead(s.score, s.tune, {k: (.46, .96, 1.6, .22, 0) for k in s.score.form}, vary=.55, reach=.032, gestures=Gestures() if how else None)
    if who == "drums":
        return who, p.drums(s.score, s.drums())
    if who == "bass":
        return who, p.bass(s.score, s.bass(), sub=.8, smooth=True)
    return who, p.strum(s.score, band.SHAPE, s.strum(), band.CAPO, body="wood")


def page(path, chords):
    s = Sheet(Path(path), chords, lead=.1, tail=2.0)
    own = {(who, s.score.section(b)[0]) for who, b in s.cells}
    for bar in range(s.total):
        k, i = s.score.section(bar)
        last = i == s.score.form[k][1] - 1
        for who, row in USUAL.items():
            if (who, k) not in own:
                full = "." * 4 * (s.beats(bar) - 4)  # an uneven bar is filled up
                s.cells[who, bar] = "." * 16 + full if i == 0 and len(s.cells.get(("sing", bar), "").strip(". ")) < 9 else row + full if not (last and who in ("hat", "strum")) else row[:8] + "." * 8 + full  # bar 1 is for a pickup
    return s


def main(args):
    from song.score import CHORDS
    path = next((a for a in args if a.endswith(".txt")), "song/hooks.txt")
    only, asking = [a for a in args if a not in (path, "ask", "his")], "ask" in args
    s = page(path, CHORDS)
    print(f"{'':12s}{'said again %':>13s}{'two notes %':>13s}{'quiet %':>9s}{'spread':>8s}{'leaps %':>9s}{'a second':>10s}")
    print(f"{'he loves':12s}" + "".join(f"{LOVED[k]:>{w}s}" for k, w in zip(LOVED, (13, 13, 9, 8, 9, 10))))
    for name in s.score.form:
        r = numbers([q for k, q in s.tune if k == name])
        print(f"{name:12s}" + "".join(f"{r[k]!s:>{w}s}" for k, w in zip(LOVED, (13, 13, 9, 8, 9, 10))))
    with ProcessPoolExecutor(4) as crew:
        got = dict(crew.map(_play, [(w, path, "his" in args) for w in ("lead", "drums", "bass", "strum")]))
    parts = got.pop("drums") | got
    d = Desk(s.score, dict(drums=p.KIT, bass=dict(bass=0), steel=dict(strum=0), voice=dict(lead=0)), dict(drums={k: 4 for k in s.score.form}, bass={k: 3 for k in s.score.form}, steel={k: -7 for k in s.score.form}),
             tone=p.DESK["tone"], yields=dict(strum=6), hall=p.DESK["hall"], near=p.DESK["near"], asis=("drums",), sides=.3, clear=dict(steel=6, bass=3), wide=dict(strum=5), wide_from=130, throw=None, loud=next(iter(s.score.form)))
    d.load = lambda k: parts[k].copy()
    d.build()
    y, out = d.master(d.total()), BUILD / "hooks"
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for name in s.score.form:
        if only and name not in only:
            continue
        a, z = s.score.edges(name)
        mine = [r for k, r in s.tune if k == name]
        a = min(a, mine[0][0][0] - .15)  # with its pickup
        c = y[round(max(0, a) * SR): round((z + .1) * SR)].copy()
        c[:480] *= np.linspace(0, 1, 480)[:, None]
        c[-9600:] *= np.linspace(1, 0, 9600)[:, None]
        sf.write(out / f"{name}.wav", c, SR)
        files.append(out / f"{name}.wav")
    print(f"{len(files)} clips in {out}")
    if asking:
        from .listen.blind import hooks
        hooks(files)


if __name__ == "__main__":
    main(sys.argv[1:])
