"""What somebody sang on the singing page, a line at a time, made into the vocal of the song: soundings sung SONG [KEY]

The best try of every line is kept (or the best pieces of several), the room's hiss is taken down, what the phone added is taken off, notes and words that missed are brought most of the way,
and the tries that were not used stand behind him where the song opens up: they are the only real doubles there are. Between them stand harmonies he never sang, in his own voice (likeness).
It goes over the song's own band.
The recording is his, and so is the voice made from it. Both stay in private/, are never sent to a listener, sing nothing but what he hears himself, and never go into git; what is made here goes to him and nobody else.

A song says how it wants to be sung in loops/SONG.sing.json:  "full": {part: 0 to 1}, "clear": {part: dB he is over the band}, "put right": 0 to 1, how far his notes are moved to the page, "hum": {part: dB the page's hum is under him}"""
import hashlib
import json
import pickle
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter, minimum_filter1d
from scipy.signal import butter, istft, sosfiltfilt, stft

from .. import PAGES, ROOT, SR
from ..sound import comp, db, fx
from . import Line, change, desk
from .follow import tries
from .takes import KEPT, Take, dB, hear, loud, pitch

TAKES, OUT = ROOT / "private" / "takes", ROOT / "private" / "sung"
GRID = 200
SPELT = dict(ohn="on")
READER = .03  # a word is read from its first letter, and the letters before a vowel belong before its note


def quieter(y, noise, most=14.):
    """The room's steady hiss and hum, taken down and not out. noise: what the microphone hears when nobody sings, one number for every band (room_of)."""
    f, _, S = stft(y, SR, nperseg=2048, noverlap=1536)
    p = np.abs(S) ** 2
    smooth = gaussian_filter1d(gaussian_filter1d(p, 1.5, axis=1), 1.5, axis=0)
    g = np.clip(1 - 2.2 * noise[:, None] / (smooth + 1e-20), db(-most) ** 2, 1) ** .5
    return istft(S * gaussian_filter1d(g, 1, axis=1), SR, nperseg=2048, noverlap=1536)[1][: len(y)].astype("f")


def room_of(takes):
    """The quiet tenth of everything recorded in one sitting, band by band."""
    p = np.concatenate([np.abs(stft(t.y, SR, nperseg=2048, noverlap=1024)[2]) ** 2 for t in takes], 1)
    e = p.sum(0)
    return gaussian_filter1d(p[:, e <= np.percentile(e, 12)].mean(1), 2)


def _up(lines, by):
    return [change(l, [replace(n, pitch=n.pitch + by) for n in l.notes]) for l in lines]


def _octave(job):
    """Whether he sings it where the page puts him, or an octave from there."""
    take, lines = job
    p = pitch(take.y)
    if np.isfinite(p).sum() < 40:
        return None
    long = [(n.pitch, n.end - n.start) for l in lines for n in l.notes]
    return 12 * round((float(np.nanmedian(p)) - float(np.average([m for m, _ in long], weights=[d for _, d in long]))) / 12)


def _late(job):
    """Seconds between the notes he was given and where his voice is, over the whole try: wireless headphones, the microphone and him. The same recording gives the same answer to a few hundredths."""
    take, lines = job
    p, e = pitch(take.y), loud(take.y, 5)
    n = min(len(p), len(e))
    on = np.isfinite(p[:n]) & (e[:n] > np.percentile(e[:n], 97) - 16)
    on = median_filter(on.astype(float), 11)
    c, want = take.start + np.arange(n) / GRID, np.zeros(n)
    for l in lines:
        for q in l.notes:
            want[(c >= q.start) & (c < q.end)] = 1
    if on.mean() < .05:
        return 0., 0.
    first = max(0, int((lines[0].notes[0].start - .3 - take.start) * GRID))
    fits = [(float(np.corrcoef(want[first: n - k], on[first + k:])[0, 1]) if k >= 0 else float(np.corrcoef(want[first: n], on[first + k: n + k])[0, 1]), k / GRID) for k in range(max(-200, -first), 260, 2)]
    fit, late = max((f for f in fits if np.isfinite(f[0])), default=(0., 0.))
    return late, fit


def _hear(job):
    """hear(), once for every try: he sings another line and only that one is read."""
    take, lines = job
    k = KEPT / (hashlib.sha1(take.y.tobytes() + repr((round(take.start, 3), lines)).encode()).hexdigest()[:24] + ".his")
    if not k.exists():
        KEPT.mkdir(parents=True, exist_ok=True)
        k.write_bytes(pickle.dumps(hear(take, lines)))
    return pickle.loads(k.read_bytes())


