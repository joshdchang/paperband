"""Render the dry English TIGER singing guide locally. Run from the Soundings root."""

import os

for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[variable] = "1"

import argparse
import itertools
import time
from dataclasses import dataclass

import numpy as np
import soundfile as sf
import soxr
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.signal import butter, sosfilt

from . import neural_voice as voice
from .neural_voice import DT, HOP, RATE
from .score import DIR, SR, N, at, bars
from .song import notes

VOWELS = {
    "aa",
    "ae",
    "ah",
    "ao",
    "aw",
    "ax",
    "ay",
    "eh",
    "er",
    "ey",
    "ih",
    "iy",
    "ow",
    "oy",
    "uh",
    "uw",
}
# Typical consonant budgets in ms. These act as priors on the bank's own predictions.
CONS = {
    "b": 68,
    "d": 63,
    "g": 68,
    "k": 81,
    "p": 78,
    "t": 73,
    "ch": 88,
    "jh": 81,
    "sh": 110,
    "s": 103,
    "z": 87,
    "f": 90,
    "th": 78,
    "dh": 58,
    "v": 64,
    "hh": 76,
    "l": 73,
    "m": 83,
    "n": 84,
    "ng": 86,
    "w": 64,
    "y": 59,
    "r": 68,
    "dx": 38,
    "cl": 44,
    "dr": 91,
    "tr": 92,
    "zh": 78,
    "q": 36,
}


