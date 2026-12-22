"""Phrasing borrowed whole from singers the owner loves.

A model that sampled the statistics of many singers came out a semitone out of
tune and was rated creepy. So nothing here is sampled. Each written note is given
the real gesture a real singer made on a similar note: how she slid into it, where
she sat against the pitch, how it wobbled and how loud it grew and fell. Gestures
come only from the isolated vocals of the reference songs, which stay on this machine.
"""

import sys
from pathlib import Path
import numpy as np
from .carry import Line, smooth, SR

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "lab/borrow"
SONGS = ("feels", "paper", "war")
RATE, HOP = 22050, 256
STEP = HOP / RATE
PRE = round(0.07 / STEP)


def track(song):
    """Pitch and loudness of an isolated vocal, cached."""
    path = CACHE / (song + ".npz")
    if not path.exists():
        sys.path.insert(0, str(ROOT / "lab/listen-deps"))
        import librosa

        y, _ = librosa.load(ROOT / f"lab/isolate/{song}-voice.wav", sr=RATE)
        f0, voiced, _ = librosa.pyin(y, fmin=90, fmax=800, sr=RATE, frame_length=2048, hop_length=HOP)
        rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=HOP)[0]
        CACHE.mkdir(parents=True, exist_ok=True)
        np.savez(path, midi=librosa.hz_to_midi(np.nan_to_num(f0, nan=1.0)), ok=voiced & ~np.isnan(f0), rms=rms)
    d = np.load(path)
    return d["midi"], d["ok"] & (d["rms"] > 0.012), d["rms"]


def gestures(song, skip=None):
    """Every clean sung note in a song with what surrounded it."""
    midi, ok, rms = track(song)
    runs, cur = [], None
    for i, (m, v) in enumerate(zip(midi, ok)):
        if v and cur and abs(m - np.median(midi[cur[0] : i])) < 0.7:
            cur[1] = i
        else:
            if cur and cur[1] - cur[0] >= 7:
                runs.append(tuple(cur))
            cur = [i, i] if v else None
    out = []
    for j, (a, b) in enumerate(runs):
        note = round(float(np.median(midi[a:b])))
        first = j == 0 or a - runs[j - 1][1] > round(0.3 / STEP)
        last = j + 1 == len(runs) or runs[j + 1][0] - b > round(0.3 / STEP)
        if skip and skip[0] < a * STEP < skip[1]:
            continue
        lo = a - PRE
        if lo < 0:
            continue
        curve = midi[lo : b + 1] - note
        heard = ok[lo : b + 1]
        if abs(np.median(curve[PRE:])) > 0.3 or np.abs(curve[PRE:]).max() > 2.5:
            continue
        # Before the note only the slide into it is kept, and only if she was singing.
        lead = np.where(heard[:PRE], np.clip(curve[:PRE], -4, 4), np.nan)
        phrase = rms[max(0, a - 200) : b + 200]
        out.append(dict(
            come=None if first else note - round(float(np.median(midi[runs[j - 1][0] : runs[j - 1][1]]))),
            go=None if last else round(float(np.median(midi[runs[j + 1][0] : runs[j + 1][1]]))) - note,
            length=(b - a) * STEP, pitch=np.concatenate([lead, curve[PRE:]]),
            loud=rms[lo : b + 1] / np.quantile(phrase, 0.9), song=song))
    return out


def stretch(curve, seconds):
    """Fit a gesture to a new length. Its way in and its way out keep their speed; the held middle gives."""
    want = PRE + max(4, round(seconds / STEP))
    head, tail = PRE + round(0.11 / STEP), round(0.07 / STEP)
    if len(curve) <= head + tail + 2 or want <= head + tail + 2:
        return np.interp(np.linspace(0, len(curve) - 1, want), np.arange(len(curve)), curve)
    middle = curve[head : len(curve) - tail]
    fitted = np.interp(np.linspace(0, len(middle) - 1, want - head - tail), np.arange(len(middle)), middle)
    return np.concatenate([curve[:head], fitted, curve[len(curve) - tail :]])


def written(phrases, n, seed=1, leave=(), skip=None):
    rng = np.random.default_rng(seed)
    bank = [g for song in SONGS if song not in leave for g in gestures(song, skip if song == "feels" else None)]
    pitch = np.full(n, np.nan)
    effort = np.zeros(n)
    weight = np.zeros(n)
    acc = np.zeros(n)
    for ph in phrases:
        for j, (when, p, d, _) in enumerate(ph):
            come = None if j == 0 else p - ph[j - 1][1]
            go = None if j + 1 == len(ph) else ph[j + 1][1] - p

            def cost(g):
                c = 2.2 * abs(np.log(g["length"] / d))
                for mine, theirs, w in ((come, g["come"], 1.0), (go, g["go"], 0.35)):
                    c += 6.0 if (mine is None) != (theirs is None) else 0.0 if mine is None else w * abs(mine - theirs)
                return c

            costs = np.array([cost(g) for g in bank])
            g = bank[int(rng.choice(np.argsort(costs)[:3]))]
            curve, loud = stretch(np.nan_to_num(g["pitch"], nan=0.0), d), stretch(g["loud"], d)
            known = stretch((~np.isnan(g["pitch"])).astype(float), d)
            a = round((when - PRE * STEP) * SR)
            m = round(len(curve) * STEP * SR)
            if a < 0 or a + m > n:
                continue
            x = np.linspace(0, len(curve) - 1, m)
            fade = np.minimum(1, np.minimum(np.arange(m) / (0.03 * SR), (m - np.arange(m)) / (0.03 * SR)))
            w = fade * np.interp(x, np.arange(len(curve)), known) + 1e-6
            acc[a : a + m] += w * (p + np.interp(x, np.arange(len(curve)), curve))
            weight[a : a + m] += w
            start = round(PRE * STEP * SR)
            effort[a + start : a + m] = np.maximum(effort[a + start : a + m], np.interp(x, np.arange(len(curve)), loud)[start:] * fade[start:] ** 0.5)
    got = weight > 1e-5
    pitch[got] = acc[got] / weight[got]
    idx = np.flatnonzero(got)
    pitch = np.interp(np.arange(n), idx, pitch[idx])
    effort = np.clip(smooth(effort, 0.006) / 1.0, 0, 1.25) ** 0.75
    wide = np.clip(smooth(effort, 0.05) * 1.25 - 0.3, 0, 1)
    return Line(smooth(pitch, 0.004), effort, np.zeros(n), wide, [ph[0][0] for ph in phrases])
