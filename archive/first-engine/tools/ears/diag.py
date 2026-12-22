"""Interpretable measurements, real take vs our render of the same score.

Because the render plays GuitarSet's own annotated notes at the same times, each
measurement is paired: the same note, string, strum and moment in both.

    .venv-ears/bin/python -m tools.ears.diag [--variant base] [--every 1]

writes lab/ears/diag-<variant>.npz and prints a ranked table of paired effects.
"""

import argparse
import json
import numpy as np
import librosa
from scipy import signal
from . import LAB
from . import clips as C

SR = C.SR
ANN = C.GS / "annotation"
BANDS = np.geomspace(63, 16000, 25)  # third-octave-ish edges for long-term spectra


def notes(stem):
    d = json.loads((ANN / f"{stem}.jams").read_text())
    out = []
    for a in d["annotations"]:
        if a["namespace"] == "note_midi":
            s = int(a["annotation_metadata"]["data_source"])
            out += [(x["time"], x["duration"], x["value"], s) for x in a["data"]]
    return sorted(out)


def env_db(x, frame=0.002, sr=SR):
    n = max(1, int(frame * sr))
    e = np.sqrt(np.convolve(x**2, np.ones(n) / n, "same") + 1e-14)
    return 20 * np.log10(e)


def bandpass(x, lo, hi):
    sos = signal.butter(4, [lo, min(hi, SR / 2 - 100)], fs=SR, btype="band", output="sos")
    return signal.sosfiltfilt(sos, x)


def ltas(x):
    f, p = signal.welch(x, SR, nperseg=8192)
    out = []
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        out.append(10 * np.log10(p[(f >= a) & (f < b)].mean() + 1e-20))
    out = np.array(out)
    return out - out.mean()


def groups(ns, window=0.05):
    g = []
    for n in ns:
        if g and n[0] - g[-1][0][0] < window:
            g[-1].append(n)
        else:
            g.append([n])
    return g


def attack(x, t0, hp):
    """Attack features of the strum starting at t0 (s)."""
    a = int((t0 - 0.03) * SR)
    seg = x[max(0, a) : a + int(0.4 * SR)]
    if len(seg) < int(0.4 * SR):
        return None
    e = env_db(seg, 0.001)
    pre = np.median(e[: int(0.02 * SR)])
    i = np.argmax(e[: int(0.09 * SR)])
    peak = e[i]
    above = np.flatnonzero(e[: i + 1] < peak - 20)
    rise = (i - (above[-1] if len(above) else 0)) / SR * 1000
    body = np.mean(e[int(0.13 * SR) : int(0.23 * SR)])
    h = env_db(hp[max(0, a) : a + int(0.4 * SR)], 0.002)
    hi_peak = h[int(0.02 * SR) : int(0.08 * SR)].max()
    hi_later = np.mean(h[int(0.13 * SR) : int(0.23 * SR)])
    return dict(rise_ms=rise, peak_minus_body_db=peak - body, onset_jump_db=peak - pre, hf_peak_minus_body_db=hi_peak - hi_later, hf_minus_full_at_peak_db=hi_peak - peak)


def partial_decays(x, f0, t0, dur, B=1e-4, kmax=12):
    """Decay (dB/s) of partials 1..kmax of one isolated note, early and late."""
    hop = 256
    n_fft = 8192
    a = int(t0 * SR)
    seg = x[a : a + int(min(dur, 2.0) * SR)]
    if len(seg) < int(0.7 * SR):
        return None
    S = np.abs(librosa.stft(seg, n_fft=n_fft, hop_length=hop, center=False))
    if S.shape[1] < 8:
        return None
    fr = np.arange(S.shape[0]) * SR / n_fft
    tt = (np.arange(S.shape[1]) * hop + n_fft / 2) / SR
    early, late, wob, freq = [], [], [], []
    for k in range(1, kmax + 1):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 12000:
            break
        sel = (fr > fk * 0.985) & (fr < fk * 1.015)
        if not sel.any():
            break
        tr = 20 * np.log10(S[sel].max(0) + 1e-9)
        m1 = (tt > 0.1) & (tt < 0.35)
        m2 = (tt > 0.35) & (tt < min(dur, 2.0) - 0.1)
        if m1.sum() < 3 or m2.sum() < 3:
            return None
        p1 = np.polyfit(tt[m1], tr[m1], 1)
        p2 = np.polyfit(tt[m2], tr[m2], 1)
        mm = m1 | m2
        p = np.polyfit(tt[mm], tr[mm], 1)
        early.append(p1[0])
        late.append(p2[0])
        wob.append(np.std(tr[mm] - np.polyval(p, tt[mm])))
        freq.append(fk)
    if len(early) < 3:
        return None
    return dict(early=np.array(early), late=np.array(late), wobble=np.array(wob), f=np.array(freq))


