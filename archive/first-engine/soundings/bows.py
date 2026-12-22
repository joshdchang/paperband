"""Quiet section writing. One line per desk, breath marked by rests in the score."""

import numpy as np
from functools import lru_cache
import soundfile as sf
from . import SR, ASSETS
from .dsp import put, render_voice, band, room, trim, strongest
from .score import note

BANK = {
    "cello": ("vc", (43, 47, 50, 53, 57, 60, 64, 67)),
    "violins": ("vn", (62, 66, 69, 72, 76, 79)),
}


@lru_cache(maxsize=16)
def take(group, p):
    x, s = sf.read(ASSETS / "bows" / f"{group}{p}.flac", dtype="float32")
    if s != SR:
        raise ValueError("Invalid string sample rate")
    return x


def render(song, at, frames):
    out = np.zeros((frames, 2), "f")
    if not song.get("strings"):
        return out
    for group, part in song["strings"].items():
        code, options = BANK[group]
        last = -999
        for i, (q, pitch, beats, gain) in enumerate(part):
            p = note(pitch)
            # As the bow changes direction there is an overlap, with no second hard onset.
            connected = abs(q - last) < 0.25
            attack = 0.38 if not connected else 0.164
            duration = at(q + beats) - at(q) + 0.388
            target = round(SR * duration)
            source = min(options, key=lambda n: abs(n - p))
            raw = take(code, source)
            mix = -0.53 if group == "cello" else 0.59
            speed = 2 ** ((p - source) / 12.0)
            j = round(SR * (0.346 + (i % 3) * 0.173)) if connected else 0
            start = min(max(0, len(raw) - int(target * speed) - 2), j)
            # Calibrate each draw from the string, retain change of pressure between beats.
            pressure = (
                [0.71, 0.91, 1.04, 0.93, 0.82, 0.95, 1.07, 0.83, 0.69]
                if i % 2 == 0
                else [0.51, 0.77, 0.93, 1.03, 1.19, 1.21, 1.06, 0.97, 0.76]
            )
            knots = np.column_stack((np.full(9, speed), pressure))
            x = render_voice(raw, knots, (target + 7) // 8, target, start)
            x = trim(x, attack, min(0.45, duration * 0.52))
            put(
                out,
                x / max(strongest(x, 0.355), 0.005),
                at(q) - attack * 0.58,
                gain,
                mix,
            )
            last = q + beats
    out = band(out, 126, 4120)
    return 0.82 * out + 0.67 * room(out, 2.45, 1.35, 6550)
