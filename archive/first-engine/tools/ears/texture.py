"""Texture measures on matched 5 s windows (real take vs our render, same moment).

    .venv-ears/bin/python -m tools.ears.texture

percussive_share  energy share of the HPSS percussive part (attacks, noise), dB
flatness_hi       median spectral flatness 2-10 kHz (1 = noise, 0 = pure tones)
flux_sustain      median frame-to-frame spectral change between attacks (dB)
partial_jitter    median frame-to-frame level change of the 8 strongest bins (dB)
contrast          median spectral contrast (peak-to-valley, 6 bands), dB
"""

import numpy as np
import librosa
from . import LAB
from . import clips as C
from .collect import windows_for, damage_stems


def feats(w):
    S = np.abs(librosa.stft(w, n_fft=2048, hop_length=512))
    H, P = librosa.decompose.hpss(S)
    perc = 10 * np.log10((P**2).sum() / ((H**2).sum() + (P**2).sum()))
    fr = librosa.fft_frequencies(sr=C.SR, n_fft=2048)
    band = (fr > 2000) & (fr < 10000)
    flat = np.median(librosa.feature.spectral_flatness(S=S[band]))
    L = 20 * np.log10(S + 1e-7)
    on = librosa.onset.onset_strength(S=L, sr=C.SR)
    quiet = on < np.percentile(on, 40)
    d = np.abs(np.diff(L, axis=1))
    flux = np.median(d[:, quiet[1:]].mean(0)) if quiet[1:].any() else np.nan
    top = np.argsort(S.mean(1))[-8:]
    jit = np.median(np.abs(np.diff(L[top], axis=1))[:, quiet[1:]]) if quiet[1:].any() else np.nan
    con = np.median(librosa.feature.spectral_contrast(S=S, sr=C.SR))
    return dict(percussive_share=perc, flatness_hi=flat, flux_sustain=flux, partial_jitter=jit, contrast=con)


def main(variants=("base", "dry", "soft_attack")):
    rows = {v: [] for v in ("real",) + tuple(variants)}
    for stem, player, kind in damage_stems():
        a = windows_for(stem)[0]
        n = int(C.WIN * C.SR)
        rows["real"].append(feats(C.gs_real(stem)[a : a + n]))
        for v in variants:
            y = C.gs_render(stem, v)
            if y is not None:
                rows[v].append(feats(y[a : a + n]))
    keys = list(rows["real"][0])
    print(f"{'measure':18s} " + " ".join(f"{k:>12s}" for k in rows))
    for k in keys:
        print(f"{k:18s} " + " ".join(f"{np.nanmedian([r[k] for r in v]) if v else np.nan:12.3f}" for v in rows.values()))
    np.save(LAB / "texture.npy", np.array(rows, dtype=object))


if __name__ == "__main__":
    main()
