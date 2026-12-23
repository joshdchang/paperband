"""Lines in, a man singing them out. He is SoulX-Singer (Apache 2.0), a model that sings any words on any notes in the manner of a short example, run by audio.cpp on this machine and nowhere else.

In a song's song/voice.py:

    from soundings.person import engine
    def lead():    return engine.lead(s, TUNE)
    def doubles(): return engine.doubles(s, TUNE, ("h2", "h3"))

    engine.lead(s, TUNE, who=SINGER, phrase=how)       somebody else than him (who.py), and phrase(lines) -> lines says how each word is sung (soundings/person/phrasing.py)
    engine.takes(lines, SINGER, seeds=(1, 2, 3))       several takes of everything, piece by piece, for takes.py to choose from

soundings sing                          the whole song, kept in build/sung (it never touches the song's own stems)
soundings sing h1 v1 steps=8 who=m6b    some sections, quickly, by somebody else, in refs/m6b.wav
soundings sing phrased=yes              every word when and how phrasing.py would have it, instead of as written
soundings sing words                    how every word will be said, before anybody sings
soundings sing check [h1 ..]            how far each note is from the written one, and which words can't be made out
soundings sing setup                    fetch the model and build its engine

Every take is kept under its own content in VOICES/sung, so the same notes, words, manner and seed are never sung twice, whichever song asks. Two sing at once on this machine and everybody else
waits: turn() is the only queue. A page's line takes about as long to sing as it takes to read this paragraph, so `soundings sing` first and `soundings render lead` after, which then only picks up."""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

from .. import BUILD, ROOT, SR, VOICES, ledger
from . import Example, Singer, as_written, words

MAC = sys.platform == "darwin"
MODEL, CLI = VOICES / "models/soulx-singer-f16.gguf", VOICES / f"audio.cpp/build/{'metal' if MAC else 'cpu'}/bin/audiocpp_cli"
KEPT, REFS = VOICES / "sung", VOICES / "refs"
SLOTS = 1 if MAC else 2  # how many sing at once
FRAME = .02  # the model thinks fifty times a second
AT = 24000  # and answers in this
BEFORE, AFTER = .3, .35  # silence round a piece, so he can breathe in and let go
LONGEST = 40.  # seconds he sings in one go. Ten was the largest part but one of what made him a machine: every line was another man starting again
SPLICE = .06  # a gap shorter than this is not a gap, it is a join
LOUD = -22  # as close.lead hands a song its singer

# How long a mouth takes over each consonant, and the ones after a vowel are the same but for the ones that end a word on a breath.
TAKES = dict(P=.07, T=.07, K=.075, B=.05, D=.045, G=.05, F=.085, V=.055, S=.1, Z=.08, SH=.1, ZH=.08, CH=.1, JH=.08, TH=.075, DH=.045, HH=.05, M=.06, N=.055, NG=.06, L=.06, R=.055, W=.06, Y=.05)


def singer(name=None):
    """The man himself (who.py), or whoever is in refs/NAME.wav, for trying somebody out."""
    if isinstance(name, Singer):
        return name
    if name in (None, "him"):
        from . import who
        return who.him()
    e = Example(REFS / f"{name}.wav", REFS / f"{name}.json")
    if not e.wav.exists() or not e.notes.exists():
        raise SystemExit(f"nobody called {name} in {REFS}: there is {' '.join(sorted(p.stem for p in REFS.glob('*.json')))}")
    return Singer(name, {"": e})


HISS = .07  # the one consonant he doesn't start early by himself is a single s: left alone, the vowel after it was 40 to 150 ms late


def before(sounds):
    """How long these consonants last. In a cluster each one is quicker."""
    return sum(TAKES[p] for p in sounds) * (1 if len(sounds) < 2 else .8 if len(sounds) == 2 else .7)


# lines to what the model reads
@dataclass
class Cell:
    """One note as the model is given it. Its start is where the vowel starts: the model puts the consonants before that by itself, inside the note before or the silence (measured on 220 notes of
    45 clips: the voice came in 0 to 15 ms after the start of the note it was given). Give it a head start for them, as we first did, and he sings a tenth of a second early."""
    start: float
    end: float
    note: object
    said: words.Said
    mouth: float  # when the first consonant starts, about

    @property
    def least(self):
        """The model goes through the sounds of a note a frame at a time and leaves out any note too short to go through once. That is how words were swallowed."""
        return (len(self.said.sounds) + 3.5) * FRAME


