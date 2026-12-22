"""The loved hook in the chosen sound, with phrasing from different sources."""

import json
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import pyloudnorm
from soundings.dsp import db, limit, trim
from . import carry, ladder, phrase, page
from .engine import notes, air, SR
from .songs2 import reference, REFERENCE

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/phrasing3"


def marked(phrases):
    """The hook with each note's beginning marked the way its words would mark it.

    The sketch of this hook carries no lyric, so the kind of consonant on each
    note is read from how long the singer leaves between notes. A new song gets
    the same marks from its words.
    """
    out = []
    for ph, r in zip(phrases, REFERENCE.split("\n")):
        cells = [[float(c.split()[0]), float(c.split()[1])] for c in r.split("|")]
        new = []
        for j, (t, p, d, _) in enumerate(ph):
            gap = cells[j][0] - cells[j - 1][1] if j else 0
            kind = True if j == 0 else "hiss" if gap > 0.095 else "hard" if gap > 0.055 else "stop" if gap > 0.025 else "soft" if p == ph[j - 1][1] else "slur"
            new.append((t, p, cells[j][1] - cells[j][0] if j + 1 == len(ph) else d, kind))
        out.append(new)
    return out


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
    band_ = ladder.clip(ROOT / "lab/bench/feels-band.wav", start, n)
    band_ *= db(-19 - 20 * np.log10(np.sqrt(np.mean(band_**2)) + 1e-9))
    forms = [
        ("singer", "Phrased like the real singer", "The mark to beat.", carry.measured(ROOT / "lab/isolate/feels-voice.wav", start, n, keep)),
        ("rules", "The rules you gave 4", "Unchanged, for comparison.", carry.written(phrases, n)),
        ("new", "Rewritten rules", "Quick, clean moves between notes, no scooping, almost no vibrato, held notes that are hit and let go, phrases that start strong and end soft, and the words cutting the line up.", phrase.written(marked(phrases), n, 1)),
        ("new-2", "Rewritten rules, another take", "The same rules making different small choices.", phrase.written(marked(phrases), n, 2)),
        ("new-plain", "Rewritten rules, not told the words", "As the first take, but every note begins the same soft way. This shows how much the words matter.", phrase.written(phrases, n, 1)),
    ]
    meta = []
    for slug, title, idea, line in forms:
        off = [100 * (np.median(line.pitch[int((t + 0.35 * d) * SR) : int((t + 0.9 * d) * SR)]) - p) for ph in phrases for t, p, d, _ in ph if d > 0.12]
        y = band_ + carry.duet(line, 66) + air(n, np.random.default_rng(4))
        y = trim(limit(y, -1.5, 0.004, 0.09), 0.15, 1.0)
        y = limit(y * db(-17.5 - pyloudnorm.Meter(SR).integrated_loudness(y.astype(float))), -1.2, 0.004, 0.09)
        sf.write(OUT / (slug + ".wav"), y, SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / (slug + ".wav")), "-b:a", "192k", str(OUT / (slug + ".mp3"))], check=True)
        meta.append(dict(slug=slug, title=title, idea=idea, lines=[], chords=[], capo=0))
        print("%-18s off the note, cents: %.0f to %.0f (10th to 90th), effort sd %.2f" % (slug, *np.percentile(off, [10, 90]), np.std(line.effort[line.effort > 0.1])), flush=True)
    (OUT / "phrasing3.json").write_text(json.dumps(meta))
    page.write("phrasing-3.html", "Phrasing, hand-written", "soundings-phrasing-3", "I measured the real singer note by note on this hook and on three whole songs, then rewrote the rules by hand from what she does. Nothing here is copied from her except in the first clip. All five use your chosen sound, now with the fuller colour and others joining.", meta, "", "build/phrasing3")

if __name__ == "__main__":
    main()
