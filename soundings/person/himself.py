"""What somebody sang on the singing page, a line at a time, made into the vocal of the song: soundings sung SONG

The best try of every line is kept (or the best pieces of several), the room's hiss is taken down, what the phone added is taken off, notes and words that missed are brought most of the way,
and the tries that were not used stand behind him where the song opens up: they are the only real doubles there are. It goes over the song's own band.
The recording is his. It stays in private/, is never sent to a listener, never teaches a voice and never goes into git; what is made here goes to him and nobody else.

A song says how it wants to be sung in loops/SONG.sing.json:  "full": {part: 0 to 1}, "clear": {part: dB he is over the band}, "put right": 0 to 1, how far his notes are moved to the page, "hum": {part: dB the page's hum is under him}"""
import hashlib
import json
import pickle
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter, minimum_filter1d
from scipy.signal import butter, istft, sosfiltfilt, stft

from .. import PAGES, ROOT, SR
from ..sound import comp, db, fx
from . import change, desk
from .follow import lines_of, tries
from .takes import KEPT, Take, dB, hear, loud, pitch

TAKES, OUT = ROOT / "private" / "takes", ROOT / "private" / "sung"
GRID = 200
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
    fits = [(float(np.corrcoef(want[first: n - k], on[first + k:])[0, 1]) if k >= 0 else float(np.corrcoef(want[first: n], on[first + k: n + k])[0, 1]), k / GRID) for k in range(max(-60, -first), 260, 2)]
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


def _lines(h):
    from . import Line
    by = {}
    for s in h.said:
        by.setdefault(s.line, []).append(s.note)
    return [Line("", j, tuple(n)) for j, n in by.items()]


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


def liked(h):
    """What can be measured of a try, higher is better: the words are there, the notes are near, and he let it out. Whether he meant it can't be measured."""
    miss = np.array([abs(s.off) for s in h.said if np.isfinite(s.off)])
    w = [s.note.end - s.note.start for s in h.said if np.isfinite(s.off)]
    e = loud(h.take.y)
    clean = np.percentile(e, 90) - np.percentile(e, 10)
    return -1.5 * len([1 for w_ in h.wrong if w_[0] is not None]) / len(h.said) * 4 - (3 * float(np.average(np.minimum(miss, 2), weights=w)) if len(miss) else 6) + float(np.mean([min(s.clear, .6) for s in h.said])) * 2 + min(clean, 45) / 45


