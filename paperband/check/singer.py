"""How a singer he loves puts notes against the beat. Runs in .venv-ears after paperband split; use paperband singer NAME BPM.
Compare with what paperband score prints for the new tune. These are symptoms to look at, not targets to hit."""
import sys

import librosa
import numpy as np

from .. import SONG

d, bpm = SONG / "private" / sys.argv[1], float(sys.argv[2])
SR, HOP, beat = 22050, 256, 60 / bpm
v, _ = librosa.load(d / "vocals.wav", sr=SR)
k, _ = librosa.load(d / "drums.wav", sr=SR)
hit = librosa.onset.onset_strength(y=k, sr=SR, hop_length=HOP, fmax=150)
t = np.arange(len(hit)) * HOP / SR
_, phase, b = max(((hit * (np.abs(((t - p) / q + .5) % 1 - .5) < .05)).sum(), p, q) for q in np.linspace(beat * .995, beat * 1.005, 21) for p in np.arange(0, beat, .01))
f0, on, _ = librosa.pyin(v, fmin=90, fmax=700, sr=SR, hop_length=HOP * 2, frame_length=1024)
rms = librosa.feature.rms(y=v, frame_length=1024, hop_length=HOP)[0]
o = librosa.onset.onset_detect(onset_envelope=librosa.onset.onset_strength(y=v, sr=SR, hop_length=HOP), sr=SR, hop_length=HOP, delta=.08, wait=6) * HOP / SR
loud = np.array([rms[int(x * SR / HOP): int((x + .15) * SR / HOP) + 1].max() for x in o])
o = o[loud > .25 * np.percentile(loud, 90)]
sings = np.r_[0, rms > .12 * np.percentile(rms, 95), 0].astype(int)
edge = np.flatnonzero(np.diff(sings)) * HOP / SR
breaths = []
for a, z in zip(edge[::2], edge[1::2]):  # a gap under a third of a second is a consonant, not a breath
    if breaths and a - breaths[-1][1] < .33:
        breaths[-1][1] = z
    else:
        breaths.append([a, z])
breaths = [(a, z, o[(o > a - .05) & (o < z)]) for a, z in breaths if z - a > .3]
long_ = np.concatenate([np.diff(np.append(q, z)) for _, z, q in breaths if len(q)])
when = np.concatenate([q for *_, q in breaths if len(q)])
n, inside = len(when), sum(z - a for a, z, _ in breaths)
held = long_ > .42
off = ((when - phase) / b + .5) % 1 - .5
print(f"{len(breaths)} breaths, notes in each {[len(q) for *_, q in breaths]}")
print(f"{n / inside:.1f} notes a second inside a breath, {100 * np.mean(long_ < .2):.0f}% under a fifth of a second")
print(f"long notes that start on a beat: {100 * np.mean(np.abs(off[held]) < .12):.0f}% of {held.sum()}; early by up to half a beat: {100 * np.mean((off[held] < -.12)):.0f}%")
m = 69 + 12 * np.log2(f0[np.isfinite(f0)] / 440)
print(f"range used most: midi {np.percentile(m, 5):.0f} to {np.percentile(m, 95):.0f}, middle {np.median(m):.0f}")
