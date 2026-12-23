"""Something pretty that carries a tune over a band: two hums in unison with a bowed electric guitar under them. Hold Still is sung with it.

None of it pretends to be a person. Everything follows one line, how high and how hard, sample by sample.
written   the line a singer might take through written notes and words
hum, swell, duet, crowd   what follows it

The rules in written were set by hand from what three singers do, measured note by note. They change note in 50 to 110 ms and are on it almost as it
starts. They do not scoop into phrases or fall off the last note. They hardly use vibrato. A held note is hit and then lets go. A phrase is loudest near
its start. Words cut the line up, and which consonant it is decides how much."""
from dataclasses import dataclass

import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

from .. import SR
from ..sound import band, db, filtered_noise, room

MAJOR = (0, 2, 4, 5, 7, 9, 11)
BLOCK = 1 << 14  # partials are summed in pieces, and only where somebody is singing


@dataclass
class Line:
    pitch: np.ndarray  # midi
    effort: np.ndarray  # 0 silent, about 1 at full voice
    closed: np.ndarray  # 1 lips shut
    open: np.ndarray  # 0 rounded, 1 wide
    starts: list  # times a phrase begins, for the breath before it


def smooth(x, seconds):
    sigma = SR * seconds
    if sigma < 600:
        if sigma < 32 or len(x) < 4096:
            return gaussian_filter1d(x, sigma)
        # Same reflected boundaries and 4-sigma window as gaussian_filter1d.
        # Render long guide tracks with FFT blocks rather than a long FIR per sample.
        radius = int(4 * sigma + 0.5)
        taps = signal.windows.gaussian(2 * radius + 1, sigma)
        padded = np.pad(x, radius, mode="symmetric")
        y = signal.oaconvolve(padded, taps / taps.sum(), mode="valid")
        # Tiny negative roundoff cannot enter a fractional power of effort.
        return np.clip(y, x.min(), x.max()).astype(x.dtype, copy=False)
    # Slow curves are worked out on a coarse grid: a 0.4 s blur at full rate took minutes.
    step = int(sigma // 150)
    m = len(x) // step
    coarse = gaussian_filter1d(np.asarray(x[: m * step], float).reshape(m, step).mean(1), sigma / step)
    return np.interp(np.arange(len(x)), (np.arange(m) + 0.5) * step, coarse)


VOICED_TH = {"the", "that", "this", "they", "then", "there", "than", "them", "these", "those", "though", "their", "theyre", "thats", "theres"}
# How a syllable begins: (seconds the sound is held down before the vowel, how far down, seconds to come back up)
ONSETS = {
    "slur": (0.0, 1.0, 0.0),  # same syllable carried to a new note
    "vowel": (0.03, 0.7, 0.03),  # a fresh vowel: a light push
    "soft": (0.04, 0.5, 0.04),  # m n l r w y v z: the sound narrows, never stops
    "stop": (0.04, 0.25, 0.03),  # b d g j
    "hard": (0.06, 0.08, 0.026),  # p t k f h: silence, then a clean start
    "hiss": (0.1, 0.03, 0.032),  # s sh ch st: a longer silence
}


def onset(text):
    """Which kind of beginning a syllable has. True is a syllable of unknown words; '' or False carries on the last one."""
    if text is True:
        return "soft"
    if not text:
        return "slur"
    if text in ONSETS:
        return text
    word = "".join(c for c in text.lower() if c.isalpha())
    if not word:
        return "slur"
    if word in VOICED_TH:
        return "soft"
    if word[0] in "aeiou":
        return "vowel"
    if word[:2] in ("sh", "ch", "st", "sp", "sk", "sc", "sl", "sm", "sn", "sw", "th") or word[0] in "sx":
        return "hiss"
    if word[:2] == "wh" or word[0] in "ptkcqfh":
        return "hard"
    if word[0] in "bdgj":
        return "stop"
    return "soft"


def clipped(text):
    """True when the syllable ends on a consonant that stops the sound early."""
    if not isinstance(text, str):
        return False
    word = "".join(c for c in text.lower() if c.isalpha())
    return bool(word) and (word[-1] in "ptkfsx" or word[-2:] in ("ch", "sh", "th", "ck"))


def drawn(score, points):
    """(bar, value) joined with straight lines, sample by sample: how a voice comes and goes over a song."""
    t, v = zip(*points)
    return np.interp(np.arange(score.N) / SR, [score.at(b) for b in t], v)


def ramp(u, seconds):
    """0 before u=0, 1 after `seconds`, eased at both ends."""
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(u / max(seconds, 1e-4), 0, 1))