def cells(line, said):
    """Notes that touch are joined, silences are kept, and nothing is too short to be said."""
    out = []
    for n, q in zip(line.notes, said):
        out.append(Cell(n.start - (HISS if q.onset == ("S",) and not q.held and not curved(line) else 0), max(n.end, n.start + .05), n, q, n.start - (0 if q.held else before(q.onset))))
    for a, b in zip(out, out[1:]):
        b.mouth = max(b.mouth, a.start + .5 * (b.start - a.start))  # a consonant takes half of a short note, never more
        if b.mouth - a.end < SPLICE:
            a.end = b.start
    for _ in range(40):  # push neighbours apart until everybody has room, a little at a time
        still = True
        for i, c in enumerate(out):
            short = c.least - (c.end - c.start)
            if short < 1e-4:
                continue
            still = False
            left, right = out[i - 1] if i else None, out[i + 1] if i + 1 < len(out) else None
            room = [c.start - left.end if left else 9., right.start - c.end if right else 9.]
            free = [left is None or room[0] > 1e-6, right is None or room[1] > 1e-6]
            spare = [0 if left is None or free[0] else left.end - left.start - left.least, 0 if right is None or free[1] else right.end - right.start - right.least]
            if free[1]:  # into the silence after it, then before it
                c.end += min(short, room[1])
            elif free[0]:
                c.start -= min(short, room[0])
            else:
                k = 0 if spare[0] >= spare[1] else 1
                step = short if spare[k] >= short else max(spare[k], short / 2)
                if k == 0:
                    c.start -= step
                    left.end = c.start
                else:
                    c.end += step
                    right.start = c.end
        if still:
            break
    return out


@dataclass
class Piece:
    """A few lines sung in one go."""
    lines: list
    cells: list  # one list a line
    start: float
    end: float


def pieces(lines, longest=LONGEST, rest=1.5, **how):
    """Lines cut into what he sings in one go, always at a breath: as many lines together as fit, because lines sung together belong together. rest: a silence longer than this ends a go."""
    out = []
    for line in sorted(lines, key=lambda r: r.start):
        row = cells(line, words.say([n.word for n in line.notes], [n.lean for n in line.notes], **how))
        last = out[-1] if out else None
        together = last and row[-1].end - last.cells[0][0].mouth < longest and row[0].mouth - last.cells[-1][-1].end < rest and last.lines[0].manner == line.manner and curved(last.lines[0]) == curved(line)
        if together:
            last.lines.append(line)
            last.cells.append(row)
        else:
            out.append(Piece([line], [row], 0, 0))
    for p in out:
        p.start, p.end = min(p.cells[0][0].mouth, p.cells[0][0].start) - BEFORE, p.cells[-1][-1].end + AFTER
        for a, b in zip(p.cells, p.cells[1:]):
            if b[0].start < a[-1].end:  # he can't start a line while he is still in the last one
                a[-1].end = max(a[-1].start + a[-1].least, b[0].start)
                b[0].start = max(b[0].start, a[-1].end)
    return out


def curved(line):
    return any(n.bend for n in line.notes)


def curve(p):
    """The pitch he follows, fifty times a second in Hz, and nothing where his voice stops: in a k or an s there is no pitch, and a curve that runs on through them smears the words."""
    n = int(round((p.end - p.start) / FRAME))
    t = p.start + (np.arange(n) + .5) * FRAME
    midi, on = np.zeros(n), np.zeros(n, bool)
    for row in p.cells:
        for c, nxt in zip(row, [*row[1:], None]):
            opening, closing = (() if c.said.held else c.said.onset), (() if nxt and nxt.said.held else c.said.coda)
            last = max((i for i, q in enumerate(opening) if words.shut(q)), default=-1)
            voiced = opening[last + 1:]
            a = max(c.mouth, c.start - before(voiced))
            end = c.end if nxt is None else min(c.end, nxt.mouth)
            first = next((i for i, q in enumerate(closing) if words.shut(q)), len(closing))
            z = end - min(.35 * (end - c.start), before(closing[first:]))
            k = (t >= c.mouth) & (t < c.end)
            bend = np.interp(t[k] - c.note.start, *zip(*c.note.bend)) if c.note.bend else 0.
            midi[k] = c.note.pitch + bend
            on |= (t >= a) & (t < z)
    for a, z in _runs(on):  # no throat jumps
        w = np.hanning(7)[1:-1]
        midi[a:z] = np.convolve(np.pad(midi[a:z], 2, mode="edge"), w / w.sum(), "valid")
    return np.where(on, 440 * 2 ** ((midi - 69) / 12), 0)


