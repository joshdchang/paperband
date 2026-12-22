"""Pretty things that can carry a tune over a guitar or a band.

None of them pretends to be a person. A try at a lifelike voice (glottal pulses
through moving formants, breaths, syllables) scored below the plain hum and was
called uncanny, so it is gone. The owner's bar: something pretty that carries the
melody.

Every carrier follows one sung line: pitch, effort and how open the sound is.
`written` makes a line from notes. `measured` reads one from a real singer.
"""

from dataclasses import dataclass
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
from soundings.dsp import db, band, room
from tools.tide.model import filtered_noise

SR = 48000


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


def written(phrases, n, seed=1, steady=False):
    """phrases: lists of (time, midi, seconds, new syllable). The line a singer might take.

    Hand-set rules. A model fitted to twelve public singers replaced these for a
    day: it matched their statistics and sat up to a semitone off the note, and
    the owner rated it 1 of 5, "creepy", against 3 for these rules and 4 to 5
    for a real singer's line. tools/sketch/borrow.py is the next attempt.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    pitch = np.full(n, np.nan)
    effort = np.zeros(n)
    closed = np.zeros(n)
    every = [e for ph in phrases for e in ph]
    low, high = min(e[1] for e in every), max(e[1] for e in every)
    peak = max(range(len(phrases)), key=lambda i: max(e[1] for e in phrases[i]))
    for index, ph in enumerate(phrases):
        a = max(0, round((ph[0][0] - 0.1) * SR))
        b = min(n, round((ph[-1][0] + ph[-1][2] + 0.1) * SR))
        seg = t[a:b]
        line = np.full(b - a, float(ph[0][1]))
        eff = np.zeros(b - a)
        lips = np.zeros(b - a)
        span = max(0.4, ph[-1][0] + ph[-1][2] - ph[0][0])
        lay = rng.normal(0.008, 0.01)
        for j, (when, p, d, syllable) in enumerate(ph):
            lay = 0.5 * lay + rng.normal(0.006, 0.011)
            on = when if steady else when + lay
            u = seg - on
            if j:
                step = p - ph[j - 1][1]
                # Wide intervals take longer, and a leap up arrives late and from below.
                width = 0.02 + 0.0055 * abs(step) + rng.uniform(0, 0.008)
                late = 0.012 + (0.02 if step >= 3 else 0.0)
                line += step / (1 + np.exp(-(u - late) / width))
                if step <= -3:
                    line -= rng.uniform(0.15, 0.45) * np.exp(-np.maximum(u, 0) / 0.07) * (u > 0)
            height = (p - low) / max(1, high - low)
            where = (when - ph[0][0]) / span
            body = 0.5 + 0.36 * height + 0.12 * np.sin(np.pi * where) + rng.normal(0, 0.05)
            if index == peak:
                body += 0.1
            end = d if j + 1 == len(ph) or ph[j + 1][0] - when - d > 0.09 else ph[j + 1][0] - when + 0.03
            held = (u >= 0) & (u < end)
            shape = np.ones(held.sum())
            if d > 0.38:
                # A held note swells and gives way, and its vibrato arrives after it settles.
                shape = 1 + rng.uniform(0.1, 0.3) * np.sin(np.pi * np.clip(u[held] / d, 0, 1)) - 0.08
                wait = rng.uniform(0.16, 0.3)
                depth = rng.uniform(0.22, 0.55) * (0.7 + 0.5 * body)
                grow = np.clip((u - wait) / 0.28, 0, 1) * (u < end)
                rate = rng.uniform(5.1, 5.9) + 0.5 * np.clip(u / d, 0, 1)
                line += depth * grow * np.sin(2 * np.pi * np.cumsum(rate) / SR + rng.uniform(0, 6.28))
            else:
                shape = 1 - 0.18 * np.clip(u[held] / max(d, 0.12), 0, 1)
            eff[held] = np.maximum(eff[held], body * shape)
            if syllable:
                lips += np.exp(-0.5 * ((u + 0.028) / 0.017) ** 2)
        first = seg - ph[0][0]
        line -= rng.uniform(0.8, 2.4) * np.exp(-np.maximum(first, 0) / rng.uniform(0.045, 0.08))
        last = seg - (ph[-1][0] + ph[-1][2])
        line -= rng.uniform(0.3, 1.6) * np.clip((last + 0.15) / 0.15, 0, 1) ** 2
        eff *= np.clip(-last / 0.2, 0, 1) ** 0.8
        eff *= np.clip((first + 0.02) / 0.05, 0, 1)
        pitch[a:b] = line
        effort[a:b] = np.maximum(effort[a:b], eff)
        closed[a:b] = np.maximum(closed[a:b], np.clip(lips, 0, 1))
    idx = np.flatnonzero(~np.isnan(pitch))
    pitch = np.interp(np.arange(n), idx, pitch[idx])
    effort = gaussian_filter1d(effort, SR * 0.009)
    effort *= 1 - 0.5 * closed
    wide = np.clip(gaussian_filter1d(effort, SR * 0.05) * 1.25 - 0.3, 0, 1)
    return Line(pitch, effort, closed, wide, [ph[0][0] for ph in phrases])


def measured(path, start, n, keep=None):
    """The line a real singer took: pitch, loudness and brightness from an isolated vocal."""
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab/listen-deps"))
    import librosa

    y, sr = librosa.load(path, sr=22050, offset=max(0, start), duration=n / SR)
    hop = 128
    f0, voiced, _ = librosa.pyin(y, fmin=150, fmax=700, sr=sr, frame_length=2048, hop_length=hop)
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=hop)[0]
    centre = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=1024, hop_length=hop)[0]
    ok = voiced & ~np.isnan(f0) & (rms > 0.012)
    tt = np.arange(len(f0)) * hop / sr
    t = np.arange(n) / SR
    pitch = np.interp(t, tt[ok], librosa.hz_to_midi(f0[ok]))
    amp = np.interp(t, tt, gaussian_filter1d(np.where(ok, rms, 0.0), 2))
    effort = np.clip(amp / np.quantile(amp[amp > 0], 0.9), 0, 1.25) ** 0.75
    if keep is not None:
        effort *= smooth(((t > keep[0]) & (t < keep[1])).astype(float), 0.02)
    rank = np.searchsorted(np.sort(centre[ok]), centre) / max(1, ok.sum())
    bright = np.interp(t, tt, gaussian_filter1d(rank, 4))
    wide = np.clip(0.55 * bright + 0.6 * smooth(effort, 0.04) - 0.1, 0, 1)
    sounding = effort > 0.05
    edges = np.flatnonzero(sounding[1:] & ~sounding[:-1])
    starts = [e / SR for e in edges if not sounding[max(0, e - round(0.3 * SR)) : e].any()]
    return Line(pitch, effort, np.zeros(n), wide, starts)


def partials(line, gains, seed, cents=0.0, top=41):
    """Harmonics of the line with a slightly unsteady pitch. gains(k, hz) may vary in time."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    wobble = 1 + 0.0035 * smooth(rng.normal(size=n), 0.004) * 8
    f = 440 * 2 ** ((line.pitch - 69 + cents / 100) / 12) * wobble
    phase = np.cumsum(2 * np.pi * f / SR)
    y = np.zeros(n)
    for k in range(1, top):
        fk = f * k
        if fk.min() > 11000:
            break
        y += gains(k, fk) * np.sin(k * phase + rng.uniform(0, 6.28)) * (fk < 11500)
    return y, phase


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


