"""The man. Nobody was recorded for him. Two young men who are not singers read a few plain sentences into a microphone for the VCTK corpus (CC BY 4.0): one from Toronto, one from Dublin. Three of
those sentences, one man, the other, and the first again, are all the model is ever given, and it is told they are one man. So he has no singing lessons in him, and he is neither of them.

    from soundings.person.who import him
    engine.lead(s, TUNE, who=him())

python -m soundings.person.who              make him again from the free recordings, from nothing
python -m soundings.person.who far A.wav    how like a take of him is to each of the 47 men of VCTK, next to how like two strangers are

He has one manner. The words and the notes tell him when to be quiet; no example does. Everybody made from trained singers was turned down: "singery, like music theatery instead of raw folksy"."""
import io
import json
import re
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

from .. import SR, VOICES
from . import Example, Singer

REFS, HIS = VOICES / "refs", VOICES / "him"
SET = "https://datashare.ed.ac.uk/server/api/core/bitstreams/535f4286-e54c-4038-838c-a02285e32cb2/content"  # VCTK 0.92, eleven gigabytes, CC BY 4.0
SAID = (  # (who_sentence, its first and last sample, every word of it as it sounds and when it is said after the first sample), in the order he is made of them
    ("p363_026", 38140, 139287, "EH1-V-R-IY0-W-AH2-N .230 .590  IH1-Z .590 .710  T-EY1-K-IH0-NG .710 1.070  AH0 1.070 1.150  B-R-EH1-TH 1.150 1.470  AH0-N-D 1.470 1.570  W-EY1-T-IH0-NG 1.570 1.950"),
    ("p245_105", 25540, 161684, "W-IY1 .224 .404  F-EH1-L-T .404 .674  AE1-T .884 .964  DH-AH0 .964 1.104  M-OW1-M-AH0-N-T 1.104 1.454  IH1-T 1.764 1.864  W-AA1-Z 1.864 2.004  N-AA1-T 2.004 2.204  "
                                "P-AA1-S-AH0-B-AH0-L 2.204 2.674"),
    ("p363_092", 35217, 136302, "IH1-T .228 .308  W-AA1-Z .308 .448  DH-AH0 .448 .568  T-ER1-N-IH0-NG .568 .908  P-OY1-N-T .908 1.168  AH1-V 1.168 1.248  DH-AH0 1.248 1.388  AE2-F-T-ER0-N-UW1-N 1.388 1.949"),
)
MEN = "226 227 232 237 241 243 245 246 247 251 252 254 255 256 258 259 260 263 270 271 272 273 274 275 278 279 281 284 285 286 287 292 298 302 304 311 315 316 326 334 345 347 360 363 364 374 376".split()


# the free recordings
class _Web(io.RawIOBase):
    """A big zip somewhere else, read a piece at a time: eleven gigabytes stay where they are and a dozen small files come here."""

    def __init__(self, url):
        self.url, self.at = url, 0
        self.long = int(self._get(0, 0).headers["Content-Range"].split("/")[1])

    def _get(self, a, z):
        return urllib.request.urlopen(urllib.request.Request(self.url, headers={"Range": f"bytes={a}-{z}"}), timeout=60)

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, to, whence=0):
        self.at = to + (0, self.at, self.long)[whence]
        return self.at

    def readinto(self, b):
        n = min(len(b), self.long - self.at)
        if n <= 0:
            return 0
        got = self._get(self.at, self.at + n - 1).read()
        b[:len(got)] = got
        self.at += len(got)
        return len(got)


def fetch(names):
    """These recordings of VCTK (p363_026 is speaker 363's 26th sentence), kept in VOICES/him/from. Nothing for one that isn't in the set."""
    to = HIS / "from"
    to.mkdir(parents=True, exist_ok=True)
    want = [n for n in names if not (to / f"{n}.flac").exists()]

    def some(mine):
        z = zipfile.ZipFile(io.BufferedReader(_Web(SET), 1 << 18))
        where = {p.rsplit("/", 1)[-1]: p for p in z.namelist()}
        for n in mine:
            if at := where.get(f"{n}_mic1.flac"):
                part = to / f"{n}.part"
                part.write_bytes(z.read(at))
                part.replace(to / f"{n}.flac")

    if want:
        print("fetching", len(want), "recordings", flush=True)
        with ThreadPoolExecutor(6) as go:
            list(go.map(some, [m for i in range(6) if (m := want[i::6])]))
    return [p for n in names if (p := to / f"{n}.flac").exists()]


