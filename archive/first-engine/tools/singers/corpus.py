"""Pairs what was written with what was sung.

    python -m tools.singers.corpus

Reads GTSinger takes (score durations, phone times, audio), vocadito excerpts
(notes as heard, no score) and three private reference vocals, and keeps for
each phrase the notes and the measured curves every 5 ms. Nothing here is
audio. The result is lab/singers/corpus.pkl.
"""

from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import pickle
import runpy
import sys
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/singers-deps"))
LAB = ROOT / "lab/singers"
GTS = ROOT / "assets/gtsinger/x"
VOCADITO = ROOT / "assets/vocadito/x"
HOP = 0.005
# What the lips and tongue do to the voice before a vowel.
HUM = {"m", "n", "ng", "ɲ", "ŋ", "nː", "n̩", "mʲ"}
GLIDE = {"l", "r", "w", "y", "ʁ", "j", "ʎ", "ɥ", "ɾ", "lː", "rː", "dx", "ʝ"}
BUZZ = {"b", "d", "g", "v", "z", "dh", "jh", "zh", "d̪", "ɟ", "ɟʝ", "β", "ð", "ɣ", "ʒ", "d͡ʒ", "d͡ʒː", "ɡ"}


def vowel(p):
    p = p.lower()
    return not p.startswith("<") and p not in ("ap", "sp") and p[0] in "aeiouɛəɔœøɪʊʏɐɑɒæʌ" or p in ("yː", "y") and p == "yː"


def manner(phones, lang):
    """How the syllable begins: open, hum, glide, buzz or cut."""
    if not phones:
        return "open"
    low = [p.lower() for p in phones]
    if lang == "French":
        low = ["u" if p == "y" else p for p in low]
    if any(p not in HUM | GLIDE | BUZZ for p in low):
        return "cut"
    if any(p in BUZZ for p in low):
        return "buzz"
    return "hum" if low[0] in HUM or low[-1] in HUM else "glide"


def curves(x, sr, low, high):
    """Pitch, loudness, brightness and clarity of one phrase, every 5 ms.

    The pitch search is held to a sixth either side of what the score asks for,
    which leaves no room for an octave error. Praat's path finder decides
    where the voice stops. Loudness counts voiced frames only, so a hiss is a
    gap in the voice, as it is for the singer in `carry.measured`.
    """
    import parselmouth

    s = parselmouth.Sound(x.astype(float), sr)
    floor, top = 440 * 2 ** ((low - 9 - 69) / 12), 440 * 2 ** ((high + 9 - 69) / 12)
    p = s.to_pitch_ac(time_step=HOP, pitch_floor=floor, pitch_ceiling=top, voicing_threshold=0.42, octave_jump_cost=0.6)
    n = int(len(x) / sr / HOP)
    grid = np.arange(n) * HOP
    f0 = p.selected_array["frequency"]
    strength = p.selected_array["strength"]
    near = np.clip(np.round((grid - p.xs()[0]) / HOP).astype(int), 0, len(f0) - 1)
    f0, strength = f0[near], strength[near]
    midi = np.where(f0 > 0, 69 + 12 * np.log2(np.maximum(f0, 1) / 440), np.nan)
    y = signal.resample_poly(x, 1, 2) if sr >= 44100 else x
    r = sr / 2 if sr >= 44100 else sr
    y = signal.sosfilt(signal.butter(2, 90, "highpass", fs=r, output="sos"), y)
    power = gaussian_filter1d(y**2, 0.008 * r)[np.minimum((grid * r).astype(int), len(y) - 1)]
    f, tt, spec = signal.stft(y, r, nperseg=1024, noverlap=1024 - 128)
    mag = np.abs(spec)
    keep = f < 11000
    centre = (mag[keep] * f[keep, None]).sum(0) / np.maximum(mag[keep].sum(0), 1e-12)
    # Share of power above 2 kHz against below: the tilt of the source.
    tilt = 10 * np.log10(((mag[(f > 2000) & keep] ** 2).sum(0) + 1e-14) / ((mag[(f > 100) & (f <= 2000)] ** 2).sum(0) + 1e-14))
    clear = 10 * np.log10(np.clip(strength, 1e-3, 0.99999) / (1 - np.clip(strength, 1e-3, 0.99999)))
    return dict(
        midi=midi,
        level=10 * np.log10(power + 1e-10),
        centre=np.interp(grid, tt, np.log2(np.maximum(centre, 50))),
        tilt=np.interp(grid, tt, tilt),
        clear=np.where(f0 > 0, clear, np.nan),
    )


