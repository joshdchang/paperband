"""Soft, then belted: does the hum change colour the way a singer does?"""

import json
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import pyloudnorm
from soundings.dsp import db, limit, trim
from . import carry, ladder
from .engine import notes, air, SR
from .songs2 import reference

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/belt"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sk = reference()
    n = round((sk.at(len(sk.bars) - sk.lead) + 1.6) * SR)
    start = ladder.DOWNBEAT - sk.at(0)
    phrases, cur = [], []
    for e in notes(sk):
        if e is None:
            phrases.append(cur)
            cur = []
        else:
            cur.append((e[0], e[1], e[2], True))
    keep = (phrases[0][0][0] - 0.08, phrases[-1][-1][0] + phrases[-1][-1][2] + 0.12)
    hers = carry.measured(ROOT / "lab/isolate/feels-voice.wav", start, n, keep)
    # Quiet at first and let go by the end, rising the whole way with no step.
    t = np.arange(n) / SR
    rise = np.interp(t, [0, phrases[0][0][0], phrases[3][0][0], n / SR], [0.5, 0.5, 1.1, 1.1])
    line = carry.Line(hers.pitch, np.clip(hers.effort * rise, 0, 1.3), hers.closed, hers.open, hers.starts)
    enter = np.interp(t, [0, phrases[1][0][0], phrases[3][0][0], n / SR], [0, 0, 1, 1]) ** 1.5
    late = carry.Line(line.pitch, line.effort * enter, line.closed, line.open, line.starts)
    band_ = ladder.clip(ROOT / "lab/bench/feels-band.wav", start, n)
    band_ *= db(-19 - 20 * np.log10(np.sqrt(np.mean(band_**2)) + 1e-9))
    under = carry.swell(line, 0.45, bite=0.0) * db(-4)

    def joined(colour):
        return carry.hum(line, colour=colour) * db(2) + carry.hum(carry.shifted(late, 0.018, 0.07), 4, colour) * db(-2) + carry.hum(carry.below(late, 66), 5, colour) * db(-4)

    forms = [
        ("one-colour", "One colour", "The plain hum, quiet at first and let go by the end. Only its volume changes. You gave the earlier cut of this 3.", carry.hum(line) * db(2)),
        ("gentle", "A gentle change of colour", "Darker and airier while it is quiet, a little brighter and fuller by the end. It moves slowly, with no grit.", carry.hum(line, colour=0.5) * db(2)),
        ("fuller", "A fuller change of colour", "The same idea taken twice as far, still slow and still clean.", carry.hum(line, colour=1.0) * db(2)),
        ("gentle-joined", "Gentle, with others joining", "The gentle version, with a second voice and a harmony below fading in over the middle instead of arriving at once.", joined(0.5)),
        ("fuller-joined", "Fuller, with others joining", "The fuller version, with the same slow arrival.", joined(1.0)),
    ]
    meta = []
    for slug, title, idea, voice in forms:
        y = band_ + voice + under + air(n, np.random.default_rng(4))
        y = trim(limit(y, -1.5, 0.004, 0.09), 0.15, 1.0)
        y = limit(y * db(-17.5 - pyloudnorm.Meter(SR).integrated_loudness(y.astype(float))), -1.2, 0.004, 0.09)
        sf.write(OUT / (slug + ".wav"), y, SR, subtype="PCM_24")
        sf.write(OUT / (slug + "-voice.wav"), voice, SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / (slug + ".wav")), "-b:a", "192k", str(OUT / (slug + ".mp3"))], check=True)
        meta.append(dict(slug=slug, title=title, idea=idea, lines=[], chords=[], capo=0))
        print(slug, flush=True)
    (OUT / "belt.json").write_text(json.dumps(meta))
    from . import page

    page.write("soft-to-belted.html", "Soft, then belted", "soundings-belt-2", "Second try. The last one moved too fast and too far and sounded like a voice cracking. Here the hook rises steadily from quiet to let go, and the colour follows slowly. The first clip only gets louder.", meta, "", "build/belt")


if __name__ == "__main__":
    main()