def inharmonicity(x, f0, t0, dur, kmax=14):
    """Fit f_k = k f0' sqrt(1+B k^2) to measured peak frequencies (0.05 to 0.5 s)."""
    a = int((t0 + 0.05) * SR)
    seg = x[a : a + int(min(dur - 0.05, 0.5) * SR)]
    if len(seg) < int(0.3 * SR):
        return None
    n = 1 << 16
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    ks, fs = [], []
    for k in range(1, kmax + 1):
        guess = k * f0 * np.sqrt(1 + 1e-4 * k * k)
        sel = np.flatnonzero((fr > guess * 0.98) & (fr < guess * 1.02))
        if not len(sel):
            break
        j = sel[np.argmax(sp[sel])]
        if sp[j] < sp.max() * 10 ** (-50 / 20):
            continue
        ks.append(k)
        fs.append(fr[j])
    if len(ks) < 6:
        return None
    ks, fs = np.array(ks, float), np.array(fs)
    y = (fs / ks) ** 2
    A = np.column_stack([np.ones_like(ks), ks**2])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return c[1] / c[0] if c[0] > 0 else None


def glide(x, f0, t0, dur):
    """Pitch of the attack (20-60 ms) relative to the settled note (150-400 ms), cents."""
    if dur < 0.45:
        return None
    try:
        f, v, _ = librosa.pyin(x[int(t0 * SR) : int((t0 + 0.42) * SR)], fmin=f0 * 0.8, fmax=f0 * 1.25, sr=SR, frame_length=2048, hop_length=128, center=True)
    except Exception:
        return None
    tt = np.arange(len(f)) * 128 / SR
    e = f[(tt > 0.02) & (tt < 0.06)]
    s = f[(tt > 0.15) & (tt < 0.4)]
    e, s = e[np.isfinite(e)], s[np.isfinite(s)]
    if len(e) < 2 or len(s) < 5:
        return None
    return 1200 * np.log2(np.median(e) / np.median(s)), 1200 * np.std(np.log2(s))


def floor_and_gaps(x, ns):
    """Noise floor and the quiet between notes, relative to the take's loudness."""
    e = env_db(x, 0.05)
    ref = np.percentile(e, 95)
    sounding = np.zeros(len(x), bool)
    for t, d, *_ in ns:
        sounding[int(t * SR) : int((t + d + 0.25) * SR)] = True
    gaps = e[~sounding]
    hp = env_db(bandpass(x, 3000, 12000), 0.05)
    return dict(floor_db=np.percentile(e, 2) - ref, gap_db=(np.median(gaps) - ref) if len(gaps) > SR * 0.3 else np.nan, hf_floor_db=np.percentile(hp, 2) - ref)


def release(x, ns):
    """How quickly notes stop after their annotated end (dB drop over 80 ms)."""
    out = []
    starts = np.array([n[0] for n in ns])
    for t, d, m, s in ns:
        end = t + d
        if np.any((starts > end - 0.05) & (starts < end + 0.2)):
            continue
        a, b = int((end - 0.04) * SR), int((end + 0.08) * SR)
        if b > len(x) or d < 0.2:
            continue
        seg = bandpass(x[a:b], hz(m) * 0.9, min(hz(m) * 4, 8000))
        e = env_db(seg, 0.01)
        out.append(np.mean(e[: int(0.03 * SR)]) - np.mean(e[-int(0.03 * SR) :]))
    return np.median(out) if out else np.nan


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def same_pitch_variation(x, ns, hp):
    """Spread of attack level and brightness among repeats of the same string+pitch."""
    by = {}
    for t, d, m, s in ns:
        a = int(t * SR)
        if a + int(0.1 * SR) > len(x):
            continue
        lv = 10 * np.log10(np.mean(x[a : a + int(0.06 * SR)] ** 2) + 1e-12)
        br = 10 * np.log10(np.mean(hp[a : a + int(0.06 * SR)] ** 2) + 1e-12) - lv
        by.setdefault((s, round(m)), []).append((lv, br))
    sl, sb = [], []
    for v in by.values():
        if len(v) >= 4:
            v = np.array(v)
            sl.append(v[:, 0].std())
            sb.append(v[:, 1].std())
    return (np.median(sl) if sl else np.nan, np.median(sb) if sb else np.nan)


def modulation(x):
    """Envelope modulation spectrum: energy of the broadband envelope at 2-8, 8-20 and 20-60 Hz."""
    e = env_db(x, 0.005)[:: int(0.005 * SR)]
    e = e - e.mean()
    f, p = signal.welch(e, 200, nperseg=512)
    tot = p[(f > 0.5) & (f < 80)].sum()
    return [10 * np.log10(p[(f >= a) & (f < b)].sum() / tot) for a, b in ((2, 8), (8, 20), (20, 60))]


