"""The live kit and the bass player (paperband/instruments/drummer.py, bassist.py): somebody with habits, and the old kit and bass left as they were."""
import numpy as np
from scipy.signal import butter, sosfilt

from paperband import SR
from paperband import ensemble
from paperband.instruments import bassist, drummer, grooves, show

BEAT = [(b * 1.6 + q * .1, n, v) for b in range(6) for n, way in (("kick", "x.....x...x....."), ("snare", "....x.......x..."), ("hat", "x.x.x.x.x.x.x.x.")) for q, c in enumerate(way) if c == "x" for v in (.7,)]


def loud(y, a, b):
    return 10 * np.log10((y[round(a * SR): round(b * SR)] ** 2).mean() + 1e-12)


def test_every_stroke_is_there_and_a_hand_moved_it():
    got = drummer.played(BEAT, drummer.steady(.4, 7), 3, ghosts=0)
    assert sorted(k for _, k, _ in got) == sorted(k for _, k, _ in BEAT)
    late = [min(abs(t - a) for a, n, _ in BEAT if n == k) for t, k, _ in got]
    assert .002 < np.mean(late) < .02 and max(late) < .045
    hats = [v for _, k, v in got if k == "hat"]
    assert np.std(hats) > .04


def test_what_the_drummer_adds_leaves_the_backbeats_alone():
    bars = [(b * 1.6 + q * .1, k, .7) for b in range(16) for q, k in ((0, "kick"), (4, "snare"), (8, "kick"), (12, "snare"), *((q, "hat") for q in range(0, 16, 2)))]
    got = drummer.played(bars, drummer.steady(.4, 17), 3, ghosts=0, own=1)
    assert len(got) > len(bars)
    for t, k, _ in bars:
        assert k == "hat" or any(n == k and abs(at - t) < .05 for at, n, _ in got)


def test_ghosts_come_between_the_strokes():
    got = drummer.played(BEAT, drummer.steady(.4, 7), 3, ghosts=1)
    soft = [r for r in got if r[1] == "ghost"]
    assert soft and all(v < .35 for *_, v in soft)


def test_backbeats_are_not_all_as_hard_even_when_he_plays_hard():
    bars = [(b * 1.6 + q * .1, "snare", .75) for b in range(24) for q in (4, 12)]
    for take in range(len(drummer.takes()["beats"])):
        v = np.array([v for *_, v in drummer.played(bars, drummer.steady(.4, 25), 3, ghosts=0, take=take)])
        assert .05 < v.std() / v.mean() < .25, take


def test_the_snare_is_one_drum():
    """A quiet stroke has the tone of a loud one: listeners heard "a small collection of sounds being alternated" when the bands were 3.7 dB apart."""
    edges, shapes = (150, 300, 600, 1200, 2400, 4800, 9600), {}
    for v in (.85, .25):
        rows = []
        for seed in range(3):
            st = drummer.play([(.1 + .4 * i, "snare", v) for i in range(8)], 3.6, seed)
            y = (st["snare"] + st["over"] + st["air"]).mean(1)
            for i in range(8):
                power = np.abs(np.fft.rfft(y[round((.1 + .4 * i) * SR):][:960])) ** 2
                rows.append([10 * np.log10(power[int(a / 50): int(b / 50)].sum()) for a, b in zip(edges, edges[1:])])
        shapes[v] = np.mean(rows, 0) - np.mean(rows)
    assert np.sqrt(np.mean((shapes[.85] - shapes[.25]) ** 2)) < 3


