"""Offline CPU rendering with the six stock TIGER DS v106 ONNX graphs.

All weights stay under lab/shortcut-neural. See its README for license and setup.
"""

from functools import cache
from pathlib import Path

import numpy as np
import onnxruntime as ort

LAB = Path(__file__).resolve().parents[2] / "lab" / "shortcut-neural"
BANK = LAB / "models" / "tiger"
RATE = 44100
HOP = 512
DT = HOP / RATE
DUR = BANK / "dsdur" / "files"
PITCH = BANK / "dspitch" / "files"
ACOUSTIC = BANK / "dsacoustic"
VOCODER = BANK / "dsvocoder"


@cache
def _pool():
    # All sessions share two compute threads. ORT also starts a monitor thread.
    ort.set_global_thread_pool_sizes(2, 1)
    ort.disable_telemetry_events()


@cache
def _graph(folder, name):
    _pool()
    options = ort.SessionOptions()
    options.use_per_session_threads = False
    options.enable_mem_pattern = False
    return ort.InferenceSession(
        str(folder / (name + ".onnx")), options, providers=["CPUExecutionProvider"]
    )


@cache
def _alphabet(folder):
    # The pitch model has a different phone inventory and different token IDs.
    return {p: i for i, p in enumerate((folder / "phonemes.txt").read_text().splitlines())}


def _tokens(folder, phones):
    ids = _alphabet(folder)
    return np.array([[ids[p] for p in phones]], dtype=np.int64)


@cache
def _profiles(folder):
    modes = ("fresh", "disco", "vinyl", "electric")
    return np.stack([np.fromfile(folder / f"tiger_{m}.emb", dtype="<f4") for m in modes])


def _mix(folder, drive):
    """Use the voicebank's own soft, standard, mature and power performance modes."""
    drive = np.clip(np.asarray(drive, np.float32), 0, 1)
    soft = np.interp(drive, [0.15, 0.4, 0.65, 0.90], [0.74, 0.46, 0.18, 0.0])
    full = np.interp(drive, [0.4, 0.78, 1.0], [0.0, 0.08, 0.46])
    warm = np.interp(drive, [0.15, 0.50, 0.90], [0.1, 0.22, 0.15])
    weights = np.stack([1 - soft - full - warm, soft, warm, full], axis=1)
    return (weights.astype(np.float32) @ _profiles(folder))[None, :, :]


def durations(phones, counts, lengths, pitches, intensity):
    """Predict an unquantized duration, in frames, for each ARPAbet-derived token."""
    enc, mask = _graph(DUR, "linguistic").run(
        None,
        {
            "tokens": _tokens(DUR, phones),
            "word_div": np.array([counts], np.int64),
            "word_dur": np.array([lengths], np.int64),
        },
    )
    return _graph(DUR, "dur").run(
        None,
        {
            "encoder_out": enc,
            "x_masks": mask,
            "ph_midi": np.repeat(np.rint(pitches).astype(np.int64), counts)[None],
            "spk_embed": _mix(DUR, np.repeat(intensity, counts)),
        },
    )[0][0]


def intonation(phones, lengths, pitches, notes, rests, intensity, steps=12):
    """Generate a connected note-level pitch performance in MIDI space."""
    duration = np.array([lengths], np.int64)
    enc, _ = _graph(PITCH, "linguistic").run(
        None,
        {
            "tokens": _tokens(PITCH, phones),
            "ph_dur": duration,
        },
    )
    shape = (1, sum(lengths))
    return _graph(PITCH, "pitch").run(
        None,
        {
            "encoder_out": enc,
            "ph_dur": duration,
            "note_midi": np.array([pitches], np.float32),
            "note_rest": np.array([rests], np.bool_),
            "note_dur": np.array([notes], np.int64),
            "pitch": np.full(shape, 60, np.float32),
            "expr": np.full(shape, 1.0, np.float32),
            "retake": np.ones(shape, np.bool_),
            "spk_embed": _mix(PITCH, intensity),
            "steps": np.array(steps, np.int64),
        },
    )[0][0]


def perform(phones, lengths, midi, intensity, steps=16, depth=0.55, shift=0.0):
    """Synthesize a connected phrase with TIGER's bundled 128-bin log10 vocoder."""
    if not len(midi) == sum(lengths) == len(intensity) or min(lengths) < 1:
        raise ValueError("Mismatched duration, pitch or intensity track")
    f0 = (440.0 * np.exp2((np.asarray(midi) - 69.0) / 12.0)).astype(np.float32)[None]
    (mel,) = _graph(ACOUSTIC, "acoustic").run(
        None,
        {
            "tokens": _tokens(ACOUSTIC, phones),
            "durations": np.array([lengths], np.int64),
            "f0": f0,
            "gender": np.full_like(f0, shift),
            "velocity": np.ones_like(f0),
            "spk_embed": _mix(ACOUSTIC, intensity),
            "steps": np.array(steps, np.int64),
            "depth": np.array(depth, np.float32),
        },
    )
    (wav,) = _graph(VOCODER, "tgm_hifigan").run(None, {"mel": mel, "f0": f0})
    return wav[0]
