"""The orchestra plays the notes it is given: the right pitch in the right octave, on time, and a line without holes in it."""
import numpy as np
import pytest

from paperband import SR, instruments

SEATS = dict(violins=(56, 70, 81, 91), violas=(49, 61, 74), cellos=(37, 51, 65), basses=(29, 38, 50), one_violin=(60, 75, 90), wood_flute=(62, 74, 91), wood_clarinet=(52, 66, 82), wood_bassoon=(36, 50, 70),
             far_horns=(41, 55, 66), concert_harp=(45, 56, 80), timpani=(40, 43, 46), grand=(31, 59, 79))


def pitch(y, key):
    """The strongest thing within a semitone and a half of the key, if nothing an octave below it is as strong."""
    n = 1 << 18
    s = np.abs(np.fft.rfft(y * np.hanning(len(y)), n))
    at = lambda k: int(440 * 2 ** ((k - 69) / 12) * n / SR)
    i = at(key - 1.5) + int(np.argmax(s[at(key - 1.5): at(key + 1.5)]))
    assert s[i] > .002 * s.max() and (key < 40 or s[at(key - 12.5): at(key - 11.5)].max() < .5 * s[i])
    return 69 + 12 * np.log2(i * SR / n / 440)


@pytest.mark.parametrize("name", SEATS)
def test_right_note(name):
    for key in SEATS[name]:
        y = instruments.play(name, [(.3, key, 1.6, .5)], 2.4, 3).mean(1)[int(.7 * SR): int(1.7 * SR)]
        assert abs(pitch(y, key) - key) < .25, (key, pitch(y, key))


@pytest.mark.parametrize("name", ["violins", "violas", "cellos", "wood_flute", "wood_clarinet"])
def test_a_line_has_no_holes(name):
    line = [62, 64, 66, 67, 64, 62]
    y = instruments.play(name, [(.3 + .5 * i, k, .5, .5) for i, k in enumerate(line)], 4, 3).mean(1)
    e = np.sqrt(np.convolve(y ** 2, np.ones(1440) / 1440, "same"))[int(.6 * SR): int(3.1 * SR)]
    assert 20 * np.log10(e.min() / np.median(e)) > -14


@pytest.mark.parametrize("name, how", [("violas", "short"), ("cellos", "pluck"), ("basses", "pluck"), ("wood_clarinet", "short")])
def test_short_notes_are_on_time(name, how):
    y = instruments.play(name, [(.5 + 1.5 * i, 60 if name != "basses" else 43, .15, .7, how) for i in range(4)], 7, 3).mean(1)
    for i in range(4):
        e = np.convolve(np.abs(y[int((.42 + 1.5 * i) * SR): int((.62 + 1.5 * i) * SR)]), np.ones(240) / 240, "same")
        e = e[: int(.11 * SR)] if how == "pluck" else e  # a plucked low string beats, and may be loudest long after the finger has left it
        first = np.argmax(e > .5 * e.max()) / SR - .08
        assert abs(first) < .03, first
