"""People who sing single syllables, on a bank of two made-up ones: what must be true whoever is in it."""
import json

import numpy as np
import pytest
import soundfile as sf

from paperband import SR
from paperband.person import vocal
from paperband.voice import people


def throat(note, seconds, lead):
    """lead seconds of mouth, soft, and then the vowel."""
    t = np.arange(int((lead + seconds + .1) * SR)) / SR
    f = 440 * 2 ** ((note - 69) / 12)
    y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, 16)) * .1
    return (y * np.where(t < lead, .05, 1) * np.clip((lead + seconds + .08 - t) / .08, 0, 1)).astype("f")


@pytest.fixture(autouse=True)
def bank(monkeypatch, tmp_path):
    index = {}
    for name, low in (("man", 48), ("woman", 64)):
        (tmp_path / name).mkdir()
        rows = []
        for w, long, lead in (("la", .9, .06), ("dum", .4, .05), ("ah", 1.5, .02)):
            for note in (low, low + 3, low + 6, low + 8, low + 10):
                sf.write(tmp_path / name / f"{w}_{note}.flac", throat(note, long, lead), SR)
                rows.append(dict(file=f"{w}_{note}.flac", says=w, note=note, true=note, shake=5, vowel=lead, ends=lead + long))
        index[name] = dict(about=f"a {name}", units=rows)
    index["alone"] = dict(about="a man who only sings alone", units=[], vowels=[])
    (tmp_path / "index.json").write_text(json.dumps(index))
    monkeypatch.setattr(people, "HOME", tmp_path)
    people.index.cache_clear()
    people._unit.cache_clear()
    yield
    people.index.cache_clear()
    people._unit.cache_clear()


@pytest.mark.parametrize("says, note, long", [("la", 50, .3), ("la", 53, .9), ("ah", 49, 4.), ("dum", 47, .3), ("sha", 51, .5), ("bom", 48, 1.2), ("hm", 50, .8)])
def test_a_syllable_is_on_its_note_and_as_long_as_it_was_asked_to_be(says, note, long):
    x, vowel = people.one("man", note, says, long)
    p = people.nearest(vocal.pitch(x), note)[int((vowel + .1) * 200): int((vowel + long - .05) * 200)]
    assert np.nanmedian(p) == pytest.approx(note, abs=.12)
    e = np.sqrt((x[: len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(1))
    assert (np.flatnonzero(e > e.max() * .1)[-1] / 200 - vowel) == pytest.approx(long, abs=.15)
    assert vowel < .14


def test_the_same_note_again_is_not_the_same_sound():
    a, b = (people.one("man", 50, "la", .5, go=g)[0] for g in (0, 1))
    n = min(len(a), len(b))
    assert np.corrcoef(a[:n], b[:n])[0, 1] < .98


def test_harder_is_louder_and_brighter():
    soft, hard = (people.one("man", 50, "la", .6, hard=h)[0] for h in (.4, 1.2))
    top = lambda v: (np.abs(np.fft.rfft(v))[int(1200 * len(v) / SR):] ** 2).sum() / (v ** 2).sum()
    assert hard.std() > 2 * soft.std() and top(hard) > 1.5 * top(soft)


def test_everybody_sings_his_own_part_in_his_own_octave_and_the_same_way_every_time():
    who = people.crew((("low", "man", 1, -.5, 0, 0), ("high", "woman", 1, .5, .4, 0)))
    parts = dict(low=[(.5, 50, .5, "la")], high=[(1.5, 55, .5, "la", 1.1)])
    a, b = people.sing(3 * SR, parts, who), people.sing(3 * SR, parts, who)
    assert a.shape == (3 * SR, 2) and np.array_equal(a, b)
    dry = people.sing(3 * SR, parts, who, dry=True)
    left, right = (dry[int(s * SR): int((s + .5) * SR)].std(0) for s in (.5, 1.5))
    assert left[0] > left[1] and right[1] > right[0]
    f = np.abs(np.fft.rfft(dry[int(1.6 * SR): int(1.95 * SR), 1] * np.hanning(int(.35 * SR)), 2 ** 17))
    assert 69 + 12 * np.log2(np.argmax(f) * SR / 2 ** 17 / 440) == pytest.approx(67, abs=.4)
    assert not dry[int(1.2 * SR): int(1.35 * SR)].any()


def test_a_chord_is_shared_out():
    who = people.crowd(4)
    z = people.sing(2 * SR, dict(all=[(.3, 48, 1, "ah"), (.3, 52, 1, "ah")]), who, dry=True)
    f = np.abs(np.fft.rfft(z.sum(1)[int(.5 * SR): int(1.2 * SR)]))
    at = lambda note: f[int(440 * 2 ** ((note - 69) / 12) * .7) - 3: int(440 * 2 ** ((note - 69) / 12) * .7) + 4].max()
    assert min(at(48), at(52), at(60), at(64)) > 3 * max(at(50), at(57))


def test_everybody_has_breathed_in_when_it_is_time():
    x = people.breath(3 * SR, [1.5], people.crowd(5))
    assert x[int(.9 * SR): int(1.4 * SR)].std() > 5 * x[int(1.48 * SR): int(1.6 * SR)].std() + 1e-9


def test_a_crowd_leaves_out_whoever_has_no_syllables_yet():
    assert {w.bank for w in people.crowd(8)} == {"man", "woman"}