def fold(c, notes):
    """Whole octaves (or a sung key change) between the page and the voice."""
    d = []
    for e in notes:
        a, b = int(e["on"] / HOP), int(e["off"] / HOP)
        v = c["midi"][a:b]
        v = v[~np.isnan(v)]
        if len(v) > 8:
            d.append(np.median(v) - e["midi"])
    return np.array(d)


def scored(rows, lang):
    """Notes of one GTSinger file. Written time adds up the score's durations."""
    out, clock = [], 0.0
    for r in rows:
        if r["word"].startswith("<") or not any(vowel(p) for p in r["ph"]):
            clock += sum(r["note_dur"])
            out.append(None)
            continue
        kinds = [vowel(p) for p in r["ph"]]
        taken = set()
        for k, (m, d, a, b) in enumerate(zip(r["note"], r["note_dur"], r["note_start"], r["note_end"])):
            inside = [i for i, v in enumerate(kinds) if v and r["ph_end"][i] > a + 0.01 and r["ph_start"][i] < b - 0.01 and i not in taken]
            fresh = [i for i in inside if r["ph_start"][i] > a - 0.03]
            if k == 0 and inside:
                fresh = inside[:1]
            if fresh:
                i = fresh[0]
                taken.update(inside[: inside.index(i) + 1])
                j = i
                while j and not kinds[j - 1]:
                    j -= 1
                out.append(dict(midi=m, due=clock, long=d, on=r["ph_start"][i], lips=r["ph_start"][j], off=b, how=manner(r["ph"][j:i], lang)))
            else:
                out.append(dict(midi=m, due=clock, long=d, on=a, lips=a, off=b, how=None))
            clock += d
    return out


def phrases(notes):
    run = []
    for e in notes + [None]:
        if e is None:
            if run:
                yield run
            run = []
        else:
            run.append(e)


def one(path):
    path = Path(path)
    lang, singer, tech, song, group = path.relative_to(GTS).parts[:5]
    rows = json.loads(path.read_text())
    notes = scored(rows, lang)
    real = [e for e in notes if e]
    if not real or not path.with_suffix(".wav").exists():
        return []
    x, sr = sf.read(path.with_suffix(".wav"))
    if x.ndim > 1:
        x = x.mean(1)
    low, high = min(e["midi"] for e in real), max(e["midi"] for e in real)
    wide = curves(x, sr, max(low - 12, 40), min(high + 12, 92))
    d = fold(wide, real)
    if len(d) < 1:
        return []
    shift = round(float(np.median(d)))
    for e in real:
        e["midi"] += shift
    c = curves(x, sr, low + shift, high + shift)
    off = np.abs(fold(c, real))
    kept = []
    for i, ph in enumerate(phrases(notes)):
        kept.append(dict(set="gtsinger", lang=lang, singer=singer, song=singer + "/" + song.lower(), take=str(path.parent.relative_to(GTS)), tech=tech if "Control" not in group else "Plain", file=path.stem, index=i, notes=ph, wrong=float(np.mean(off > 1.0)), **c))
    return kept


def heard(track):
    """vocadito: the notes are what an annotator heard, so there is no lateness."""
    singer = {r.split(",")[0]: r.split(",")[1] for r in (VOCADITO / "vocadito_metadata.csv").read_text().split("\n")[1:] if r}[str(track)]
    x, sr = sf.read(VOCADITO / f"Audio/vocadito_{track}.wav")
    x = x if x.ndim == 1 else x.mean(1)
    rows = np.loadtxt(VOCADITO / f"Annotations/Notes/vocadito_{track}_notesA1.csv", delimiter=",", ndmin=2)
    m = 69 + 12 * np.log2(rows[:, 1] / 440)
    # Written pitch is the nearest step of the singer's own tuning.
    turn = np.angle(np.exp(2j * np.pi * m).mean()) / (2 * np.pi)
    c = curves(x, sr, m.min(), m.max())
    out, run = [], []
    for (a, _, d), p in zip(rows, m):
        e = dict(midi=float(np.round(p - turn) + turn), due=a, long=d, on=a, lips=a, off=a + d, how=None)
        if run and a - run[-1]["off"] > 0.18:
            out.append(run)
            run = []
        run.append(e)
    out.append(run)
    return [dict(set="vocadito", lang="", singer="vocadito-" + singer, song=f"vocadito-{track}", take=f"vocadito-{track}", tech="Plain", file=str(track), index=i, notes=r, wrong=0.0, **c) for i, r in enumerate(out)]