def _runs(on):
    e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    return list(zip(e[::2], e[1::2]))


def spread(row):
    """[(start, end, sounds, cell)]: what is said when. A word held over several notes is its vowel all the way and shuts at the very end: told the whole word on every note, he shut "tongue" at
    once and hummed the ng for three seconds."""
    out = []
    for c, nxt in zip(row, [*row[1:], None]):
        q, on = c.said, nxt is not None and nxt.said.held
        if not q.held and not on:
            out.append((c.start, c.end, q.sounds, c))
            continue
        vowel = q.sounds[len(q.onset): len(q.sounds) - len(q.coda)]
        opened = vowel if q.held else q.onset + vowel
        shuts = c.end - max(before(q.coda) + .1, (len(vowel + q.coda) + 3.5) * FRAME)
        if on or not q.coda:
            out.append((c.start, c.end, opened, c))
        elif shuts - c.start < (len(opened) + 3.5) * FRAME:
            out.append((c.start, c.end, opened + q.coda, c))
        else:
            out += [(c.start, shuts, opened, c), (shuts, c.end, vowel + q.coda, c)]
    return out


def written(p):
    """A piece in the model's own form, with its clock starting at nothing."""
    at = lambda t: round((t - p.start) / .005) * .005
    rows, last = [], 0.
    for start, end, sounds, c in (x for row in p.cells for x in spread(row)):
        a, z = at(start), at(end)
        if a - last > .001:
            rows.append(("<SP>", a - last, 0, 1))
        rows.append(("en_" + "-".join(sounds), z - a, round(c.note.pitch), 3 if c.said.held else 2))
        last = z
    whole = at(p.end)
    rows.append(("<SP>", whole - last, 0, 1))
    name, long, pitch, kind = zip(*rows)
    text = " ".join(name)
    out = dict(index="piece", language="English", time=[0, round(whole * 1000)], duration=" ".join(f"{x:.3f}" for x in long), text=text, phoneme=text, note_pitch=" ".join(map(str, pitch)), note_type=" ".join(map(str, kind)))
    if curved(p.lines[0]):
        out["f0"] = " ".join(f"{x:.1f}" for x in curve(p))
    return out


# the queue, and the singing
@contextlib.contextmanager
def turn(slots=None):
    """A place at the microphone. The lock goes to the program that sings as well, so if this one dies the place is still taken until that one is done."""
    d = VOICES / "slots"
    (d / "line").mkdir(parents=True, exist_ok=True)
    fd, new = tempfile.mkstemp(dir=d / "line", prefix="new-")
    fcntl.flock(fd, fcntl.LOCK_EX)
    mine = d / "line" / f"{time.time_ns():020d}-{os.getpid()}-{threading.get_ident()}"  # a ticket, locked for as long as its owner lives
    os.rename(new, mine)
    got, said = None, False
    try:
        while got is None:
            if _first(mine):
                got = _free(d, slots or SLOTS)
            if got is None:
                if not said:
                    print("waiting for a place: others are in front", file=sys.stderr, flush=True)
                    said = True
                time.sleep(.5)
    finally:
        mine.unlink(missing_ok=True)
        os.close(fd)
    try:
        yield got.fileno()
    finally:
        got.close()


def _try(path):
    """The file, locked, or nothing if somebody has it."""
    f = open(path, "a")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except BlockingIOError:
        f.close()


def _free(d, slots):
    return next((f for i in range(1, slots + 1) if (f := _try(d / str(i)))), None)


def _first(mine):
    """Whether everybody who came before has gone in, or has died waiting."""
    for p in sorted(mine.parent.glob("0*-*")):
        if p.name >= mine.name:
            return True
        if not p.exists():
            continue
        if not (f := _try(p)):
            return False
        p.unlink(missing_ok=True)
        f.close()
    return True


