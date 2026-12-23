"""frames: is every frame there, any black or frozen stretch, any flashing. video FILE ...: does the file match the song."""

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from . import draw

LIGHT = np.float32([0.0722, 0.7152, 0.2126])


def say(ok, text):
    print("ok  " if ok else "LOOK", text)
    return ok


def flashes(X):
    """Frames where a quarter of the picture swings a tenth brighter or darker, against the swing before."""
    T = [cv2.resize((np.clip(x, 0, 1) ** 2.2) @ LIGHT, (16, 9), interpolation=cv2.INTER_AREA) for x in X]
    out, ref, way = [], T[0].copy(), 0
    for i, c in enumerate(T):
        e = c - ref
        up, down = ((e > 0.1) & (ref < 0.8)).mean(), ((e < -0.1) & (c < 0.8)).mean()
        now = 1 if up >= 0.25 else -1 if down >= 0.25 else 0
        if now:
            if now != way:
                out.append(i)
            way, ref = now, c.copy()
        elif i % 12 == 0:
            ref = 0.5 * ref + 0.5 * c
    return out


def frames():
    draw.load()
    N = draw.song.N

    def small(f):
        x = cv2.imread(str(draw.name(f)), cv2.IMREAD_REDUCED_COLOR_8) if draw.name(f).exists() else None
        return None if x is None else x.astype(np.float32) / 255

    with ThreadPoolExecutor(4) as crew:
        X = list(crew.map(small, range(N)))
    missing = [i for i, x in enumerate(X) if x is None]
    good = [say(not missing, f"{N - len(missing)} of {N} frames" + (f"; missing {missing[:12]} (the encode would stop at the first)" if missing else ""))]
    if len(missing) == N:
        return 1
    black = np.zeros_like(next(x for x in X if x is not None))
    X = [black if x is None else x for x in X]
    dark = [round(i / 24, 1) for i in range(48, N - 72) if (X[i] @ LIGHT).mean() < 0.02]
    good.append(say(not dark, f"black frames away from the ends: {dark[:8] or 'none'}"))
    run = best = at = 0
    for i, v in enumerate(np.abs(p - q).mean() for p, q in zip(X[1:], X)):
        run = run + 1 if v < 0.0015 else 0
        at, best = (i, run) if run > best else (at, best)
    good.append(say(best < 36, f"longest frozen stretch {best / 24:.1f} s" + (f" ending at {at / 24:.1f}" if best >= 36 else "")))
    swings = flashes(X)
    second = [sum(i <= j < i + 24 for j in swings) for i in swings]
    where = [round(i / 24, 1) for i, n in zip(swings, second) if n > 6]
    good.append(say(not where, f"most brightness swings in one second: {max(second, default=0)} (keep to 6, which is three flashes)" + (f" around {where[:8]} s" if where else "")))
    return not all(good)


def video(path):
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], capture_output=True, text=True).stdout or "{}")
    found = {s["codec_type"]: s for s in q.get("streams", [])}
    v, a, end = found.get("video"), found.get("audio"), draw.song.END
    if not v or not a:
        return say(False, f"{path}: no readable picture and sound (still encoding?)")
    dv, da = float(v["duration"]), float(a["duration"])
    text = f"{Path(path).name}: {v['width']}x{v['height']}, picture {dv:.2f} s, sound {da:.2f} s, song {end:.2f} s, {Path(path).stat().st_size / 1e6:.0f} MB"
    good = say(abs(dv - end) < 0.2 and abs(da - end) < 0.2, text)
    wrong = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-8", "-i", path, "-f", "null", "-"], capture_output=True, text=True).stderr.strip()
    return say(not wrong, "its last eight seconds play" + (": " + wrong[:200] if wrong else "")) and good


def videos(paths):
    draw.load()
    return not all([video(str(p)) for p in paths])
