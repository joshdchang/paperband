"""One loved hook over its band, with the tune carried by different pretty things."""

import json
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import pyloudnorm
from soundings.dsp import db, limit, trim
from .engine import guitar, guide, air, notes, SR
from .songs2 import reference
from . import carry

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/ladder"
DOWNBEAT = 28.28


def clip(path, start, n):
    x, sr = sf.read(path, dtype="float32", start=round(start * 48000), frames=n)
    assert sr == 48000
    return x


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sk = reference()
    n = round((sk.at(len(sk.bars) - sk.lead) + 1.6) * SR)
    start = DOWNBEAT - sk.at(0)
    phrases, cur = [], []
    for e in notes(sk):
        if e is None:
            phrases.append(cur)
            cur = []
        else:
            cur.append((e[0], e[1], e[2], True))
    keep = (phrases[0][0][0] - 0.08, phrases[-1][-1][0] + phrases[-1][-1][2] + 0.12)
    hers = carry.measured(ROOT / "lab/isolate/feels-voice.wav", start, n, keep)
    g = guitar(sk, n)
    bandmix = clip(ROOT / "lab/bench/feels-band.wav", start, n)
    bandmix *= db(-19 - 20 * np.log10(np.sqrt(np.mean(bandmix**2)) + 1e-9))
    g *= db(-21 - 20 * np.log10(np.sqrt(np.mean(g**2)) + 1e-9))
    low = carry.below(hers, 66)
    # The hums stay as they were in version 6 so that only the guitar part is being judged.
    hums = carry.pair(hers) * db(1) + carry.hum(low, 4) * db(-5)
    hot = carry.swell(hers, 1.0, tame=True)
    forms = [
        ("harmony-pair-edge", "Version 6, as before", "Still the mark to beat.", None),
        ("bold-crowd", "A room of people humming", "Nine people instead of two. Nobody is quite together or quite in tune, and some take the octave below.", bandmix + carry.crowd(hers) * db(1) + hot * db(-7)),
        ("bold-whale", "Something large, far off", "Under the hums, an octave down and slow to turn, with a call that rises when each phrase ends.", bandmix + hums + carry.whale(hers) * db(1)),
        ("bold-band-sings", "The band sings it", "No added instrument. The band's own sound is filtered so that only what falls on the tune gets through, and laid under the hums.", bandmix + hums * db(-1) + carry.sung_by(bandmix, hers) * db(-1)),
        ("bold-reeds", "Pump organ", "Three reeds slightly out of tune with each other and one an octave down, on bellows that sag and catch up.", bandmix + hums + carry.reeds(hers) * db(-3)),
        ("bold-wake", "A wake behind the tune", "Slivers of the notes just sung, scattered late behind them, some backwards, some an octave up.", bandmix + hums + hot * db(-5) + carry.wake(hums + hot * db(-4), hers) * db(-6)),
        ("bold-feedback", "Leaning into the amp", "When a note is held, a high overtone catches and grows, the way a guitar does when you stand close to the speaker.", bandmix + hums + hot * db(-5) + carry.feedback(hers) * db(-6)),
    ]
    meta = []
    for slug, title, idea, y in forms:
        meta.append(dict(slug=slug, title=title, idea=idea, lines=[], chords=[], capo=0))
        if y is None:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / (slug + ".wav")), "-b:a", "192k", str(OUT / (slug + ".mp3"))], check=True)
            continue
        y = y + air(n, np.random.default_rng(4))
        y = trim(limit(y, -1.5, 0.004, 0.09), 0.15, 1.0)
        loud = pyloudnorm.Meter(SR).integrated_loudness(y.astype(float))
        y = limit(y * db(-17.5 - loud), -1.2, 0.004, 0.09)
        sf.write(OUT / (slug + ".wav"), y, SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / (slug + ".wav")), "-b:a", "192k", str(OUT / (slug + ".mp3"))], check=True)
        print(slug, round(float(loud), 1), round(float(np.abs(y).max()), 2), flush=True)
    (OUT / "bold.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    main()