def private(name):
    """The owner's references. Statistics only; the notes come from the private charts."""
    beat, start = dict(feels=(60 / 145, 0.1), paper=(60 / 133, None), war=(60 / 110, None))[name]
    rows = []
    if name == "feels":
        from tools.benchmarks.feels_voice_score import score

        for r in score():
            on = list(r.beats) + [r.end]
            rows.append([(on[i], on[i], on[i + 1], manner([p for p in s.split()[: next(k for k, q in enumerate(s.split()) if vowel(q))]], ""), r.pitch[i]) for i, s in enumerate(r.syllables)])
    else:
        if name == "paper":
            from tools.benchmarks.paper_voice_score import VERSE

            lines = [p.lyric for p in VERSE]
        else:
            lines = [t[2] for t in runpy.run_path(str(ROOT / "lab/bench/war_voice/score.py"))["takes"] if t[0][0] in "vcb" and t[0][1].isdigit()]
        for text in lines:
            tok = text.split()
            t, ph = [float(v) for v in tok[::2]], tok[1::2]
            row = []
            for i, p in enumerate(ph):
                if not vowel(p):
                    continue
                j = i
                while j and not vowel(ph[j - 1]) and ph[j - 1] not in ("AP", "SP"):
                    j -= 1
                row.append((t[i], t[j], t[i + 1], manner(ph[j:i], ""), None))
            rows.append([(a, l, (row[k + 1][0] if k + 1 < len(row) else b), h, p) for k, (a, l, b, h, p) in enumerate(row)])
    info = sf.info(ROOT / f"lab/isolate/{name}-voice.wav")
    out = []
    phase = []
    for index, row in enumerate(rows):
        t0 = max(0, row[0][1] - 0.6)
        x, sr = sf.read(info.name, start=int(t0 * info.samplerate), stop=int((row[-1][2] + 0.6) * info.samplerate))
        x = x.mean(1)
        c = curves(x, sr, *((61, 61) if name == "feels" else (54, 54)))
        notes = []
        for a, l, b, h, p in row:
            v = c["midi"][int((a - t0) / HOP) : int((b - t0) / HOP)]
            v = v[~np.isnan(v)]
            if len(v) < 6:
                continue
            v = np.sort(v)
            p = p if p is not None else round(float(np.median(v)))
            notes.append(dict(midi=p, due=a, long=b - a, on=a - t0, lips=l - t0, off=b - t0, how=h))
        if len(notes) < 2:
            continue
        phase += [e["due"] for e in notes]
        for e in notes:
            v = c["midi"][int(e["on"] / HOP) : int(e["off"] / HOP)]
            heard_at = float(np.nanmedian(v))
            # The private charts round a turn to one note. The voice says which.
            if 1.2 < abs(heard_at - e["midi"]) < 4:
                e["midi"] = round(heard_at)
        d = fold(c, notes)
        shift = 12 * round(float(np.median(d)) / 12)
        for e in notes:
            e["midi"] += shift
        out.append(dict(set="private", lang="English", singer=name, song=name, take=name, tech="Plain", file=name, index=index, notes=notes, wrong=float(np.mean(np.abs(d - shift) > 1.0)), t0=t0, **c))
    # The page has sixteenths. Where the grid sits is found from the voice itself, which hides any constant lag.
    step = beat / 4
    turn = np.angle(np.exp(2j * np.pi * np.array(phase) / step).mean()) / (2 * np.pi) * step
    for r in out:
        due = [turn + step * round((e["due"] - turn) / step) for e in r["notes"]]
        for i, e in enumerate(r["notes"]):
            e["due"] = due[i] - r["t0"]
        for e, f in zip(r["notes"], r["notes"][1:]):
            e["long"] = max(step, f["due"] - e["due"])
        r["notes"][-1]["long"] = max(step, step * round((r["notes"][-1]["off"] - r["notes"][-1]["due"]) / step))
    return out


def job(a):
    try:
        return {"g": one, "v": heard, "p": private}[a[0]](a[1])
    except Exception as err:  # one bad file is named, not fatal
        return [f"{a[1]}: {type(err).__name__} {err}"]


def main():
    jobs = [("p", n) for n in ("feels", "paper", "war")] + [("v", i) for i in range(1, 41)]
    jobs += [("g", str(p)) for p in sorted(GTS.rglob("*.json"))]
    rows, bad = [], []
    with ProcessPoolExecutor(4) as pool:
        for got in pool.map(job, jobs, chunksize=8):
            for r in got:
                (bad if isinstance(r, str) else rows).append(r)
    (LAB / "corpus.pkl").write_bytes(pickle.dumps(rows))
    count = defaultdict(lambda: [0, 0])
    for r in rows:
        count[r["singer"]][0] += 1
        count[r["singer"]][1] += len(r["notes"])
    print(len(rows), "phrases;", len(bad), "unreadable", bad[:3])
    print({k: tuple(v) for k, v in count.items() if not k.startswith("vocadito")}, "vocadito", sum(v[1] for k, v in count.items() if k.startswith("vocadito")))


if __name__ == "__main__":
    main()
