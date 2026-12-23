"""The guitarist who listens: every change has its reason, the same music gives the same part, and the song has the last word."""
import pytest

from soundings.instruments.guitar import STANDARD, solid
from soundings.instruments.guitar import accompany
from soundings.score import Score

CHORDS = {k: (40, [52, 56, 59]) for k in ("E", "A", "B")}
NOTES = dict(E=[52, 59, 64], A=[45, 52, 57], B=[47, 54, 59])
# two lines and the room after each: bars 1-2 and 5-6
TUNE = [("v", [(b * 1.6 + .4 * q, 64, .38, "la", 0) for b in bars for q in (range(4) if b % 4 == 0 else range(2))]) for bars in ((0, 1), (4, 5))]


@pytest.fixture
def s():
    return Score(150, [("v", 8), ("c", 8)], ["E", "E", "A", "A", "E", "B", "A", "B"] * 2, CHORDS, lead=0, tail=1)


def beats(play, bar):
    return {q: r for q, *r in play(bar)}


def test_the_same_music_gives_the_same_part(s):
    a, b = (accompany.Part(s, TUNE, dict(v=.4, c=.8)).eighths(NOTES) for _ in range(2))
    assert all(a(k) == b(k) for k in range(s.total))


def test_a_line_that_ends_is_answered_and_a_pair_of_bars_is_not_the_same_bar_twice(s):
    part = accompany.Part(s, TUNE, dict(v=.4, c=.8))
    play = part.eighths(NOTES)
    under, after = beats(play, 1)[0], beats(play, 1)[2.5]
    assert after[1] > 1.2 * under[1]            # harder
    assert after[2] < under[2]                  # the palm is off
    assert len(after[0]) > len(under[0]) or after[3] > under[3]
    assert "answers the line that just ended" in part.why(1, 1)
    assert play(2) != play(3)


def test_the_hand_stops_when_eight_bars_are_over_and_digs_in_before_something_bigger(s):
    play = accompany.Part(s, (), dict(v=.4, c=.8)).eighths(NOTES)
    rising = [r[1] for _, r in sorted(beats(play, 7).items())][-4:]
    assert rising == sorted(rising)
    assert max(beats(play, 15)) <= 2.6


def test_an_answer_at_the_end_of_eight_bars_is_the_last_thing_heard(s):
    line = [("c", [(15 * 1.6 + .4 * q, 64, .38, "la", 0) for q in (0, 1)])]
    assert max(beats(accompany.Part(s, line, dict(c=.8)).eighths(NOTES), 15)) == 2.5


def test_every_missing_or_changed_stroke_has_a_reason(s):
    part = accompany.Part(s, TUNE, dict(v=.4, c=.8))
    for hand in (part.strum, part.pick, lambda: part.eighths(NOTES)):
        hand()
        assert part.said and all(why for *_, why in part.said)


def test_the_song_has_the_last_word(s):
    part = accompany.Part(s, TUNE, dict(v=.4), but={(2, 1): None, (3, .5): dict(what="F", hard=.9)})
    play = part.strum()
    assert 4 not in beats(play, 2)
    assert beats(play, 3)[2][:2] == [.9, "u4"]
    assert play(9) == []                        # a section nobody gave a size is silent


def test_the_songs_own_page_is_kept_where_nothing_happens(s):
    page = lambda bar: [(0, .7, "D", 1), (4, .4, "d", 1), (6, .3, "u3", 1), (12, .5, "d", 1)]
    play = accompany.Part(s, (), dict(v=.5, c=.5), page=page).strum()
    assert play(2) == [(0, .7, "D", 1), (4, .4, "d", 1), (6, .3, "u3", 1), (12, .5, "d", 1)]


def test_a_line_of_single_notes_keeps_nearly_all_of_them_and_gets_off_her_note(s):
    notes = [(.2 * i + .001, 64 if i == 2 else 71 + i % 3, 1., .6, 5, "pick") for i in range(32)]
    got = accompany.Part(s, TUNE, dict(v=.4, c=.8)).answer(notes)
    assert 64 not in [m for _, m, *_ in got]
    assert len(got) >= 27
    under, alone = ([v for t, _, _, v, *_ in got if a < t < b] for a, b in ((.1, 2.2), (2.6, 6)))
    assert sum(alone) / len(alone) > 1.25 * sum(under) / len(under)


def test_a_finger_does_not_knock_louder_than_its_note():
    """The recurring little plunk of One House to the Left: on soft high notes the wood was within 1 to 6 dB of the string."""
    import numpy as np
    notes = [(.1 + .3 * i, 76, .28, .2 if i % 2 else .9, 5, "tap") for i in range(12)]
    strings, knocks = solid.played(round(4.2 * 48000), notes, 3, STANDARD, "middle", parts=True)
    y = sum(strings)
    size = lambda x, t: 20 * np.log10(np.sqrt(np.mean(x[round(t * 48000):][:1200] ** 2)) + 1e-9)
    assert max(size(knocks, t) - size(y, t) for t, *_ in notes) < -8
