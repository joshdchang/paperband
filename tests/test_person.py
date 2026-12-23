"""The singer with words, without the model: that the right sounds reach the right notes, and that what comes back is laid down clean."""
import json
import threading
import time

import numpy as np
import pytest
import soundfile as sf

from soundings import SR
from soundings.person import Example, Line, Note, Singer, as_written, engine, words
from soundings.person.words import say


def heard(text, **how):
    pieces = text.split()
    return " ".join("-".join(q.sounds) for q in say(pieces, [2 if p.isupper() else 0 for p in pieces], **how))


@pytest.mark.parametrize("page, sounds", [
    ("the KITCH en stopped TALK ing", "DH-AH0 K-IH1-CH AH0-N S-T-AA1-P-T T-AO1-K IH0-NG"),
    ("SOME bo dy's MOTH er", "S-AH1-M B-AA2 D-IY0-Z M-AH1-DH ER0"),
    ("the ICE cream a WAY", "DH-IY0 AY1-S K-R-IY1-M AH0 W-EY1"),
    ("the RIV er from HERE", "DH-AH0 R-IH1-V ER0 F-R-AH1-M HH-IY1-R"),
    ("two FIN gers", "T-UW1 F-IH1-NG G-ER0-Z"),  # the g goes to the second note
    ("some one ELSE", "S-AH1-M W-AH2-N EH1-L-S"),  # and no syllable ends on a w
    ("it IS n't MINE", "IH1-T IH1-Z AH0-N-T M-AY1-N"),
    ("EV er y", "EH1-V ER0 IY0"),
    ("EV ery", "EH1-V R-IY0"),  # the same word on two notes instead of three
    ("the WIND is", "DH-AH0 W-IH1-N-D IH1-Z"),
    ("LAND ~", "L-AE1-N-D L-AE1-N-D"),
])
def test_the_page_cuts_words_its_own_way(page, sounds):
    assert heard(page) == sounds


def test_small_words_beside_each_other_stay_words():
    """"now here" is not "nowhere", "in a" is not somebody called Ina, and a comma ends a word."""
    whole = lambda t: [t.split()[a:z] for a, z in words.group(t.split())]
    assert whole("now here in a car") == [["now"], ["here"], ["in"], ["a"], ["car"]]
    assert whole("HER ons in the DRIVE way") == [["HER", "ons"], ["in"], ["the"], ["DRIVE", "way"]]
    assert whole("be, FORE") == [["be,"], ["FORE"]]


def test_a_song_has_the_last_word():
    assert heard("come OHN", spelt={"ohn": "on"}) == "K-AH1-M AA1-N"
    assert heard("the WIND er", sounds={"winder": "W-AY1-N-D-ER0"}) == "DH-AH0 W-AY1-N-D ER0"


def test_words_no_dictionary_has():
    said = say("runnin' nooo glim mer iest snor kle zipp".split())
    assert "-".join(said[0].sounds) == "R-AH1-N-IH0-N" and "-".join(said[1].sounds) == "N-OW1"
    assert all(any(words.vowel(p) for p in q.sounds) for q in said)
    assert not say(["blorv"])[0].known, "a word worked out from its spelling has to say so"


ROW = [("v", [(1., 62, .25, "the", 0), (1.25, 62, .5, "STREET", 2), (1.75, 60, .125, "in", 0), (1.875, 59, .12, "its", 0), (2., 62, .8, "SOCKS", 2), (2.8, 64, .6, "~", 0)]), ("v", [(5., 62, 1., "ON", 2)])]


def test_as_written_is_the_page():
    lines = as_written(ROW)
    assert [r.index for r in lines] == [0, 1] and [n.pitch for n in lines[0].notes] == [50, 50, 48, 47, 50, 52] and lines[0].end == pytest.approx(3.4)


def test_every_word_has_room_and_nobody_overlaps():
    """A note shorter than its sounds is left out by the model without a word, so short ones borrow from their neighbours."""
    (p,) = engine.pieces(as_written(ROW)[:1])
    row = p.cells[0]
    assert all(c.end - c.start >= c.least - 1e-6 for c in row)
    assert all(a.end <= b.start + 1e-9 for a, b in zip(row, row[1:]))
    assert row[1].mouth < 1.25 - .1 and row[1].start == pytest.approx(1.25) and row[5].start == pytest.approx(3.4 - .6)  # str comes before the beat and the vowel is on it


def test_the_model_is_told_the_whole_piece():
    (p,) = engine.pieces(as_written(ROW)[:1])
    w = engine.written(p)
    n = len(w["phoneme"].split())
    assert all(len(w[k].split()) == n for k in ("duration", "note_pitch", "note_type")) and "f0" not in w
    assert w["note_type"].split()[-2] == "3" and sum(map(float, w["duration"].split())) == pytest.approx(w["time"][1] / 1000, abs=.01)


def test_a_held_word_stays_open_and_shuts_at_the_end():
    (p,) = engine.pieces(as_written([("v", [(1, 62, .6, "TONGUE", 2), (1.6, 64, .4, "~", 1), (2, 62, 1.6, "~", 1)])]))
    w = engine.written(p)
    assert w["phoneme"].split() == ["<SP>", "en_T-AH1", "en_AH1", "en_AH1", "en_AH1-NG", "<SP>"] and w["note_type"].split() == ["1", "2", "3", "3", "3", "1"]
    assert .1 < float(w["duration"].split()[4]) < .3 and float(w["duration"].split()[3]) > 1.3