def sing(name, takes=None, about=None, how=None, out=None, crew=4, say=print):
    """Everything he has sung of a song so far, over its band. Returns the finished file."""
    about = about or next(l for l in json.loads((PAGES / "hum" / "loops.json").read_text()) if l["name"] == name)
    how = how or json.loads((ROOT / "loops" / f"{name}.sing.json").read_text())
    takes = takes or sorted(TAKES.glob(f"*--{name}.wav"))
    out = Path(out or OUT / name)
    out.mkdir(parents=True, exist_ok=True)
    have = tries(takes, about, lines_of(about))
    assert have, f"nobody has sung {name} yet"
    part_of = {l["lines"][0][0][0]: part for part, some in about["parts"] for l in some}
    noise = {}
    for _, ts in have:
        for t in ts:
            noise.setdefault(t.name.rsplit("-", 1)[0], []).append(t)
    noise = {k: room_of(v) for k, v in noise.items()}
    jobs = []
    for lines, ts in have:
        for t in ts:
            y = sosfiltfilt(butter(2, 65, fs=SR, btype="highpass", output="sos"), t.y).astype("f")
            jobs.append((Take(t.name, quieter(y, noise[t.name.rsplit("-", 1)[0]]), t.start), lines))
    with ProcessPoolExecutor(crew) as pool:
        octaves = list(pool.map(_octave, jobs))
        jobs, octaves = [j for j, o in zip(jobs, octaves) if o is not None], [o for o in octaves if o is not None]
        assert jobs, "there is no singing in what was recorded"
        octave = max(set(octaves), key=octaves.count)
        own = list(pool.map(_late, jobs))
        sittings = {}
        for (t, _), (late, fit) in zip(jobs, own):
            if fit > .45:
                sittings.setdefault(t.name.rsplit("-", 1)[0], []).append(late)
        usual = float(np.median([a for v in sittings.values() for a in v])) if sittings else 0.
        lates = []
        for (t, _), (late, fit) in zip(jobs, own):  # his own entry is believed when it is near the others of that recording: early or late is only when he pressed on, and is taken off
            near = float(np.median(sittings.get(t.name.rsplit("-", 1)[0], [usual])))
            lates.append(late if fit > .45 and abs(late - near) < .35 else near)
        say(f"{len(jobs)} tries at {len(have)} turns; {" ".join(f"{a:.2f}" for a in lates)} s late, taken off; {octave:+d} semitones from where the page puts him")
        heard = list(pool.map(_hear, [(Take(t.name, t.y, t.start - late), _up(ls, o)) for (t, ls), o, late in zip(jobs, octaves, lates)]))
    by = {}
    for (_, lines), o, h in zip(jobs, octaves, heard):
        by.setdefault(lines[0].notes[0].start, []).append((h, o))
    x, _ = sf.read(PAGES / "hum" / f"{name}.flac", dtype="float32", always_2d=True)
    hum, _ = sf.read(PAGES / "hum" / f"{name}-guide.flac", dtype="float32", always_2d=True)
    scale = {int(n[1]) % 12 for _, some in about["parts"] for u in some for row in u["lines"] for n in row}
    v, parts, report = desk.Vocal(len(x), about["beat"], kind="folk", strength=how.get("put right", .5), say=lambda *_: None), [], []
    v.how = v.how | dict(ride=how.get("ride", .45))  # somebody who has just learned the line leans on words by accident, and a singer doesn't
    for first in sorted(by):
        tried = by[first]
        some = [h for h, o in tried if o == octave] or [h for h, _ in tried]
        some = [nearer(his_tune(h, scale)) for h in sorted(some, key=liked, reverse=True)[:4]]
        part = part_of[first]
        full = how.get("full", {}).get(part, .1)
        behind = some[1:3] if full >= .25 else []
        layers = dict(zip(("left", "right"), ([b] for b in behind)))
        words = _lines(some[0])
        # a try is kept whole unless something in it is wrong and another has it right
        v.section(words, some, layers, full=full, order=[h.take.name for h in some])
        parts.append((part, words[0].notes[0].start - .3, max(s.end for s in some[0].said) + .5))
        report.append(dict(part=part, words=" ".join(q.note.word for q in some[0].said), tries=len(tried), kept=some[0].take.name, wrong=[w[2] for w in some[0].wrong], off=round(float(np.nanmedian([abs(q.off) for q in some[0].said])), 2)))
        say(f"{part:16s} {report[-1]['words'][:46]:46s} {len(tried)} tries, kept {some[0].take.name[-12:]}, {report[-1]['off']} semitones off before it was tuned, {len(some[0].wrong)} things wrong")
    y = v.total()
    # each part at its own height over the band, where words are heard; the bar lines in between are glided over
    mid = lambda z: desk.power(z.mean(1), 500, 4000, .03)
    e, f = mid(y), mid(x)
    c, g = np.arange(len(e)) / GRID, np.full(len(e), np.nan)
    for part, a, z in parts:
        i = slice(int(a * GRID), int(z * GRID))
        on = e[i] > np.percentile(e[i], 95) * .1
        g[i] = how.get("clear", {}).get(part, 7) - 10 * np.log10((e[i][on] ** 2).mean() / ((f[i][on] ** 2).mean() + 1e-12))
    ok = np.isfinite(g)
    g = np.interp(c, c[ok], g[ok])
    g = .5 * g + .5 * np.median(g[ok])
    y = y * desk.grow(db(gaussian_filter1d(g, 40)), len(y))[:, None]
    there = np.zeros(len(c))
    under = np.full(len(c), -60.)
    for part, a, z in parts:
        i = slice(int(a * GRID), int(z * GRID))
        there[i], under[i] = 1, how.get("hum", {}).get(part, -60)
    size = lambda z: np.sqrt((z[np.abs(z).max(1) > .05 * np.abs(z).max()] ** 2).mean() + 1e-12)
    hum = hum * size(y) / size(hum) * desk.grow(db(gaussian_filter1d(under, 20)) * gaussian_filter1d(there, 12), len(hum))[:, None]
    # the band leans back a little where words are heard, only while he sings
    lean = gaussian_filter1d((e > np.percentile(e, 95) * .12).astype(float), 14)
    b = x - desk.band(x, 700, 3500) * (1 - desk.grow(db(-2.5 * lean), len(x)))[:, None]
    a, z = max(0, parts[0][1] - 5), min(len(x) / SR, parts[-1][2] + 3)
    if parts[-1][0] == about["parts"][-1][0]:
        z = len(x) / SR
    if parts[0][0] == about["parts"][0][0]:
        a = 0
    whole = fx((b + y + hum) * .8, comp(-14, 1.4, 30, 200))
    top = np.abs(whole).max(1)
    hold = -minimum_filter1d(-top, 480)
    whole *= gaussian_filter1d(np.minimum(1, .89 / np.maximum(hold, 1e-6)), 120)[:, None]
    i, j = int(a * SR), int(z * SR)
    clip = whole[i:j].copy()
    n = int(1.2 * SR)
    if z < len(x) / SR:
        clip[-n:] *= np.linspace(1, 0, n)[:, None]
    if a:
        clip[:n] *= np.linspace(0, 1, n)[:, None]
    sf.write(out / f"{name}.wav", np.clip(clip, -.99, .99), SR, subtype="PCM_24")
    sf.write(out / "vocal.wav", y, SR, subtype="FLOAT")
    (out / "report.json").write_text(json.dumps(dict(late=lates, octave=octave, turns=report), indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out / f"{name}.wav", "-b:a", "320k", out / f"{name}.mp3"], check=True)
    say(out / f"{name}.mp3")
    return out / f"{name}.mp3"


if __name__ == "__main__":
    sing(*sys.argv[1:2])
