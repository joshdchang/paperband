"""The man. Nobody was recorded for him: three men who let their voices be used (VocalSet, CC BY 4.0) each sing a page that was written for this, their three throats are averaged into one and
made a little bigger, and what comes out is the example the model sings from. So he is two steps away from anybody, and the averaging is what makes him nobody.

    from soundings.person.who import him
    engine.lead(s, TUNE, who=him())             his full voice unless a line asks for another: Line(manner="quiet")

python -m soundings.person.who              make him again from the free recordings, from nothing
python -m soundings.person.who far [a.wav]  how like he is to each man he was made from, next to how like two strangers are

His manners are one man because all of them are the same three men in the same shares through the same size of throat. Only what the three were doing differs: belting for `full`, breathing for `quiet`."""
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
from . import Example, Singer, engine

REFS, HIS = VOICES / "refs", VOICES / "him"
SET = "https://zenodo.org/api/records/1442513/files/VocalSet11.zip/content"  # VocalSet, CC BY 4.0
MEN = {"m4": 1.0, "m11": 1.0, "m7": 1.0}  # whose throats, and how much of each. The first one's breath and grain are the ones that are heard
BIGGER = 1.05  # his throat is this much longer than theirs, on average
SEED, STEPS = 7, 24

# What the three of them sing. Words and tune were written for this and are nobody's song: "*" is a rest, otherwise sounds, note, seconds.
FULL = """* 0 .35 OW1 62 .5 AH0-N-D 62 .2 DH-AH0 62 .18 R-IH1 64 .3 V-ER0 62 .25 K-EY1-M 66 .55 AH1-P 64 .28 T-IH0 62 .18 DH-AH0 62 .18 D-AO1-R 69 1.05 * 0 .3 AH0-N-D 66 .2 AY1 66 .26 S-T-UH1-D 67 .5
 DH-EH1-R 66 .32 K-AO1-L 64 .4 IH0-NG 62 .22 Y-AO1-R 62 .24 N-EY1-M 66 1.1 * 0 .35 AH0-N-D 62 .2 N-OW1 64 .36 B-AA2 64 .22 D-IY0 62 .2 K-EY1-M 57 .9 * 0 .35"""  # oh and the river came up to the door, and I stood there calling your name, and nobody came
QUIET = """* 0 .35 AY1 48 .25 L-EH1-F-T 50 .25 DH-AH0 48 .17 T-R-AH1-K 50 .25 B-AY1 48 .17 DH-AH0 47 .17 S-AY1-D 48 .42 AH1-V 47 .17 DH-AH0 45 .17 R-OW1-D 43 .55 * 0 .5 AH0-N-D 45 .17 AY1 47 .25 W-AO1-K-T 48 .34
 AA1-N 47 .25 HH-OW1-M 50 .6 * 0 .35 IH0-N 48 .17 DH-AH0 47 .17 M-AO1-R 47 .2 N-IH0-NG-Z 47 .24 R-EY1-N 45 .95 * 0 .45 N-OW1 48 .24 B-AA2 48 .17 D-IY0 47 .15 AE1-S-K-T 50 .34 M-IY1 48 .25 W-EH1-R 47 .32
 AY1-D 45 .25 B-IH1-N 43 .5 * 0 .35"""  # I left the truck by the side of the road and I walked on home in the morning's rain, nobody asked me where I'd been
MANNERS = {"full": ("belt", FULL), "quiet": ("breathy", QUIET)}
SR, N, HOP = engine.AT, 2048, 256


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
def pitch(y, sr=SR):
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


def page(name, text):
    """A page above, as the model reads it."""
    t, rows, w = 0., [], text.split()
    for q, p, d in zip(w[::3], w[1::3], w[2::3]):
        if q != "*":
            rows.append((round(t, 3), round(t + float(d), 3), q, int(p)))
        t += float(d)
    f = np.zeros(int(round(t * 50)))
    for a, z, _, p in rows:
        f[int(a * 50):int(z * 50)] = 440 * 2 ** ((p - 69) / 12)
    return entry(name, rows, f)


def keep(folder, name, y, sr, e):
    folder.mkdir(parents=True, exist_ok=True)
    sf.write(folder / f"{name}.wav", y, sr)
    (folder / f"{name}.json").write_text(json.dumps([e]))
    return Example(folder / f"{name}.wav", folder / f"{name}.json")