def test_only_a_single_s_gets_a_head_start():
    row = engine.pieces(as_written([("v", [(1, 62, .5, "SEA", 2), (1.5, 62, .5, "STAY", 2), (2, 62, .5, "COME", 2)])]))[0].cells[0]
    assert [c.note.start - c.start for c in row] == pytest.approx([engine.HISS, 0, 0])


def test_the_pitch_stops_where_the_voice_does():
    line = Line("v", 0, (Note(1, 1.6, 50, "SOCKS", 2, bend=((-.1, -2), (.1, 0), (.6, 1))), Note(1.6, 2.4, 52, "LOW", 2)))
    (p,) = engine.pieces([line])
    f = engine.curve(p)
    at = lambda t: f[round((t - p.start) / engine.FRAME)]
    assert at(.95) == 0 and at(1.52) == 0  # in the s, and in the ks
    assert 69 + 12 * np.log2(at(1.3) / 440) == pytest.approx(50.4, abs=.15) and at(1.58) > 0  # l has a pitch
    assert len(engine.written(p)["f0"].split()) == len(f)


def sung(p, loud):
    t = np.arange(round((p.end - p.start) * SR)) / SR + p.start
    y = np.zeros(len(t), "f")
    for row, v in zip(p.cells, loud):
        k = (t > row[0].start) & (t < row[-1].end)
        y[k] = v * np.sin(2 * np.pi * 150 * t[k])
    return engine.Sung("x", y, p.start, p, 1, None)


def test_joins_do_not_click_or_jump():
    lines = as_written([("v", [(1., 62, 1.5, "ON", 2)]), ("v", [(3.2, 62, 1.5, "ON", 2)]), ("v", [(5.6, 62, 1.5, "ON", 2)])])
    a, b = engine.pieces(lines, longest=4.5)
    y = engine.lay([sung(a, (.5, .05)), sung(b, (.2,))], 8 * SR)
    loud = [np.std(y[round(t * SR): round((t + .8) * SR)]) for t in (1.3, 3.5, 5.9)]
    assert max(loud) / min(loud) < 1.1
    gaps = np.concatenate([y[round(2.6 * SR): round(3.05 * SR)], y[round(4.8 * SR): round(5.4 * SR)]])
    assert abs(gaps).max() < 1e-4
    soft = engine.lay([sung(engine.pieces([Line("v", 0, (Note(1, 2.5, 50, "ON", 2, hard=.5),))])[0], (.5,))], 4 * SR)
    assert 20 * np.log10(np.std(soft[round(1.3 * SR): 2 * SR]) / loud[0]) == pytest.approx(-7.2, abs=.6)


@pytest.fixture
def pretend(tmp_path, monkeypatch):
    """A singer who writes down what he is asked for and hums."""
    (tmp_path / "him.wav").write_bytes(b"him")
    (tmp_path / "him.json").write_text("[]")
    asked = []

    def run(cmd, log, seconds):
        rows = json.loads(open(cmd[cmd.index("--request-sequence") + 1]).read())
        for r in rows:
            (piece,) = json.loads(open(r["options"]["target_metadata_file"]).read())
            asked.append(r["options"]["seed"])
            sf.write(f"{cmd[cmd.index('--out-dir') + 1]}/{r['id']}.wav", .1 * np.ones(24 * piece["time"][1]), 24000)
        log.write_text("")
        return 0
    monkeypatch.setattr(engine, "KEPT", tmp_path / "sung")
    monkeypatch.setattr(engine, "run", run)
    monkeypatch.setattr(engine, "command", lambda *more, **_: list(map(str, more)))
    return Singer("him", {"": Example(tmp_path / "him.wav", tmp_path / "him.json")}), asked


def test_nothing_is_sung_twice(pretend):
    him, asked = pretend
    lines = as_written(ROW)
    first = engine.takes(lines, him, seeds=(1, 2))
    n = len(asked)
    assert n == 4 and [len(r) for r in first] == [2, 2]
    engine.takes(lines, him, seeds=(1, 2))
    assert len(asked) == n
    later = [Line(r.section, r.index, tuple(Note(q.start + 7, q.end + 7, q.pitch, q.word, q.lean) for q in r.notes)) for r in lines]
    engine.takes(later, him, seeds=(1,))
    assert len(asked) == n, "the same line at another place in the song is the same take"
    engine.takes(lines + later, him, seeds=(1,))
    assert sorted(asked[n:]) == ["1001", "1001"], "but in one song nobody sings a chorus twice the same"


def test_two_sing_and_the_rest_go_in_the_order_they_came(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "VOICES", tmp_path)
    (tmp_path / "slots/line").mkdir(parents=True)
    (tmp_path / "slots/line/00000000000000000001-1-1").touch()  # somebody who died waiting
    now, most, order, lock = [0], [0], [], threading.Lock()

    def go(i):
        with engine.turn(2):
            with lock:
                order.append(i)
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(.7)
            with lock:
                now[0] -= 1
    crowd = [threading.Thread(target=go, args=(i,)) for i in range(6)]
    for t in crowd:
        t.start()
        time.sleep(.03)
    [t.join(20) for t in crowd]
    assert most[0] == 2 and now[0] == 0 and order == sorted(order)
    assert not list((tmp_path / "slots/line").iterdir())


def test_a_chorus_that_comes_back_is_doubled():
    tune = [("h1", [(0, 60, 1, "ON", 2)]), ("v2", [(2, 60, 1, "OUT", 2)]), ("h2", [(4, 60, 1, "ON", 2)])]
    assert engine.again(tune) == ("h2",)
