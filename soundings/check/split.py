"""Split a reference into drums, bass, voice and the rest, for measuring only. Runs in .venv-ears; use soundings split NAME FILE [from s]."""
import os
import sys
import time
from pathlib import Path

import soundfile as sf
import torch

from .. import MODELS

os.environ["TORCH_HOME"] = str(MODELS / "demucs")
from demucs.apply import apply_model  # noqa: E402  (they read that when they load)
from demucs.pretrained import get_model  # noqa: E402

torch.set_num_threads(4)
d, t = Path(sys.argv[1]), time.time()
m = get_model("htdemucs").eval()
x, sr = sf.read(d / "mix.wav", dtype="float32", always_2d=True)
w = torch.from_numpy(x.T.copy())
r = w.mean(0)
a, s = r.mean(), r.std()
with torch.no_grad():
    o = apply_model(m, ((w - a) / s)[None], shifts=1, split=True, overlap=.25, progress=False)[0] * s + a
for n, y in zip(m.sources, o):
    sf.write(d / f"{n}.wav", y.numpy().T, sr, subtype="FLOAT")
print("split in", round(time.time() - t), "s")