def command(*more, threads=6):
    if not CLI.exists() or not MODEL.exists():
        raise SystemExit("the singer isn't here yet: soundings sing setup")
    return ["nice", str(CLI), "--task", "gen", "--family", "soulx_singer", "--model", str(MODEL), "--backend", "metal" if MAC else "cpu", "--threads", str(threads), *map(str, more), "--metrics"]


def run(cmd, log, seconds):
    """One go at the microphone, when it is free."""
    with turn() as slot, open(log, "w") as f:
        return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, pass_fds=(slot,), timeout=seconds, env=os.environ | {"OMP_NUM_THREADS": "6"}).returncode


@lru_cache(None)
def _print(path, _when):
    return hashlib.file_digest(open(path, "rb"), "sha256").hexdigest()


def fingerprint(path):
    return _print(str(path), os.stat(path).st_mtime_ns)


@dataclass
class Sung:
    """A piece as he sang it. It reads as a takes.Take does: name, y, start."""
    name: str
    y: np.ndarray  # mono, 48 kHz
    start: float  # seconds on the song's clock of its first sample
    piece: Piece
    seed: int
    path: Path

    @property
    def end(self):
        return self.start + len(self.y) / SR


def _heard(path):
    import soxr
    y, r = sf.read(path, dtype="float32")
    return soxr.resample(y, r, SR).astype("f")


def _ask(p, who, seed, steps):
    e, target = who.example(p.lines[0].manner), written(p)
    control = "melody" if "f0" in target else "score"
    key = json.dumps([MODEL.name, fingerprint(e.wav), fingerprint(e.notes), target, control, seed, steps], sort_keys=True)
    return dict(key=hashlib.sha256(key.encode()).hexdigest()[:24], example=e, target=target, control=control, seed=seed, steps=steps, who=who.name, long=p.end - p.start)


def _sing(asks):
    """Whatever isn't kept already, a few pieces each time the microphone is free, so that nobody waits for a whole song."""
    KEPT.mkdir(parents=True, exist_ok=True)
    for d in KEPT.glob("now-*"):  # left by somebody who was stopped
        if time.time() - d.stat().st_mtime > 86400:
            shutil.rmtree(d, ignore_errors=True)
    have = lambda a: (KEPT / f"{a['key']}.wav").exists()
    new = list({a["key"]: a for a in asks if not have(a)}.values())
    if not new:
        return
    batches, now = [], []
    for a in new:
        if now and sum(b["long"] for b in now) + a["long"] > 24:
            batches.append(now)
            now = []
        now.append(a)
    batches.append(now)
    print(f"{len(asks)} pieces, {len(new)} of them new: {sum(a['long'] for a in new):.0f} seconds to sing", file=sys.stderr, flush=True)

    def go(batch):
        with tempfile.TemporaryDirectory(dir=KEPT, prefix="now-") as d:
            d = Path(d)
            rows = []
            for a in batch:
                (d / f"{a['key']}.json").write_text(json.dumps([a["target"]]))
                rows.append(dict(id=a["key"], voice_ref=str(a["example"].wav), options=dict(reference_metadata_file=str(a["example"].notes), target_metadata_file=str(d / f"{a['key']}.json"), control=a["control"], seed=str(a["seed"]), num_steps=str(a["steps"]))))
            (d / "all.json").write_text(json.dumps(rows))
            (d / "out").mkdir()
            t = time.time()
            code = run(command("--request-sequence", d / "all.json", "--out-dir", d / "out"), d / "log", 600 + 90 * sum(a["long"] for a in batch))
            log = (d / "log").read_text(errors="replace")
            for a in batch:
                wav = d / "out" / f"{a['key']}.wav"
                if not wav.exists() or code and f"metrics[{a['key']}]" not in log:
                    raise SystemExit(f"he didn't sing it (exit {code}):\n" + "\n".join(log.splitlines()[-8:]))
                (KEPT / f"{a['key']}.json").write_text(json.dumps({k: str(v) if k == "example" else v for k, v in a.items()}))
                wav.replace(KEPT / f"{a['key']}.wav")
            print(f"{len(batch)} sung in {time.time() - t:.0f} s with the wait", file=sys.stderr, flush=True)
    with ThreadPoolExecutor(SLOTS) as pool:
        list(pool.map(go, batches))


