"""The two of them, moving, with the song coming through the wall:  .venv/bin/python dance.py plan | carve | cut

plan   -> out/times.json, where in the dance every drawing is; every time he puts a foot down it is on the beat
         (then, a few at a time:  ./blend.sh building.py move pair out/times.json 0 3)
carve  -> out/move/NNNN_cut.png
cut    -> out/dance.mp4, 24 pictures a second, each drawing held for two"""
import os, sys
ENV = dict(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MALLOC_TRIM_THRESHOLD_="4000000000", MALLOC_MMAP_THRESHOLD_="4000000000")  # eight at once, one thread each, and memory kept: ten times faster than letting them fight
if __name__ == "__main__" and any(k not in os.environ for k in ENV): os.execve(sys.executable, [sys.executable, *sys.argv], {**os.environ, **ENV})
import json, cv2, subprocess, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter, sosfilt, fftconvolve
import bodies

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; B = 60 / 126; FPS = 12; BEATS = 32; MEET = 24; TAKE = "60_01"; AT = 16.6; SPEED = .78  # beats in the clip, the beat their hands reach the wall, and where that is in the dance
SONG = Path.home() / "Downloads/While-It-Catches/While It Catches, the whole song.mp3"; FROM = .085 + 11 * 4 * B  # bar 12, so the hands land with the chorus


def plan():
    T = np.arange(5, 18.3, 1 / 60); F = np.array([[bodies.pose(TAKE, t)[0][s + "ToeBase"] for s in ("Left", "Right")] for t in T]); v = np.linalg.norm(np.diff(F, axis=0), axis=2) * 60; v = np.array([np.convolve(v[:, i], np.ones(5) / 5, "same") for i in (0, 1)]); hit = sorted(T[k] for i in (0, 1) for k in range(10, len(v[i]) - 4) if v[i][k] < .4 and v[i][k - 1] >= .4 and v[i][k - 9:k].max() > .7)
    pts = [(MEET * B, AT), ((MEET + 1.5) * B, AT + .10)]  # they stay there a moment
    for h in hit:
        t = MEET * B + (h - AT) / SPEED if h < AT else (MEET + 1.5) * B + (h - AT - .10) * .60; g = round(t / (B / 2)) * B / 2
        if all(abs(g - a) > .20 and (g - a) * (h - b) > 0 and .38 < (h - b) / (g - a) < 1.25 for a, b in pts): pts.append((g, h))
    pts.sort(); a, b = np.array(pts).T; t = np.arange(int(BEATS * B * FPS)) / FPS; x = np.interp(t, a, b); x = np.where(t < a[0], b[0] + (t - a[0]) * SPEED, np.where(t > a[-1], b[-1] + (t - a[-1]) * .30, x)); k = np.array([1, 2, 3, 2, 1.]) / 9; x = np.convolve(np.pad(x, 2, "edge") + np.r_[-.13, -.065, np.zeros(len(x)), .03, .06], k, "valid"); json.dump([float(min(q, 18.2)) for q in x], open(OUT / "times.json", "w")); print(len(x), "drawings;", len(pts), "landings on the beat; from", round(x[0], 2), "to", round(x[-1], 2), "slowest and fastest", np.round([np.diff(x).min() * FPS, np.diff(x).max() * FPS], 2))


ease = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
def one(i):
    from carve import carve
    cv2.setNumThreads(1); rd = lambda p: cv2.imread(str(p), -1)[..., :3].astype(np.float32) / 65535; lit = rd(OUT / f"move/{i:04d}.png"); e = cv2.resize(rd(OUT / "pair_empty.png"), lit.shape[1::-1], interpolation=cv2.INTER_AREA); b = i / FPS / B; f = b % 1; ring = int(b) + 1 - (1 - f) ** 2.4
    o = carve(lit, e, json.load(open(OUT / "pair.json")), 2160, ring * .5 if b < MEET else MEET * .5 + (ring - MEET), sway=.007 * np.sin(np.pi * b / 2) * (.3 + .7 * ease(4, MEET, b)), reach=.45 + 2.9 * ease(1, MEET - 2, b) + 4 * ease(MEET - .3, MEET + 1, b), loud=.55 + .30 * ease(4, MEET - 2, b) + .55 * ease(MEET - .2, MEET + .3, b)); cv2.imwrite(str(OUT / f"move/{i:04d}_cut.png"), cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA).round().astype(np.uint8))


def cut():
    sr = 48000; n = int(BEATS * B * sr); a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(FROM), "-t", str(BEATS * B), "-i", str(SONG), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)[:n].astype(float); g = np.random.default_rng(1); r = g.standard_normal((int(.5 * sr), 2)) * np.exp(-np.arange(int(.5 * sr)) / sr / .11)[:, None]; r /= np.sqrt((r ** 2).sum(0)); far = a.mean(1, keepdims=True).repeat(2, 1); far = .7 * far + .5 * np.stack([fftconvolve(far[:, c], r[:, c])[:len(far)] for c in (0, 1)], 1); far = sosfilt(butter(2, 60, "high", fs=sr, output="sos"), sosfilt(butter(4, 420, fs=sr, output="sos"), far, axis=0), axis=0)
    t = np.arange(len(a)) / sr / B; u = np.clip((t - MEET + .15) / .5, 0, 1)[:, None]; u = u * u * (3 - 2 * u); near = a * 1.; far *= .55 * np.sqrt((a ** 2).mean() / (far ** 2).mean()); o = far * np.cos(u * np.pi / 2) + near * np.sin(u * np.pi / 2); o *= np.minimum(1, np.minimum(np.arange(len(o)) / sr / .4, (len(o) - np.arange(len(o))) / sr / 1.2))[:, None]; o *= min(1, .89 / np.abs(o).max()); (OUT / "dance.f32").write_bytes(o.astype(np.float32).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(OUT / "move/%04d_cut.png"), "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", str(OUT / "dance.f32"), "-vf", f"fps=24,fade=out:st={BEATS * B - .5}:d=0.5,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-threads", "8", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(OUT / "dance.mp4")], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "plan": plan()
    if sys.argv[1] == "carve":
        n = [int(q) for q in sys.argv[2:]] or range(len(json.load(open(OUT / "times.json"))))
        with ProcessPoolExecutor(8) as ex: list(ex.map(one, n))
    if sys.argv[1] == "cut": cut()