def test_no_two_backbeats_alike():
    st = drummer.play([(.1 + .5 * i, "snare", .75) for i in range(8)], 4.4, 2)
    y = st["snare"].mean(1)
    hits = [y[round((.1 + .5 * i) * SR):][: SR // 10] for i in range(8)]
    for a, b in zip(hits, hits[1:]):
        assert np.dot(a, b) / np.sqrt(np.dot(a, a) * np.dot(b, b)) < .97


def test_a_cloth_stops_the_note_and_not_the_crack():
    def fall(cloth):
        got = drummer.play([(.1 + .5 * i, "snare", .9) for i in range(6)], 3.2, 2, cloth=cloth)["snare"].mean(1)
        low = sosfilt(butter(4, [150, 300], "bandpass", fs=SR, output="sos"), got)
        return [np.mean([10 * np.log10((y[round((.1 + .5 * i + a) * SR):round((.1 + .5 * i + z) * SR)] ** 2).mean()) for i in range(6)]) for y, a, z in ((low, .03, .1), (got, 0, .03))]
    (ring, crack), (dead, same) = fall(0), fall(1)
    assert ring - dead > 6 and abs(crack - same) < 4


def test_weight_is_in_the_body_of_the_snare():
    page = [(.1 + .5 * i, "snare", .9) for i in range(4)]
    plain, heavy = (drummer.play(page, 2.2, 2, weight=w) for w in (0, 12))
    part = lambda y, a, z: 10 * np.log10((sosfilt(butter(4, [a, z], "bandpass", fs=SR, output="sos"), y["snare"].mean(1)) ** 2).mean())
    assert part(heavy, 180, 700) - part(plain, 180, 700) > 8 and part(heavy, 4000, 9000) - part(plain, 4000, 9000) < 3
    assert np.array_equal(plain["kick"], heavy["kick"]) and np.array_equal(plain["over"], heavy["over"])


def test_shaped_parts_hold_a_figure_and_stop_together():
    s = show.score(158, "D " * 16, tail=.5)
    part = grooves.shaped("racing", s, [("verse", 0, 4), ("lift", 4, 8), ("chorus", 8, 16)])

    def bar(b, small=0):
        got = [], []
        part(b, lambda q, k, v, late=0.: got[0].append((q, k)), lambda q, k, v, late=0.: got[1].append((q, k)))
        return got[small]
    for a, b in ((8, 10), (8, 12), (9, 13)):  # the same two bars come round again, as on the records
        assert {h for h in bar(a) if h[1] == "kick"} == {h for h in bar(b) if h[1] == "kick"}
    assert all({(1., "snare"), (3., "snare")} <= set(bar(b)) for b in (8, 9, 12, 13))
    for b in [*range(7), *range(8, 15)]:  # and it carries: the foot and the backbeat never stop, whatever is going on above them
        assert {(0., "kick"), (1., "kick"), (2., "kick"), (3., "kick"), (1., "snare"), (3., "snare")} <= set(bar(b))
    small = lambda b: [k for _, k in bar(b, 1)]
    assert "clap" in small(13) and "clap" not in small(9)  # the second half of a chorus goes up a gear
    stops = grooves.holes("racing", [("lift", 4, 8), ("chorus", 8, 16)])
    assert [b for b, _, _ in stops] == [7]


def test_a_flam_is_two_sticks_and_never_twice_running():
    clock, page = drummer.steady(.4, 40), [(.4 * i + .4, "snare", .8) for i in range(60)]
    plain, both = (drummer.played(page, clock, 3, ghosts=0, flams=f) for f in (0, .4))
    soft = [i for i, r in enumerate(both) if r not in plain]
    assert set(plain) <= set(both) and 8 < len(soft) < 30
    assert all(.015 < both[i + 1][0] - both[i][0] < .037 and both[i][2] < .5 * both[i + 1][2] for i in soft)
    assert min(b - a for a, b in zip(soft, soft[1:])) > 2


def test_a_page_plays_on_either_kit():
    s = show.score(140, "D D", tail=.5)
    page = show.page(dict(KICK="x.......x.......", SNARE="....x.......x...", HAT="x.x.x.x.x.x.x.x.", TOM1="..............x.", CRASH="x...............", shaker="x.x.x.x.x.x.x.x."))
    for kit in ("big", "live"):
        got = ensemble.drums(s, page, kit=kit)
        assert set(ensemble.KIT) <= set(got) and all(len(got[k]) == s.N and np.isfinite(got[k]).all() for k in ensemble.KIT)
        assert loud(got["shakes"], 0, 2) > -80


def test_the_bass_follows_the_foot():
    foot = [.52, 1.03, 1.49]
    line = bassist.hands([(.5, 33, .4, .8), (1., 33, .4, .8), (1.5, 33, .4, .8)], np.random.default_rng(1), foot, slides=0, ghosts=0, lock=1)
    assert all(abs(n["t"] - f - .006) < .012 for n, f in zip(line, foot))


def test_a_slide_is_one_note_that_moves():
    line = bassist.hands([(.5, 35, .5, .7), (1., 37, .5, .7)], np.random.default_rng(1), slides=1, ghosts=0)
    assert len(line) == 1 and [m for _, m, _ in line[0]["path"]][-1] == 37


def test_the_bass_is_in_tune_and_stops():
    from banks.tools.measure import cents_off
    for touch in bassist.TOUCH:
        y = bassist.play([(.1, 40, 1.2, .7)], 2, 3, touch, slides=0, ghosts=0)
        assert np.isfinite(y).all() and loud(y, 1.6, 2) < loud(y, .15, .6) - 30
    y = np.repeat(bassist.play([(.1, 40, 1.8, .7)], 2, 3, slides=0, ghosts=0)[:, None], 2, 1)
    assert abs(cents_off(y[round(.1 * SR):], SR, 40, start=.3, length=1.2)) < 20


def test_no_bass_note_begins_with_a_crack():
    for seed in range(6):  # the hardest low notes, where nine of the recordings are broken
        y = bassist.play([(.1 + .3 * i, m, .28, .95) for i, m in enumerate((31, 34, 28, 31, 34, 28, 31, 34))], 3, seed, slides=0, ghosts=0)
        assert np.abs(np.diff(y, 2)).max() < .4 * np.abs(y).max()