def takes(lines, who=None, seeds=(1,), steps=32, longest=LONGEST, rest=1.5, **how):
    """[[one Sung for each seed] for each piece], in the order of the song. how: spelt=, sounds= as in words.say.
    A piece the song has word for word and beat for beat somewhere else is sung again with another seed, because nobody sings a chorus twice the same."""
    who, seen, asks = singer(who), Counter(), []
    plan = pieces(lines, longest, rest, **how)
    for p in plan:
        k = json.dumps(written(p))
        asks.append([_ask(p, who, seed + 1000 * seen[k], steps) for seed in seeds])
        seen[k] += 1
    _sing([a for row in asks for a in row])
    return [[Sung(f"{p.lines[0].section}-{p.lines[0].index}-{a['seed']}", _heard(KEPT / f"{a['key']}.wav"), p.start, p, a["seed"], KEPT / f"{a['key']}.wav") for a in row] for p, row in zip(plan, asks)]


def again_as(ys, like, steps=24):
    """The same singing, sung again in the voice of a recording: every slide, breath and beat of it kept, the room and the seams gone. ys: [(sound, seed), ..]. like: a few seconds of whose voice it is to be. [sound, ..]
    Slow here (eighteen seconds for every one), so everything is kept and nothing is done twice."""
    model = MODEL.with_name("soulx-singer-svc-f16.gguf")
    KEPT.mkdir(parents=True, exist_ok=True)
    keys = [hashlib.sha256(repr((model.name, fingerprint(like), hashlib.sha256(np.asarray(y, "f").tobytes()).hexdigest(), seed, steps)).encode()).hexdigest()[:24] for y, seed in ys]
    new = {k: q for k, q in zip(keys, ys) if not (KEPT / f"{k}.wav").exists()}

    def go(some):
        with tempfile.TemporaryDirectory(dir=KEPT, prefix="now-") as d:
            d, rows = Path(d), []
            for k, (y, seed) in some:
                sf.write(d / f"{k}.wav", y, SR)
                rows.append(dict(id=k, audio=str(d / f"{k}.wav"), voice_ref=str(like), options=dict(seed=str(seed), num_steps=str(steps))))
            (d / "all.json").write_text(json.dumps(rows))
            (d / "out").mkdir()
            cmd = command("--request-sequence", d / "all.json", "--out-dir", d / "out")
            cmd[cmd.index("gen")], cmd[cmd.index(str(MODEL))] = "svc", str(model)
            code = run(cmd, d / "log", 600 + 90 * sum(len(y) for _, (y, _) in some) / SR)
            for k, _ in some:
                wav = d / "out" / f"{k}.wav"
                if not wav.exists():
                    raise SystemExit(f"he wasn't sung again (exit {code}):\n" + "\n".join((d / "log").read_text(errors="replace").splitlines()[-8:]))
                wav.replace(KEPT / f"{k}.wav")
    todo = sorted(new.items(), key=lambda q: -len(q[1][0]))
    if todo:
        print(f"{len(ys)} pieces, {len(new)} of them new: {sum(len(y) for y, _ in new.values()) / SR:.0f} seconds to sing again", file=sys.stderr, flush=True)
        with ThreadPoolExecutor(SLOTS) as pool:
            list(pool.map(go, [todo[i::SLOTS] for i in range(min(SLOTS, len(todo)))]))
    out = []
    for k, (y, _) in zip(keys, ys):
        z = _heard(KEPT / f"{k}.wav")[: len(y)]
        out.append(np.pad(z, (0, len(y) - len(z))))
    return out


# takes to a stem
def apart(sung):
    """[(line, its cells, sound, where it starts)]: a piece cut into its lines again, each cut at the quietest moment of the breath between them."""
    p, y, cuts = sung.piece, sung.y, [0]
    h = SR // 200
    e = np.convolve(y ** 2, np.ones(2 * h) / (2 * h), "same")
    for a, b in zip(p.cells, p.cells[1:]):
        i, j = (max(0, min(len(y) - 1, round((t - sung.start) * SR))) for t in (a[-1].end - .04, b[0].mouth + .01))
        cuts.append(i + int(np.argmin(e[i: max(i + 1, j)])))
    cuts.append(len(y))
    return [(line, row, y[a:z], sung.start + a / SR) for line, row, a, z in zip(p.lines, p.cells, cuts, cuts[1:])]


