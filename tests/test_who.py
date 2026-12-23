"""The man's example as the model reads it. Nothing here sings or fetches anything."""
import json

import numpy as np
import pytest
import soundfile as sf

from soundings.person import who

pytest.importorskip("librosa")
SR = 48000


@pytest.fixture
def two(monkeypatch, tmp_path):
    """Two made-up men, one quiet on C3 and one loud on E3, each with half a second of nothing before he speaks."""
    t = np.arange(int(1.5 * SR)) / SR
    for man, note, loud in (("one", 48, .1), ("two", 52, .8)):
        y = sum(np.sin(2 * np.pi * 440 * 2 ** ((note - 69) / 12) * k * t) / k for k in range(1, 12))
        sf.write(tmp_path / f"{man}.wav", np.r_[np.zeros(SR // 2), y / abs(y).max() * loud], SR)
    monkeypatch.setattr(who, "fetch", lambda names: [tmp_path / f"{n}.wav" for n in names])
    monkeypatch.setattr(who, "REFS", tmp_path / "refs")
    said = "AA1 .1 .7  OW1 .7 1.6"
    return who.make(much=0, said=(("one", int(.4 * SR), 2 * SR, said), ("two", int(.4 * SR), 2 * SR, said)))


def test_the_model_can_read_him(two):
    e = json.loads(two.notes.read_text())[0]
    assert len({len(e[k].split()) for k in ("phoneme", "duration", "note_pitch", "note_type")}) == 1
    assert sum(map(float, e["duration"].split())) == pytest.approx(len(e["f0"].split()) / 50, abs=.05)
    assert sf.info(two.wav).duration == pytest.approx(e["time"][1] / 1000, abs=.05)


def test_it_is_told_what_each_man_said_when_and_on_what_note(two):
    e = json.loads(two.notes.read_text())[0]
    ends = np.cumsum(np.array(e["duration"].split(), float))
    said = [(w, int(p), round(float(z), 1)) for w, p, z in zip(e["phoneme"].split(), e["note_pitch"].split(), ends) if w != "<SP>"]
    assert said == [("en_AA1", 48, .7), ("en_OW1", 48, 1.6), ("en_AA1", 52, 2.4), ("en_OW1", 52, 3.3)]


def test_neither_man_is_louder_than_the_other(two):
    y, sr = sf.read(two.wav)
    a, b = np.array_split(y, 2)
    assert a.std() == pytest.approx(b.std(), rel=.05)


def test_every_word_he_is_made_of_is_inside_its_recording_and_in_order():
    for name, first, last, words in who.SAID:
        t = np.array([x for i, x in enumerate(words.split()) if i % 3], float)
        assert (np.diff(t) >= 0).all() and t[0] > 0 and t[-1] < (last - first) / SR, name
    assert {q[0][1:4] for q in who.SAID} <= set(who.MEN)


def test_a_records_balance_is_brighter_and_no_louder_and_keeps_the_timing():
    y = np.random.default_rng(1).normal(size=SR) * .05
    z = who.record(y, SR)
    share = lambda x, a, z: (abs(np.fft.rfft(x)[a:z]) ** 2).sum() / (abs(np.fft.rfft(x)) ** 2).sum()
    assert len(z) == len(y) and z.std() == pytest.approx(y.std(), rel=.02)
    assert share(z, 2000, 4000) > 1.5 * share(y, 2000, 4000) and share(z, 100, 300) < share(y, 100, 300) / 2
