"""What somebody sang on the singing page, a line at a time, made into the vocal of the song: soundings sung SONG [KEY]

The best try of every line is kept (or the best pieces of several), the room's hiss is taken down, what the phone added is taken off, notes and words that missed are brought most of the way,
and the tries that were not used stand behind him where the song opens up: they are the only real doubles there are. Between them stand harmonies he never sang, in his own voice (above, likeness).
It goes over the song's own band.
The recording is his, and so is the voice made from it. Both stay in private/, sing nothing but what he hears himself, and never go into git; what is made here goes to him and nobody else. A listener may hear it:
he asked for that when he heard a crackle in it that nothing here had measured ("Use the listener model").

What he held back is let out at his sides and not in him (leaning.py).

A song says how it wants to be sung in loops/SONG.sing.json:  "full": {part: 0 to 1}, "clear": {part: dB he is over the band}, "hum": {part: dB the page's hum is under him},
"words": {word: dB it stands over or under the others, "to$" where it ends a line}, "moved": {word, or "word next": seconds later}, "held": {word: seconds longer}"""
import hashlib
import json
import pickle
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, median_filter, minimum_filter1d
from scipy.signal import butter, istft, sosfiltfilt, stft

from .. import PAGES, ROOT, SR
from ..sound import comp, db, fx
from . import Line, change, engine, leaning, vocal
from .follow import tries
from .takes import KEPT, Take, dB, hear, loud, pitch

TAKES, OUT, VOICE = ROOT / "private" / "takes", ROOT / "private" / "sung", ROOT / "private" / "voice" / "himself.wav"
GRID = 200
LOUD = -14.5  # the finished thing while he sings, dB
# How he is finished, where that differs from vocal.KINDS["folk"]. That kind is for a man the model sings, whose every note is already round; this one is for somebody at home with a laptop: notes steadied and put right (ready), a full chest,
# the doubles close and wide from the first verse, a plate behind him and an echo you notice only when it stops. He asked for "much prettier, much fuller", with "some of the rasp". Of five finishes a listener who wasn't told put the two first that
# brighten him least ("lovely low-level rasp... the most inviting") and wanted more chest still; the brightest was last, "slightly metallic", so he goes half the way to the records' balance and no further.
FINISH = dict(places=vocal.FOLK | dict(left=(-.62, -2.5, 0), right=(.62, -2.5, 0), up=(-.8, -4.5, .5), up2=(.8, -4.5, .5)), thin=(60, 75), chest=(2, 1), box=(-1, -1.5), ring=1, edge=(-.5, 0), top=(0, 0), warm=(.5, .7), under=(-14, -12), squeeze=1.5,
              near=(-19, -17), plate=(-25, -18), slap=(-34, -27), breath=-29., lips=-13, gap=.08, air=-6., lift=3., loose=.35, tune=.85, ride=.12, front=.55)
ARRIVE = (-2.5, -.5, 0.)  # how the others come in over the lines of a part that opens up: behind his first line, nearly there by the second, all there after. dB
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


