"""One player alone: how far it sinks between two notes that touch, how much its level jumps from one to the next, how much it moves inside a long one, how far the pitch wanders there, how bright it is.
paperband alive LINE.wav [ANOTHER.wav ...]

The figures it prints beside each are the lines Josh has liked (the whispered saxophone, the first blended singer, the hum in Static) and disliked (the first fiddle: "robotic and pulsey"; a blend that bent like a voice:
"a whiny voice cracking up"). Three of the five measures tell them apart. How far it sinks at a join does not, and a pitch that wanders as much as a real singer's was the worst of all. Five lines is a hint and not a law:
when he judges another, put it in."""
import subprocess
import sys

import numpy as np

SR, HOP, SIZE = 22050, 128, 1024


def sound(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, timeout=60).stdout, "f4")


def heard(path):
    """Loudness in dB and pitch in semitones, one of each every 6 ms."""
    return traced(sound(path))


def bright(path):
    x = sound(path)
    f, P = np.fft.rfftfreq(len(x), 1 / SR), np.abs(np.fft.rfft(x)) ** 2
    return 10 * np.log10(P[(f >= 500) & (f < 4000)].sum() / P[(f >= 60) & (f < 500)].sum())


def traced(x):
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(x, SIZE // 2), SIZE)[::HOP]
    loud = 10 * np.log10((frames[:, SIZE // 4: 3 * SIZE // 4] ** 2).mean(1) + 1e-9)
    w = np.hanning(SIZE)
    alike = lambda y: np.fft.irfft(np.abs(np.fft.rfft(y, 2 * SIZE)) ** 2)[..., :SIZE]
    own = alike(w)
    first, last = SR // 1300, SR // 70
    a = alike(frames * w)
    a = (a / (a[:, :1] + 1e-9) / (own / own[0] + 1e-3))[:, first: last]
    lag = np.argmax(a > .9 * a.max(1, keepdims=True), 1)
    at = lambda k: np.take_along_axis(a, np.clip(k, 0, a.shape[1] - 1)[:, None], 1)[:, 0]
    for _ in range(12):  # up to the top of the first hill, so that an octave under is never taken
        lag = np.where(at(lag + 1) > at(lag), np.minimum(lag + 1, a.shape[1] - 1), lag)
    l, m, r = at(lag - 1), at(lag), at(lag + 1)
    between = np.clip(.5 * (l - r) / np.where(np.abs(l - 2 * m + r) < 1e-9, 1, l - 2 * m + r), -.5, .5)
    return loud, 69 + 12 * np.log2(SR / (lag + first + between) / 440)


def notes(loud, pitch):
    on, out, i = loud > np.percentile(loud, 95) - 32, [], 0
    while i < len(loud):
        j = i
        while on[i] and j + 1 < len(loud) and on[j + 1] and abs(pitch[j + 1] - np.median(pitch[i: j + 1])) < .75:
            j += 1
        if (j - i) * HOP / SR > .09:
            out.append((i, j))
        i = j + 1
    return out


def measure(loud, pitch):
    """dict of name: one value for every join or long note."""
    got, out = notes(loud, pitch), dict(sinks=[], jumps=[], moves=[], drifts=[])
    for (a, b), (c, d) in zip(got, got[1:]):
        if (c - b) * HOP / SR < .1:
            was, now = np.percentile(loud[a: b + 1], 75), np.percentile(loud[c: d + 1], 75)
            out["sinks"].append(min(was, now) - loud[max(a, b - 12): min(d, c + 12)].min())
            out["jumps"].append(abs(was - now))
    for a, b in got:
        if (b - a) * HOP / SR > .5:
            out["moves"].append(np.ptp(loud[a + 14: b - 14]))
            out["drifts"].append(100 * np.ptp(np.percentile(pitch[a + 20: b - 20], (10, 90))))
    return {k: np.array(v) for k, v in out.items()}


if __name__ == "__main__":
    say = lambda v, unit: f"{np.median(v):4.1f} {unit}, a quarter over {np.percentile(v, 75):4.1f}" if len(v) else "none"
    for path in sys.argv[1:]:
        m = measure(*heard(path))
        print(f"\n{path.split('/')[-1]}: {len(m['sinks'])} places where notes touch, {len(m['moves'])} long notes")
        print("  sinks between touching notes ", say(m["sinks"], "dB"), "   real singers 2 to 4, saxophonists 3. He has liked 2 to 10")
        print("  jumps from note to note      ", say(m["jumps"], "dB"), "   liked 1.4 to 1.5, disliked 2.8 and 4.8")
        print("  loudness inside a long note  ", say(m["moves"], "dB"), "   liked 3.5 to 8, disliked 11 and 14")
        print("  pitch inside a long note     ", say(m["drifts"], "cents"), "   liked 7 to 15, disliked 43. Real singers 18 to 56: don't chase that with an instrument")
        print(f"  500 Hz to 4 kHz against below {bright(path):5.1f} dB   liked -10.5 to -3.5, disliked -2.3 and 0.4")
    print("\nThese catch a fault. They don't say that a line is beautiful.")