def across(x, seconds, rng, last, swell):
    """How loud a note is across its length, 0 to 1 of its peak."""
    if seconds < 0.3:
        # A short note: a small rise and a small give.
        return 0.88 + 0.12 * np.sin(np.pi * np.clip(x / 0.7, 0, 1)) - 0.2 * np.clip((x - 0.35) / 0.65, 0, 1) ** 1.5
    draw = rng.random()
    if swell or (not last and seconds > 0.6 and draw < 0.2):
        # Grown into: starts held back and is loudest most of the way through.
        start, top = rng.uniform(0.4, 0.6), rng.uniform(0.65, 0.85)
        up = start + (1 - start) * ramp(x, top)
        return np.where(x < top, up, 1 - 0.3 * np.clip((x - top) / (1 - top), 0, 1) ** 2)
    if not last and draw < 0.4:
        top = rng.uniform(0.35, 0.55)
        return np.where(x < top, 0.72 + 0.28 * ramp(x, top), 1 - 0.42 * np.clip((x - top) / (1 - top), 0, 1) ** 1.6)
    # Hit and let go: the usual way.
    top = rng.uniform(0.05, 0.25)
    end = rng.uniform(0.3, 0.55) if seconds > 0.6 else rng.uniform(0.45, 0.75)
    start = rng.uniform(0.75, 0.95)
    z = np.clip((x - top) / (1 - top), 0, 1)
    fall = 1 - (1 - end) * (1 - np.exp(-2.6 * z)) / (1 - np.exp(-2.6))
    return np.where(x < top, start + (1 - start) * ramp(x, top), fall)


@dataclass
class Phrase:
    """When everything in one phrase really happens. notes: [(time, midi, seconds, syllable)]."""
    notes: list
    ons: list  # each vowel
    offs: list  # where each note stops sounding
    gaps: list  # how long the consonant before it holds the sound down
    kinds: list  # which kind of consonant, a key of ONSETS

    def long(self, j):
        return self.offs[j] - self.ons[j]


def timed(notes, rng, steady):
    """A singer sits a few ms behind the written time and drifts."""
    lay, ons = rng.normal(.004, .006), []
    for when, *_ in notes:
        lay = .5 * lay + rng.normal(.003, .007)
        ons.append(when if steady else when + lay)
    kinds = ["first"] + [onset(e[3]) for e in notes[1:]]
    # A repeated pitch cannot be slurred: it has to be said again.
    kinds = [("soft" if k == "slur" and j and notes[j][1] == notes[j - 1][1] else k) for j, k in enumerate(kinds)]
    gaps = [0.0] * len(notes)
    for j in range(1, len(notes)):
        hold = ONSETS[kinds[j]][0] * rng.uniform(.85, 1.2) + (.035 if clipped(notes[j - 1][3]) else 0)
        gaps[j] = min(hold, .45 * (ons[j] - ons[j - 1]))
    offs = []
    for j, (_, _, d, text) in enumerate(notes):  # at the next one's consonant, or where the score ends it
        stop = ons[j] + d - (.03 if clipped(text) else 0.0)
        if j + 1 < len(notes):
            stop = min(stop, ons[j + 1] - gaps[j + 1])
        offs.append(max(stop, ons[j] + .05))
    return Phrase(notes, ons, offs, gaps, kinds)