def only(take, lines, before=.55, after=.7):
    """The try without the lines round it. He sings along with the line before his turn and goes on into the next, and a reader who is only told this one finds its first word in the last: cut at the quietest moment before the
    first note and after the last."""
    e = gaussian_filter1d(10 ** (loud(take.y, 5) / 10), 3)
    at = lambda t: int(np.clip((t - take.start) * GRID, 0, len(e) - 1))
    first, last = lines[0].notes[0], lines[-1].notes[-1]
    i, j = at(first.start - before), at(first.start - .04)
    a = i + int(np.argmin(e[i:j])) if j > i else 0
    i, j = at(last.end + .05), at(last.end + after)
    z = i + int(np.argmin(e[i:j])) if j > i + 4 else len(e)
    y = take.y[a * SR // GRID: z * SR // GRID].copy()
    n = min(len(y) // 4, SR // 100)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return Take(take.name, y, take.start + a / GRID)


def _hear(job):
    """hear(), once for every try: he sings another line and only that one is read. It is read with the room's hiss taken down and kept as the microphone had it: what took the hiss down left a papery edge on his notes that a listener
    heard as soon as they were brightened, and the hiss itself is 30 dB under him and behind a band."""
    clean, lines, y = job
    take = only(clean, lines)
    k = KEPT / (hashlib.sha1(take.y.tobytes() + repr((round(take.start, 3), lines)).encode()).hexdigest()[:24] + ".his")
    if not k.exists():
        KEPT.mkdir(parents=True, exist_ok=True)
        k.write_bytes(pickle.dumps(hear(take, lines)))
    h = pickle.loads(k.read_bytes())
    a = round((take.start - clean.start) * SR)
    y, n = y[a: a + len(take.y)].copy(), min(len(take.y) // 4, SR // 100)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return replace(h, take=Take(h.take.name, y, h.take.start))


def nearer(h, n, much=.8, least=.04):
    """Words that came early or late brought most of the way to where the song has them. A person's own few hundredths stay. Returns him with his words there, and which second of the recording is heard at each of `n` moments."""
    own = np.arange(n) / GRID
    off = np.array([s.start - s.note.start for s in h.said])
    whole = float(np.median(off)) + READER
    h = replace(h, take=Take(h.take.name, h.take.y, h.take.start - whole), said=[replace(q, start=q.start - whole, end=q.end - whole) for q in h.said])
    off -= np.median(off)
    ok = np.array([s.clear > .02 for s in h.said]) & (np.abs(off) < .5)
    fix = np.where(ok, np.sign(off) * np.maximum(np.abs(off) - least, 0) * much, np.nan)
    if not ok.any() or not np.nanmax(np.abs(fix)) > .01:
        return h, own
    at = np.array([s.start for s in h.said])
    moved = lambda t: t - float(np.interp(t, at[ok], fix[ok]))
    when = own + gaussian_filter1d(np.interp(own + h.take.start, [moved(t) for t in at[ok]], fix[ok]), 12)
    return replace(h, said=[replace(q, start=moved(q.start), end=moved(q.end)) for q in h.said]), np.maximum.accumulate(when)


def let_go(h, p, e, gap=.05, under=26., sooner=.15):
    """Where every word really begins and ends. A reader calls a word over once its letters are said, and on a last word he is often still holding it: everything that asked the reader when he had stopped cut a third of a second or more off
    "snow", "to" and "now". He heard that: "weird cutouts of the voice at weird moments". A word lasts as long as there is a voice. p, e: his pitch and how loud he is, every 5 ms."""
    n, on = len(p), np.isfinite(p)
    if on.sum() < 20:
        return h
    on = on & (e > np.percentile(e[on], 90) - under)
    k = int(gap * GRID) | 1
    on = minimum_filter1d(maximum_filter1d(on.astype(np.uint8), k), k).astype(bool)  # lips that close in the middle of a word are not the end of it
    at, said = lambda s: int(np.clip((s - h.take.start) * GRID, 0, n - 1)), []
    for i, (s, nxt) in enumerate(zip(h.said, [*h.said[1:], None])):
        a, z, stop = at(s.start), at(s.end), at(nxt.start) if nxt else n - 1
        while z < stop and on[z]:
            z += 1
        while i == 0 and a > at(s.start - sooner) and on[a - 1]:
            a -= 1
        said.append(replace(s, start=min(s.start, h.take.start + a / GRID), end=max(s.end, h.take.start + z / GRID)))
    return replace(h, said=said)


def steady(h, p, much=.7, rise=.09, last=.07):
    """The slow wandering inside a held note taken down: that is what an untrained voice does and a finished record hasn't. How he slides from note to note, how he lets go and any quick shake are his and stay. Semitones, every 5 ms."""
    c, by = h.take.start + np.arange(len(p)) / GRID, np.zeros(len(p))
    for b, s, n in zip([None, *h.said], h.said, [*h.said[1:], None]):
        a, z = s.start + READER, min(max(s.end, s.note.end), n.start if n else 1e9)
        k = np.flatnonzero((c >= a) & (c < z) & np.isfinite(p))
        if len(k) < 30:
            continue
        fresh = b is None or a - b.end > .12  # into a note out of nothing he climbs half a semitone, and men who sing for a living hardly at all: only there is the climb itself made smaller. From one note to the next it is a slide, and stays
        d = p[k] - np.median(p[k])
        d = np.clip(gaussian_filter1d(median_filter(d, 5, mode="nearest"), 9, mode="nearest"), -1.2, 1.2)
        way = np.clip((c[k] - a) / rise, 0, 1) ** 2
        by[k] = -much * d * (np.maximum(way, .75) if fresh else way) * np.clip((z - c[k]) / last, 0, 1)
    return gaussian_filter1d(by, 3)


def rounder(y, p=None, much=.7, above=700., beside=(.75, .4), wander=.05):
    """A held note without the creak in it: above `above` Hz every opening of his throat is mixed with the ones beside it, laid where they fit it best. What is the note is the same in all of them and stays; what is creak and air is new in each
    and goes down. On soft held notes ("song", "gone", "now") his throat catches a little, and brightened by the 15 dB a laptop's microphone needs, that was "this weird crinkly quality": from one opening to the next, 1.2 to 4 kHz agreed .68,
    where Hix with no production agrees .95. With this it is .93, and nothing is in it but him. much: how far. Where there is no note nothing is touched, and since what is mixed in is his own sound in step with itself there is no seam."""
    p, y, n = pitch(y) if p is None else p, y.astype("f"), len(y)
    low = sosfiltfilt(butter(2, above, fs=SR, btype="lowpass", output="sos"), y).astype("f")
    high, pad, on = y - low, 6000, np.isfinite(p)
    if not on.any():
        return y
    x, out, sure, t = np.pad(high, pad), np.zeros(n + 2 * pad, "f"), np.zeros(n + 2 * pad, "f"), 0
    while t < n:
        k = min(int(t / SR * GRID), len(p) - 1)
        if not on[k]:
            t += 120
            continue
        T = SR / (440 * 2 ** ((p[k] - 69) / 12))
        half, a = int(T), t + pad
        own, w = x[a - half: a + half], np.hanning(2 * half + 1)[: 2 * half].astype("f")
        size, got, total = float(own @ own) + 1e-12, own.copy(), 1.
        for j, share in enumerate(beside, 1):
            r = max(3, int(wander * T * j ** .5))
            for way in (-1, 1):
                c = int(round(a + way * j * T))
                near = np.lib.stride_tricks.sliding_window_view(x[c - half - r: c + half + r], 2 * half)
                power = (near ** 2).sum(1) + 1e-12
                fits = near @ own / np.sqrt(power * size)
                i = int(np.argmax(fits))
                if fits[i] > .15:
                    s = share * min(1., 2 * float(fits[i]))
                    got += s * near[i] * min(1.5, (size / float(power[i])) ** .25)
                    total += s
        out[a - half: a + half] += got / total * w
        sure[a - half: a + half] += w
        t += max(24, half // 2)
    out, sure = out[pad:-pad], sure[pad:-pad]
    out /= np.maximum(sure, 1e-3)
    height = lambda z: np.sqrt(gaussian_filter1d(z ** 2, SR / 40)) + 1e-6
    out *= np.clip(height(high) / height(out), 1, db(3))
    here = np.interp(np.arange(n) / SR * GRID, np.arange(len(p)), on.astype("f"))
    here = gaussian_filter1d(minimum_filter1d(here, SR // 100), SR / 200) * np.clip(sure, 0, 1)
    return (y + (out - high) * here * much).astype("f")


def ready(h, scale):
    """A try as it goes to the desk: the notes he chose, his words in time and as long as he sang them, his notes steady and put right, and nothing round it. All of that is worked out first and done to him once: a voice taken to pieces and
    put together four times over is a voice with four sets of seams."""
    y = h.take.y
    p, e = pitch(y), loud(y, 5)
    n = min(len(p), len(e))
    h, when = nearer(his_tune(h, scale), n)
    i = np.clip(np.round(when * GRID).astype(int), 0, n - 1)
    q = p[i]
    h = let_go(h, q, e[i])
    by = steady(h, q)
    by = by + vocal.tune(None, h.take.start, as_sung(h), FINISH["tune"], q + by)
    y = rounder(vocal.move(y, p, by, when))
    there = gaussian_filter1d(((when > .01) & (when < (n - 3) / GRID)).astype(float), 1)  # moved past the end of what was recorded, the last piece of it would be said over and over, and that hums
    return alone(replace(h, take=Take(h.take.name, y * np.interp(np.arange(len(y)) / SR * GRID, np.arange(n), there).astype("f"), h.take.start)))


def as_sung(h):
    """The lines with every note where he has it: what he is tuned to, and what a second voice has to sing along with."""
    by, said = {}, h.said
    for s, n in zip(said, [*said[1:], None]):
        a = s.start + READER
        z = max(a + .06, min(max(s.end, s.note.end), n.start + READER if n and n.line == s.line else 1e9))
        by.setdefault(s.line, []).append(replace(s.note, start=a, end=z, bend=()))
    return [Line("", j, tuple(n)) for j, n in by.items()]


def alone(h, before=.55, after=.4, down=-40., breath=-18., first=.2):
    """Nothing but him. A laptop's microphone hears the room 30 dB under him, and half of that is gone once he is as bright as a record: it was there after every held word and then switched off, which a listener heard as him being cut.
    So where he doesn't sing it sinks away behind him, `down` dB, as slowly as a note dies; a breath he takes stays, well under him (he asked for less of it; with none left, listeners said he was less of a person); and what is before the line and after it (a chair, a finger on the button, the next line) goes altogether.
    first: the letters before a first note are his from this many seconds before it."""
    y = h.take.y
    e = dB(vocal.power(y, 1500, 9000, .02) + 1e-9)
    c = h.take.start + (np.arange(len(e)) + .5) / GRID
    air = e > np.percentile(e[e > -120], 10) + 9 if (e > -120).any() else e > 0
    g = np.where(air & (c < h.said[-1].end), breath, down)  # a breath after the last word is for the next line, and that one has its own
    for b, s in zip([None, *h.said], h.said):
        rest = b is None or s.start - b.end > .25
        g[(c > (s.start - first if rest else b.end - .01)) & (c < s.end + .03)] = 0
    for i in range(1, len(g)):
        g[i] = max(g[i], g[i - 1] - 60 / GRID)  # 60 dB a second
    a, z = h.said[0].start - before, h.said[-1].end + after
    g = db(gaussian_filter1d(g, 9)) * np.interp(c, [a, a + .12, z - .25, z], [0, 1, 1, 0])
    return replace(h, take=Take(h.take.name, (y * vocal.grow(g, len(y))).astype("f"), h.take.start))


def his_tune(h, scale, far=1.4, most=5, long=.25):
    """Where he plainly sang another note, that is the note now: the nearest one the song has. Dragging it back to the page is heard, and he may have meant it. A short word that jumps is a crack and not a choice, and counts against the try."""
    said, wrong = [], [w for w in h.wrong]
    for i, s in enumerate(h.said):
        by = 0
        if np.isfinite(s.off) and abs(s.off) > far:
            if abs(s.off) <= most and s.note.end - s.note.start >= long:
                by = min((k for k in range(-9, 10) if (s.note.pitch + k) % 12 in scale), key=lambda k: abs(k - s.off))
                wrong = [w for w in wrong if w[0] != i or not w[2].startswith("off its note")]
            elif not any(w[0] == i for w in wrong):
                wrong.append((i, s.start, f"off its note by {s.off:+.1f}"))
        said.append(replace(s, note=replace(s.note, pitch=s.note.pitch + by), off=s.off - by) if by else s)
    return replace(h, said=said, wrong=sorted(wrong, key=lambda w: w[1]))


KINDS = {"maj7": (0, 4, 7), "add9": (0, 4, 7), "m7": (0, 3, 7), "sus4": (0, 5, 7), "m": (0, 3, 7), "6": (0, 4, 7), "7": (0, 4, 7), "": (0, 4, 7)}


def chords(how, up=0):
    """song seconds -> the three notes that make the chord there, for vocal.harmony. Sevenths and ninths are the guitar's business."""
    at, sets = [], []
    for t, name in how["at"]:
        root, kind = re.match(r"([A-G][b#]?)([^/]*)", name).groups()
        base = "C D EF G A B".index(root[0]) + root.count("#") - root.count("b") + how.get("capo", 0) + up
        at.append(t - .05)
        sets.append({(base + k) % 12 for k in KINDS[kind]})
    return lambda t: sets[max(0, int(np.searchsorted(at, t, "right")) - 1)]


def firmness(h):
    """How much of a try is ring and not hum: dB of 1 to 2 kHz under what is below it, and how loud he is. More is firmer."""
    p = np.isfinite(pitch(h.take.y))
    f, _, S = stft(h.take.y, SR, nperseg=2048, noverlap=2048 - SR // GRID)
    P = np.abs(S[:, : len(p)][:, p[: S.shape[1]]]) ** 2
    return float(dB(P[(f > 1000) & (f < 2000)].sum() ** .5) - dB(P[(f > 80) & (f < 1000)].sum() ** .5) + loud(h.take.y).max())


def likeness(tries, path=VOICE, most=11.):
    """The recording of him the model copies when it sings what he never did: his firmest tries as the microphone had them. It copies the throat too, so a firmer one gives a firmer voice, but only his own: with a reference that had been sung
    again and brightened, a listener who wasn't told called the result metallic, nasal and thin (6.5 of 10 for a real person, where this one had 9 and he himself 9.5).
    Made once and kept, for every song and key; delete it when he has sung something out louder than before. tries: takes.Heard."""
    if path.exists():
        return path
    ys, at = [], 0.
    for h in sorted(tries, key=firmness, reverse=True):
        a, z = (round((t - h.take.start) * SR) for t in (h.said[0].start - .1, h.said[-1].end + .1))
        y = h.take.y[max(0, a): z]
        if not ys or at + len(y) / SR < most:
            ys.append(y * .075 / np.sqrt(np.mean(y[np.abs(y) > .1 * np.abs(y).max()] ** 2)))
            at += len(y) / SR
    path.parent.mkdir(parents=True, exist_ok=True)
    y = np.concatenate(ys)
    sf.write(path, y / np.abs(y).max() * .7, SR)
    return path


def turns(lead):
    """Where each turn begins and ends, so that two never sound for long at once: he sings on into the next line, and what is left of that under the next line's own take is two of him. A last note rings until he lets go of it or the next line
    begins, whichever is first. {when: (from, to)}; a breath goes with the line it is for."""
    row, at = sorted(lead), {}
    for a, b in zip(row, row[1:]):
        end, new = lead[a].said[-1].end, lead[b].said[0].start
        at[a] = new if new < end + .03 else float(np.clip(new - .55, end + .03, end + .2))  # the breath and the letters before the next line's first note are its own
    return {a: (at.get(b, -1e9), at.get(a, 1e9)) for b, a in zip([None, *row], row)}


def within(h, a, z, fade=.07):
    """Only that stretch of it. One turn goes out while the next comes in, over the same few hundredths, so that a line sung straight on from the last has no hole where they meet."""
    c = h.take.start + np.arange(len(h.take.y)) / SR
    way = lambda t: np.sin(np.clip((c - t) / fade + .5, 0, 1) * np.pi / 2)
    return replace(h, take=Take(h.take.name, (h.take.y * way(a) * np.cos(np.clip((c - z) / fade + .5, 0, 1) * np.pi / 2)).astype("f"), h.take.start))


def whole(some):
    """The best of a turn's tries as one take."""
    if len(some) < 2:
        return some[0]
    take, cuts = vocal.join(some, [h.take.name for h in some])
    by = {h.take.name: h for h in some}
    return replace(some[0], take=take, said=[q for (a, name, _), z in zip(cuts, [*[c[0] for c in cuts[1:]], len(some[0].said)]) for q in by[name].said[a:z]])


OTHERS = dict(up=(1, 1), up2=(2, 2))  # who else he is in a chorus: over himself in the chord, twice, on two of his other tries so that neither is a copy of him. {where he stands: (which try, seed)}


def above(at, some, chord):
    """The harmonies he never sang, out of what he did sing: another of his tries moved to the notes, for the model to sing again. [(place, seed, Heard)]"""
    out = []
    for place, (i, seed) in OTHERS.items():
        h = whole([some[i] if i < len(some) else some[0]])
        lines = as_sung(h)
        page = [change(l, [replace(n, start=n.start - READER) for n in l.notes]) for l in lines]
        h = vocal.lend(h, page, vocal.harmony(lines, chord, 1, 66, 45))
        out.append((place, seed, h))
    return out


def liked(h):
    """What can be measured of a try, higher is better: the words are there, the notes are near, and he let it out. Whether he meant it can't be measured."""
    miss = np.array([abs(s.off) for s in h.said if np.isfinite(s.off)])
    w = [s.note.end - s.note.start for s in h.said if np.isfinite(s.off)]
    e = loud(h.take.y)
    clean = np.percentile(e, 90) - np.percentile(e, 10)
    return -1.5 * len([1 for w_ in h.wrong if w_[0] is not None]) / len(h.said) * 4 - (3 * float(np.average(np.minimum(miss, 2), weights=w)) if len(miss) else 6) + float(np.mean([min(s.clear, .6) for s in h.said])) * 2 + min(clean, 45) / 45


def in_time(have, pool, say=print):
    """Every try with its hiss down, its lateness and its octave found, read word by word. have: tries(...). Returns ({when a turn begins: [(Heard, octave), ..]}, the usual octave, how late each was)."""
    noise, jobs, mic = {}, [], []
    sitting = lambda t: t.name.rsplit("-", 1)[0]
    for _, ts in have:
        for t in ts:
            noise.setdefault(sitting(t), []).append(t)
    noise = {k: room_of(v) for k, v in noise.items()}
    for lines, ts in have:
        for t in ts:
            y = sosfiltfilt(butter(2, 65, fs=SR, btype="highpass", output="sos"), t.y).astype("f")
            jobs.append((Take(t.name, quieter(y, noise[sitting(t)]), t.start), lines))
            mic.append(y)
    octaves = list(pool.map(_octave, jobs))
    jobs, mic, octaves = [j for j, o in zip(jobs, octaves) if o is not None], [y for y, o in zip(mic, octaves) if o is not None], [o for o in octaves if o is not None]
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
    heard = pool.map(_hear, [(Take(t.name, t.y, t.start - late), _up(ls, o), y) for (t, ls), o, late, y in zip(jobs, octaves, lates, mic)])
    for (_, lines), o, h in zip(jobs, octaves, heard):
        by.setdefault(lines[0].notes[0].start, []).append((h, o))
    return by, octave, lates


def over_band(y, band, hum, parts, how):
    """Him over the song's band, each part at its own height where words are heard, the bar lines in between glided over. parts: [(name, start, end), ..]"""
    mid = lambda z: vocal.power(z.mean(1), 500, 4000, .03)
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
    y = y * vocal.grow(db(gaussian_filter1d(g, 40)), len(y))[:, None]
    size = lambda z: np.sqrt((z[np.abs(z).max(1) > .05 * np.abs(z).max()] ** 2).mean() + 1e-12)
    hum = hum * size(y) / size(hum) * vocal.grow(db(gaussian_filter1d(under, 20)) * gaussian_filter1d(there, 12), len(hum))[:, None]
    lean = gaussian_filter1d((e > np.percentile(e, 95) * .12).astype(float), 14)  # the band leans back a little where words are heard, only while he sings
    b = band - vocal.band(band, 700, 3500) * (1 - vocal.grow(db(-2.5 * lean), len(band)))[:, None]
    mix = fx((b + y + hum) * .8, comp(-14, 1.4, 30, 200))
    i = slice(int(parts[0][1] * SR), int(parts[-1][2] * SR))
    mix = mix * db(LOUD - 10 * np.log10((mix[i] ** 2).mean()))  # as loud as his other songs, the highest hits held for a moment instead of clipped
    hold = -minimum_filter1d(-np.abs(mix).max(1), 480)
    return y, mix * gaussian_filter1d(np.minimum(1, .89 / np.maximum(hold, 1e-6)), 120)[:, None]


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
            best[at] = [pool.submit(ready, h, scale) for h in sorted(some, key=liked, reverse=True)[:4]]
        best = {at: [f.result() for f in some] for at, some in best.items()}
        ear = leaning.loudness(hum[: int((max(best) + 30) * SR)].mean(1))
        lead = {at: leaning.nudged(leaning.weights(h, ear), moved=how.get("moved", {}), held=how.get("held", {})) for at, h in zip(best, pool.map(whole, best.values()))}
        chord = chords(how["chords"], up) if "chords" in how else None
        plan = [(at, *q) for at, some in best.items() if chord and full(at) >= .5 for q in above(at, some, chord)]
    sung = engine.again_as([(h.take.y, seed) for _, _, seed, h in plan], likeness([h for some in best.values() for h in some])) if plan else []
    behind = {}
    for (at, place, _, h), y in zip(plan, sung):
        behind.setdefault(at, {})[place] = [replace(h, take=Take(h.take.name, y, h.take.start))]
    big = [at for at in best if full(at) >= .5]
    like = leaning.example([lead[at] for at in big], VOICE.with_name("let-out.wav")) if big else None
    for i, side in enumerate(("left", "right"), 1):
        for at, h in (leaning.let_out({at: best[at][i] for at in big if len(best[at]) > i}, like, seed=i + 1) if big else {}).items():
            behind.setdefault(at, {})[side] = [h]
    v, parts, report = leaning.Fader(len(band), about["beat"], kind="folk", strength=0, say=lambda *_: None, words=how.get("words", {})), [], []
    v.how = v.how | FINISH
    span, places, opening = turns(lead), v.how["places"], 0
    for at, h in lead.items():
        part, first = part_of[at], best[at][0]
        opening = opening + 1 if full(at) >= .5 else 0
        come = ARRIVE[min(opening, len(ARRIVE)) - 1] if opening else 0.
        v.how = v.how | dict(places={k: (pan, under + come, needs) for k, (pan, under, needs) in places.items()})
        h = within(leaning.opened(leaning.softened(h, 1.5 if opening else 1.)), *span[at])
        layers = {k: [within(alone(q, breath=-24., down=-28.), *span[at]) for q in some] for k, some in (dict(zip(("left", "right"), ([b] for b in best[at][1:3]))) | behind.get(at, {})).items()}
        v.section(as_sung(h), [h], layers, full=full(at))
        parts.append((part, h.said[0].note.start - .3, max(s.end for s in h.said) + .5))
        report.append(dict(part=part, words=" ".join(q.note.word for q in h.said), tries=len(by[at]), kept=first.take.name, wrong=[w[2] for w in first.wrong], off=round(float(np.nanmedian([abs(q.off) for q in first.said])), 2), with_him=sorted(layers)))
        say(f"{part:16s} {report[-1]['words'][:46]:46s} {len(by[at])} tries, kept {first.take.name[-12:]}, {report[-1]['off']} semitones off before it was tuned, {len(first.wrong)} things wrong, with {' '.join(report[-1]['with_him']) or 'nobody'}")
    y, mix = over_band(v.total(), band, hum, parts, how)
    first, last = parts[0][0] == about["parts"][0][0], parts[-1][0] == about["parts"][-1][0]
    clip = cut(mix, 0 if first else parts[0][1] - 5, 1e9 if last else parts[-1][2] + 3)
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
