"""The listening page: a hallway before dawn. There is a lamp on behind the door. The day comes in at the hall window, a little more with everybody who joins, and whoever is in there doesn't notice."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s, SHEET as page

IDEA = "Somebody has been up all night working something out, and the room is getting light without their noticing. One small figure goes round and never finishes. In the last bar, alone, it does. Nobody sings; the saxophone is playing the words, and they are here if you want to."
NAMES = dict(open="One hand", rise="Others", walk="The tune", wide="The light", under="Nodding off", climb="Back to it", big="Morning", end="Finished")
CHORUS = ["There's a light un-der your door,", "and the ket-tle's cold.", "You were up all through the rain,", "and the sun's half-way up the stairs."]
TEXT = dict(  # nobody sings: the saxophone plays these, and they are there for whoever wants to
    walk=["Coat on the chair.", "You have gone qui-et", "all this time.", "Moth on the glass.", "Walk-ing up and down.", "What for?"],
    wide=CHORUS,
    under=["Head on your arm now,", "and the clock talk-ing low.", "It will all keep."],
    climb=["Some-thing moves.", "One more time.", "Then your hand starts to run."],
    big=[*CHORUS, "There's a light un-der your door.", "It's day, and you don't e-ven know.", "Come on and look.", "You can put it all down"],
    end=["now."])
MOMENTS = [
    ("open", 0, 0, "One figure on a felt piano. It always stops one note short of home."),
    ("open", 1, 0, "The floor arrives, very low."),
    ("rise", 0, 0, "Wood, a thumb piano and a muted guitar fit themselves into its gaps."),
    ("walk", 0, 0, "The tune, on a saxophone played almost at a whisper."),
    ("wide", 0, 0, "The figure goes up a step and stands on the note it could never leave."),
    ("under", 0, 0, "Half the speed, and nothing underneath."),
    ("climb", 0, 0, "Everybody comes back."),
    ("big", 0, 0, "Morning. A piano says the tune along with the saxophone."),
    ("big", 7, 1, "They let go for a moment."),
    ("big", 8, 0, "The same again, an octave brighter."),
    ("end", 0, 0, "Once, all together, and stop."),
    ("end", 5, 0, "Home."),
]
LOOK = dict(ground="#0b0d13", line="#232833", dim="#8d93a1", text="#dedfe4", bright="#fff3dc", light="#ffc879", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")

_t = lambda name, bar=0, q=0: round(s.at(s.S(name, bar), q), 2)
CUE = dict(
    beat=round(s.U, 4),
    notes=[[round(s.at(b, q), 2), m - 56, round(float(v), 2)] for b, q, m, d, v in page.notes("fig", 56, .5)],
    runs=[round(s.at(b, q), 2) for b, q, m, d, v in page.notes("runs", 80, .5)],
    # how much day there is: [seconds, 0 to 1]
    day=[[0, 0], [_t("rise"), .03], [_t("walk"), .1], [_t("wide"), .2], [_t("wide", 0, 2), .36], [_t("under"), .4], [_t("climb"), .44], [_t("big"), .6], [_t("big", 0, 2), .82], [_t("big", 8), .92], [_t("end"), 1], [round(s.at(s.total), 2), 1]],
    nod=[_t("under"), _t("climb")], off=_t("end", 5), all=_t("end"))
