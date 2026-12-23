"""A whisper that can be understood. A small free speech model (Kokoro 82M, Apache 2.0) says the words; everything that was a voice in it is thrown away, and what its mouth did is given to plain breath.
So nobody is recorded and nobody is imitated: there is no pitch in it at all, only a mouth.

    whisper.say("nˈɑk twˈIs, ɪf jʊɹ əwˈAk.", .85)      (samples, 2), about as fast as somebody says it to one person; the letters are the ones in models/kokoro/tokenizer.json (I is eye, A is ay, O is oh)
    whisper.pieces(x, [(from, to), ..])                  cut it between words, to put them on a beat

First tried as shaped noise with our own table of consonants: a speech recogniser heard "hot spice if you're a". This one it hears word for word. python -m paperband.voice.whisper fetches the model (90 MB)."""
import json
import urllib.request
from functools import lru_cache

import numpy as np
import soxr
from scipy.signal import istft, stft

from .. import BANKS, SR
from ..sound import band, bell, comp, fx, trim

HOME = BANKS.parent / "models" / "kokoro"
FROM = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/"
VOICES = "af_nicole af_heart af_bella af_kore af_sarah am_adam am_michael am_fenrir am_onyx am_puck bf_emma bf_isabella bm_george bm_lewis bm_fable af_alloy af_aoede af_jessica af_nova af_river af_sky am_echo am_eric am_liam bf_alice bf_lily bm_daniel".split()
WIN, HOP = 960, 120


@lru_cache(None)
def model():
    import onnxruntime
    how = onnxruntime.SessionOptions()
    how.intra_op_num_threads = 2
    return onnxruntime.InferenceSession(HOME / "model_quantized.onnx", how), json.loads((HOME / "tokenizer.json").read_text())["model"]["vocab"]


def spoken(letters, speed=.85, who="af_nicole"):
    run, letter = model()
    ids = [letter[c] for c in letters]
    style = np.fromfile(HOME / f"{who}.bin", "<f4").reshape(-1, 1, 256)[len(ids)]
    x = run.run(None, dict(input_ids=np.array([[0, *ids, 0]], "i8"), style=style, speed=np.array([speed], "f4")))[0].reshape(-1)
    return soxr.resample(x, 24000, SR)


def breathed(x, seed=1):
    """What the mouth did in x, done to breath. Two ears an inch from it hear almost the same."""
    f, _, Z = stft(x, SR, nperseg=WIN, noverlap=WIN - HOP)
    c = np.fft.irfft(np.log(np.abs(Z) + 1e-7), axis=0)  # smooth over the voice's own overtones and keep the mouth
    q = np.arange(len(c))
    c *= np.clip((150 - np.minimum(q, len(c) - q)) / 50, 0, 1)[:, None]
    mouth = np.exp(np.fft.rfft(c, axis=0).real)
    loud = np.abs(Z) ** 2
    voiced = loud[f < 900].sum(0) / (loud.sum(0) + 1e-9)
    tilt = np.clip((f / 500.) ** .7, .12, 3.2)[:, None] ** voiced[None]  # a whisper has far less bottom than a voice; an s stays an s
    rng, out = np.random.default_rng(seed), []
    air = rng.standard_normal(len(x))
    for _ in range(2):
        N = stft(air + .3 * rng.standard_normal(len(x)), SR, nperseg=WIN, noverlap=WIN - HOP)[2]
        out.append(istft(N * mouth * tilt, SR, nperseg=WIN, noverlap=WIN - HOP)[1][:len(x)])
    n = min(map(len, out))
    return np.stack([y[:n] for y in out], 1).astype("f")


def voiced(x, notes):
    """The same mouth with a little voice in it, on our notes: what is under a whisper when somebody nearly sings. notes: [(second in x, midi)], straight from one to the next.
    Laid under breathed(x) it is one person. A second singer under a whisper, however quiet, was heard as a second person."""
    f, _, Z = stft(x, SR, nperseg=WIN, noverlap=WIN - HOP)
    c = np.fft.irfft(np.log(np.abs(Z) + 1e-7), axis=0)
    q = np.arange(len(c))
    c *= np.clip((130 - np.minimum(q, len(c) - q)) / 50, 0, 1)[:, None]
    mouth, loud = np.exp(np.fft.rfft(c, axis=0).real), np.abs(Z) ** 2
    open_ = np.clip((loud[f < 900].sum(0) / (loud.sum(0) + 1e-9) - .35) / .3, 0, 1) * np.clip(loud.sum(0) / loud.sum(0).max() / .01, 0, 1)
    rng, t = np.random.default_rng(len(x)), np.arange(len(x)) / SR
    knots = np.arange(0, t[-1] + .2, .05)
    pitch = np.full(len(t), float(notes[0][1])) + np.interp(t, knots, np.cumsum(rng.normal(0, .05, len(knots))) * np.exp(-knots) + rng.normal(0, .06, len(knots)))
    for (_, a), (when, b) in zip(notes, notes[1:]):
        pitch += (b - a) * np.clip((t - when + .025) / .05, 0, 1)
    pitch -= .5 * np.exp(-t / .05) + .6 * np.clip((t - t[-1] + .16) / .16, 0, 1)
    hz = 440 * 2 ** ((pitch - 69) / 12)
    turn = 2 * np.pi * np.cumsum(hz) / SR
    pulse = sum(np.cos(h * turn) * np.clip((6000 - h * hz) / 1500, 0, 1) for h in range(1, int(6000 / hz.min()) + 1)) / np.sqrt(SR / 2 / hz.mean())
    y = istft(stft(pulse, SR, nperseg=WIN, noverlap=WIN - HOP)[2] * mouth * open_, SR, nperseg=WIN, noverlap=WIN - HOP)[1][: len(x)]
    return np.pad(y, (0, len(x) - len(y))).astype("f")


@lru_cache(None)
def say(letters, speed=.85, seed=1, who="af_nicole"):
    y = breathed(spoken(letters, speed, who), seed)
    y = fx(band(y, 90, 14000), bell(200, 4, .8), bell(3000, -1.5, .8), comp(-24, 2.2, 3, 80))
    return trim(y / np.abs(y).max() * .7, .01, .05)


def pieces(y, cuts):
    return [trim(y[round(a * SR): round(b * SR)].copy(), .006, .012) for a, b in cuts]


if __name__ == "__main__":
    HOME.mkdir(parents=True, exist_ok=True)
    for q in ("onnx/model_quantized.onnx", "tokenizer.json", *(f"voices/{v}.bin" for v in VOICES)):
        to = HOME / q.split("/")[-1]
        if not to.exists():
            urllib.request.urlretrieve(FROM + q, to)
