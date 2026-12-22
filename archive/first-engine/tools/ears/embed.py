"""Pretrained audio embeddings, one vector per clip, cached on disk.

Three models that were trained on different things, so they hear different things:
  clap - LAION CLAP (HTSAT), contrastive audio/text, 48 kHz, general sound + music
  mert - MERT v1 95M, self-supervised on music, 24 kHz (mean of all layers' means)
  ast  - Audio Spectrogram Transformer fine-tuned on AudioSet, 16 kHz
A trivial baseline, `mfcc` (mean and std of 20 MFCCs + deltas), shows what a
non-learned measure sees.
"""

import hashlib
import numpy as np
import torch
import librosa
from . import LAB

torch.set_num_threads(4)
RATES = {"clap": 48000, "mert": 24000, "ast": 16000, "mfcc": 16000}
_models = {}


def _load(name):
    if name in _models:
        return _models[name]
    from transformers import AutoFeatureExtractor, AutoModel, AutoProcessor
    if name == "clap":
        from transformers import ClapModel
        m = ClapModel.from_pretrained("laion/clap-htsat-unfused").eval()
        p = AutoProcessor.from_pretrained("laion/clap-htsat-unfused")
    elif name == "mert":
        m = AutoModel.from_pretrained("m-a-p/MERT-v1-95M", trust_remote_code=True).eval()
        p = AutoFeatureExtractor.from_pretrained("m-a-p/MERT-v1-95M", trust_remote_code=True)
    elif name == "ast":
        from transformers import ASTModel
        m = ASTModel.from_pretrained("MIT/ast-finetuned-audioset-10-10-0.4593").eval()
        p = AutoFeatureExtractor.from_pretrained("MIT/ast-finetuned-audioset-10-10-0.4593")
    _models[name] = (m, p)
    return m, p


@torch.inference_mode()
def embed_batch(name, clips):
    """clips: list of mono float arrays at RATES[name]. Returns (n, d)."""
    if name == "mfcc":
        out = []
        for x in clips:
            c = librosa.feature.mfcc(y=x, sr=16000, n_mfcc=20)
            d = librosa.feature.delta(c)
            out.append(np.concatenate([c.mean(1), c.std(1), d.std(1)]))
        return np.array(out, "f")
    m, p = _load(name)
    sr = RATES[name]
    if name == "clap":
        inp = p(audio=list(clips), sampling_rate=sr, return_tensors="pt")
        out = m.get_audio_features(**inp)
        if not torch.is_tensor(out):
            out = out.pooler_output
        return out.numpy()
    if name == "mert":
        # This model's remote code ignores output_hidden_states under current
        # transformers, so the 12 encoder layers are read with forward hooks.
        inp = p(list(clips), sampling_rate=sr, return_tensors="pt", padding=True)
        got = []
        hooks = [L.register_forward_hook(lambda mod, a, o: got.append(o[0] if isinstance(o, tuple) else o)) for L in m.encoder.layers]
        try:
            last = m(**inp).last_hidden_state
        finally:
            for h in hooks:
                h.remove()
        h = torch.stack(got[:-1] + [last])  # layer outputs, final one after layer norm
        return h.mean(2).permute(1, 0, 2).reshape(len(clips), -1).numpy()
    if name == "ast":
        inp = p(list(clips), sampling_rate=sr, return_tensors="pt")
        return m(**inp).pooler_output.numpy()


def key(x, sr, tag=""):
    return hashlib.sha1(np.ascontiguousarray(x, "f").tobytes() + f"{sr}{tag}".encode()).hexdigest()[:20]


def embed(name, clips, sr, cache=None, batch=8):
    """Embed clips given at rate sr, with an on-disk cache keyed by content."""
    cache = cache or (LAB / "cache" / name)
    cache.mkdir(parents=True, exist_ok=True)
    keys = [key(x, sr) for x in clips]
    out = [None] * len(clips)
    todo = []
    for i, k in enumerate(keys):
        f = cache / (k + ".npy")
        if f.exists():
            out[i] = np.load(f)
        else:
            todo.append(i)
    for j in range(0, len(todo), batch):
        idx = todo[j : j + batch]
        xs = [librosa.resample(np.asarray(clips[i], "f"), orig_sr=sr, target_sr=RATES[name]) if sr != RATES[name] else np.asarray(clips[i], "f") for i in idx]
        e = embed_batch(name, xs)
        for i, v in zip(idx, e):
            np.save(cache / (keys[i] + ".npy"), v)
            out[i] = v
    return np.array(out)