def nearer(h, much=.6, least=.045):
    """Words that came early or late brought most of the way to where the song has them. A person's own few hundredths stay."""
    off = np.array([s.start - s.note.start for s in h.said])
    whole = float(np.median(off)) + READER
    h = replace(h, take=Take(h.take.name, h.take.y, h.take.start - whole), said=[replace(q, start=q.start - whole, end=q.end - whole) for q in h.said])
    off -= np.median(off)
    ok = np.array([s.clear > .02 for s in h.said]) & (np.abs(off) < .35)
    fix = np.where(ok, np.sign(off) * np.maximum(np.abs(off) - least, 0) * much, np.nan)
    if not ok.any() or not np.nanmax(np.abs(fix)) > .01:
        return h
    at = np.array([s.start for s in h.said])
    y, p = h.take.y, pitch(h.take.y)
    c = h.take.start + np.arange(len(p)) / GRID
    shift = np.interp(c, at[ok], fix[ok])
    y = desk.move(y, p, when=np.arange(len(p)) / GRID - gaussian_filter1d(shift, 12))
    moved = lambda t: t - float(np.interp(t, at[ok], fix[ok]))
    return replace(h, take=Take(h.take.name, y, h.take.start), said=[replace(q, start=moved(q.start), end=moved(q.end)) for q in h.said])


def as_sung(h):
    """The lines with every note where he has it: what he is tuned to, and what a second voice has to sing along with."""
    by, said = {}, h.said
    for s, n in zip(said, [*said[1:], None]):
        a = s.start + READER
        z = max(a + .06, min(max(s.end, s.note.end), n.start + READER if n and n.line == s.line else 1e9))
        by.setdefault(s.line, []).append(replace(s.note, start=a, end=z, bend=()))
    return [Line("", j, tuple(n)) for j, n in by.items()]


def alone(h, before=.4, after=.45):
    """Nothing but him: what the microphone has before his first word and after his last is a chair, a finger on the button and the next line in his headphones."""
    y = h.take.y.copy()
    c = h.take.start + np.arange(len(y)) / SR
    y *= np.interp(c, [h.said[0].start - before, h.said[0].start - before + .1, h.said[-1].end + after - .2, h.said[-1].end + after], [0, 1, 1, 0]).astype("f")
    return replace(h, take=Take(h.take.name, y, h.take.start))


def his_tune(h, scale, far=1.4):
    """Where he plainly sang another note, that is the note now: the nearest one the song has. Dragging it back to the page is heard, and he may have meant it."""
    said = []
    for s in h.said:
        by = 0
        if np.isfinite(s.off) and abs(s.off) > far:
            by = min((k for k in range(-9, 10) if (s.note.pitch + k) % 12 in scale), key=lambda k: abs(k - s.off))
        said.append(replace(s, note=replace(s.note, pitch=s.note.pitch + by), off=s.off - by) if by else s)
    moved = {i for i, (a, b) in enumerate(zip(h.said, said)) if a.note.pitch != b.note.pitch}
    return replace(h, said=said, wrong=[w for w in h.wrong if not (w[0] in moved and w[2].startswith("off its note"))])


KINDS = {"maj7": (0, 4, 7), "add9": (0, 4, 7), "m7": (0, 3, 7), "sus4": (0, 5, 7), "m": (0, 3, 7), "6": (0, 4, 7), "7": (0, 4, 7), "": (0, 4, 7)}


def chords(how, up=0):
    """song seconds -> the three notes that make the chord there, for desk.harmony. Sevenths and ninths are the guitar's business."""
    at, sets = [], []
    for t, name in how["at"]:
        root, kind = re.match(r"([A-G][b#]?)([^/]*)", name).groups()
        base = "C D EF G A B".index(root[0]) + root.count("#") - root.count("b") + how.get("capo", 0) + up
        at.append(t - .05)
        sets.append({(base + k) % 12 for k in KINDS[kind]})
    return lambda t: sets[max(0, int(np.searchsorted(at, t, "right")) - 1)]


