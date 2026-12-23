"""The listening page: the hotel cut in half. Every window is somebody, and it is lit while they play. The shaft goes up the middle, and the fan in it turns as fast as you hear it turn."""
from . import SLUG, TITLE  # noqa: F401
from .score import FAN, SCORE as s, SHEET as page
from .band import SECTIONS

IDEA = "A hotel at three in the morning. One air shaft runs past every room, and its fan hums a low B. Somebody is playing to themselves, and it's sad, because of the B. Then the fan is switched off. No words. It's a band of strangers who don't know yet that they're one."
NAMES = dict(shaft="The fan", open="Off", v1="Another room", lift1="The stairs", c1="The one that springs", v2="The one that sighs", lift2="The stairs", c2="The one that springs", alone="Listening", spin="The switch", hum="The fan", c3="Together", home="Doors")
TEXT = {}
MOMENTS = [
    ("shaft", 0, 0, "A fan, and a tune that sounds sad over it. Remember the last long note."),
    ("open", 0, 0, "The same notes. Nothing has changed but the fan."),
    ("open", 5, 0, "Somebody answers through the wall."),
    ("v1", 0, 0, "He has a different tune."),
    ("lift1", 0, 0, "Doors open. Everybody is on the stairs."),
    ("c1", 0, 0, "Everybody who is awake plays his."),
    ("v2", 0, 0, "Everybody with a horn plays hers."),
    ("alone", 0, 0, "They listen."),
    ("alone", 7, 0, "A switch, a long way down."),
    ("spin", 0, 0, "She tries three notes of his."),
    ("hum", 0, 0, "Only the fan."),
    ("hum", 2, 0, "One player has never been heard, because he only plays along with it."),
    ("c3", 0, 0, "Both tunes. They always fitted."),
    ("c3", 8, 0, "The smallest voice in the building. Every other time, this went down."),
    ("c3", 12, 0, "His, by the whole building."),
    ("home", 0, 0, "Doors."),
    ("home", 4, 2, "Off, on the same note as before."),
]
LOOK = dict(ground="#0c0f16", line="#262c38", dim="#8b91a0", text="#dcdfe6", bright="#fff1d8", light="#ffcf87", title="Georgia,'Times New Roman',serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")


def lit(*rows, floor=.35):
    """When somebody plays: [from, to], joined where the gap is short."""
    got = []
    for a, z in sorted((s.at(e.bar, e.beat), s.at(e.bar, e.beat) + s.long(e.bar, e.beat, e.beats)) for r in rows for e in page.events(r)):
        if got and a - got[-1][1] < floor:
            got[-1][1] = max(z, got[-1][1])
        else:
            got.append([a, z])
    return [[round(a, 2), round(z, 2)] for a, z in got]


_t = lambda name, bar=0, q=0: round(s.at(s.S(name, bar), q), 2)
CUE = dict(beat=round(s.U, 4), zero=s.lead, fan=[[round(max(0, float(x)), 2) for x in r] for r in FAN], glad=[_t("shaft", 3), _t("alone", 7)], voices=[_t("c3", 12), _t("home")], together=[_t("c3"), _t("home")], end=round(s.at(s.total), 2),
           drums=[[round(s.at(a), 2), round(s.at(z), 2)] for _, a, z in SECTIONS],
           rooms=[lit("piano", "left"), lit("harp"), lit("squeeze"), lit("horns"), lit("fingers", "strum"), lit("stomps", "claps", floor=.9), lit("upright", "bass"), lit("lead", floor=.9)])
