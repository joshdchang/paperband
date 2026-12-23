"""What tells a pedal steel from a horn or a fiddle: where the sound stops, that a note falls, a hush before it is picked again, and no two grips alike."""
import numpy as np

from paperband.instruments.guitar import pedalsteel as steel

SR = 48000


def alone(strings, seconds=3.0, **how):
    return steel.play(round(seconds * SR), strings, 5, **dict(dict(wet=0, far=0), **how)).mean(1)


def loud(y, a, z, low=0, high=24000):
    y = y[round(a * SR): round(z * SR)]
    s, f = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2, np.fft.rfftfreq(len(y), 1 / SR)
    return 10 * np.log10(s[(f >= low) & (f < high)].sum() + 1e-12)


def test_it_stops_where_the_loudspeaker_does():
    y = alone([[(.1, [(0, 69)], 2, .8)]])
    assert loud(y, .3, .8, 3800) < loud(y, .3, .8) - 22  # the first version had 11


def test_a_held_note_falls():
    y = alone([[(.1, [(0, 69)], 2.4, .8)]])
    assert 2 < loud(y, .2, .4) - loud(y, 1.0, 1.2) < 14


def test_a_finger_lies_on_the_string_before_it_is_picked_again():
    row = [(.1 + .8 * i, [(0, 69)], .8, .8) for i in range(6)]
    y = alone([row], 5.5)
    hush = [loud(y, .1 + .8 * i - .03, .1 + .8 * i - .005) - loud(y, .1 + .8 * i - .25, .1 + .8 * i - .225) for i in range(1, 6)]
    assert min(hush) < -10


def test_a_pedal_pulls_one_string_while_the_other_stays_and_the_bar_moves_both():
    assert steel.pedalled([[(0, [(0, 57)], 1, .5)], [(.02, [(0, 69), (.5, 71)], 1, 1)]])[1, 0]
    assert not steel.pedalled([[(0, [(0, 57), (.5, 59)], 1, .5)], [(.02, [(0, 69), (.5, 71)], 1, 1)]])[1, 0]
    assert not steel.pedalled([[(0, [(0, 69), (.5, 71)], 1, .5)]])[0, 0]


def test_one_hand_plays_a_grip_and_no_two_are_alike():
    rows = [[(t, [(0, 57)], .9, .5) for t in (0, 1, 2)], [(t + .02, [(0, 69)], .9, 1) for t in (0, 1, 2)]]
    h = steel.grips(rows, np.random.default_rng(1), 1.0)
    assert h[0, 0]["slow"] == h[1, 0]["slow"] and [h[0, 0]["order"], h[1, 0]["order"]] == [0, 1]
    assert len({round(h[1, j]["slow"], 3) for j in range(3)}) == 3
    machine = steel.grips(rows, np.random.default_rng(1), 0.0)
    assert {machine[1, j]["slow"] for j in range(3)} == {1.0} and machine[1, 0]["lift"] == 0