def take_features(x, stem):
    ns = notes(stem)
    hp = bandpass(x, 4000, 12000)
    xn = C.loudnorm(x)
    out = dict(ltas=ltas(xn))
    at = [attack(xn, g[0][0], hp * (xn.std() / max(x.std(), 1e-9))) for g in groups(ns)]
    at = [a for a in at if a]
    for k in (at[0] if at else {}):
        out[k] = np.median([a[k] for a in at])
    out.update(floor_and_gaps(xn, ns))
    out["release_drop_db"] = release(xn, ns)
    out["repeat_level_sd_db"], out["repeat_bright_sd_db"] = same_pitch_variation(xn, ns, hp)
    out["mod_2_8"], out["mod_8_20"], out["mod_20_60"] = modulation(xn)
    # isolated notes: nothing else starts within the note's first 0.7 s
    starts = np.array([n[0] for n in ns])
    dec, inh, gl, vib = [], [], [], []
    for t, d, m, s in ns:
        if d < 0.75 or np.sum((starts > t - 0.3) & (starts < t + 0.7)) > 1:
            continue
        f0 = hz(round(m))
        pdc = partial_decays(xn, f0, t, d)
        if pdc:
            dec.append((s, m, pdc))
        b = inharmonicity(xn, f0, t, d)
        if b is not None and 0 < b < 0.01:
            inh.append(b)
        g = glide(xn, f0, t, d)
        if g:
            gl.append(g[0])
            vib.append(g[1])
    out["iso_notes"] = len(dec)
    if dec:
        e1 = np.concatenate([p["early"][:3] for _, _, p in dec])
        e2 = np.concatenate([p["early"][5:10] for _, _, p in dec if len(p["early"]) > 5] or [np.array([np.nan])])
        out["decay_low_partials_dbs"] = np.median(e1)
        out["decay_high_partials_dbs"] = np.nanmedian(e2)
        out["decay_curvature_dbs"] = np.median(np.concatenate([p["early"][:6] - p["late"][:6] for _, _, p in dec]))
        out["partial_wobble_db"] = np.median(np.concatenate([p["wobble"][:6] for _, _, p in dec]))
        out["decay_spread_db"] = np.median([np.std(p["early"][:8] - np.polyval(np.polyfit(np.log(p["f"][:8]), p["early"][:8], 1), np.log(p["f"][:8]))) for _, _, p in dec if len(p["f"]) >= 5] or [np.nan])
        out["fund_decay_dbs"] = np.median([p["early"][0] for _, _, p in dec])
    if inh:
        out["inharmonicity_log10"] = np.median(np.log10(inh))
    if gl:
        out["attack_glide_cents"] = np.median(gl)
        out["steady_pitch_sd_cents"] = np.median(vib)
    return out


def report(rows):
    keys = sorted({k for row in rows for k in row["real"] if k != "ltas"})
    print(f"{'measure':30s} {'real':>8s} {'ours':>8s} {'d(paired)':>9s}  n")
    for k in keys:
        r = np.array([row["real"].get(k, np.nan) for row in rows], float)
        o = np.array([row["ours"].get(k, np.nan) for row in rows], float)
        ok = np.isfinite(r) & np.isfinite(o)
        if ok.sum() < 5:
            continue
        diff = o[ok] - r[ok]
        print(f"{k:30s} {np.median(r[ok]):8.2f} {np.median(o[ok]):8.2f} {diff.mean() / (diff.std() + 1e-9):9.2f}  {ok.sum()}")
    L = np.array([row["ours"]["ltas"] - row["real"]["ltas"] for row in rows])
    print("LTAS ours-real dB per band (centre Hz):")
    cen = np.sqrt(BANDS[:-1] * BANDS[1:])
    print(" ".join(f"{c:.0f}:{v:+.1f}" for c, v in zip(cen, np.median(L, 0))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="base")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--kind", default="")
    a = ap.parse_args()
    rows = []
    for i, (stem, player, kind) in enumerate(C.gs_index()):
        if i % a.every or (a.kind and kind != a.kind):
            continue
        y = C.gs_render(stem, a.variant)
        if y is None:
            continue
        x = C.gs_real(stem)
        n = min(len(x), len(y))
        try:
            rows.append(dict(stem=stem, player=player, kind=kind, real=take_features(x[:n], stem), ours=take_features(y[:n], stem)))
        except Exception as err:  # one bad take is skipped with a note, never the whole pass
            print("skipped", stem, repr(err)[:120])
    np.save(LAB / f"diag-{a.variant}.npy", np.array(rows, dtype=object))
    report(rows)
