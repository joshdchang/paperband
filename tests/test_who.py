"""The man's page, and how his voice is kept warm up high. Nothing here sings or fetches anything."""
import numpy as np
import pytest

from soundings.person import engine, who

pytest.importorskip("librosa")


def vowel(f0, formants, seconds=1.2):
    """A buzz through a throat with these resonances."""
    t = np.arange(int(seconds * who.SR)) / who.SR
    y = np.zeros_like(t)
    for k in range(1, int(9000 / f0)):
        y += sum(1 / (1 + ((k * f0 - f) / 90) ** 2) for f in formants) * np.sin(2 * np.pi * k * f0 * t)
    return y / abs(y).max() * .5


@pytest.mark.parametrize("text", [who.EASE, who.QUIET])
def test_a_page_is_one_the_model_can_read(text):
    e = who.page("x", text)
    n = {k: len(e[k].split()) for k in ("phoneme", "duration", "note_pitch", "note_type")}
    assert len(set(n.values())) == 1
    assert sum(map(float, e["duration"].split())) == pytest.approx(len(e["f0"].split()) / 50, abs=.05)
    assert e["time"][1] < 11000  # an example is under about ten seconds
    assert {p for w in e["phoneme"].split() if w != "<SP>" for p in w[3:].split("-")} <= {p + s for p in list(engine.TAKES) for s in [""]} | {v + s for v in engine.words.VOWELS for s in "012"}


def test_he_keeps_his_chest_up_high_and_starts_from_silence():
    y = who.warm(vowel(370, (500, 3000), 1.5))
    s = lambda x, lo, hi: 10 * np.log10((np.abs(np.fft.rfft(x)[int(lo * 1.5):int(hi * 1.5)]) ** 2).sum())
    was = vowel(370, (500, 3000), 1.5)
    assert abs(y[:int(.29 * who.SR)]).max() < .02
    assert s(y, 2000, 5000) - s(y, 80, 1100) < s(was, 2000, 5000) - s(was, 80, 1100) - 3
