"""What six guitarists' picking hands did, whole takes long, from GuitarSet (Q. Xi, R. Bittner, J. Pauwels, X. Ye and J. P. Bello, https://doi.org/10.5281/zenodo.3371780, CC BY 4.0): python -m banks.tools.fingers FOLDER, where FOLDER has
ann/TAKE.jams and hex-pickup_original/TAKE.wav (every string by itself). Goes to soundings/instruments/guitar/fingers.npz: numbers only, no sound. LEFT_OUT are the players' takes ours is held against."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

LEFT_OUT = ("05_SS1-68-E_comp", "04_SS2-107-Ab_comp")
JOIN = .045  # seconds: nearer than this on different strings is one movement of the hand


def loud(x, sr, wide):
    c, i = np.cumsum(np.r_[0, x ** 2]), np.arange(0, len(x), round(sr / 1000))
    a, b = np.clip(i - round(wide * sr / 2), 0, len(x)), np.clip(i + round(wide * sr / 2), 0, len(x))
    return 10 * np.log10((c[b] - c[a]) / np.maximum(b - a, 1) + 1e-11)


def heard(folder, name):
    """[(seconds, string, midi, seconds long, dB, dB of its front over that, seconds the finger lay on the string first, dB of the touch, 1 if the left hand sounded it)], seconds a beat, when beat one is, chords"""
    page = json.loads((folder / "ann" / f"{name}.jams").read_text())["annotations"]
    x, sr = sf.read(folder / "hex-pickup_original" / f"{name}.wav")
    beats = [(o["time"], o["value"]["position"]) for a in page if a["namespace"] == "beat_position" for o in a["data"]]
    T, t0 = np.polyfit(np.arange(len(beats)), [b[0] for b in beats], 1)
    chords = [(o["time"], o["value"]) for o in next(a for a in page if a["namespace"] == "chord")["data"]]
    out = []
    for a in (a for a in page if a["namespace"] == "note_midi"):
        s = int(a["annotation_metadata"]["data_source"])
        y = x[:, s]
        front, body, quick = loud(sosfiltfilt(butter(2, 1500, "high", fs=sr, output="sos"), y), sr, .003), loud(y, sr, .024), loud(y, sr, .006)
        floor = np.percentile(body, 5)
        own = sorted((o["time"], o["value"], o["duration"]) for o in a["data"])
        for i, (t, m, long) in enumerate(own):
            # The page often says when the finger landed: the pluck is where the string's own level jumps, up to .17 s later.
            k, until = round(t * 1000), round((own[i + 1][0] - .03) * 1000) if i + 1 < len(own) else 10 ** 9
            lo, hi = max(26, k - 40), min(len(front) - 60, k + 170, until)
            if hi - lo < 20:
                continue
            step = quick[lo + 12: hi + 12] - quick[lo - 12: hi - 12] + .5 * (front[lo + 6: hi + 6] - front[lo - 10: hi - 10])
            j = lo + int(np.argmax(step - .02 * np.abs(np.arange(hi - lo) - (k - lo))))
            on = max(4, j - 8 + int(np.argmax(np.diff(quick[j - 8: j + 10]))) - 2)
            jump = body[min(on + 30, len(body) - 1)] - body[max(on - 14, 0)]
            level = body[min(on + 30, len(body) - 1)]
            after = own[i + 1][0] if i + 1 < len(own) else 1e9
            was, land, touch = body[max(0, on - 260): max(1, on - 170)].max() if on > 270 else -110, 0., -99.
            if was > floor + 12 and was > level - 30:
                low = np.flatnonzero(body[on - 200: on - 6] < was - 7)
                if len(low):
                    land = (200 - low[0] + 6) / 1000
                    down = on - round(land * 1000)
                    peak = front[max(0, down - 12): min(on - 6, down + 25)].max(initial=-99)
                    touch = peak - level if peak > np.median(front[max(0, down - 60): max(1, down - 14)]) + 3 else -99.  # it was heard
            before = own[i - 1] if i else None
            slurred = bool(before and before[1] != m and t - before[0] - before[2] < .03 and abs(before[1] - m) < 4.5 and not land and jump < 4)
            if jump < 1.5 and not slurred:
                continue  # nothing was plucked there
            out.append((on / 1000, s, m, max(.03, min(t + long, after) - on / 1000), level, front[on + 3: on + 14].max() - level, land, touch, slurred))
    return np.array(sorted(out)), T, t0 - (beats[0][1] - 1) * T, chords


def strokes(N, T, t0, pers=None):
    """Each note as what the hand did, against the player's own idea of the pulse."""
    N = N[N[:, 8] == 0]
    first = np.r_[True, np.diff(N[:, 0]) > JOIN]
    who = np.cumsum(first) - 1
    at = np.array([N[who == k, 0].min() for k in range(who[-1] + 1)])
    miss = []
    for per in (3, 4) if pers is None else (pers,):
        u = (at - t0) / T * per
        lag = min(np.arange(-.3, .3, .02), key=lambda q: np.abs(u - q - np.round(u - q)).mean())
        miss.append((np.abs(u - lag - np.round(u - lag)).mean() * T / per, per, lag))
    _, per, lag = min(miss, key=lambda r: r[0] * r[1])
    u = (at - t0) / T * per - lag
    slot, off = np.round(u), (u - np.round(u)) * T / per
    usual = np.array([np.median(N[N[:, 1] == s, 4]) if (N[:, 1] == s).any() else 0 for s in range(6)])
    S, dv = N[:, 1].astype(int), None
    dv = N[:, 4] - usual[S]
    front = N[:, 5].copy()
    for s in range(6):  # how bright it is besides what being hard makes it
        own = S == s
        if own.sum() > 8:
            front[own] -= np.polyval(np.polyfit(dv[own], front[own], 1), dv[own])
        else:
            front[own] -= np.median(front[own]) if own.any() else 0
    rest = np.array([(N[(S == S[i]) & (N[:, 0] > N[i, 0] + .02), 0].min(initial=99) - N[i, 0]) for i in range(len(N))])
    return np.column_stack([who, slot[who] * 4 / per if per == 4 else slot[who], np.full(len(N), per), off[who], N[:, 0] - at[who], S, N[:, 2], dv, front, N[:, 6], N[:, 7], N[:, 3], np.minimum(rest, 9), at[who]])