# examples, as the model reads them
def pitch(y, sr):
    """His pitch as the model wants it: hertz, fifty times a second, 0 where there is none."""
    from ..voice import take
    h = take.hear(_at(y / (abs(y).max() + 1e-9) * .7, sr, take.FS).astype("f"))
    p, n = np.where(np.isfinite(h.pitch) & (h.pitch > 0), 440 * 2 ** ((np.nan_to_num(h.pitch) - 69) / 12), 0), int(len(y) / sr * 50)
    return p[np.clip(np.searchsorted(np.asarray(h.clock), np.arange(n) / 50), 0, len(p) - 1)]


def _at(y, sr, to):
    import soxr
    return y if sr == to else soxr.resample(y, sr, to)


def midi(f):
    return np.where(f > 0, 69 + 12 * np.log2(np.maximum(f, 1) / 440), np.nan)


def entry(name, rows, f0):
    """rows: (start, end, sounds, note), and rests wherever there is a hole."""
    out, last = [], 0.
    for a, z, w, p in rows:
        if a - last > .03:
            out.append(["<SP>", a - last, 0, 1])
        elif out:
            out[-1][1] += a - last
        out.append(["en_" + w, z - a, p, 2])
        last = z
    long = len(f0) / 50
    out.append(["<SP>", max(.04, long - last), 0, 1])
    ph, d, n, k = zip(*out)
    ph = " ".join(ph)
    return dict(index=name, language="English", time=[0, round(long * 1000)], duration=" ".join(f"{x:.3f}" for x in d), text=ph, phoneme=ph, note_pitch=" ".join(map(str, n)),
                note_type=" ".join(map(str, k)), f0=" ".join(f"{x:.1f}" for x in f0))


def keep(folder, name, y, sr, e):
    folder.mkdir(parents=True, exist_ok=True)
    sf.write(folder / f"{name}.wav", y, sr)
    (folder / f"{name}.json").write_text(json.dumps([e]))
    return Example(folder / f"{name}.wav", folder / f"{name}.json")


def sentence(path, first, last):
    """One sentence, from just before he opens his mouth to just after he shuts it, as loud as every other."""
    y, sr = sf.read(path, start=first, stop=last)
    n = sr // 50
    e = np.convolve(y ** 2, np.ones(n) / n, "same")
    y = y * .075 / np.sqrt(np.mean(y[e > e.max() * .02] ** 2))
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y, sr


# him
def record(y, sr, much=1.):
    """The same talking with the balance of a finished record instead of a microphone in a booth: less under 300 Hz, more the higher it goes, as loud as before. Five broad bands, the same for whoever
    talks, set by the middle of four records by four different men; nobody's own sound is in them. The model sings as brightly as it is spoken to."""
    from ..sound import bell, fx, shelf
    x = _at(np.stack([y, y], 1).astype("f"), sr, SR)
    z = fx(x, bell(180, -4 * much, .6), bell(700, 2 * much, .7), bell(1500, 5 * much, .7), bell(3000, 9 * much, .6), shelf(5500, 8 * much))
    z = _at(z * np.sqrt((x ** 2).mean() / (z ** 2).mean()), SR, sr)[:len(y), 0]
    return z * min(1, .9 / abs(z).max())


def make(name="him", said=SAID, much=1., between=.1):
    """Him, from nothing but the free recordings. much: how far towards a record's balance; 0 leaves the talking as it was."""
    ys, rows, at = [], [], 0.
    for path, (_, first, last, words) in zip(fetch([q[0] for q in said]), said, strict=True):
        y, sr = sentence(path, first, last)
        q = words.split()
        rows += [(float(a) + at, float(z) + at, w) for w, a, z in zip(q[::3], q[1::3], q[2::3])]
        ys += [y, np.zeros(int(between * sr))]
        at += (len(y) + len(ys[-1])) / sr
    y = np.concatenate(ys[:-1])
    y = y / abs(y).max() * .7
    f0 = pitch(y, sr)
    m, sung = midi(f0), []
    usual = note = np.nanmedian(m)
    slip = abs(m - usual) > 14  # the last hiss of a word, taken for a note two octaves up
    f0[slip], m[slip] = 0, np.nan
    for a, z, w in rows:  # a word he only breathes has the note of the one before
        here = m[int(a * 50):max(int(a * 50) + 1, int(z * 50))]
        note = np.nanmedian(here) if np.isfinite(here).sum() > 2 else note
        sung.append((a, z, w, int(round(note))))
    return keep(REFS, name, record(y, sr, much) if much else y, sr, entry(name, sung, f0))


