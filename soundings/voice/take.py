"""Somebody hums into a phone over a loop; the program's own voice then sings it the way they did.

Only measurements are taken from the recording: how high, how hard, how open the mouth, forty times in every tenth of a second. The recording itself never goes into a song.
What a person does without thinking (arriving late on the word that matters, falling off a note, pushing and letting go) is what rules never got right, so it is kept
exactly. Two things are put right, because nobody hums in tune into a phone: every held note is moved to the nearest note of the key, with its bends and its shake
left as they were, and the whole take is moved by the phone's delay.

soundings take                        every take in private/takes, newest first
soundings take NAME                   sing it: build/takes/NAME.mp3 over its loop, and its notes written the way a song's page writes them"""
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import butter, resample_poly, sosfilt

from .. import PAGES, ROOT, SR
from ..measure import level
from ..sound import bell, comp, db, fx, limit, room, trim
from . import hum, singer
from .throat import NEUTRAL, RATE

TAKES, OUT = ROOT / "private" / "takes", ROOT / "build" / "takes"
FS, HOP = 16000, 80  # 5 ms
LOW, HIGH = 62.0, 900.0
MAJOR = (0, 2, 4, 5, 7, 9, 11)


@dataclass
class Heard:
    """What was measured, every 5 ms."""
    pitch: np.ndarray  # midi, nan where nobody is singing
    loud: np.ndarray  # dB
    open_: np.ndarray  # 0 a hum, 1 a wide vowel
    sure: np.ndarray  # how much like one voice it is, 0 to 1

    @property
    def clock(self):
        return np.arange(len(self.pitch)) * HOP / FS