def moves(folder, name, N, chords):
    """What the left hand did at each change of chord: a row for each string that was still sounding: [which change, seconds from the last pluck of the old to the first of the new, string, how far through that it was let go (-1: it rang on), dB of the sound of that beside that string's notes]."""
    x, sr = sf.read(folder / "hex-pickup_original" / f"{name}.wav")
    N = N[N[:, 8] == 0]
    front = [loud(sosfiltfilt(butter(2, 1500, "high", fs=sr, output="sos"), x[:, s]), sr, .003) for s in range(6)]
    body = [loud(x[:, s], sr, .02) for s in range(6)]
    usual = [np.median(N[N[:, 1] == s, 4]) if (N[:, 1] == s).any() else 0 for s in range(6)]
    out = []
    for i, ((_, was), (c, now)) in enumerate(zip(chords, chords[1:])):
        new = N[N[:, 0] > c - .13, 0]
        if now == was or not len(new) or new[0] > c + .6 or not (N[:, 0] < new[0] - .03).any():
            continue
        first = new[0]
        last = N[N[:, 0] < first - .03, 0][-1]
        for s in range(6):
            own = N[(N[:, 1] == s) & (N[:, 0] < first - .02), 0]
            if not len(own):
                continue
            b = round(first * 1000) - 4
            a = max(round(own[-1] * 1000) + 45, round(last * 1000), b - 900)
            if b - a < 25 or body[s][a: a + 15].max() < usual[s] - 22:
                continue
            hit = np.flatnonzero(body[s][a: b - 20] - body[s][a + 20: b] > 7)
            j = a + hit[0] + 8 if len(hit) else 0
            out.append((i, first - last, s, (j / 1000 - last) / (first - last) if j else -1, front[s][max(a, j - 20): j + 30].max() - usual[s] if j else -99))
    return np.array(out).reshape(-1, 5)


def one(job):
    folder, name = job
    N, T, t0, chords = heard(folder, name)
    return name, T, strokes(N, T, t0), moves(folder, name, N, chords)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    names = sorted(p.stem for p in (folder / "hex-pickup_original").glob("*.wav") if p.stem not in LEFT_OUT)
    with ProcessPoolExecutor(3) as crew:
        got = list(crew.map(one, [(folder, n) for n in names]))
    got = [g for g in got if g[2][np.unique(g[2][:, 0], return_index=True)[1], 3].std() < .05]  # wider than that, we have not found the pulse the player had
    for name, T, R, _ in got:
        k = np.unique(R[:, 0], return_index=True)[1]
        print(f"{name:20s} {len(R):4d} notes, {int(R[0, 2])} to a beat of {T * 1000:.0f} ms, off {R[k, 3].std() * 1000:3.0f} ms | dB spread {R[:, 7].std():.1f}, note to note {np.median(np.abs(np.diff(R[:, 7]))):.1f} | front {R[:, 8].std():.1f} | landed first {(R[:, 9] > 0).mean():.2f}, {np.median(R[R[:, 9] > 0, 9]) * 1000:.0f} ms | rings {np.median(R[:, 11] / np.minimum(R[:, 12], 4)):.2f}")
    M = [np.column_stack([np.full(len(g[3]), i), g[3]]) for i, g in enumerate(got)]
    np.savez_compressed(Path(__file__).parents[2] / "soundings/instruments/guitar/fingers.npz", names=np.array([g[0] for g in got]), beat=np.array([g[1] for g in got], "f4"), take=np.concatenate([np.full(len(g[2]), i) for i, g in enumerate(got)]).astype("i2"), rows=np.concatenate([g[2] for g in got]).astype("f4"), moves=np.concatenate(M).astype("f4"))
