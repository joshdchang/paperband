"""The man. Nobody was recorded for him. Two young men who let their voices be used (VocalSet, CC BY 4.0) go up and down a chord, one after the other, on nothing but "ah" and "oh". The model is told that
this is one man, and sings every song as him. So it never hears either of them say a word, and the voice that comes out is neither.

    from soundings.person.who import him
    engine.lead(s, TUNE, who=him())             at ease, singing, unless a line asks for another: Line(manner="quiet")

python -m soundings.person.who              make him again from the free recordings, from nothing
python -m soundings.person.who far A.wav    how like a take of him is to each man of VocalSet, next to how like two strangers are

His manners are one man because both are the same two, in the same order. Only what they were doing differs: a plain straight tone for `ease`, breath for `quiet`. Nobody belts: a belted example
made him old, nasal and operatic. And he isn't sung into being first: an example that was itself sung by the model made him stiff."""
import io
import json
import re
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

from .. import VOICES
from . import Example, Singer

REFS, HIS = VOICES / "refs", VOICES / "him"
SET = "https://zenodo.org/api/records/1442513/files/VocalSet11.zip/content"  # VocalSet, CC BY 4.0
MEN = (("m7", "a"), ("m6", "o"))  # who, on which vowel, in turn
MANNERS = {"ease": "straight", "quiet": "breathy"}  # his manner, and what the two were doing


# the free recordings
class _Web(io.RawIOBase):
    """A big zip somewhere else, read a piece at a time: two gigabytes stay where they are and a dozen small files come here."""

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
    """These recordings of VocalSet, kept in VOICES/him/from."""
    to = HIS / "from"
    to.mkdir(parents=True, exist_ok=True)
    want = [n for n in names if not (to / f"{n}.wav").exists()]

    def some(mine):
        if not mine:
            return
        z = zipfile.ZipFile(io.BufferedReader(_Web(SET), 1 << 18))
        where = {p.rsplit("/", 1)[-1].replace(" ", ""): p for p in z.namelist() if "__MACOSX" not in p}
        for n in mine:
            part = to / f"{n}.part"
            part.write_bytes(z.read(where[f"{n}.wav"]))
            part.replace(to / f"{n}.wav")
            print("fetched", n, flush=True)

    with ThreadPoolExecutor(6) as go:
        list(go.map(some, [want[i::6] for i in range(6)]))
    return [to / f"{n}.wav" for n in names]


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


def vowels(name, how, seconds=4.2):
    """The men in turn, each going up and down a chord on one vowel, plainly or on the breath: all the model is ever given of them."""
    ys, rows, at = [], [], 0.
    for path, (_, v) in zip(fetch([f"{man}_arpeggios_{how}_{v}" for man, v in MEN]), MEN):
        y, sr = sf.read(path)
        y = (y if y.ndim == 1 else y.mean(1))[:int(seconds * sr)]
        y = y / np.sqrt((y ** 2).mean()) * .1
        n = int(.02 * sr)
        y[:n] *= np.linspace(0, 1, n)
        y[-n:] *= np.linspace(1, 0, n)
        m = midi(pitch(y, sr))
        near = [m[max(0, i - 2):i + 3] for i in range(len(m))]
        q = np.array([np.round(np.nanmedian(x)) if np.isfinite(x).sum() > 2 else 0 for x in near])
        edge = np.r_[0, np.flatnonzero(np.diff(q)) + 1, len(q)]
        held = [[a / 50, z / 50, int(q[a])] for a, z in zip(edge, edge[1:]) if q[a] and z - a > 5]
        for a, z in zip(held, held[1:]):
            a[1] = z[0] if z[0] - a[1] < .15 else a[1]
        rows += [(a + at, z + at, {"a": "AA1", "o": "OW1", "e": "EH1", "u": "UW1"}[v], p) for a, z, p in held]
        ys.append(y)
        at += len(y) / sr
    y = np.concatenate(ys)
    y = y / abs(y).max() * .6
    return keep(REFS, name, y, sr, entry(name, rows, pitch(y, sr)))


# him
def make():
    """Him, from nothing but the free recordings."""
    for manner, how in MANNERS.items():
        print(vowels(f"him-{manner}", how).wav, flush=True)
    return him()


def him():
    """The singer, for engine.lead(s, TUNE, who=him()). His first manner is the one he usually has."""
    got = {m: Example(REFS / f"him-{m}.wav", REFS / f"him-{m}.json") for m in MANNERS}
    if not all(e.wav.exists() and e.notes.exists() for e in got.values()):
        raise SystemExit("he has not been made on this machine yet: python -m soundings.person.who")
    return Singer("him", got)


# is he anybody
EAR = "https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM/resolve/main/voxceleb_resnet34_LM.onnx"  # tells speakers apart. WeSpeaker, CC BY 4.0
ALIKE = ("row_straight", "row_spoken", "dona_straight", "caro_straight")  # what every man of VocalSet sang or said in words


def voiceprint(path, seconds=None):
    """Whose voice this is, as 256 numbers. Two prints multiplied together: 1 is the same, 0 is nothing alike."""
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
    y, sr = sf.read(path, dtype="float32")
    y = _at(y if y.ndim == 1 else y.mean(1), sr, 16000)
    rows = y[:len(y) // 400 * 400].reshape(-1, 400)
    loud = (rows ** 2).mean(1)
    y = rows[loud > loud.max() * 1e-4].reshape(1, -1)
    f = torchaudio.compliance.kaldi.fbank(torch.tensor(y / abs(y).max() * 16384), num_mel_bins=80, sample_frequency=16000, window_type="hamming")
    v = net.run(None, {net.get_inputs()[0].name: (f - f.mean(0))[None].numpy()})[0][0]
    return v / np.linalg.norm(v)


def far(paths):
    """How like every man of VocalSet he is, at the most over four things each sang or said, and how like two different men there are, counted the same way."""
    men = [f"m{i}" for i in range(1, 12)]
    names = [f"{m}_{k}" for m in men for k in ALIKE if (m, k) != ("m8", "row_straight")]
    prints = {p.stem: voiceprint(p) for p in fetch(names)}
    of = {m: [v for n, v in prints.items() if n.split("_")[0] == m] for m in men}
    most = lambda a, b: max(float(x @ y) for x in a for y in b)
    two = [most(of[a], of[b]) for i, a in enumerate(men) for b in men[:i]]
    one = [float(x @ y) for v in of.values() for i, x in enumerate(v) for y in v[:i]]
    print(f"two different men   usually {np.median(two):.2f}, one pair in twenty over {np.percentile(two, 95):.2f}\none man, two songs  usually {np.median(one):.2f}")
    for p in paths:
        v = [voiceprint(p)]
        near = sorted(((most(v, of[m]), m) for m in men), reverse=True)
        print(f"{re.sub('.wav$', '', str(p).rsplit('/', 1)[-1]):20s}", " ".join(f"{m}{'*' if m in dict(MEN) else ''} {x:.2f}" for x, m in near))


if __name__ == "__main__":
    far(sys.argv[2:]) if sys.argv[1:2] == ["far"] else make()
