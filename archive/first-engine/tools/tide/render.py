"""Render a clean session. Every source starts as numbers in the score or the seed."""

import json
import subprocess
import sys
import numpy as np
import soundfile as sf
from .model import (
    SR,
    N,
    OUT,
    at,
    score_data,
    db,
    level,
    trim,
    zeros,
    put,
    limit,
    finish,
)
from .player import play
from .pulse import drums, bottom, membrane
from .air import bend, arrangement, current
from .answer import lead, windows, answer, headroom, highlights
from .mix import assemble, load
from .lines import cues

DEST = OUT / "All-the-Birds-Go-White"


def synthesize():
    for key, fn in [
        ("oak", lambda: play(N)),
        ("left", lambda: play(N, True)),
        ("right", lambda: play(N, True, True)),
        ("air", current),
        ("bend", bend),
        ("mist", arrangement),
        ("drums", drums),
        ("bass", bottom),
        ("keys", windows),
        ("answer", answer),
        ("guide", lead),
        ("high", headroom),
        ("highlights", highlights),
    ]:
        x = fn()
        if not np.isfinite(x).all() or x.shape != (N, 2):
            raise ValueError(key)
        np.save(OUT / (key + ".npy"), x)
        print(key, x.shape, flush=True)


def audio(folder, name, x, rate=256, wav=False):
    f = folder / (name + ".wav")
    if not np.isfinite(x).all() or np.max(abs(x)) >= 1:
        raise ValueError(name)
    with sf.SoundFile(f, "w", samplerate=SR, channels=2, subtype="PCM_24") as h:
        h.title = name.replace("-", " ")
        h.artist = "Soundings"
        h.comment = "Original instrumental. Rendered from the score with a physical model and procedural synthesis."
        h.write(x)
    out = f.with_suffix(".mp3")
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(f),
            "-map_metadata",
            "0",
            "-c:a",
            "libmp3lame",
            "-b:a",
            str(rate) + "k",
            "-y",
            str(out),
        ],
        timeout=90,
        check=True,
    )
    if sf.info(out).frames != len(x):
        raise ValueError("MP3 timing")
    if not wav:
        f.unlink()
    return out


def tap():
    v = zeros(round(SR * 0.119))
    put(v, membrane(np.random.default_rng(411), "wood")[: len(v)], 0, -15)
    return trim(v, 0.001, 0.017)


def rehearsal(g):
    # An entirely silent answer. The singer gets a full breath after the cue.
    lines = cues()
    a = lines[7]["notes"][0][0]
    b = lines[9]["notes"][-1][1]
    line = trim(g[round((a - 0.055) * SR) : round((b + 0.235) * SR)], 0.032, 0.146)
    line *= db(-16.74 - level(line))
    click = tap()
    step = 60 / 106
    example = 0.25
    count = example + len(line) / SR + 0.22
    first = count + 4 * step
    end = first + (b - a) + 1.37
    phrase = zeros(round(end * SR))
    put(phrase, line, example)
    for i in range(4):
        put(phrase, click, count + i * step, 1.6 if not i else 0)
    audio(DEST, "Sing-back", limit(np.concatenate([phrase, phrase]), -1.9), 192)
    print("Answer windows", first, end, first + end, 2 * end)
    (OUT / "timings.json").write_text(json.dumps(dict(first=first, end=end)))


def stems(parts, guide):
    stem = OUT / "studio"
    stem.mkdir(exist_ok=True)
    peak = max(
        np.max(abs(y))
        for y in [
            *parts.values(),
            guide,
            sum(parts.values()) + guide,
            sum(parts.values()),
        ]
    )
    gain = db(-5.75) / peak
    check = zeros()
    for i, (k, x) in enumerate([*parts.items(), ("melody", guide)], 1):
        f = stem / f"{i:02d} {k}.flac"
        sf.write(f, x * gain, SR, subtype="PCM_24")
        y, r = sf.read(f, dtype="float32")
        if r != SR or np.max(abs(y - x * gain)) > 1.2e-7:
            raise ValueError(f)
        if k != "melody":
            check += y
    if np.max(abs(check - sum(parts.values()) * gain)) > 1.6e-6:
        raise ValueError("Stem alignment")
    (stem / "Song.json").write_text(
        json.dumps(
            dict(
                title=score_data["title"],
                sample_rate=SR,
                samples=N,
                bpm=106,
                stem_gain=float(gain),
                lyrics=cues(),
                bars=[
                    dict(chord=b["chord"], beat=4 * i, start=at(4 * i))
                    for i, b in enumerate(score_data["bars"])
                ],
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


def main():
    DEST.mkdir(exist_ok=True)
    if "--mix-only" not in sys.argv:
        synthesize()
    parts, g = assemble()
    np.save(OUT / "cue.npy", g)
    rehearsal(g)
    guide = g + 0.89 * load("highlights", N)
    y = sum(parts.values())
    for k, signal in [("Instrumental", y), ("Melody", y + guide)]:
        print("Rendering", k, flush=True)
        m = finish(signal, -14.16)
        audio(DEST, k, m, 320, True)
        print("dB", k, level(m), float(np.max(abs(m))), flush=True)
    stems(parts, guide)


if __name__ == "__main__":
    main()