def load(path):
    y, r = sf.read(path, dtype="float32", always_2d=True)
    y = y.mean(1)
    if r != FS:
        g = np.gcd(r, FS)
        y = resample_poly(y, FS // g, r // g).astype("f")
    return sosfilt(butter(2, 55, fs=FS, btype="highpass", output="sos"), y).astype("f")


def _candidates(y, size=1280, best=4, block=4000):
    """The few likeliest periods in every frame, and how well each fits: the difference function of YIN, evened out by its own running mean."""
    lo, hi = int(FS / HIGH), int(FS / LOW) + 2
    n = len(y) // HOP + 1
    y = np.concatenate([np.zeros(size // 2, "f"), y, np.zeros(size + hi, "f")])
    hz, bad = np.zeros((n, best)), np.ones((n, best))
    span = np.arange(size + hi)
    for a in range(0, n, block):
        at = np.arange(a, min(n, a + block)) * HOP
        x = y[np.minimum(at[:, None] + span, len(y) - 1)].astype("d")
        big = 1 << int(np.ceil(np.log2(2 * size + hi)))
        A, B = np.fft.rfft(x[:, :size], big), np.fft.rfft(x, big)
        both = np.fft.irfft(np.conj(A) * B, big)[:, :hi]
        power = np.concatenate([np.zeros((len(x), 1)), np.cumsum(x**2, 1)], 1)
        lag = np.arange(hi)
        d = np.maximum(power[:, [size]] + power[:, lag + size] - power[:, lag] - 2 * both, 0)
        d[:, 0] = 0
        d = d / np.maximum(np.cumsum(d, 1) / np.maximum(lag, 1), 1e-9)
        mid = d[:, lo:hi - 1]
        dip = (mid <= d[:, lo - 1:hi - 2]) & (mid < d[:, lo + 1:hi])
        score = np.where(dip, mid, 9)
        order = np.argsort(score, 1)[:, :best]
        row = np.arange(len(x))[:, None]
        k = order + lo
        l, c, r = d[row, k - 1], d[row, k], d[row, np.minimum(k + 1, hi - 1)]
        fine = np.clip(.5 * (l - r) / np.where(np.abs(l - 2 * c + r) < 1e-9, 1e-9, l - 2 * c + r), -.5, .5)
        hz[a: a + len(x)], bad[a: a + len(x)] = FS / (k + fine), np.minimum(score[row, order], 1.5)
    return hz, bad


def _path(hz, bad, quiet):
    """The one line through the candidates that a throat could have sung. The last state is silence."""
    n, k = hz.shape
    note = np.where(bad < 1.4, 69 + 12 * np.log2(np.maximum(hz, 1) / 440), 0)
    here = np.concatenate([bad + np.where(bad >= 1.4, 5, 0), (.34 - .3 * quiet)[:, None]], 1)
    # the first dip deep enough wins over a deeper one an octave below it
    shallow = np.where(bad < .28, note, -1)
    here[:, :k] += .018 * np.clip(shallow.max(1, keepdims=True) - note, 0, 24) / 12
    cost, back = here[0].copy(), np.zeros((n, k + 1), int)
    for i in range(1, n):
        jump = np.abs(note[i][:, None] - note[i - 1][None])
        move = np.full((k + 1, k + 1), .22)
        move[:k, :k] = np.minimum(.055 * jump + .5 * (jump > 7), 1.6)
        move[k, k] = 0
        total = cost[None] + move
        back[i] = total.argmin(1)
        cost = total[np.arange(k + 1), back[i]] + here[i]
    s, out = int(cost.argmin()), np.full(n, np.nan)
    for i in range(n - 1, -1, -1):
        if s < k:
            out[i] = note[i, s]
        s = back[i, s]
    return out


def _octaves(pitch):
    """A voice that runs out of breath creaks, and every second pulse goes missing: that is still the note it was, not one an octave down."""
    out = pitch.copy()
    for a, z in _runs(np.isfinite(out)):
        for i in np.flatnonzero(np.abs(np.abs(np.diff(out[a:z])) - 12) < 1.6) + a + 1:
            far = out[i] - out[i - 1]
            if abs(abs(far) - 12) < 1.6:
                j = next((k for k in range(i + 1, z) if abs(out[k] - out[k - 1]) > 8), z)
                if j - i <= 60 or far < 0:
                    out[i:j] -= 12 * np.sign(far)
    return out


def hear(y):
    """Everything measured from one recording."""
    hz, bad = _candidates(y)
    n = len(hz)
    pad = np.concatenate([np.zeros(200, "f"), y, np.zeros(800, "f")])
    cut = lambda lo, hi: sosfilt(butter(2, [lo, hi], fs=FS, btype="bandpass", output="sos"), pad) ** 2
    frame = lambda p: np.convolve(p, np.hanning(400) / np.hanning(400).sum(), "same")[200::HOP][:n]
    body, top = frame(cut(70, 900)), frame(cut(900, 4200))
    loud = 10 * np.log10(body + top + 1e-10)
    full = np.percentile(loud, 97)
    floor = min(np.percentile(loud, 8), full - 30)
    quiet = np.clip((full - 22 - loud) / 10, 0, 1) if full - floor > 12 else np.zeros(n)
    pitch = _octaves(_path(hz, bad, quiet))
    live = np.isfinite(pitch) & (loud > full - 34)
    live = _brief(live, 9)  # a voice that is there for less than 45 ms isn't one
    pitch = np.where(live, pitch, np.nan)
    ratio = 10 * np.log10((top + 1e-10) / (body + 1e-10))
    lo, hi = (np.percentile(ratio[live], (10, 90)) if live.sum() > 40 else (-30, -10))
    return Heard(pitch, loud, gaussian_filter1d(np.clip((ratio - lo) / max(hi - lo, 6), 0, 1), 4), 1 - np.minimum(bad.min(1), 1))


def _runs(on):
    e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    return list(zip(e[::2], e[1::2]))


def _brief(on, least):
    on = on.copy()
    for a, z in _runs(on):
        if z - a < least:
            on[a:z] = False
    return on


def notes(h, least=.07):
    """[(start s, midi as sung, length s)]: held pitches, cut where the voice stops, where it is struck again, and where it moves to stay somewhere else.
    A soft syllable run on from a louder one on the same note, with no gap between, is written as one long note; it is still sung back as it was, since loudness is copied whole."""
    out = []
    dip = h.loud - gaussian_filter1d(h.loud, 9)
    for a, z in _runs(np.isfinite(h.pitch)):
        p = median_filter(h.pitch[a:z], 11, mode="nearest")
        slow = gaussian_filter1d(p, 5)
        speed = np.abs(np.gradient(slow)) * FS / HOP  # semitones a second
        cuts = [0]
        for i, j in _runs(speed > 11):
            if abs(np.median(slow[j: j + 10]) - np.median(slow[max(0, i - 10): max(1, i)])) > .65 if j < z - a else False:
                cuts.append((i + j) // 2)
        for i, j in _runs(dip[a:z] < -2.2):  # struck again on the same note
            k = i + int(np.argmin(dip[a + i: a + j]))
            if 8 < k < z - a - 8:
                cuts.append(k)
        cuts = sorted(cuts) + [z - a]
        row = []
        for i, j in zip(cuts, cuts[1:]):
            if (j - i) * HOP / FS < least and row:
                row[-1][1] = j
            elif j > i:
                row.append([i, j])
        for i, j in row:
            m = (j - i) // 5
            out.append(((a + i) * HOP / FS, float(np.median(p[i + m: max(i + m + 1, j - m)])), (j - i) * HOP / FS))
    return out


def scale(key, steps=MAJOR):
    return np.array([o * 12 + key + s for o in range(-1, 11) for s in steps])


def tuned(h, key, pull=.9, steps=MAJOR, held=.12):
    """(the pitch line with every held note moved to the key, bends and all; the notes, as (start, midi, length)). pull: how much of the way.
    First the whole take is moved by however sharp or flat the person was all the way through."""
    row = notes(h)
    if not row:
        return h.pitch, []
    grid = scale(key, steps)
    m, w = np.array([r[1] for r in row]), np.array([r[2] for r in row])
    miss = lambda off: (w * np.minimum(np.abs(m + off - grid[np.abs(m[:, None] + off - grid[None]).argmin(1)]), .6)).sum() / w.sum()
    off = min(np.arange(-.5, .5, .02), key=lambda o: miss(o) + .03 * abs(o))
    want, at, move = [], [], []
    for a, p, d in row:
        q = grid[np.abs(p + off - grid).argmin()]
        want.append((a, int(q), d))
        far = (q - p) * (pull if d >= held else pull * .6)
        at += [a + .25 * d, a + .75 * d]
        move += [far, far]
    return h.pitch + gaussian_filter1d(np.interp(h.clock, at, move), 5), want


def delay(row, bpm, first=0.0, most=.3):
    """Seconds the phone adds between the loop and the voice: the shift that puts the most struck notes near a sixteenth. Late singing is kept: only shifts longer than a person's are undone."""
    if len(row) < 8:
        return 0.0
    step = 60 / bpm / 4
    a = np.array([r[0] for r in row]) - first
    w = np.sqrt([r[2] for r in row])
    turn = np.angle((w * np.exp(2j * np.pi * a / step)).sum()) / (2 * np.pi) * step
    return float(turn if abs(turn) <= most else 0)


def breath(h, line, seconds, late=0.0, octave=0, mouth=.35, flat=.9):
    """The measurements as the program's voice takes them: a singer.Breath. mouth: how much of the opening and closing of the person's mouth it copies, 0 to 1. All of it
    made every short note a "wah": a phone hears a mouth open far more than a listener does. flat: under 1 brings soft and loud nearer to each other."""
    n = round(seconds * RATE)
    t, on = np.arange(n) / RATE + late, np.isfinite(line)
    if on.sum() < 5:
        return None
    c = h.clock
    pitch = np.interp(t, c[on], gaussian_filter1d(line[on], 1.2)) + 12 * octave
    top = np.percentile(h.loud[on], 85)
    force = np.where(on, db(h.loud - top), 0) ** flat
    force = np.clip(np.interp(t, c, gaussian_filter1d(force, 2.4), 0, 0), 0, 1.15)
    wide = np.interp(t, c, gaussian_filter1d(h.open_, 10))
    shut = np.clip(1 - force / .35, 0, 1)  # the only times it closes: between words, and as a line ends
    lips = gaussian_filter1d(np.clip(.12 + .7 * shut + mouth * .5 * (.5 - wide), 0, .85), .025 * RATE)
    shape = np.repeat(NEUTRAL[None], n, 0) + mouth * gaussian_filter1d(wide - .5, .05 * RATE)[:, None] * np.array([130.0, -60, 0])
    return singer.Breath(pitch, force, lips, shape, np.zeros(n), np.zeros(n))


def sing(b, bright=.42, wide=.95, low=1.8, chest=.2):
    """The hum he likes, doing what the person did. Stereo, SR."""
    y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.1, fat=.3, air=.4)
    h = hum.close(b, low=chest, wide=.55, clear=.2, edge=.06, air=.3)[: len(y)]
    y = y[: len(h)]
    y = np.stack([y, y], 1) / (y.std() + 1e-9) + low * h / (h.std() + 1e-9)
    y = fx(y.astype("f"), comp(-24, 2, 8, 120), bell(300, -1, .8), bell(820, -1.5, .7), bell(1500, 2, .7), bell(2700, 3.5, .8))
    return trim(y * db(-22 - level(y)), .02, .2).astype("f")


def written(row, bpm, key, first=0.0, bars=None, one=None):
    """The notes the way a song's page writes a line: a sixteenth a character, bars between |. Words can go straight under it."""
    step = 60 / bpm / 4
    base = one if one is not None else key + 12 * round((np.median([p for _, p, _ in row]) - 5 - key) / 12) if row else key
    cells = {}
    for a, p, d in row:
        i, n = round((a - first) / step), max(1, round(d / step))
        up, st = divmod(p - base, 12)
        name = str(MAJOR.index(st) + 1) if st in MAJOR else "?"
        cells[i] = name
        mark = "'" * up if up > 0 else "," * -up
        for j in range(1, n):
            cells.setdefault(i + j, mark[j - 1] if j <= len(mark) else "-")
    if not cells:
        return []
    last = max(cells) // 16 + 1
    lines = ["".join(cells.get(16 * b + i, ".") for i in range(16)) for b in range(max(0, min(cells) // 16), bars or last)]
    return lines


def loops():
    """{name: what the page and the takes need to know about it}: key (0 is C), bpm, seconds, what it is."""
    f = PAGES / "hum" / "loops.json"
    return {r["name"]: r for r in json.loads(f.read_text())} if f.exists() else {}


def answer(path, loop=None, out=None, octave=None):
    """One recording, sung back over the loop it was hummed to. Returns what the page shows."""
    path = Path(path)
    note = path.with_suffix(".json")
    about = json.loads(note.read_text()) if note.exists() else {}
    loop = loop or loops()[about["loop"]]
    out = Path(out or OUT / f"{path.stem}.mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    y = load(path)
    h = hear(y)
    line, row = tuned(h, loop["key"], steps=tuple(loop.get("steps", MAJOR)))
    if not row:
        return {}
    at, known = about.get("at", 0.0), about.get("late", 0.0)  # where in the loop the recording starts; what the phone says it adds
    late = known + delay([(a - known, p, d) for a, p, d in row], loop["bpm"], -at)
    if octave is None:  # the voice is most itself from about C4 to C5; a low voice hums an octave under that
        octave = 1 if np.median([p for _, p, _ in row]) < 56 else 0
    voice = sing(breath(h, line, len(y) / FS, late, octave))
    bed = sf.read(PAGES / "hum" / f"{loop['name']}.flac", dtype="float32", always_2d=True)[0]
    turn = np.roll(bed, -round((at % loop["seconds"]) * SR), 0)
    mix = np.concatenate([turn] * (len(voice) // len(bed) + 1))[: len(voice)]
    voice = voice * db(level(mix) + 3 - level(voice))
    mix = mix + voice + .12 * room(voice, 1.8, 1.0, 4200)[: len(voice)]
    sf.write(out.with_suffix(".wav"), voice, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-b:a", "192k", str(out)], input=limit(mix, -1.5).astype("f").tobytes(), check=True, timeout=180)
    row = [(round(a - late + at, 3), p + 12 * octave, round(d, 3)) for a, p, d in row]  # seconds from the first beat of the loop's first time round
    got = dict(take=path.stem, loop=loop["name"], late=round(late, 3), octave=octave, seconds=round(len(y) / FS, 1), notes=row, page=written(row, loop["bpm"], loop["key"]))
    out.with_suffix(".json").write_text(json.dumps(got))
    return got


if __name__ == "__main__":
    if len(sys.argv) < 2:
        for p in sorted(TAKES.glob("*.wav"), key=lambda p: -p.stat().st_mtime):
            print(p.stem, f"{sf.info(p).duration:.0f} s")
        sys.exit()
    for name in sys.argv[1:]:
        p = Path(name) if name.endswith(".wav") else TAKES / f"{name}.wav"
        got = answer(p)
        print(p.stem, {k: v if k != "notes" else len(v or ()) for k, v in got.items() if k != "page"})
        for i, r in enumerate(got.get("page", [])):
            print(f"  {i + 1:3d} {r}")