def hum(line, seed=3, colour=0.0):
    """A hum that opens toward 'oh' as each note gets louder.

    colour lets the whole sound shift with how hard the phrase is being pushed:
    darker and airier through a quiet passage, brighter and fuller through a
    loud one. It follows the push over about a third of a second, never note by
    note. The first try moved fast and far and added grit; the owner heard a
    voice cracking. colour=0 is the plain hum that scored 5 with the swell.
    """
    rng = np.random.default_rng(seed)
    loud = line.effort
    wide = smooth(np.clip((loud - 0.45) / 0.5, 0, 1), 0.03)
    slow = np.clip((smooth(loud, 0.35) - 0.25) / 0.7, 0, 1)
    push = np.clip(wide + colour * 0.6 * (slow - 0.5), 0, 1)
    tilt = 2.1 - 0.5 * wide + colour * (0.45 - 0.9 * slow)
    ring = 0.5 * colour * slow**2
    air = 0.6 + 1.2 * colour * (1 - slow) ** 2

    def gains(k, fk):
        closed = peak(fk, 270, 110, 1.0) + peak(fk, 1050, 160, 0.10) + peak(fk, 2500, 260, 0.03)
        ah = peak(fk, 520 + 120 * ring, 130, 1.0) + peak(fk, 950 + 140 * ring, 150, 0.5) + peak(fk, 2650, 280, 0.12 + 0.2 * ring) + peak(fk, 3300, 300, 0.06 + 0.1 * ring)
        return k**-tilt * ((1 - push) * closed + push * ah)

    y, _ = partials(line, gains, seed)
    shimmer = 1 + 0.04 * smooth(rng.normal(size=len(y)), 0.006) * 9
    breath = filtered_noise(rng, len(y), 1400, 6500) * (0.012 + 0.03 * np.abs(np.gradient(loud)) * SR / 20)
    tone = y * shimmer + breath * air
    # Level follows effort itself. Scaling each line to its own average made a voice
    # that was only meant to creep in as loud as the lead. 0.535 keeps a full line where it was.
    tone = tone / (np.std(tone[loud > 0.02]) + 1e-9) / 0.535
    return finish(tone * loud ** (1 + 0.35 * colour), line, -22, 0.55, 1.9, fixed=True)