def likeness(best, folder, most=10.):
    """His voice for the engine: a few of his own lines, with what he sang and when. best: takes.Heard, the cleanest first. most: seconds; the model is made for an example under ten."""
    from . import Singer, who
    from .engine import pieces, written
    ys, whole, at = [], {}, 0.
    for h in best:
        for p in pieces(as_sung(h), spelt=SPELT):
            a, z = (round((t - h.take.start) * SR) for t in (p.start, p.end))
            if at + p.end - p.start > most or a < 0 or z > len(h.take.y):
                continue
            y, e = h.take.y[a:z], written(p)
            ys.append(y * .075 / np.sqrt(np.mean(y[np.abs(y) > .1 * np.abs(y).max()] ** 2)))
            for k in ("duration", "text", "phoneme", "note_pitch", "note_type"):
                whole[k] = f"{whole[k]} {e[k]}" if k in whole else e[k]
            at += len(y) / SR
    assert ys, "none of his lines is whole enough to make his voice from"
    y = np.concatenate(ys)
    e = whole | dict(index="himself", language="English", time=[0, round(1000 * len(y) / SR)], f0=" ".join(f"{x:.1f}" for x in who.pitch(y, SR)))
    return Singer("himself", {"": who.keep(Path(folder), "himself", y / np.abs(y).max() * .8, SR, e)})


BEHIND = dict(over=dict(up=1, up2=2), octave=dict(high=3))  # who else he is in a chorus: over himself in the chord, twice, and once with the tune an octave up. {what he sings: {where he stands: seed}}


def others(turns, chord, singer, pool):
    """The voices he never sang. turns: {when a turn begins: its lines as he sang them}. Returns {when: {place: [Heard]}}.
    Turns that follow each other are sung in one breath, as he would, and cut apart afterwards."""
    from . import engine
    lines = [change(l, None, section=f"{at:.2f}") for at, some in sorted(turns.items()) for l in some]
    sings = dict(over=desk.harmony(lines, chord, 1, 66, 45), octave=desk.octave(lines, 12))
    with ThreadPoolExecutor(len(BEHIND)) as go:
        sung = dict(zip(BEHIND, go.map(lambda k: engine.takes(sings[k], singer, tuple(BEHIND[k].values()), spelt=SPELT), BEHIND)))
    whose = [(place, take) for k, places in BEHIND.items() for row in sung[k] for place, take in zip(places, row)]
    out = {at: {} for at in turns}
    for (place, take), h in zip(whose, pool.map(_hear, [(Take(f"{place}-{t.name}", t.y, t.start), t.piece.lines) for place, t in whose])):
        for section in dict.fromkeys(l.section for l in take.piece.lines):
            mine = {j for j, l in enumerate(take.piece.lines) if l.section == section}
            at = min(turns, key=lambda t: abs(t - float(section)))
            out[at].setdefault(place, []).append(alone(replace(h, said=[q for q in h.said if q.line in mine]), .15, .25))
    return {at: {place: [_joined(hs)] for place, hs in places.items()} for at, places in out.items()}


def _joined(hs):
    """Pieces of one turn as one take."""
    hs = sorted(hs, key=lambda h: h.take.start)
    if len(hs) == 1:
        return hs[0]
    at = hs[0].take.start
    y = np.zeros(max(round((h.take.start - at) * SR) + len(h.take.y) for h in hs), "f")
    for h in hs:
        k = round((h.take.start - at) * SR)
        y[k: k + len(h.take.y)] += h.take.y
    return replace(hs[0], take=Take(hs[0].take.name, y, at), said=[q for h in hs for q in h.said], text=" ".join(h.text for h in hs), wrong=[w for h in hs for w in h.wrong])


def liked(h):
    """What can be measured of a try, higher is better: the words are there, the notes are near, and he let it out. Whether he meant it can't be measured."""
    miss = np.array([abs(s.off) for s in h.said if np.isfinite(s.off)])
    w = [s.note.end - s.note.start for s in h.said if np.isfinite(s.off)]
    e = loud(h.take.y)
    clean = np.percentile(e, 90) - np.percentile(e, 10)
    return -1.5 * len([1 for w_ in h.wrong if w_[0] is not None]) / len(h.said) * 4 - (3 * float(np.average(np.minimum(miss, 2), weights=w)) if len(miss) else 6) + float(np.mean([min(s.clear, .6) for s in h.said])) * 2 + min(clean, 45) / 45