def weight(ph, j, low, high):
    """How loud a note is among the others: high ones, leaps and long ones more, short ones and the end of a phrase less. low, high: the lowest and highest note of the song."""
    p, long, last = ph.notes[j][1], ph.long(j), j + 1 == len(ph.notes)
    step = 0 if j == 0 else p - ph.notes[j - 1][1]
    out = 1 + .16 * ((p - low) / max(1, high - low) - .5)
    out += .06 if j == 0 else .12 if step >= 3 else .07 if step > 0 else -.07 if step < 0 else 0.0
    out += -.18 if long < .15 else -.05 if long < .3 else .05 if long > .6 else 0.0
    out *= 1.02 * (1 - .1 * (ph.ons[j] - ph.ons[0]) / max(.4, ph.ons[-1] - ph.ons[0]))
    if last and len(ph.notes) >= 3:
        out *= .8
    # A short first note leaning into a long one is a pickup, half said.
    if j == 0 and len(ph.notes) > 1 and ph.notes[1][1] >= p and (ph.ons[1] - ph.ons[0]) < .5 * ph.long(1):
        out *= .55
    return out


def pushed(ph, t, rng, low, high):
    """How hard, through one phrase: a level for each note, a shape across it, and the words cutting in."""
    notes, ons, offs = ph.notes, ph.ons, ph.offs
    level, cut = np.zeros(len(t)), np.ones(len(t))
    for j in range(len(notes)):
        long = ph.long(j)
        # The long note a pickup leans into is grown into.
        swell = j == 1 and notes[1][1] >= notes[0][1] and (ons[1] - ons[0]) < .5 * long and long > .6
        top = float(np.clip(weight(ph, j, low, high) + rng.normal(0, .035), .2, 1.25))
        u = t - ons[j]
        shape = top * across(np.clip(u / long, 0, 1), long, rng, j + 1 == len(notes), swell)
        # Notes hand over to each other across 30 ms so a slur has no seam.
        mine = ramp(u + .015, .03) if j else np.ones(len(t))
        level = level * (1 - mine) + shape * mine
        if j:
            hold, floor, back = ONSETS[ph.kinds[j]]
            if hold:
                down = ramp(t - (ons[j] - ph.gaps[j] - .03), .03)
                up = ramp(t - (ons[j] - .006), back)
                cut *= 1 - (1 - floor) * down * (1 - up)
    cut *= ramp(t - ons[0] + .02, rng.uniform(.06, .11))
    tail = min(.45 * ph.long(-1), rng.uniform(.14, .28))
    cut *= np.clip((offs[-1] + .06 - t) / (tail + .06), 0, 1) ** 1.1
    return level * cut