def loudness(y):
    """How loud he is while he is singing, in the mixer's own measure."""
    from ..sound import level
    if len(y) < SR // 2:
        y = np.pad(y, (0, SR // 2 - len(y)))
    return level(np.stack([y, y], 1).astype("f"))


def force(row, n, start):
    """How hard each note is, as loudness: a smooth line through the page's numbers. Half as hard is 7 dB less."""
    t = start + np.arange(0, n + 480, 480) / SR
    g = np.zeros(len(t))
    for c, nxt in zip(row, [*row[1:], None]):
        g[t >= c.mouth] = 24 * np.log10(max(c.note.hard, .1))
    w = np.hanning(9)[1:-1]
    g = np.convolve(np.pad(g, 3, mode="edge"), w / w.sum(), "valid")
    return np.interp(np.arange(n) / 480, np.arange(len(g)), 10 ** (g / 20)).astype("f")


def lay(sung, n, loud=LOUD):
    """Pieces on the song's clock, n samples of it, mono: every line as loud as every other before its own hardness, faded where it is cut, so no join clicks or jumps."""
    out = np.zeros(n, "f")
    for one in sung:
        for line, row, y, start in apart(one):
            y = y * 10 ** ((loud - loudness(y)) / 20) * force(row, len(y), start)
            f = min(len(y) // 4, round(.012 * SR))
            up = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
            y[:f] *= up
            y[-f:] *= up[::-1]
            i = round(start * SR)
            y, i = (y[-i:], 0) if i < 0 else (y, i)
            y = y[: max(0, n - i)]
            out[i: i + len(y)] += y
    return out


def _song(how):
    """What the song itself says about its words."""
    score = sys.modules.get("song.score")
    return dict(spelt=getattr(score, "SPELT", None), sounds=getattr(score, "SOUNDS", None)) | how


def octave(tune):
    """How far under the page a man sings it: the octave that puts the middle of the tune nearest D3."""
    mid = np.median([p for _, r in tune for _, p, *_ in r])
    return min((-12, 0, 12, 24), key=lambda d: abs(mid - d - 50))


def _lines(tune, phrase, down):
    lines = as_written(tune, octave(tune) if down is None else down)
    return phrase(lines) if phrase else lines


def lead(s, tune, who=None, phrase=None, seed=1, steps=32, down=None, choose=None, **how):
    """The lead stem. who: a Singer, or the name of one in refs. phrase(lines) -> lines. choose([several Sung of one piece]) -> one of them, with seed=(1, 2, 3)."""
    lines = _lines(tune, phrase, down)
    for r in lines:
        for n in r.notes:
            ledger.note("lead", n.start, n.pitch, n.end - n.start)
    got = takes(lines, who, seed if isinstance(seed, tuple) else (seed,), steps, **_song(how))
    y = lay([choose(row) if choose else row[0] for row in got], s.N)
    return np.stack([y, y], 1)


def doubles(s, tune, sections=None, who=None, phrase=None, seeds=(21, 31), steps=32, down=None, side=.85, **how):
    """Himself twice more, one each side. sections: where; left out, wherever a section's words come back for a second time."""
    from ..sound import band
    lines = [r for r in _lines(tune, phrase, down) if r.section in (sections if sections is not None else again(tune))]
    out = np.zeros((s.N, 2), "f")
    if not lines:
        return out
    got = takes(lines, who, seeds, steps, **_song(how))
    for j, pan in zip(range(len(seeds)), (-side, side)):
        out += lay([row[j] for row in got], s.N)[:, None] * np.sqrt([1 - pan, 1 + pan]).astype("f")
    return band(.7 * out, 180, 12000)


def again(tune):
    """The sections whose words were mostly sung before: the second chorus and the ones after it."""
    seen, out, rows = set(), [], {}
    for k, r in tune:
        rows.setdefault(k, []).append(" ".join(words.mouth.word(w) for _, _, _, w, *_ in r))
    for k, row in rows.items():
        if sum(r in seen for r in row) > len(row) / 2:
            out.append(k)
        seen |= set(row)
    return tuple(out)


# checking it
def notes_off(sung):
    """[(cell, semitones off the written note, or nan)] for every note of a piece, by the pitch follower the humming page uses."""
    import soxr
    from ..voice import take
    y = soxr.resample(sung.y, SR, take.FS).astype("f")
    h = take.hear(y / (abs(y).max() + 1e-9) * .7)
    t, out = h.clock + sung.start, []
    for c in (c for row in sung.piece.cells for c in row):
        a = c.note.start + .3 * (c.end - c.note.start)
        k = (t > a) & (t < c.note.start + .9 * (c.end - c.note.start)) & np.isfinite(h.pitch)
        goal = c.note.pitch + (np.interp(t[k] - c.note.start, *zip(*c.note.bend)) if c.note.bend else 0)
        out.append((c, float(np.median(h.pitch[k] - goal)) if k.sum() > 3 else np.nan))
    return out


# getting it
ENGINE = ("https://github.com/0xShug0/audio.cpp", "9d6b50e9e3ac51b4d398f87a06bb8545037b77c4")
WEIGHTS = ("https://huggingface.co/audio-cpp/SoulX-Singer-GGUF/resolve/ded36295f789661e590e4bf6ad49a25470cf830d/SoulX-Singer-GGUF/", {"soulx-singer-f16.gguf": "1b346c8b61b0bc2655dfb48ef8b52f58f4692d247c81230808f8addf057edc3b", "LICENSE": None, "LICENSE.amphion": None, "NOTICE": None})


def setup():
    """The model (1.5 GB) and its engine, exactly the ones used here, checked."""
    models, src = MODEL.parent, VOICES / "audio.cpp"
    models.mkdir(parents=True, exist_ok=True)
    for name, want in WEIGHTS[1].items():
        p = models / name
        if not p.exists():
            part = p.with_name(name + ".part")
            subprocess.run(["curl", "-fL", "--retry", "5", "-C", "-", "-o", str(part), WEIGHTS[0] + name], check=True)
            part.replace(p)
        if want and fingerprint(p) != want:
            raise SystemExit(f"{p} did not arrive whole: delete it and try again")
    print("model: here and whole")
    if not CLI.exists():
        for tool in ("git", "cmake", "ninja"):
            if not shutil.which(tool, path=_path()):
                raise SystemExit(f"{tool} is missing: " + ("brew install cmake ninja, and xcode-select --install" if MAC else "uv tool install cmake ninja"))
        if not src.exists():
            subprocess.run(["git", "clone", "--filter=blob:none", "--recurse-submodules", ENGINE[0], str(src)], check=True)
            subprocess.run(["git", "-C", str(src), "checkout", "--recurse-submodules", ENGINE[1]], check=True)
        build = src / f"build/{'metal' if MAC else 'cpu'}"
        env = os.environ | {"PATH": _path()}
        flags = ["-DENGINE_ENABLE_METAL=ON", "-DENGINE_ENABLE_OPENMP=OFF", "-DGGML_METAL_EMBED_LIBRARY=ON"] if MAC else []
        subprocess.run(["cmake", "-S", str(src), "-B", str(build), "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", *flags], check=True, env=env)
        subprocess.run(["nice", "cmake", "--build", str(build), "--target", "audiocpp_cli", "-j", str(max(2, min(8, (os.cpu_count() or 4) // 2)))], check=True, env=env)
    print("engine: built", "for Apple's graphics chip, which nobody has tried yet" if MAC else "for this processor")
    from . import who
    if not all((REFS / f"him-{m}.wav").exists() for m in who.MANNERS):
        who.make()
    print("he is here. To hear him, from a song's folder: soundings sing h1" + (", and tell the thread how long that took and whether it sounds like the one made on Kraken" if MAC else ""))
    return 0


def _path():
    return f"{VOICES / 'env/bin'}:{os.environ.get('PATH', '')}"


def here():
    return CLI.exists() and MODEL.exists()


# the command
def one(section, voice, control, seed="2026", steps="32", *more):
    """What run.sh asks for: VOICES/SECTION.json by VOICES/refs/VOICE, into VOICES/out."""
    tag = os.environ.get("TAG")
    out, meta, e = VOICES / "out" / ("-".join([section, voice, control, seed]) + (f"-{tag}" if tag else "")), VOICES / f"{section}.json", Example(REFS / f"{voice}.wav", REFS / f"{voice}.json")
    wav, name = out.with_name(out.name + ".wav"), f"{section} {voice} {control} {seed}"
    if wav.exists() and wav.stat().st_size and wav.stat().st_mtime > max(meta.stat().st_mtime, e.wav.stat().st_mtime):
        print(name, "already sung")
        return 0
    part, log = out.with_name(out.name + ".part.wav"), out.with_name(out.name + ".log")
    options = [f"reference_metadata_file={e.notes}", f"target_metadata_file={meta}", f"control={control}", f"seed={seed}", f"num_steps={steps}", *more]
    code = run(command("--voice-ref", e.wav, *(x for o in options for x in ("--request-option", o)), "--out", part), log, 7200)
    if not code:
        part.replace(wav)
    print(name, "exit", code, *([] if not code else log.read_text(errors="replace").splitlines()[-3:]))
    return code


def main(args):
    if args[:1] == ["setup"]:
        return setup()
    if args[:1] == ["one"]:
        return one(*args[1:])
    from song.score import SCORE as s, TUNE
    told = dict(a.split("=", 1) for a in args if "=" in a)
    what = [a for a in args if "=" not in a]
    job = what.pop(0) if what[:1] and what[0] in ("words", "check") else "sing"
    if odd := [k for k in what if k not in {k for k, _ in TUNE}]:
        raise SystemExit(f"nobody sings in {' '.join(odd)}: there is {' '.join(dict.fromkeys(k for k, _ in TUNE))}")
    tune = [r for r in TUNE if not what or r[0] in what]
    how = _song({})
    if job == "words":
        return tell(tune, how)
    who, steps, seed = told.get("who"), int(told.get("steps", 32)), int(told.get("seed", 1))
    down = int(told["down"]) if "down" in told else octave(TUNE)
    phrase = None
    if told.get("phrased"):
        from .phrasing import perform as phrase
    if job == "check":
        return check(takes(_lines(tune, phrase, down), singer(who), (seed,), steps, **how))
    out = BUILD / "sung"
    out.mkdir(parents=True, exist_ok=True)
    made = dict(lead=lead(s, tune, who, phrase, seed=seed, steps=steps, down=down))
    twice = told["doubles"].split(",") if "doubles" in told else [k for k in again(TUNE) if not what or k in what]
    if twice := [k for k in twice if k]:
        made["doubles"] = doubles(s, tune, twice, who, phrase, seeds=(seed + 20, seed + 30), steps=steps, down=down)
    for name, y in made.items():
        sf.write(out / f"{name}.wav", y, SR, subtype="FLOAT")
        print(f"{out / name}.wav  peak {abs(y).max():.2f}" + (f"  in {' '.join(twice)}" if name == "doubles" else ""))
    return 0


def tell(tune, how):
    seen = {}
    for _, r in tune:
        row = words.say([n[3] for n in r], [n[4] for n in r], **how)
        print("  ".join(f"{n[3]} {'-'.join(q.sounds)}" for n, q in zip(r, row)))
        seen |= {q.whole: q for q in row}
    guessed = [w for w, q in seen.items() if not q.known]
    both = {w: [" ".join(words.sounds_of(q)) for q in words.ways(w)[0]] for w in seen if w not in words.WEAK and len({tuple(p.rstrip("012") for p in words.sounds_of(q)) for q in words.ways(w)[0]}) > 1}
    print("\nworked out from their spelling, so read them:", " ".join(guessed) or "none")
    print("can be said another way (SOUNDS in song/score.py):", *(f"\n  {w}: {' | '.join(q)}" for w, q in both.items()) or ["none"])
    return 0


def check(got):
    from . import takes as judge
    bad = total = lost = 0
    for (sung,) in got:
        print(f"{sung.name}  {sung.start:.1f} s  {' / '.join(' '.join(n.word for n in r.notes) for r in sung.piece.lines)}")
        off = notes_off(sung)
        total, bad = total + len(off), bad + sum(abs(x) > .6 for _, x in off)
        print("   notes, semitones off:", " ".join(f"{c.note.word}{'' if np.isnan(x) else f' {x:+.1f}'}" for c, x in off))
        heard = judge.hear(judge.Take(sung.name, sung.y, sung.start), sung.piece.lines)
        gone = [w for w in heard.wrong if "not there" in w[2]]
        lost += len(gone)
        print("   heard:", re.sub(r"\s+", " ", heard.text.lower()), *(f"\n   {t:.2f} s: {what}" for _, t, what in heard.wrong))
    print(f"{total} notes, {bad} more than .6 of a semitone off; {lost} syllables neither reader could make out")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