def ooh(line, seed=11):
    """Three soft voices on one note, a hair apart in pitch and time, spread left to right."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    loud = smooth(line.effort, 0.012)
    wide = smooth(np.clip((loud - 0.3) / 0.6, 0, 1), 0.05)
    out = np.zeros((n, 2))
    for j, (cents, late, pan) in enumerate([(0, 0.0, 0.0), (8, 0.014, -0.55), (-6, 0.023, 0.55)]):

        def gains(k, fk):
            oo = peak(fk, 340, 120, 1.0) + peak(fk, 860, 150, 0.16) + peak(fk, 2500, 300, 0.02)
            oh = peak(fk, 520, 140, 1.0) + peak(fk, 930, 160, 0.4) + peak(fk, 2700, 300, 0.07)
            return k ** -(2.4 - 0.7 * wide) * ((1 - wide) * oo + wide * oh)

        y, _ = partials(line, gains, seed + j, cents + 4 * np.sin(2 * np.pi * (0.21 + 0.07 * j) * np.arange(n) / SR + j))
        y *= (1 + 0.03 * smooth(rng.normal(size=n), 0.01) * 12) * loud**1.4
        k = round(late * SR)
        y = np.concatenate([np.zeros(k), y[: n - k]])
        out += np.outer(y, np.sqrt([1 - pan, 1 + pan])) * (1.0 if j == 0 else 0.7)
    air = filtered_noise(rng, n, 2000, 7500) * 0.012 * loud
    return finish(out + air[:, None] * np.std(out), line, -22, 0.75, 2.6, 1.0, 4800)


def bowed(line, seed=23):
    """A bowed string in a wooden body: warm low down, with a little rosin on the attack."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    loud = smooth(line.effort, 0.035)

    def gains(k, fk):
        body = 0.25 + peak(fk, 290, 60, 1.0) + peak(fk, 470, 70, 0.8) + peak(fk, 700, 110, 0.6) + peak(fk, 1150, 180, 0.5) + peak(fk, 1900, 300, 0.4) + peak(fk, 2900, 500, 0.35)
        return k ** -(1.35 - 0.3 * loud) * body / (1 + (fk / 5200) ** 4)

    y, _ = partials(line, gains, seed)
    rosin = filtered_noise(rng, n, 1500, 6000) * (0.01 + 0.05 * np.clip(np.gradient(loud) * SR / 12, 0, 1))
    return finish((y + rosin * np.std(y)) * loud**1.3, line, -23, 0.6, 1.8, 0.85, 5200, 120, 8500)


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
    for k in range(1, 30):
        fk = f0 * k
        y += k**-1.25 * (1.5 if k == 2 else 1) / (1 + (fk / 3600) ** 4) * np.sin(k * phase + rng.uniform(0, 6.28))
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


def ends(line, hold=0.3):
    """Times where a sung stretch of at least `hold` seconds stops."""
    on = line.effort > 0.12
    edges = np.flatnonzero(on[:-1] & ~on[1:])
    return [e for e in edges if on[max(0, e - round(hold * SR)) : e].all()]