def tuned(ph, t, rng):
    """How high, through one phrase: quick moves between notes, almost nothing else."""
    notes, ons, offs = ph.notes, ph.ons, ph.offs
    sit = np.clip(rng.normal(-2, 6, len(notes)), -15, 13) / 100
    line = np.full(len(t), notes[0][1] + sit[0])
    for j in range(1, len(notes)):
        step, u = notes[j][1] - notes[j - 1][1], t - ons[j]
        size = abs(step)
        took = rng.uniform(.05, .07) if size <= 2 else rng.uniform(.07, .09) if size <= 4 else rng.uniform(.085, .115)
        if ph.gaps[j] > .055:  # Through a consonant the move is made unheard; the note starts a little short of itself.
            centre = -max(.5 * ph.gaps[j], .6 * took)
            short = -rng.uniform(.2, .6) if step > 0 else rng.uniform(.1, .4) if step < 0 else -rng.uniform(0.0, .35)
            line += short * np.exp(-np.maximum(u, 0) / .022) * (u > -.01)
        else:  # She is on the new note as it starts: most of the move is made just ahead of it.
            centre = -.018 if step >= 3 else -.008
        line += (step + sit[j] - sit[j - 1]) / (1 + np.exp(-(u - centre) / (took / 4.4)))
    # The first note: usually just under and up in a blink; now and then a real reach.
    deep, quick = (rng.uniform(.6, 1.1), .05) if notes[0][2] >= .35 and rng.random() < .3 else (rng.uniform(0.0, .45), .03)
    line -= deep * np.exp(-np.maximum(t - ons[0], 0) / quick)
    # The last note holds, and lifts or settles a few cents as it goes.
    line += rng.uniform(-.15, .35) * ramp(t - (offs[-1] - .1), .12)
    for j in range(len(notes)):  # Held notes: the faintest vibrato, late.
        long, u = ph.long(j), t - ons[j]
        if long < .45:
            continue
        depth = rng.uniform(.05, .12) if long > .8 else rng.uniform(.03, .08)
        grow = ramp(u - rng.uniform(.22, .35), .3) * (1 - ramp(u - long, .05))
        line += depth * grow * np.sin(2 * np.pi * rng.uniform(5.0, 5.7) * u + rng.uniform(0, 6.28))
    # A slow drift of a few cents under everything.
    coarse = rng.normal(size=len(t) // 480 + 2)
    drift = gaussian_filter1d(coarse, 9)
    return line + .05 * np.interp(np.arange(len(t)) / 480, np.arange(len(coarse)), drift / (drift.std() + 1e-9))


def written(phrases, n, seed=1, steady=False, push=None):
    """phrases: lists of (time, midi, seconds, syllable).

    syllable is the lyric on that note (its consonants shape how the note begins
    and ends), True for a syllable whose words are unknown, or '' to carry the
    last syllable on. push, one number per phrase, scales how hard each is sung.
    """
    rng, t = np.random.default_rng(seed), np.arange(n) / SR
    every = [e[1] for notes in phrases for e in notes]
    pitch, effort = np.full(n, np.nan), np.zeros(n)
    for k, notes in enumerate(phrases):
        here = slice(max(0, round((notes[0][0] - .25) * SR)), min(n, round((notes[-1][0] + notes[-1][2] + .3) * SR)))
        ph, seg = timed(notes, rng, steady), t[here]
        hard = pushed(ph, seg, rng, min(every), max(every)) * (1.0 if push is None else push[k])
        line = tuned(ph, seg, rng)
        pitch[here] = np.where((seg > ph.ons[0] - .05) & (seg < ph.offs[-1] + .08), line, pitch[here])
        effort[here] = np.maximum(effort[here], hard)
    known = np.flatnonzero(~np.isnan(pitch))
    pitch = np.interp(np.arange(n), known, pitch[known])
    effort = smooth(effort, .004)
    wide = np.clip(smooth(effort, .05) * 1.25 - .3, 0, 1)
    return Line(pitch, effort, np.zeros(n), wide, [notes[0][0] for notes in phrases])


def peak(f, centre, width, gain):
    return gain / (1 + ((f - centre) / width) ** 2)


def finish(y, line, level, wet, seconds, size=0.9, damp=5200, lo=110, hi=9000, fixed=False):
    y = np.atleast_2d(y.T).T
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    # fixed: the caller already set the level, so a quiet line stays quiet.
    y = y.astype("f") / (1.0 if fixed else max(1e-6, np.std(y[line.effort > 0.1])))
    dry = band(y, lo, hi) * db(level)
    return dry + wet * room(band(dry, 200, 5000), seconds, size, damp)


def blocks(effort):
    for a in range(0, len(effort), BLOCK):
        b = min(len(effort), a + BLOCK)
        if effort[a:b].max() > 1e-5:
            yield a, b


def hum(line, seed=3, colour=0.0):
    """A hum that opens toward "oh" as each note gets louder.

    colour lets the whole sound shift with how hard the phrase is pushed: darker and airier when quiet, fuller when loud. It follows the push over
    about a third of a second, never note by note."""
    rng = np.random.default_rng(seed)
    loud = line.effort
    wide = smooth(np.clip((loud - 0.45) / 0.5, 0, 1), 0.03)
    slow = np.clip((smooth(loud, 0.35) - 0.25) / 0.7, 0, 1)
    push = np.clip(wide + colour * 0.6 * (slow - 0.5), 0, 1)
    tilt = 2.1 - 0.5 * wide + colour * (0.45 - 0.9 * slow)
    ring = 0.5 * colour * slow**2
    air = 0.6 + 1.2 * colour * (1 - slow) ** 2
    inner = np.random.default_rng(seed)
    n = len(line.pitch)
    wobble = 1 + 0.0035 * smooth(inner.normal(size=n), 0.004) * 8
    f = 440 * 2 ** ((line.pitch - 69) / 12) * wobble
    phase = np.cumsum(2 * np.pi * f / SR)
    low, turns = f.min(), []
    for k in range(1, 41):
        if low * k > 11000:
            break
        turns.append(inner.uniform(0, 6.28))
    y = np.zeros(n)
    for a, b in blocks(loud):
        s = slice(a, b)
        F, P, T, R, p = f[s], phase[s], tilt[s], ring[s], push[s]
        base = np.log(np.arange(1, 42))
        for k, turn in enumerate(turns, 1):
            fk = F * k
            if fk.min() >= 11500:
                break
            closed = peak(fk, 270, 110, 1.0) + peak(fk, 1050, 160, 0.10) + peak(fk, 2500, 260, 0.03)
            ah = peak(fk, 520 + 120 * R, 130, 1.0) + peak(fk, 950 + 140 * R, 150, 0.5) + peak(fk, 2650, 280, 0.12 + 0.2 * R) + peak(fk, 3300, 300, 0.06 + 0.1 * R)
            y[s] += np.exp(-T * base[k - 1]) * ((1 - p) * closed + p * ah) * np.sin(k * P + turn) * (fk < 11500)
    shimmer = 1 + 0.04 * smooth(rng.normal(size=n), 0.006) * 9
    breath = filtered_noise(rng, n, 1400, 6500) * (0.012 + 0.03 * np.abs(np.gradient(loud)) * SR / 20)
    tone = y * shimmer + breath * air
    tone = tone / (np.std(tone[loud > 0.02]) + 1e-9) / 0.535
    return finish(tone * loud ** (1 + 0.35 * colour), line, -22, 0.55, 1.9, fixed=True)


def swell(line, edge=0.0, seed=5, bite=1.0, tame=False):
    """An electric guitar note that is bowed more than picked, through a small warm amp.

    edge turns the amp up: more drive, a lopsided clip that adds even harmonics,
    more bite around 2.8 kHz, a quicker attack and a short echo behind it. The
    owner liked the edge (taking it out cost a point) but heard it as slightly
    whiny at the peak, so tame backs the drive and the bite off as the line
    reaches full push and leaves the rest alone.
    """
    rng = np.random.default_rng(seed)
    slow = smooth(line.effort, 0.045 - 0.02 * edge)
    top = np.clip((slow - 0.68) / 0.35, 0, 1) if tame else np.zeros(len(slow))
    f0 = 440 * 2 ** ((line.pitch - 69) / 12)
    phase = np.cumsum(2 * np.pi * f0 / SR)
    y = np.zeros(len(f0))
    turns = [rng.uniform(0, 6.28) for _ in range(1, 30)]
    for a, b in blocks(slow):
        s = slice(a, b)
        F, P = f0[s], phase[s]
        for k, turn in enumerate(turns, 1):
            y[s] += k**-1.25 * (1.5 if k == 2 else 1) / (1 + (F * k / 3600) ** 4) * np.sin(k * P + turn)
    x = y * slow / max(1e-6, np.abs(y).max()) * (4 + 11 * edge * (0.6 + 0.4 * slow) * (1 - 0.45 * top))
    y = np.tanh(x + 0.35 * edge * x * x / (1 + x * x)) - 0.12 * edge * np.tanh(x) ** 2
    y = band(np.column_stack([y, y]).astype("f"), 140, 3600 + 2900 * edge * bite)
    if edge * bite:
        sos = signal.iirpeak(2800, 1.4, fs=SR)
        y = y + ((db(5 * edge * bite) - 1) * (1 - 0.85 * top))[:, None] * signal.lfilter(*sos, y, axis=0)
        y = y.astype("f")
    y /= max(1e-6, np.std(y[slow > 0.1]))
    dry = y * db(-23)
    if edge:
        k = round(0.31 * SR)
        echo = np.zeros_like(dry)
        echo[k:] = band(dry[:-k, ::-1], 300, 2600) * db(-13)
        dry = dry + echo * edge
    return dry * 0.8 + 0.9 * room(dry, 3.0, 1.2, 4200)


def strings(x, tonic, seed=37, seconds=2.6):
    """Open strings nearby, tuned to the key, that pick up the note and keep ringing after it."""
    rng = np.random.default_rng(seed)
    mono = x.mean(1).astype(float)
    out = np.zeros((len(x), 2))
    for octave in (2, 3, 4):
        for degree in (0, 2, 4, 7, 9):
            hz = 440 * 2 ** ((12 * (octave + 1) + tonic % 12 + degree - 69 + rng.normal(0, 0.03)) / 12)
            ring = seconds * rng.uniform(0.7, 1.2) * (220 / hz) ** 0.25
            b, a = signal.iirpeak(hz, hz * ring / 2.2, fs=SR)
            y = signal.lfilter(b, a, mono)
            pan = rng.uniform(-0.8, 0.8)
            out += np.outer(y, np.sqrt([1 - pan, 1 + pan]))
    out *= np.std(x) / (np.std(out) + 1e-9)
    return out.astype("f")


def bloom(line, x):
    """Each note is breathed in before it starts, and a faint octave opens above it once it is held."""
    back = room(np.ascontiguousarray(x[::-1]), 2.2, 1.0, 4200)[::-1]
    late = Line(line.pitch + 12, smooth(line.effort, 0.22) * 0.9, line.closed, line.open, line.starts)
    halo = swell(late, 0.0, seed=9)
    return x + back * db(-7) + band(halo, 500, 6000) * db(-13)


def shifted(line, seconds=0.0, semitones=0.0, effort=1.0, cents=None):
    """The same line a little later, higher or lower, or pushed differently."""
    k = round(seconds * SR)
    late = lambda v: np.concatenate([np.full(k, v[0]), v[: len(v) - k]]) if k else v
    pitch = late(line.pitch) + semitones + (0 if cents is None else cents / 100)
    return Line(pitch, late(line.effort) * effort, late(line.closed), late(line.open), [t + seconds for t in line.starts])


def crowd(line, count=9, seed=51):
    """A room of people humming along. Nobody is quite together or quite in tune, some sing the octave below."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    out = np.zeros((n, 2), "f")
    for j in range(count):
        wander = 14 * smooth(rng.normal(size=n), 0.5) * np.sqrt(SR * 0.5 * 3.5) + rng.normal(0, 7)
        one = shifted(line, 0.0 if j == 0 else rng.uniform(0.0, 0.075), -12.0 if j % 3 == 2 else 0.0, rng.uniform(0.72, 1.08), wander)
        one.pitch = smooth(one.pitch, rng.uniform(0.004, 0.03))
        y = hum(one, seed + j)
        pan = np.linspace(-0.85, 0.85, count)[(j * 4) % count]
        out += y * np.sqrt([1 - pan, 1 + pan]).astype("f") * (0.8 if j % 3 == 2 else 1.0)
    out /= np.sqrt(count) * 0.8
    return out + 0.35 * room(band(out, 200, 4500), 2.8, 1.3, 4200)


def below(line, tonic, steps=2):
    """The same line a third lower in the key, for a second singer."""
    degrees = np.array([12 * o + d + tonic % 12 for o in range(1, 9) for d in MAJOR])
    near = np.abs(line.pitch[::64, None] - degrees[None, :]).argmin(1)
    shift = degrees[np.maximum(near - steps, 0)] - degrees[near]
    shift = smooth(np.repeat(shift.astype(float), 64)[: len(line.pitch)], 0.03)
    return Line(line.pitch + shift, line.effort * 0.9, line.closed, line.open, line.starts)


def duet(line, tonic=None, join=None, colour=0.0):
    """The sound the owner chose.

    Two hums in unison carry the tune over the electric swell with its peak tamed,
    each note breathed in with a faint octave above. Given the key, a third hum
    sings a third below and open strings tuned to the key ring on after each note.

    join, 0 to 1 per sample, holds the second hum and the harmony back and lets them arrive. Without it everyone sings throughout.
    """
    late = line if join is None else Line(line.pitch, line.effort * join, line.closed, line.open, line.starts)
    hot = swell(line, 1.0, tame=True)
    first, second = hum(line, 3, colour), hum(shifted(late, 0.018, 0.07), 4, colour)
    y = (first * np.array([1.12, 0.86], "f") + second * np.array([0.86, 1.12], "f")) * db(-1.5) + bloom(line, hot) * db(-5)
    if tonic is not None:
        y = y + hum(below(late, tonic), 4, colour) * db(-5) + strings(hot, tonic) * db(-10.5)
    return y
