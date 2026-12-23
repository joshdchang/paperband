"""She may move the way he hums, but she has to sing the notes on the page, when the page says."""
import numpy as np
import pytest
import soundfile as sf

from paperband.voice import gesture, mouth
from paperband.voice.throat import RATE
from test_take import hummed

TUNE = [[(.5, 62, .25, "come", 0), (.75, 67, .9, "ON", 2)], [(2.2, 62, .25, "be", 0), (2.45, 64, .25, "FORE", 2), (2.7, 59, .6, "the", 0)]]


@pytest.fixture(scope="module")
def his(tmp_path_factory):
    mouth.SAID.update(come="uh", on="ah", be="ih", fore="aw", the="uh")
    d = tmp_path_factory.mktemp("takes")
    for i, sharp in enumerate((0, .2, -.3)):
        sf.write(d / f"{i}.wav", hummed(sharp), 16000)
    gesture.learn(sorted(d.glob("*.wav")), to=d / "g.npz")
    return gesture.Gestures(d / "g.npz")


def test_she_sings_the_notes_on_the_page(his):
    b = his.perform(TUNE, 0, 4, 1)
    t = np.arange(len(b.pitch)) / RATE
    for line in TUNE:
        for a, p, d, *_ in line:
            held = (t > a + .45 * d) & (t < a + .8 * d)
            assert abs(np.median(b.pitch[held]) - p) < .5, (a, p)


def test_she_is_silent_where_the_page_is(his):
    b = his.perform(TUNE, 0, 4, 1)
    t = np.arange(len(b.pitch)) / RATE
    sung = b.force > .1
    assert sung[(t > .8) & (t < 1.4)].all()
    assert not sung[(t < .25) | ((t > 1.85) & (t < 1.98)) | (t > 3.6)].any()


def test_past_a_note_he_never_goes_far():
    n = 200
    since = np.linspace(0, 1, n)
    over = gesture._near(np.full(n, 3.0), since, 1 - since, 5, np.nan)  # three half tones too high, all the way through
    assert over[since < .85].max() < .36
    under = gesture._near(np.full(n, -3.0), since, 1 - since, 5, np.nan)
    assert under[0] < -2.5 and abs(under[n // 2]) < .36