def whale(line, seed=57):
    """Something large and far off following the tune an octave down, slow to turn, calling upward when a phrase ends."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    t = np.arange(n) / SR
    pitch = smooth(line.pitch - 12, 0.11)
    push = smooth(line.effort, 0.14)
    call = np.zeros(n)
    for e in ends(line):
        length = rng.uniform(0.6, 1.1)
        a, b = e, min(n, e + round(length * SR))
        u = (np.arange(b - a) / SR) / length
        pitch[a:b] = pitch[max(0, a - 1)] + 12 + rng.uniform(4, 9) * u**1.7
        call[a:b] = np.sin(np.pi * u) ** 0.8 * rng.uniform(0.5, 0.9)
    idx = np.flatnonzero(push + call > 0.02)
    f0 = 440 * 2 ** ((pitch - 69) / 12)
    phase = np.cumsum(2 * np.pi * f0 / SR)
    mouth = 380 + 520 * smooth(push + call, 0.2) + 120 * np.sin(2 * np.pi * 0.23 * t)
    y = np.zeros(n)
    for k in range(1, 26):
        fk = f0 * k
        y += k**-1.5 * (0.25 + peak(fk, mouth, 140, 1.0) + peak(fk, mouth * 2.6, 300, 0.25)) * np.sin(k * phase + rng.uniform(0, 6.28))
    # A moan is a string of pulses: slow enough to hear as a creak when it is quiet.
    pulses = 1 - 0.38 * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(24 + 14 * push) / SR)) * (1 - 0.6 * push)
    y *= pulses * (push**1.2 + call)
    y = np.column_stack([y, y]).astype("f")
    y /= max(1e-6, np.std(y[idx])) if len(idx) else 1.0
    dry = band(y, 90, 3800) * db(-25)
    far = np.zeros_like(dry)
    k = round(0.07 * SR)
    far[k:] = room(dry, 4.6, 1.6, 2600)[:-k]
    return 0.45 * dry + 1.2 * far


def sung_by(x, line, voices=16):
    """Whatever is already playing, made to sing the tune: only the parts of its sound that fall on the melody's overtones are let through."""
    width, hop = 4096, 512
    f, _, spec = signal.stft(x.T, SR, nperseg=width, noverlap=width - hop)
    frames = spec.shape[-1]
    at = np.minimum(np.arange(frames) * hop, len(line.pitch) - 1)
    f0 = 440 * 2 ** ((line.pitch[at] - 69) / 12)
    push = smooth(line.effort, 0.02)[at]
    mask = np.zeros((len(f), frames))
    for k in range(1, voices + 1):
        centre = k * f0[None, :]
        mask += k**-0.35 * np.exp(-0.5 * ((f[:, None] - centre) / (0.011 * centre + 5)) ** 2)
    _, y = signal.istft(spec * (mask * push[None, :] ** 0.8)[None], SR, nperseg=width, noverlap=width - hop)
    y = np.resize(y.T, x.shape) if y.shape[-1] < len(x) else y.T[: len(x)]
    y = y.astype("f") / max(1e-6, np.std(y[line.effort > 0.2]))
    dry = band(y, 150, 9000) * db(-23)
    return dry + 0.8 * room(dry, 2.4, 1.1, 5200)