def in_time(have, pool, say=print):
    """Every try with its hiss down, its lateness and its octave found, read word by word. have: tries(...). Returns ({when a turn begins: [(Heard, octave), ..]}, the usual octave, how late each was)."""
    noise, jobs = {}, []
    sitting = lambda t: t.name.rsplit("-", 1)[0]
    for _, ts in have:
        for t in ts:
            noise.setdefault(sitting(t), []).append(t)
    noise = {k: room_of(v) for k, v in noise.items()}
    for lines, ts in have:
        for t in ts:
            y = sosfiltfilt(butter(2, 65, fs=SR, btype="highpass", output="sos"), t.y).astype("f")
            jobs.append((Take(t.name, quieter(y, noise[sitting(t)]), t.start), lines))
    octaves = list(pool.map(_octave, jobs))
    jobs, octaves = [j for j, o in zip(jobs, octaves) if o is not None], [o for o in octaves if o is not None]
    assert jobs, "there is no singing in what was recorded"
    octave = max(set(octaves), key=octaves.count)
    own, sittings = list(pool.map(_late, jobs)), {}
    for (t, _), (late, fit) in zip(jobs, own):
        if fit > .45:
            sittings.setdefault(sitting(t), []).append(late)
    usual = float(np.median([a for v in sittings.values() for a in v])) if sittings else 0.
    lates = []
    for (t, _), (late, fit) in zip(jobs, own):  # his own entry is believed when it is near the others of that recording: early or late is only when he pressed on, and is taken off
        near = float(np.median(sittings.get(sitting(t), [usual])))
        lates.append(late if fit > .45 and abs(late - near) < .35 else near)
    say(f"{len(jobs)} tries at {len(have)} turns; {' '.join(f'{a:.2f}' for a in lates)} s late, taken off; {octave:+d} semitones from where the page puts him")
    by = {}
    heard = pool.map(_hear, [(Take(t.name, t.y, t.start - late), _up(ls, o)) for (t, ls), o, late in zip(jobs, octaves, lates)])
    for (_, lines), o, h in zip(jobs, octaves, heard):
        by.setdefault(lines[0].notes[0].start, []).append((h, o))
    return by, octave, lates


def over_band(y, band, hum, parts, how):
    """Him over the song's band, each part at its own height where words are heard, the bar lines in between glided over. parts: [(name, start, end), ..]"""
    mid = lambda z: desk.power(z.mean(1), 500, 4000, .03)
    e, f = mid(y), mid(band)
    c, g = np.arange(len(e)) / GRID, np.full(len(e), np.nan)
    there, under = np.zeros(len(c)), np.full(len(c), -60.)
    for part, a, z in parts:
        i = slice(int(a * GRID), int(z * GRID))
        on = e[i] > np.percentile(e[i], 95) * .1
        g[i] = how.get("clear", {}).get(part, 7) - 10 * np.log10((e[i][on] ** 2).mean() / ((f[i][on] ** 2).mean() + 1e-12))
        there[i], under[i] = 1, how.get("hum", {}).get(part, -60)
    ok = np.isfinite(g)
    g = np.interp(c, c[ok], g[ok])
    g = .5 * g + .5 * np.median(g[ok])
    y = y * desk.grow(db(gaussian_filter1d(g, 40)), len(y))[:, None]
    size = lambda z: np.sqrt((z[np.abs(z).max(1) > .05 * np.abs(z).max()] ** 2).mean() + 1e-12)
    hum = hum * size(y) / size(hum) * desk.grow(db(gaussian_filter1d(under, 20)) * gaussian_filter1d(there, 12), len(hum))[:, None]
    lean = gaussian_filter1d((e > np.percentile(e, 95) * .12).astype(float), 14)  # the band leans back a little where words are heard, only while he sings
    b = band - desk.band(band, 700, 3500) * (1 - desk.grow(db(-2.5 * lean), len(band)))[:, None]
    whole = fx((b + y + hum) * .8, comp(-14, 1.4, 30, 200))
    hold = -minimum_filter1d(-np.abs(whole).max(1), 480)
    return y, whole * gaussian_filter1d(np.minimum(1, .89 / np.maximum(hold, 1e-6)), 120)[:, None]


def cut(x, a, z, fade=1.2):
    """A piece of the song that comes in and goes out, unless it begins or ends where the song does."""
    a, z = max(0, a), min(len(x) / SR, z)
    y, n = x[int(a * SR): int(z * SR)].copy(), int(fade * SR)
    if a:
        y[:n] *= np.linspace(0, 1, n)[:, None]
    if z < len(x) / SR:
        y[-n:] *= np.linspace(1, 0, n)[:, None]
    return y


