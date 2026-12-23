"""What a listening model thinks it hears. paperband ears, paperband name, paperband names, paperband blame.

It is a namer, not a judge. It can tell you a thing sounds like beeps or like heavy metal, and which part is to blame. It scored a song Josh
disliked as high as one he loved, so never quote it as proof that something is good."""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch

from .. import MODELS, SONG

os.environ.update(HF_HOME=str(MODELS / "hf"), HF_HUB_OFFLINE=os.environ.get("HF_HUB_OFFLINE", "1"))
from transformers import ClapModel, ClapProcessor  # noqa: E402  (it reads those two when it loads)

torch.set_num_threads(3)
MODEL = "laion/clap-htsat-unfused"
m, pr = ClapModel.from_pretrained(MODEL).eval(), ClapProcessor.from_pretrained(MODEL)


def unit(o):
    v = o if isinstance(o, torch.Tensor) else o.pooler_output
    return (v / v.norm(dim=-1, keepdim=True)).numpy()


def text(xs):
    with torch.no_grad():
        return unit(m.get_text_features(**pr(text=xs, return_tensors="pt", padding=True)))


def clip(p, a=0, d=9):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(d), "-i", str(p), "-ar", "48000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, timeout=60).stdout, "f4")
    return x * (.1 / (x.std() + 1e-9))


def heard(xs):
    with torch.no_grad():
        try:
            i = pr(audio=xs, sampling_rate=48000, return_tensors="pt")
        except Exception:
            i = pr(audios=xs, sampling_rate=48000, return_tensors="pt")
        return unit(m.get_audio_features(**i))


def share(clips, say):
    s = heard(clips) @ text(say).T * float(m.logit_scale_a.exp())
    e = np.exp(s - s.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


THINGS = """children playing outside|children laughing|children shouting hooray|children saying goodbye|a crowd of adults|people screaming|a lawn sprinkler|water spray|a bicycle bell|
a bicycle wheel spinning|a doorbell|a music box|an ice cream truck|a wooden door slamming|a squeaky door|a squeaky playground swing|a basketball bouncing|a ball bouncing|footsteps running|
a skateboard rolling|a dog barking|a bird singing|crickets at night|a firework whistle|a firework exploding|a camera shutter|a lawn mower|an engine|a car horn|a train whistle|a slide whistle|
a rubber band being plucked|a guitar string|blowing across a bottle|wind|electrical hum|a car door closing|a drum|gunshots|a soda can opening|static noise|a machine|ping pong|a flute|marbles and coins|a telephone ringing""".replace("\n", "").split("|")
say = [q for r in (SONG / "song/listen.txt").read_text().splitlines() if (q := r.strip()) and q[0] != "#"]
what, *rest = sys.argv[1:]
if what == "song":  # the middle of every section
    form = json.loads((SONG / "build/form.json").read_text())
    jobs = [(k, max(a, (a + z) / 2 - 4.5), min(9, z - a)) for k, (a, z) in form.items() if z - a > 2]
    for (k, *_), r in zip(jobs, share([clip(rest[0], a, d) for _, a, d in jobs], say)):
        print(f"%{k:10s}", "; ".join(f"{say[i]} {r[i] * 100:.0f}" for i in np.argsort(-r)[:3]))
elif what == "name":  # name FILE "a phone ringing" "a bicycle bell" ... : can it be recognised?
    r = share([clip(rest[0])], rest[1:])[0]
    print("%", "; ".join(f"{rest[1 + i]} {r[i] * 100:.0f}" for i in np.argsort(-r)))
elif what == "names":  # names FILE ... : what is each of these, from a long list of ordinary things?
    things = text(["the sound of " + q for q in THINGS])
    clips = [(Path(f).stem, x) for f in rest if len(x := clip(f)) > 4800]
    for i in range(0, len(clips), 8):
        for (name, _), v in zip(clips[i:i + 8], heard([x for _, x in clips[i:i + 8]])):
            q = things @ v
            print(f"%{name:16s}", " | ".join(f"{THINGS[k]} {q[k]:.2f}" for k in np.argsort(-q)[:4]))
elif what == "blame":  # every clip in build/blame, one part missing from each
    files = sorted(Path(rest[0] if rest else SONG / "build/blame").glob("*.wav"), key=lambda p: p.stem != "everything")
    R = share([clip(p) for p in files], say)
    top = np.argsort(-R[0])[:4]
    print("%" + " " * 22, " | ".join(say[i][:24].ljust(24) for i in top))
    for p, r in zip(files, R):
        print(f"%{p.stem:22s}", " | ".join(f"{r[i] * 100:3.0f} ({(r[i] - R[0][i]) * 100:+4.0f})".ljust(24) for i in top))
