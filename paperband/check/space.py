"""How full the sides are, second by second, and where a record you love is fuller. paperband space OURS.wav [RECORD.mp3]

Made after Josh said a version "really loses the fullness, the atmospheric feeling". The record opened 8 to 13 dB at the sides every time somebody sang: doubles and a long wide echo. Ours had one line in the middle.
Give it the whole mix. build/print/voice.wav is the singer before his rooms, and always looks dry."""
import subprocess
import sys

import numpy as np

SR, SIZE = 16000, 2048


def heard(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, timeout=60).stdout, "f4").reshape(-1, 2)


def cloud(x):
    """dB a second of what fills 500 Hz to 5 kHz at the sides. The middle value over frequency, so that a few steady strings don't count as fullness."""
    side = np.pad((x[:, 0] - x[:, 1]) / 2, (0, SIZE))
    f = np.fft.rfftfreq(SIZE, 1 / SR)
    keep = (f > 500) & (f < 5000)
    out = []
    for a in range(0, len(x) - SR + 1, SR):
        F = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(side[a: a + SR + SIZE], SIZE)[:-1:512] * np.hanning(SIZE))
        out.append(np.median(np.median(10 * np.log10(np.abs(F[:, keep]) ** 2 + 1e-6), 1)))
    return np.array(out)


def openness(x):
    """The sides against the middle, dB. Five real singers taken out of their records, with their echo: -8 to -18. One recorded with nothing done to him: -21."""
    return 10 * np.log10(((x[:, 0] - x[:, 1]) ** 2).mean() / (((x[:, 0] + x[:, 1]) ** 2).mean() + 1e-12) + 1e-9)


def spans(where, gap=2):
    out = []
    for t in np.flatnonzero(where):
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


if __name__ == "__main__":
    clock = lambda t: f"{t // 60}:{t % 60:02d}"
    songs = [(p.split("/")[-1], heard(p)) for p in sys.argv[1:]]
    for name, x in songs:
        print(f"{name}: sides {openness(x):.0f} dB against the middle")
        print("   filled, every 4 s:", " ".join(f"{v:.0f}" for v in cloud(x)[::4]))
    if len(songs) == 2:
        ours, record = (cloud(x) for _, x in songs)
        n = min(len(ours), len(record))
        less = record[:n] - ours[:n]
        print(f"the second is fuller at the sides by {np.median(less):.0f} dB (a quarter of the time over {np.percentile(less, 75):.0f}); over 5 dB at",
              ", ".join(f"{clock(a)}-{clock(b + 1)} ({less[a: b + 1].mean():.0f})" for a, b in spans(less > 5)) or "no point")
