"""A mix of made-up sounds: where the plan puts somebody is where they are."""
import numpy as np
import pytest

from paperband import SR, sound
from paperband.measure import held
from paperband.mixer import ROOMS, Desk, Room
from paperband.score import Score

SONG = Score(120, [("v1", 2), ("c1", 2), ("v2", 2), ("end", 2)], ["C"] * 8, dict(C=(48, [60, 64, 67])), tail=1.0)
T = np.arange(SONG.N) / SR


def tone(hz, amp=.1):
    return sound.both(amp * np.sin(2 * np.pi * hz * T))


@pytest.fixture
def mix(tmp_path):
    def made(plan=None, treat=None, **told):
        plan = plan or dict(low=dict(v1=-6, c1=0), top=dict(c1=-3, v2=(-12, -3)))
        d = Desk(SONG, dict(low=dict(bass=0), top=dict(bells=0), voice=dict(lead=0)), plan, sing=dict(c1=3), loud="c1", throw=None, treat=treat, parts=dict(bass=tone(220), bells=tone(1500, .02), lead=tone(500), hummed=tone(400)), **told)
        d.memory = tmp_path / "held.json"
        d.build()
        return d
    return made


def loud(d, stem, name, late=.6):
    a, z = SONG.edges(name)
    return held(d.x[stem][round((a + late) * SR): round((z - .1) * SR)])


def test_everybody_is_where_the_plan_says(mix):
    d = mix()
    for stem, name, want in (("lead", "v1", 0), ("lead", "c1", 3), ("bass", "v1", -6), ("bass", "c1", 0), ("bells", "c1", -3)):
        assert abs(loud(d, stem, name) - (-24 + want)) < .5, (stem, name)


def test_who_is_not_in_the_plan_is_gone(mix):
    d = mix()
    a = round((SONG.edges("v2")[0] + .4) * SR)
    assert not d.x["bass"][a:].any()  # and stays gone from one section to the next
    comes = SONG.edges("c1")[0]
    assert not d.x["bells"][round(.8 * SR): round((comes - .15) * SR)].any()
    assert d.x["bells"][round((comes - .06) * SR): round(comes * SR)].any()  # back in time for a hit that is a little early
    just_after = d.x["bass"][round(SONG.edges("v2")[0] * SR): a - round(.1 * SR)]
    assert just_after.any()


def test_a_faint_one_stays_in_the_room(mix):
    assert abs(loud(mix(faint=("low",)), "bass", "end") - (-24 - 40)) < 2


def test_rooms_by_name_and_one_of_your_own(mix):
    d = mix(hall=dict(lead=.3), sends=dict(church=dict(bells=.5), tin=dict(lead=.2)), rooms=dict(tin=Room(.2, .3, 9000)))
    assert {"hall", "church", "tin"} <= set(d.x) and all(np.abs(d.x[k]).max() > 1e-4 for k in ("hall", "church", "tin"))
    assert ROOMS["church"].but(seconds=1).seconds == 1
    with pytest.raises(AssertionError, match="no room called cellar"):
        mix(sends=dict(cellar=dict(lead=1)))


def test_walking_and_riding(mix):
    d = mix(pan=dict(lead=[(0, -.9), (8, .9)]), rides=dict(top=[(0, 0), (2, 0), (2.1, -20), (8, -20)]))
    early, late = d.x["lead"][SR: 2 * SR], d.x["lead"][-3 * SR: -2 * SR]
    assert early[:, 0].std() > 2 * early[:, 1].std() and late[:, 1].std() > 2 * late[:, 0].std()
    assert abs(loud(d, "bells", "c1") - (-24 - 3 - 20)) < 1


def test_the_songs_own_step_sees_every_stem_and_its_changes_are_heard(mix):
    seen = []

    def treat(x, d):
        seen.extend(x)
        x["lead"][:] = 0
    y = mix(treat=treat).total()
    assert set(seen) == {"bass", "bells", "lead"} and y.shape == (SONG.N, 2)
    f = np.abs(np.fft.rfft(y[SR: 3 * SR, 0]))
    assert f[2 * 500] < .01 * f[2 * 220]


def test_names_that_do_not_exist_are_said(mix):
    with pytest.raises(AssertionError, match="no such section"):
        mix(plan=dict(low=dict(chorus=0)))
    with pytest.raises(AssertionError, match="bus the desk does not"):
        mix(plan=dict(brass=dict(v1=0)))


def test_a_fader_keeps_the_songs_own_time_when_only_a_part_is_mixed(mix):
    d = mix()
    a = SONG.edges("c1")[0]
    whole = d.fader([a + 1, a + 1.5], [1, 0])
    d.skip = round(a * SR) // d.grid * d.grid
    assert np.allclose(d.fader([a + 1, a + 1.5], [1, 0])[: SR], whole[d.skip: d.skip + SR], atol=1e-4)


def test_the_hum_stands_where_the_lead_stands(mix, monkeypatch):
    monkeypatch.setattr("sys.argv", ["song.mix", "hum"])
    d = mix(hall=dict(lead=.3), tone=dict(lead=lambda y: y * 0, hummed=lambda y: y))
    assert "hummed" not in d.x and abs(loud(d, "lead", "c1") - (-24 + 3)) < .5 and np.abs(d.x["hall"]).max() > 1e-4


def test_what_is_left_over_where_nobody_sings_is_not_brought_up(tmp_path):
    a, z = (round(q * SR) for q in SONG.edges("c1"))
    lead = tone(500)
    lead[:a] *= 10 ** (-55 / 20)  # an amplifier waiting for her to begin
    d = Desk(SONG, dict(voice=dict(lead=0)), {}, loud="c1", throw=None, parts=dict(lead=lead))
    d.memory = tmp_path / "held.json"
    d.build()
    assert loud(d, "lead", "v1") < loud(d, "lead", "c1") - 40
