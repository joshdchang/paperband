"""20 s test: G C Em D at 100 BPM, a near-empty first half and a wide second half.

    python -m tools.band.demo      -> build/band/demo.wav and build/band/demo-<stem>.wav
"""

import numpy as np
import soundfile as sf

from soundings import dsp

from . import feel, keys, kit
from .bank import BANK, SR, db

OUT = BANK.parents[1] / "build" / "band"
BPM, SECONDS = 100, 20.0
BEAT = 60 / BPM
BAR = 4 * BEAT
CHORDS = [  # bass, piano, pad
    (31, (55, 59, 62, 67), (43, 55, 62, 71)),
    (36, (55, 60, 64, 67), (48, 55, 64, 72)),
    (28, (55, 59, 64, 67), (40, 55, 64, 71)),
    (38, (57, 62, 66, 69), (50, 57, 66, 74)),
]


def score():
    drums, bass, sub, piano, pad, strings = [], [], [], [], [], []
    rng = np.random.default_rng(5)
    for bar in range(8):
        t, wide = bar * BAR, bar >= 4
        low, hand, wash = CHORDS[bar % 4]
        beat = lambda b: t + b * BEAT  # noqa: E731, B023
        if bar >= 2:
            drums += [(beat(0), "kick_soft", 0.8), (beat(2.5), "kick_soft", 0.6)]
            drums += [(beat(b), "snare_low" if wide else "rim", 0.75 if wide else 0.5) for b in (1, 3)]
        if wide:
            drums += [(beat(0), "kick", 0.55), (beat(2.5), "kick", 0.45), (beat(3), "clap_group", 0.45)]
            drums += [(beat(b / 2), "hat", 0.55 if b % 2 == 0 else 0.38) for b in range(7)] + [(beat(3.5), "hat_open", 0.4)]
            drums += [(beat(b / 4), "shaker" if b % 2 == 0 else "shaker_up", 0.45) for b in range(16)]
            strings += [(t, m + 12, BAR, 0.35) for m in wash[2:]]
        elif bar >= 2:
            drums += [(beat(b), "hat", 0.35) for b in range(4)]
        if bar >= 2:
            sub.append((t, low, 2.4 * BEAT, 0.6 if wide else 0.45))
            bass += [(t, low, 2.3 * BEAT, 0.6), (beat(2.5), low, 0.9 * BEAT, 0.5), (beat(3.5), low + 7, 0.45 * BEAT, 0.42)]
        for k, m in enumerate(hand):
            piano.append((max(0, t + k * 0.012 + rng.normal(0, 0.004)), m, BAR * 0.97, 0.42 + 0.05 * (k == 3) + 0.12 * wide + rng.normal(0, 0.03)))
            if wide:
                piano.append((beat(2) + k * 0.01 + rng.normal(0, 0.004), m, BAR * 0.47, 0.42 + rng.normal(0, 0.03)))
        if bar >= 1:
            pad += [(t, m, BAR * 1.02, 0.5 if wide else 0.3) for m in wash]
    return feel.humanize(drums, BPM, seed=2), {"bass_electric": bass, "sub_synth": sub, "piano_soft": piano, "pad": pad, "strings": strings}


LEVEL = {"kick": -1, "snare": -5, "rim": -3, "clap": -5, "hat": -1, "shaker": -3, "bass_electric": -2, "sub_synth": 2, "piano_soft": -2, "pad": -4, "strings": -5}
SEND = {"snare": -14, "rim": -14, "clap": -10, "piano_soft": -13, "pad": -10, "strings": -8, "hat": -22, "shaker": -20}


def render():
    drums, parts = score()
    stems = kit.play(drums, SECONDS, seed=1)
    stems |= {name: keys.play(name, notes, SECONDS, seed=1) for name, notes in parts.items()}
    out = {}
    for name, y in stems.items():
        y = y * np.float32(db(LEVEL[name]))
        if name in SEND:  # the project's own room, sent per stem so stems still add up to the mix
            y = y + dsp.room(np.ascontiguousarray(y), rt=1.3, size=0.7) * np.float32(db(SEND[name]))
        out[name] = y
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stems = render()
    mix = sum(stems.values())
    gain = db(-1.0) / max(np.abs(mix).max(), 1e-9)
    print("| stem | peak dBFS | RMS dBFS | loudest 0.4 s RMS |\n| --- | ---: | ---: | ---: |")
    for name, y in [*stems.items(), ("demo", mix)]:
        y = (y * np.float32(gain)).astype("f")
        path = OUT / ("demo.wav" if name == "demo" else f"demo-{name}.wav")
        sf.write(path, y, SR, subtype="PCM_24")
        print(f"| {name} | {20 * np.log10(np.abs(y).max() + 1e-9):.1f} | {20 * np.log10(dsp.rms(y) + 1e-9):.1f} | {20 * np.log10(dsp.strongest(y, 0.4) + 1e-9):.1f} |")


if __name__ == "__main__":
    main()