def syllable(note, previous=None):
    phones = note.phones.lower().split()
    if note.word.lower() in {
        "a",
        "the",
        "sen",
        "en",
        "tle",
        "to",
        "and",
        "can",
        "have",
        "of",
        "ond",
    }:
        phones = ["ax" if p == "ah" else p for p in phones]
    # The chart splits "never" into two notes. Restore the /v/ between them.
    if (
        note.word == "er"
        and previous
        and previous.word == "nev"
        and "V" not in (previous.phones + " " + note.phones).split()
    ):
        phones.insert(0, "v")
    if note.word == "been" and previous and previous.word == "had":
        # A sustained, stressed "been" distinguishes the /d b/ join from "happened".
        phones = ["b", "iy", "n"]
    section = bars[int(note.q // 4)].section
    if section == "verse1":
        # The soft long vowels in the first verse need a definite glottal release.
        if note.word in {"light", "sight"}:
            phones.append("q")
        if note.word == "and":
            phones = ["ae", "n", "d"]
        if note.word == "of":
            phones = ["ah", "v"]
    if section == "outro":
        # After the long stop, give the answer a fresh attack and a crisp release.
        if note.word == "and":
            phones = ["ae", "n", "d"]
        if note.word == "right":
            phones.append("q")
    if note.word == "tle":
        phones[0] = "dx"
    if phones[:2] == ["d", "r"]:
        phones[:2] = ["dr"]
    vowel = next(i for i, p in enumerate(phones) if p in VOWELS)
    return phones[:vowel], phones[vowel:]


def distribute(phones, estimate, frames):
    """Anchor every vowel on its beat. Put the next consonant just before it."""
    if frames < len(phones):
        raise ValueError(f"Too little time for {phones} ({frames} frames)")
    if len(phones) == 1:
        return [int(frames)]
    # Preserve a clear vowel in fast clusters. Keep consonants from stretching
    # out on long notes, especially the /n/ leading into a downbeat.
    sizes = []
    for phone, predicted in zip(phones[1:], estimate[1:]):
        if phone in VOWELS:
            # A second vowel in a word such as 'tired'.
            sizes.append(np.clip(predicted, 10.0, 19.0))
        else:
            ref = CONS[phone] * 0.001 / DT
            sizes.append(0.50 * ref + 0.50 * np.clip(predicted, ref * 0.6, ref * 1.35))
    sizes = np.asarray(sizes)
    reserve = min(15.0, max(5.0, 0.46 * frames)) if phones[0] != "SP" else 6.0
    budget = max(len(sizes), frames - reserve)
    sizes *= min(1.0, budget / sizes.sum())
    split = np.rint(np.cumsum(sizes)).astype(int)
    return [int(frames - split[-1]), *np.diff(split, prepend=0).tolist()]


@dataclass
class Line:
    origin: float
    phones: list
    ph_frames: list
    frames: np.ndarray
    midi: list
    rests: list
    drive: np.ndarray
    vowel_end: int


def schedule(row, prev_end, rng, *, clock=at, chart=bars):
    """One timeline for the independent duration, pitch and spectral networks."""
    vowels = [clock(n.q) for n in row]
    vowels += [clock(row[-1].end)]
    gap = vowels[0] - prev_end
    # A loose pickup and a fractionally late landing keep the lead off the grid.
    drift = rng.uniform(-0.008, 0.013)
    vowels = np.array(vowels) + drift + rng.uniform(-0.007, 0.007, len(vowels))
    attack = min(0.315, max(0.12, gap * 0.78))
    inhale = 0.23 + rng.uniform(-0.04, 0.04) if gap > 0.79 else 0.0
    origin = vowels[0] - attack - inhale
    frames = np.diff(np.rint((vowels - origin) / DT)).astype(int)
    groups = [["SP"]]
    for j, note in enumerate(row):
        lead, body = syllable(note, row[j - 1] if j else None)
        previous = groups[-1]
        if lead and lead[0] == previous[-1] and lead[0] not in VOWELS:
            previous.pop()
        previous.extend(lead)
        groups.append(body)
    head = round((vowels[0] - origin) / DT)
    groups.append(["SP"])
    frames = np.r_[head, frames, 17]
    midi = [row[0].pitch, *[n.pitch for n in row], row[-1].pitch]
    rests = [True, *([False] * len(row)), True]
    section = chart[round(row[0].q / 4)].section
    bias = {"verse1": -0.15, "verse2": -0.08, "outro": -0.18, "last": 0.025}.get(section, 0.0)
    drive = np.array([row[0].v * 0.67, *[n.v for n in row], row[-1].v * 0.6]) + bias
    estimate = voice.durations(
        list(itertools.chain(*groups)), list(map(len, groups)), frames, midi, drive
    )
    lengths, phones = [], []
    cursor = 0
    for index, (group, budget) in enumerate(zip(groups, frames)):
        sizes = distribute(group, estimate[cursor : cursor + len(group)], budget)
        if group[-3:] == ["f", "t", "s"] and index == len(groups) - 2:
            sizes[0] -= 4
            sizes[-1] += 4
        if index == 0 and inhale:
            # A soft breath in the rest, followed by a short space to reset.
            breath = min(round(inhale / DT), sizes[0] - 8)
            sizes = [sizes[0] - breath - 4, breath, 4, *sizes[1:]]
            phones.extend(["SP", "AP", "SP", *group[1:]])
        else:
            phones.extend(group)
        lengths.extend(sizes)
        cursor += len(group)
    if sum(lengths) != sum(frames) or min(lengths) < 1:
        raise ValueError(f"Duration mismatch in phrase {row[0].phrase}")
    vowel_end = sum(lengths[: 1 + max(i for i, p in enumerate(phones) if p in VOWELS)])
    drive = smooth(np.repeat(drive, frames), 0.042 / DT)
    for start, duration in zip(np.cumsum(frames)[:-1], frames[1:-1]):
        if duration * DT > 0.46:
            drive[start : start + duration] += np.interp(
                np.arange(duration) / duration,
                [0.0, 0.13, 0.44, 0.72, 1.0],
                [0.0, 0.035, -0.06, -0.02, -0.11],
            )
    return Line(origin, phones, lengths, frames, midi, rests, drive, vowel_end)


def pitch_curve(line, rng, steps):
    """Retain learned portamento, but give long notes a narrower, later vibrato."""
    pred = voice.intonation(
        line.phones, line.ph_frames, line.midi, line.frames, line.rests, line.drive, steps=steps
    )
    grid = np.repeat(line.midi, line.frames).astype(float)
    root = smooth(grid, 0.040 / DT)
    error = pred - root
    gesture = smooth(error, 0.036 / DT)
    flutter = error - gesture
    times = np.arange(len(root)) * DT
    pitch = root + 0.62 * np.tanh(gesture / 0.90)
    depth = np.full_like(grid, 0.105)
    for start, width in zip(np.cumsum(line.frames)[:-1], line.frames[1:-1]):
        span = slice(start, start + width)
        seconds = np.arange(width) * DT
        rise = np.clip((seconds - 0.17) / 0.28, 0.0, 1.0)
        depth[span] += rng.uniform(0.125, 0.188) * rise
        pitch[span] += rng.uniform(-0.045, 0.04)
    pitch += depth * np.tanh(flutter / 0.46)
    # Contour the vowel entrances and let the last vowel fall into its coda.
    dt = times - line.frames[0] * DT
    first = line.frames[1] * DT
    scoop = rng.uniform(0.45, 0.94) * min(1.0, first / 0.39)
    pitch -= scoop * np.exp(-0.5 * ((dt + 0.035) / 0.055) ** 2)
    remain = line.vowel_end * DT - times
    pitch -= rng.uniform(0.46, 1.02) * np.clip((0.13 - remain) / 0.17, 0.0, 1.0) ** 1.65
    return smooth(pitch, 0.69)


def sing(row, prev_end, steps, seed):
    rng = np.random.default_rng(seed + row[0].phrase)
    line = schedule(row, prev_end, rng)
    midi = pitch_curve(line, rng, steps=max(12, steps))
    audio = voice.perform(line.phones, line.ph_frames, midi, line.drive, steps=steps)
    if not np.all(np.isfinite(audio)) or len(audio) != len(midi) * HOP:
        raise ValueError(f"Bad render in phrase {row[0].phrase}")
    # Shape the actual generated breath and let the unvoiced endings finish.
    env = np.clip(0.78 + 0.40 * (line.drive - 0.55), 0.54, 1.0)
    for p, (start, end) in zip(
        line.phones, itertools.pairwise(np.r_[0, np.cumsum(line.ph_frames)])
    ):
        if p == "AP":
            env[start:end] *= 0.40
        if p == "SP":
            env[start:end] *= 0.12
        if p == "s" and end == len(env) - line.frames[-1]:
            env[start:end] *= 1.62
    env = smooth(env, 0.022 / DT)
    # Ride vowel levels gently, never lifting a breath or a fricative by itself.
    rides = np.ones_like(env)
    for start, width in zip(np.cumsum(line.frames)[:-1], line.frames[1:-1]):
        mid = start + min(7, width // 4)
        last = start + max(width // 2, width - 10)
        rms = np.std(audio[mid * HOP : last * HOP]) * env[mid]
        aim_db = -19.5 + 8 * (line.drive[mid] - 0.78)
        adjustment = np.clip(0.45 * (aim_db - 20 * np.log10(max(rms, 0.002))), -2.5, 2.4)
        rides[start : start + width] = 10.0 ** (adjustment / 20.0)
    env *= smooth(rides, 0.05 / DT)
    audio = audio * np.interp(np.arange(len(audio)) / HOP, np.arange(len(env)), env)
    audio = sosfilt(butter(2, 70, fs=RATE, btype="highpass", output="sos"), audio)
    fade = round(0.045 * RATE)
    ramp = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
    audio[:fade] *= ramp
    audio[-fade:] *= ramp[::-1]
    audio = soxr.resample(audio, RATE, SR, quality="VHQ")
    return line, audio


def save_wav(name, stereo):
    tmp = voice.LAB / "tmp" / name
    sf.write(tmp, stereo, SR, subtype="PCM_24")
    tmp.replace(DIR / name)


def render(hook=False, steps=24, seed=714):
    voice.ort.set_seed(seed)
    rows = [list(group) for _, group in itertools.groupby(notes(), lambda n: n.phrase)]
    chorus = [row for row in rows if 62 <= row[0].q < 69]
    if hook:
        rows = chorus
    prev_end = 0.0
    t0 = time.monotonic()
    track = np.zeros(N, np.float32)
    for row in rows:
        line, audio = sing(row, prev_end, steps, seed)
        start = round(line.origin * SR)
        track[start : start + len(audio)] += audio
        prev_end = at(row[-1].end)
        print(
            f"{row[0].phrase:02d}  {time.monotonic() - t0:5.1f}s  "
            f"RMS {audio.std():.3f}  Peak {np.max(abs(audio)):.3f}  "
            f"{' '.join(f'{p}:{d}' for p, d in zip(line.phones, line.ph_frames))}",
            flush=True,
        )
    if not np.isfinite(track).all() or not track.any():
        raise ValueError("Invalid or silent render")
    track *= 0.82 / max(abs(track.min()), track.max())
    stereo = np.column_stack([track, track])
    DIR.mkdir(exist_ok=True, parents=True)
    (voice.LAB / "tmp").mkdir(exist_ok=True)
    begin = round((at(chorus[0][0].q) - 0.61) * SR)
    stop = round((at(chorus[-1][-1].end) + 0.32) * SR)
    save_wav("neural-hook.wav", stereo[begin:stop])
    if not hook:
        save_wav("neural-lead.wav", stereo)
        tmp = voice.LAB / "tmp" / "neural-lead.npy"
        np.save(tmp, stereo, allow_pickle=False)
        tmp.replace(DIR / tmp.name)
    seconds = ((stop - begin) if hook else len(track)) / SR
    print(f"Finished {seconds:.2f}s in {time.monotonic() - t0:.2f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hook", action="store_true")
    parser.add_argument("--steps", type=int, choices=range(4, 41), default=24)
    parser.add_argument("--seed", type=int, default=714)
    render(**vars(parser.parse_args()))