def vowels(man, how, seconds=4.2):
    """One of the three going up and down a chord on "ah" and then "oh", belting it or breathing it: all the model is ever given of him."""
    ys, rows, at = [], [], 0.
    for path, sound in zip(fetch([f"{man}_arpeggios_{how}_{v}" for v in "ao"]), ("AA1", "OW1")):
        y, sr = sf.read(path)
        y = (y if y.ndim == 1 else y.mean(1))[:int(seconds * sr)]
        y = y / abs(y).max() * .6
        m = midi(pitch(y, sr))
        near = [m[max(0, i - 2):i + 3] for i in range(len(m))]
        q = np.array([np.round(np.nanmedian(x)) if np.isfinite(x).sum() > 2 else 0 for x in near])
        edge = np.r_[0, np.flatnonzero(np.diff(q)) + 1, len(q)]
        held = [[a / 50, z / 50, int(q[a])] for a, z in zip(edge, edge[1:]) if q[a] and z - a > 5]
        for a, z in zip(held, held[1:]):
            a[1] = z[0] if z[0] - a[1] < .15 else a[1]
        rows += [(a + at, z + at, sound, p) for a, z, p in held]
        ys.append(y)
        at += len(y) / sr
    y = np.concatenate(ys)
    return keep(HIS / "vowels", f"{man}-{how}", y, sr, entry(f"{man}-{how}", rows, pitch(y, sr)))


def sung(name, text, example, seed=SEED, steps=STEPS):
    """The page sung from an example, through the one queue."""
    out = HIS / "sung" / f"{name}.wav"
    if not out.exists() or out.stat().st_mtime < example.wav.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        meta, part, log = out.with_suffix(".json"), out.with_suffix(".part.wav"), out.with_suffix(".log")
        meta.write_text(json.dumps([page(name, text)]))
        ask = [f"reference_metadata_file={example.notes}", f"target_metadata_file={meta}", "control=score", f"seed={seed}", f"num_steps={steps}"]
        if engine.run(engine.command("--voice-ref", example.wav, *(x for o in ask for x in ("--request-option", o)), "--out", part), log, 7200):
            raise SystemExit(f"{name} was not sung: {log.read_text(errors='replace')[-600:]}")
        part.replace(out)
        print("sung", name, flush=True)
    return out


# three throats into one
def outline(y):
    """The smooth shape the mouth and throat give each moment, riding the tops of the overtones."""
    import librosa
    s = np.log(np.abs(librosa.stft(y, n_fft=N, hop_length=HOP)) + 1e-6)
    q = SR // 330
    w = np.zeros(N)
    w[:q] = w[-q + 1:] = 1
    w[q] = w[-q] = .5
    smooth = lambda x: np.fft.rfft(np.fft.irfft(x, axis=0) * w[:, None], axis=0).real
    for _ in range(3):
        s = np.maximum(s, smooth(s))
    return smooth(s)


def abreast(a, b):
    """For each moment of a, the moment of b that is the same sound."""
    import librosa
    f = lambda y: librosa.util.normalize(librosa.feature.mfcc(y=y, sr=SR, n_mfcc=14, hop_length=HOP, n_fft=N)[1:], axis=1)
    x = f(a)
    way = librosa.sequence.dtw(x, f(b), global_constraints=True, band_rad=.04)[1]
    total, count = np.zeros(x.shape[1]), np.zeros(x.shape[1])
    np.add.at(total, way[:, 0], way[:, 1])
    np.add.at(count, way[:, 0], 1)
    return np.round(total / np.maximum(count, 1)).astype(int)


