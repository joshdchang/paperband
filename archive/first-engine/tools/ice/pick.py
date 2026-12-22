"""Fit on other music offline. Rendering requires only the pooled coefficients."""

import argparse
import json
from pathlib import Path
import numpy as np
import soundfile as sf
import soxr
from soundings.plectrum import Decay, SettledDecay, energy, find, inputs, response
from .score import ROOT, DIR, LAB, SR

MODEL = Path(__file__).with_name("decay.npz")


def passages(path, windows):
    rows = []
    with sf.SoundFile(path) as f:
        for a, b in windows:
            f.seek(round(f.samplerate * a))
            v = f.read(round((b - a) * f.samplerate), dtype="float32")
            e = energy(soxr.resample(v, f.samplerate, SR))
            p = find(e)
            rows.append((inputs(e, p), response(e, p)))
    return tuple(np.vstack(t) for t in zip(*rows))


def learn():
    dataset = {
        "war": passages(ROOT / "lab/isolate/war-music.wav", [(0.14, 50.5), (141, 153)]),
        "paper": passages(
            ROOT / "lab/isolate/paper-music.wav", [(9.35, 53), (117, 133)]
        ),
        "keep": passages(LAB / "keep.mp3", [(2.14, 15.66)]),
    }
    extra = passages(LAB / "past.mp3", [(0.0, 4.99)])
    report = {}
    for song in dataset:
        train = [v for k, v in dataset.items() if k != song]
        x0, y0 = (np.vstack(t) for t in zip(*train))
        model = Decay.learn(x0, y0)
        early = Decay.learn(x0[:, :8], y0)
        pooled = SettledDecay.learn(x0, y0)

        def simple(x):
            # A fairer alternative also sees 64 ms, but applies the same
            # median falloff to every measured stroke from then on.
            return pooled.predict(x)

        x, y = dataset[song]
        error = abs(model.predict(x) - y)
        short = abs(early.predict(x[:, :8]) - y)
        fixed = abs(model.base - y)

        def stats(err):
            return dict(
                all_db=round(float(err.mean()), 3),
                bright_db=round(float(err[:, 2::3].mean()), 3),
            )

        report[song] = dict(
            contacts=len(x),
            fixed=stats(fixed),
            early_24ms=stats(short),
            simple_64ms=stats(abs(simple(x) - y)),
            full_64ms=stats(error),
        )
        # Keep the two-song fit. The third passage is a check only.
        if song == "keep":
            np.savez(MODEL, tail=pooled.tail)
            a, b = extra
            report["past"] = dict(
                contacts=len(a),
                fixed=stats(abs(model.base - b)),
                early_24ms=stats(abs(early.predict(a[:, :8]) - b)),
                simple_64ms=stats(abs(simple(a) - b)),
                full_64ms=stats(abs(model.predict(a) - b)),
            )
    print(report)
    (LAB / "decay-check.json").write_text(json.dumps(report, indent=2) + "\n")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--fit", action="store_true")
    if a.parse_args().fit:
        learn()
    with np.load(MODEL) as arc:
        obj = SettledDecay(arc["tail"])
    x = np.load(DIR / "maple.npy")
    y = obj.render(x)
    print(
        "contacts",
        len(find(energy(x))),
        "difference relative dB",
        20 * np.log10((y - x).std() / x.std()),
    )
    assert np.isfinite(y).all()
    np.save(DIR / "picked.npy", y)


if __name__ == "__main__":
    main()
