"""What Josh hears and a score doesn't: a line that pulses, a pitch that stands still, sides with nothing in them."""
import numpy as np

from paperband.check import alive, space

T = np.arange(6 * alive.SR) / alive.SR
STEPS = np.array([57, 60, 62, 60, 64, 62, 60, 57])[np.minimum((T / .75).astype(int), 7)]


def line(dip, shake=0.0):
    """Eight joined notes. dip: dB it sinks at every join. shake: cents the pitch wanders."""
    hz = 440 * 2 ** ((STEPS + shake / 100 * np.sin(2 * np.pi * 1.7 * T) - 69) / 12)
    into = np.minimum(T % .75, .75 - T % .75)
    return sum(np.sin(k * 2 * np.pi * np.cumsum(hz) / alive.SR) / k for k in range(1, 8)) * .1 * 10 ** (-dip * np.exp(-(into / .03) ** 2) / 20)


def test_a_line_that_pulses_is_told_from_one_breath():
    smooth, pulses = (np.median(alive.measure(*alive.traced(line(d)))["sinks"]) for d in (2, 14))
    assert smooth < 4 and pulses > 8


def test_a_pitch_on_a_ruler_is_told_from_one_that_lives():
    ruler, lives = (np.median(alive.measure(*alive.traced(line(2, c)))["drifts"]) for c in (0, 15))
    assert ruler < 5 and lives > 12


def test_empty_sides_are_told_from_full_ones():
    rng = np.random.default_rng(1)
    middle, sides = rng.normal(0, .1, (2, 4 * space.SR)).astype("f4")
    dry, wide = (np.stack([middle + g * sides, middle - g * sides], 1) for g in (.03, .4))
    assert space.openness(dry) < space.openness(wide) - 15
    assert np.all(space.cloud(wide) - space.cloud(dry) > 15)