def reeds(line, seed=61):
    """A small pump organ: three reeds a little out of tune with each other, one an octave down, and bellows that sag and catch up."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    t = np.arange(n) / SR
    wind = smooth(line.effort, 0.09) * (1 + 0.07 * np.sin(2 * np.pi * 0.55 * t + 1))
    out = np.zeros((n, 2))
    for cents, octave, gain, pan in [(0, 0, 1.0, 0.0), (9, 0, 0.8, -0.4), (-7, 0, 0.8, 0.4), (3, -12, 0.55, 0.0)]:
        f0 = 440 * 2 ** ((line.pitch + octave - 69 + (cents - 14 * (1 - np.clip(wind * 1.6, 0, 1))) / 100) / 12)
        phase = np.cumsum(2 * np.pi * f0 / SR)
        y = np.zeros(n)
        for k in range(1, 30):
            fk = f0 * k
            box = 0.5 + peak(fk, 430, 120, 0.7) + peak(fk, 900, 200, 0.6) + peak(fk, 1850, 350, 0.4)
            y += k**-0.95 * (1.25 if k % 2 else 0.8) * box / (1 + (fk / 4300) ** 4) * np.sin(k * phase + rng.uniform(0, 6.28))
        out += np.outer(y, np.sqrt([1 - pan, 1 + pan])) * gain
    hiss = filtered_noise(rng, n, 300, 2600) * (0.04 + 0.5 * np.abs(np.gradient(wind)) * SR / 30)
    out = (out / np.std(out) + hiss[:, None] * 0.5) * wind[:, None] ** 1.1
    return finish(out, line, -23, 0.45, 1.5, 0.8, 4800, 90, 7000)


def wake(x, line, grains=520, seed=67):
    """What the tune leaves behind it: slivers of the notes just sung, scattered late, some backwards, some an octave up."""
    rng = np.random.default_rng(seed)
    n = len(x)
    sung = np.flatnonzero(line.effort > 0.25)
    out = np.zeros((n, 2), "f")
    for _ in range(grains):
        a = int(rng.choice(sung))
        m = round(rng.uniform(0.09, 0.27) * SR)
        g = x[a : a + m]
        if len(g) < m:
            continue
        if rng.random() < 0.2:
            g = g[::2]
        if rng.random() < 0.35:
            g = g[::-1]
        g = g * np.hanning(len(g))[:, None]
        wait = rng.uniform(0.12, 3.0) ** 1.2
        b = a + round(wait * SR)
        if b + len(g) >= n:
            continue
        pan = rng.uniform(-0.9, 0.9)
        out[b : b + len(g)] += g * np.sqrt([1 - pan, 1 + pan]).astype("f") * np.exp(-wait / 1.4) * rng.uniform(0.4, 1.0)
    out = band(out, 350, 7500)
    out *= np.std(x) / (np.std(out) + 1e-9)
    return 0.6 * out + 0.9 * room(out, 3.2, 1.3, 5000)


def feedback(line, seed=71):
    """A held note leaning into the amp until it catches: a high overtone that grows the longer the note stays."""
    rng = np.random.default_rng(seed)
    n = len(line.pitch)
    still = np.abs(line.pitch - smooth(line.pitch, 0.12)) < 0.7
    held = ((line.effort > 0.4) & still)[::480]
    grow = np.zeros(len(held))
    level = 0.0
    for i, h in enumerate(held):
        level += (1 - level) * 0.011 if h else -level * 0.09
        grow[i] = level
    grow = np.interp(np.arange(n), np.arange(len(held)) * 480, grow) ** 1.6
    f0 = 440 * 2 ** ((line.pitch - 69) / 12)
    phase = np.cumsum(2 * np.pi * f0 / SR)
    turn = 0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR + rng.uniform(0, 6.28))
    y = np.tanh(2.5 * grow * (np.sin(3 * phase) * (1 - turn) + np.sin(4 * phase + 1) * turn + 0.3 * np.sin(2 * phase)))
    y = band(np.column_stack([y, y]).astype("f"), 500, 5200)
    y /= max(1e-6, np.std(y[grow > 0.1])) if (grow > 0.1).any() else 1.0
    dry = y * grow[:, None].astype("f") ** 0.3 * db(-25)
    return 0.6 * dry + 1.0 * room(dry, 3.4, 1.3, 4400)


def pair(line, seed=3, colour=0.0):
    """Two hums on the same tune, one a touch sharp and late, leaning left and right."""
    second = Line(line.pitch + 0.07, line.effort, line.closed, line.open, line.starts)
    a, b = hum(line, seed, colour), hum(second, seed + 1, colour)
    k = round(0.018 * SR)
    b = np.concatenate([np.zeros((k, 2), "f"), b[:-k]])
    return (a * np.array([1.12, 0.86], "f") + b * np.array([0.86, 1.12], "f")) * db(-2.5)


MAJOR = (0, 2, 4, 5, 7, 9, 11)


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
    This is exactly what scored 5 with the real singer's phrasing.

    join, 0 to 1 per sample, holds the second hum and the harmony back and lets
    them arrive ("others joining" scored 5 on a passage that grows from quiet to
    let go; colour 1.0 was the favourite there). Without join everyone sings
    throughout. On 21 Dec a page changed the sound to join by itself and to the
    fuller colour while testing phrasing, and every clip, the real singer's
    included, dropped to "sort of fine": never change sound and phrasing together.
    """
    late = line if join is None else Line(line.pitch, line.effort * join, line.closed, line.open, line.starts)
    hot = swell(line, 1.0, tame=True)
    first, second = hum(line, 3, colour), hum(shifted(late, 0.018, 0.07), 4, colour)
    y = (first * np.array([1.12, 0.86], "f") + second * np.array([0.86, 1.12], "f")) * db(-1.5) + bloom(line, hot) * db(-5)
    if tonic is not None:
        y = y + hum(below(late, tonic), 4, colour) * db(-5) + strings(hot, tonic) * db(-10.5)
    return y


CARRIERS = {"duet": duet, "hum": hum, "ooh": ooh, "bowed": bowed, "swell": swell}


def voice(line, gain=1.0, kind="duet", tonic=None):
    """The carrier sketches use."""
    return (duet(line, tonic) if kind == "duet" else CARRIERS[kind](line)) * gain
