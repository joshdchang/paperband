"""The song as numbers and a picture: film/song.json, film/env.npz, film/out/song.png.

A song with a score knows its bars, sections and words exactly, and its players come from the rendered stems. Without a score
the audio in film/song.wav is measured: tempo and first bar are guesses unless given, words come from film/words.lrc."""

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
import soundfile as sf

from .. import BUILD, SONG
from . import HERE


def load(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    return x.mean(1), sr


def level(x, sr):
    """Loudness of every film frame, 0..1."""
    h = sr / 24
    n = int(len(x) / h)
    i = (np.arange(n + 1) * h).astype(int)
    c = np.r_[0, np.cumsum(x.astype(np.float64) ** 2)]
    e = np.sqrt(np.maximum(c[i[1:]] - c[i[:-1]], 0) / np.diff(i))
    return (e / (np.percentile(e, 99.5) + 1e-9)).astype(np.float32)


def spectrum(x, hop, n=2048):
    w = np.hanning(n).astype(np.float32)
    return np.stack([np.abs(np.fft.rfft(x[i * hop : i * hop + n] * w)) for i in range((len(x) - n) // hop)]).astype(np.float32)


class Sound:
    """The audio, and what can be read off it."""

    def __init__(self, path):
        self.x, self.sr = load(path)
        self.end, self.hop = len(self.x) / self.sr, self.sr // 100
        self.P, self.fr = spectrum(self.x, self.hop), np.fft.rfftfreq(2048, 1 / self.sr)

    def levels(self):
        """The whole mix, and its low, middle and high parts."""
        E = {"mix": level(self.x, self.sr)}
        for name, lo, hi in (("low", 20, 160), ("mid", 160, 2000), ("high", 4000, 16000)):
            v = np.sqrt((self.P[:, (self.fr >= lo) & (self.fr < hi)] ** 2).sum(1))
            v = np.interp(np.arange(len(E["mix"])) / 24, (np.arange(len(v)) * self.hop + 1024) / self.sr, v)
            E[name] = (v / (np.percentile(v, 99.5) + 1e-9)).astype(np.float32)
        return E

    def bars(self, given):
        """given: [tempo, beats in a bar, first downbeat], as many as are known. The rest is guessed."""
        L = np.log1p(50 * self.P)
        flux = np.r_[0, np.maximum(np.diff(L, axis=0), 0).mean(1)]
        flux = np.maximum(flux - np.convolve(flux, np.ones(41) / 41, "same"), 0)
        rate, beats = self.sr / self.hop, int(given[1]) if len(given) > 1 else 4
        if given:
            bpm = float(given[0])
        else:
            f = flux - flux.mean()
            ac = np.fft.irfft(np.abs(np.fft.rfft(f, 2 * len(f))) ** 2)[: int(rate * 4)]
            tempos = np.arange(60, 190, 0.25)
            fit = [sum(np.interp(60 / q * rate * m, np.arange(len(ac)), ac) for m in (1, 2, 4)) * np.exp(-((np.log2(q / 110) / 1.1) ** 2)) for q in tempos]
            bpm = float(tempos[int(np.argmax(fit))])
        bar = 60 / bpm * beats
        if len(given) > 2:
            first = float(given[2])
        else:
            tm = (np.arange(len(flux)) * self.hop + 1024) / self.sr
            low = np.r_[0, np.maximum(np.diff(L[:, self.fr < 160], axis=0), 0).mean(1)]
            g = flux / flux.std() + 0.7 * low / (low.std() + 1e-9)
            tries = np.arange(0, bar, 0.01)
            first = float(tries[int(np.argmax([np.interp(np.arange(q, self.end, bar), tm, g).sum() for q in tries]))])
        return dict(tempo="given" if given else "guessed", bpm=round(bpm, 4), beats=beats, bar=round(bar, 6), first=round(first, 4))


def players(files, end):
    """How loud each stem is. A stem of another length belongs to another version of the song."""
    odd = [(f.name, round(sf.info(f).duration, 1)) for f in files if abs(sf.info(f).duration - end) > 0.5]
    if odd:
        sys.exit(f"the song is {end:.1f} s but these parts are not: {odd[:4]}. They are from another version of it; use matching files.")
    with ThreadPoolExecutor(4) as crew:
        return dict(zip([f.stem.rstrip("_") for f in files], crew.map(lambda f: level(*load(f)), files)))


def turns(E, B, end):
    """The bars where the music changes: the eight seconds before compared with the eight after."""
    F = np.stack([np.interp(np.arange(0, end, 0.25), np.arange(len(e)) / 24, np.convolve(e, np.ones(12) / 12, "same")) for e in E.values()], 1)
    new = []
    for t in B:
        i = int(t * 4)
        u, v = F[max(0, i - 32) : i], F[i : i + 32]
        new.append(np.abs(u.mean(0) - v.mean(0)).mean() if len(u) > 7 and len(v) > 7 else 0)
    new = np.array(new)
    return [[i, round(float(B[i]), 2)] for i in range(len(new)) if new[i] > new.mean() + 0.35 * new.std() and new[i] == new[max(0, i - 3) : i + 4].max()]


def from_score():
    """Bars, sections and words from song/score.py. Nothing here is a guess."""
    from song import SLUG, TITLE, score

    s = score.SCORE
    audio = BUILD / "print" / f"{SLUG}.wav"
    if not audio.exists():
        sys.exit(f"no {audio}: run paperband mix first")
    bars = [round(s.at(k), 4) for k in range(s.total + 1)]
    out = dict(
        title=TITLE,
        audio=str(audio.relative_to(SONG)),
        tempo="from the score",
        bpm=s.bpm,
        beats=s.meter(0),
        bar=round(float(np.median(np.diff(bars))), 6),
        first=bars[0],
        bars=bars,
    )
    out["sections"] = {k: [round(t, 3) for t in s.edges(k)] for k in s.form}
    try:
        from ..page.maker import words

        lines = [[(w[0][0], "".join(x for *_, x in w)) for w in line] for _, line in words()]
    except AssertionError as wrong:  # the page isn't written yet, so there is no spelling to go by
        print(f"words are single syllables, as the score has them ({wrong})")
        lines = [[(round(t, 2), w) for t, _, _, w, _ in line if w.strip(".,!?") != "~"] for _, line in s.tune(score.HOW)]
    out["words"] = [list(w) for line in lines for w in line]
    out["lines"] = [[line[0][0], " ".join(w for _, w in line)] for line in lines]
    return audio, out, sorted((BUILD / "parts").glob("*.wav"))


def from_audio(given):
    """Everything from film/song.wav, film/stems/ and film/words.lrc."""
    audio = HERE / "song.wav"
    if not audio.exists():
        sys.exit(f"no song/score.py and no {audio}: nothing to listen to")
    old = json.loads((HERE / "song.json").read_text()) if (HERE / "song.json").exists() else {}
    out = dict(title=old.get("title", SONG.name), audio=str(audio.relative_to(SONG)))
    lrc = HERE / "words.lrc"
    if lrc.exists():
        out["lines"] = [[round(int(m) * 60 + float(s), 2), text.strip()] for m, s, text in re.findall(r"\[(\d+):([\d.]+)\]([^\n\[]*)", lrc.read_text()) if text.strip()]
    return audio, out, sorted((HERE / "stems").rglob("*.wav"))


def picture(E, S):
    wide, h = 1800, 34
    im = np.full((h * len(E) + 30, wide + 110, 3), 22, np.uint8)
    for r, (name, e) in enumerate(E.items()):
        y = (r + 1) * h
        cv2.putText(im, name[:12], (4, y - 10), 0, 0.42, (220, 220, 220), 1, cv2.LINE_AA)
        for i, q in enumerate(np.interp(np.linspace(0, len(e), wide), np.arange(len(e)), e)):
            cv2.line(im, (110 + i, y), (110 + i, int(y - min(1, q) * (h - 5))), (90, 190, 250), 1)
        print(f"{name[:10]:10}", "".join(" .:-=+*#%@"[min(9, int(9 * q.mean()))] for q in np.array_split(e, 90)))
    for name, t in S["changes"]:
        x = 110 + int(t / S["end"] * wide)
        cv2.line(im, (x, 0), (x, h * len(E)), (90, 90, 255), 1)
        cv2.putText(im, str(name), (x - 6, h * len(E) + 20), 0, 0.45, (140, 140, 255), 1, cv2.LINE_AA)
    (HERE / "out").mkdir(exist_ok=True)
    cv2.imwrite(str(HERE / "out/song.png"), im)


def main(given):
    scored = (SONG / "song/score.py").exists()
    audio, S, stems = from_score() if scored else from_audio(given)
    if scored and given:
        print("this song has a score, so its own tempo is used")
    sound = Sound(audio)
    if not scored:
        S |= sound.bars(given)
    S["end"] = round(sound.end, 3)
    E = sound.levels() | players(stems, sound.end)
    S["changes"] = [[k, a] for k, (a, _) in S["sections"].items()] if scored else turns(E, np.arange(S["first"], sound.end - 1, S["bar"]), sound.end)
    (HERE / "song.json").write_text(json.dumps(S, indent=1) + "\n")
    np.savez(HERE / "env.npz", **E)
    print({k: v for k, v in S.items() if k not in ("bars", "words", "lines", "sections")})
    picture(E, S)
    print(len(S.get("lines", [])), "timed lines;", len(stems), "players; look at", HERE / "out/song.png")
    return 0