def blend(takes, shares, bigger=1.):
    """Several men on the same page: the first one's breath, grain and pitch, everybody's throat."""
    import librosa
    ys = [y / np.sqrt((y ** 2).mean()) * .08 for y in takes]
    ys = [y[:min(map(len, ys))] for y in ys]
    shapes = [outline(y) for y in ys]
    level = lambda e: e.mean(0, keepdims=True)
    mix = 0
    for i, (e, share) in enumerate(zip(shapes, shares)):
        e = e if not i else e[:, np.clip(abreast(ys[0], ys[i]), 0, e.shape[1] - 1)]
        mix = mix + share * (e - level(e))
    k = np.arange(N // 2 + 1)
    mix = np.stack([np.interp(np.minimum(k * bigger, N // 2), k, m) for m in (mix / sum(shares)).T], 1)
    move = np.clip(mix - (shapes[0] - level(shapes[0])), -2.8, 2.8)
    move = np.apply_along_axis(lambda v: np.convolve(v, np.ones(3) / 3, "same"), 1, move)
    return librosa.istft(librosa.stft(ys[0], n_fft=N, hop_length=HOP) * np.exp(move), hop_length=HOP, length=len(ys[0]))


def warm(y, most=-7., chest=3., before=.3):
    """High up he keeps his chest: the bite (2 to 5 kHz) never nearer the body than `most` dB, the low of his voice up by `chest`. And silence until he starts."""
    import librosa
    y, k, e = y.copy(), int(before * SR), int(.15 * SR)
    y[:k] = 0
    y[k:k + 720] *= np.linspace(0, 1, 720)
    y[-e:] *= np.linspace(1, 0, e)
    z, hz = librosa.stft(y, n_fft=N, hop_length=HOP), np.arange(N // 2 + 1) * SR / N
    m = np.nan_to_num(midi(pitch(y)))
    m = m[np.clip((np.arange(z.shape[1]) * HOP / SR * 50).astype(int), 0, len(m) - 1)]
    db = lambda lo, hi: 10 * np.log10((np.abs(z[(hz >= lo) & (hz < hi)]) ** 2).sum(0) + 1e-9)
    glide = lambda v: np.convolve(v, np.hanning(13) / np.hanning(13).sum(), "same")
    over = glide(np.where(m > 0, np.clip((db(1900, 5200) - db(80, 1100) - most) * .8, 0, 9), 0))
    high = glide(np.clip((m - 60) / 6, 0, 1))
    move = chest * high * np.interp(hz, [90, 170, 700, 1100], [0, 1, 1, 0])[:, None] - over * np.interp(hz, [1300, 2000, 5000, 6500], [0, 1, 1, .6])[:, None]
    y = librosa.istft(z * 10 ** (move / 20), hop_length=HOP, length=len(y))
    return y / abs(y).max() * .7


# him
def make():
    """Him, from nothing but the free recordings. Every step already done is kept."""
    for manner, (how, text) in MANNERS.items():
        takes = [sf.read(sung(f"{manner}-{m}", text, vowels(m, how)))[0] for m in MEN]
        y, e = warm(blend(takes, list(MEN.values()), BIGGER)), page(f"him-{manner}", text)
        y = np.pad(y, (0, max(0, int(e["time"][1] / 1000 * SR) - len(y))))
        e["f0"] = " ".join(f"{x:.1f}" for x in pitch(y))
        print(keep(REFS, f"him-{manner}", y, SR, e).wav, round(len(y) / SR, 1), "s", flush=True)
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


def far(paths=()):
    """How like every man of VocalSet he is, at the most over four things each sang or said, and how like two different men there are, counted the same way."""
    men = [f"m{i}" for i in range(1, 12)]
    names = [f"{m}_{k}" for m in men for k in ALIKE if (m, k) != ("m8", "row_straight")]
    prints = {p.stem: voiceprint(p) for p in fetch(names)}
    of = {m: [v for n, v in prints.items() if n.split("_")[0] == m] for m in men}
    most = lambda a, b: max(float(x @ y) for x in a for y in b)
    two = [most(of[a], of[b]) for i, a in enumerate(men) for b in men[:i]]
    one = [float(x @ y) for v in of.values() for i, x in enumerate(v) for y in v[:i]]
    print(f"two different men   usually {np.median(two):.2f}, one pair in twenty over {np.percentile(two, 95):.2f}\none man, two songs  usually {np.median(one):.2f}")
    for p in paths or [e.wav for e in him().manners.values()]:
        v = [voiceprint(p)]
        near = sorted(((most(v, of[m]), m) for m in men), reverse=True)
        print(f"{re.sub('.wav$', '', str(p).rsplit('/', 1)[-1]):20s}", " ".join(f"{m}{'*' if m in MEN else ''} {x:.2f}" for x, m in near))


if __name__ == "__main__":
    far(sys.argv[2:]) if sys.argv[1:2] == ["far"] else make()
