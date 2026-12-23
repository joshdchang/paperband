"""The man's examples as the model reads them. Nothing here sings or fetches anything."""
import json

import numpy as np
import pytest
import soundfile as sf

from soundings.person import who

pytest.importorskip("librosa")


@pytest.fixture
def two(monkeypatch, tmp_path):
    """Two made-up men, each holding C3 and then E3."""
    sr, paths = 24000, []
    t = np.arange(int(1.5 * sr)) / sr
    for man, loud in (("one", .1), ("two", .8)):
        y = np.concatenate([sum(np.sin(2 * np.pi * 440 * 2 ** ((n - 69) / 12) * k * t) / k for k in range(1, 12)) for n in (48, 52)])
        paths.append(tmp_path / f"{man}.wav")
        sf.write(paths[-1], y / abs(y).max() * loud, sr)
    monkeypatch.setattr(who, "fetch", lambda names: paths)
    monkeypatch.setattr(who, "REFS", tmp_path / "refs")
    return who.vowels("him-ease", "straight")


def test_the_model_can_read_him(two):
    e = json.loads(two.notes.read_text())[0]
    assert len({len(e[k].split()) for k in ("phoneme", "duration", "note_pitch", "note_type")}) == 1
    assert sum(map(float, e["duration"].split())) == pytest.approx(len(e["f0"].split()) / 50, abs=.05)
    assert e["time"][1] < 10000


def test_it_is_told_what_the_two_men_sang_and_in_what_order(two):
    e = json.loads(two.notes.read_text())[0]
    sung = [(w, int(p)) for w, p in zip(e["phoneme"].split(), e["note_pitch"].split()) if w != "<SP>"]
    assert [x for i, x in enumerate(sung) if not i or x != sung[i - 1]] == [("en_AA1", 48), ("en_AA1", 52), ("en_OW1", 48), ("en_OW1", 52)]


def test_neither_man_is_louder_than_the_other(two):
    y, sr = sf.read(two.wav)
    a, b = np.array_split(y, 2)
    assert a.std() == pytest.approx(b.std(), rel=.05)