def him():
    """The singer, for engine.lead(s, TUNE, who=him())."""
    e = Example(REFS / "him.wav", REFS / "him.json")
    if not e.wav.exists() or not e.notes.exists():
        raise SystemExit("he has not been made on this machine yet: python -m soundings.person.who")
    return Singer("him", {"ease": e})


# is he anybody
EAR = "https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM/resolve/main/voxceleb_resnet34_LM.onnx"  # tells speakers apart. WeSpeaker, CC BY 4.0


def voiceprint(*paths):
    """Whose voice this is, as 256 numbers, from one recording or several of the same person. Two prints multiplied together: 1 is the same, 0 is nothing alike."""
    import onnxruntime
    import torch
    import torchaudio
    ear = HIS / "ear.onnx"
    if not ear.exists():
        ear.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(EAR, ear.with_suffix(".part"))
        ear.with_suffix(".part").replace(ear)
    o = onnxruntime.SessionOptions()
    o.intra_op_num_threads = 2
    net = onnxruntime.InferenceSession(str(ear), o, providers=["CPUExecutionProvider"])
    got = [sf.read(p, dtype="float32", always_2d=True) for p in paths]
    y = np.concatenate([_at(y.mean(1), sr, 16000) for y, sr in got])
    rows = y[:len(y) // 400 * 400].reshape(-1, 400)
    loud = (rows ** 2).mean(1)
    y = rows[loud > loud.max() * 1e-4].reshape(1, -1)
    f = torchaudio.compliance.kaldi.fbank(torch.tensor(y / abs(y).max() * 16384), num_mel_bins=80, sample_frequency=16000, window_type="hamming")
    v = net.run(None, {net.get_inputs()[0].name: (f - f.mean(0))[None].numpy()})[0][0]
    return v / np.linalg.norm(v)


def far(paths):
    """How like every man of VCTK he is, at the most over four stretches of each man's talking, and how like two different men there are, counted the same way."""
    kept = HIS / "men.npz"  # their voices as numbers, so that only the first time takes a minute
    if not kept.exists():
        names = {m: [[f"p{m}_{n:03d}" for n in range(k, k + 4)] for k in (1, 5, 9, 13)] for m in MEN}
        here = {p.stem: p for p in fetch([n for four in names.values() for k in four for n in k])}
        with ThreadPoolExecutor(3) as go:
            of = dict(zip(names, go.map(lambda four: [voiceprint(*got) for k in four if (got := [here[n] for n in k if n in here])], names.values())))
        np.savez(kept, **of)
    of = dict(np.load(kept))
    most = lambda a, b: max(float(x @ y) for x in a for y in b)
    two = [most(of[a], of[b]) for i, a in enumerate(MEN) for b in MEN[:i]]
    one = [float(x @ y) for v in of.values() for i, x in enumerate(v) for y in v[:i]]
    print(f"two different men  usually {np.median(two):.2f}, one pair in twenty over {np.percentile(two, 95):.2f}\none man, twice      usually {np.median(one):.2f}")
    made = {q[0][1:4] for q in SAID}
    for p in paths:
        v = [voiceprint(p)]
        near = sorted(((most(v, of[m]), m) for m in MEN), reverse=True)
        print(f"{re.sub('.wav$', '', str(p).rsplit('/', 1)[-1]):20s}", " ".join(f"{m}{'*' if m in made else ''} {x:.2f}" for i, (x, m) in enumerate(near) if i < 5 or m in made))


if __name__ == "__main__":
    if sys.argv[1:2] == ["far"]:
        far(sys.argv[2:])
    else:
        print(make().wav)