def sing(name, takes=None, about=None, how=None, out=None, up=None, crew=4, say=print):
    """Everything he has sung of a song so far, over its band. Returns the finished file."""
    about = about or next(l for l in json.loads((PAGES / "hum" / "loops.json").read_text()) if l["name"] == name)
    how = how or json.loads((ROOT / "loops" / f"{name}.sing.json").read_text())
    takes = takes or sorted(TAKES.glob(f"*--{name}.wav"))
    if up is None:  # the key he sang in last
        up = json.loads(takes[-1].with_suffix(".json").read_text()).get("up", 0)
    out = Path(out or OUT / f"{name}+{up}")
    out.mkdir(parents=True, exist_ok=True)
    have = tries(takes, about, up)
    assert have, f"nobody has sung {name} yet"
    part_of = {l["lines"][0][0][0]: part for part, some in about["parts"] for l in some}
    band, hum = (sf.read(PAGES / "hum" / f"{name}{which}+{up}.flac", dtype="float32", always_2d=True)[0] for which in ("", "-guide"))
    scale = {int(n[1] + up) % 12 for _, some in about["parts"] for u in some for row in u["lines"] for n in row}
    full = lambda at: how.get("full", {}).get(part_of[at], .1)
    best = {}
    with ProcessPoolExecutor(crew) as pool:
        by, octave, lates = in_time(have, pool, say)
        for at, tried in sorted(by.items()):
            some = [h for h, o in tried if o == octave] or [h for h, _ in tried]
            best[at] = [alone(nearer(his_tune(h, scale))) for h in sorted(some, key=liked, reverse=True)[:4]]
        big = {at: as_sung(some[0]) for at, some in best.items() if full(at) >= .5}
        behind = {}
        if big and "chords" in how:
            first = sorted((some[0] for some in best.values()), key=liked, reverse=True)
            behind = others(big, chords(how["chords"], up), likeness(first, out), pool)
    v, parts, report = desk.Vocal(len(band), about["beat"], kind="folk", strength=how.get("put right", .5), say=lambda *_: None), [], []
    v.how = v.how | dict(ride=how.get("ride", .45))  # somebody who has just learned the line leans on words by accident, and a singer doesn't
    for at, some in best.items():
        h, part = some[0], part_of[at]
        layers = dict(zip(("left", "right"), ([b] for b in some[1:3]))) if full(at) >= .25 else {}
        # a try is kept whole unless something in it is wrong and another has it right
        v.section(as_sung(h), some, layers | behind.get(at, {}), full=full(at), order=[h.take.name for h in some])
        parts.append((part, h.said[0].note.start - .3, max(s.end for s in h.said) + .5))
        report.append(dict(part=part, words=" ".join(q.note.word for q in h.said), tries=len(by[at]), kept=h.take.name, wrong=[w[2] for w in h.wrong], off=round(float(np.nanmedian([abs(q.off) for q in h.said])), 2), with_him=sorted({*layers, *behind.get(at, {})})))
        say(f"{part:16s} {report[-1]['words'][:46]:46s} {len(by[at])} tries, kept {h.take.name[-12:]}, {report[-1]['off']} semitones off before it was tuned, {len(h.wrong)} things wrong, with {' '.join(report[-1]['with_him']) or 'nobody'}")
    y, whole = over_band(v.total(), band, hum, parts, how)
    first, last = parts[0][0] == about["parts"][0][0], parts[-1][0] == about["parts"][-1][0]
    clip = cut(whole, 0 if first else parts[0][1] - 5, 1e9 if last else parts[-1][2] + 3)
    sf.write(out / f"{name}.wav", np.clip(clip, -.99, .99), SR, subtype="PCM_24")
    sf.write(out / "vocal.wav", y, SR, subtype="FLOAT")
    for k, x in v.stems.items():
        sf.write(out / f"stem-{k}.wav", x, SR, subtype="FLOAT")
    (out / "report.json").write_text(json.dumps(dict(up=up, late=lates, octave=octave, turns=report), indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out / f"{name}.wav", "-b:a", "320k", out / f"{name}.mp3"], check=True)
    say(out / f"{name}.mp3")
    return out / f"{name}.mp3"


if __name__ == "__main__":
    sing(sys.argv[1], up=int(sys.argv[2]) if len(sys.argv) > 2 else None)
