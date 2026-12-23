"""The listening page: the road through the windscreen. Every joint in the concrete reaches the car when you hear it."""
from . import SLUG, TITLE  # noqa: F401
from .score import FOOT, LAST, SCORE as s, STILL, TUNE, joints

IDEA = "The joints in a concrete road go da-DUM under the wheels, and the driver has worked out that it is saying the name of whoever used to sit in the passenger seat. Everybody in the car is made up: the four men who are the road, and the driver, who sings the words."
NAMES = dict(away="Pulling away", lock="The road is a man", v1="Verse", pre1="The hole", c1="Who left the lights on", on1="On", v2="The toll", c2="Who left the lights on", clouds="Clouds", dark="Lights off", c3="Who left the lights on", brake="The deer", off="Engine off")
Q = "Who left the lights on in you?"
TEXT = dict(
    away=["Say it a-gain."],
    v1=["The moon's been in the pas-sen-ger seat since Ma-con.", "Your lamp sits up bet-ter than you did.", "There's a peach in the door if you're hun-gry.", "The road says your name", "in two pie-ces."],
    pre1=["There's a hole in the road the shape of a deer.", "Eve-ry-bo-dy goes round it."],
    c1=[Q, "Who left the lights on…", "Moon in the seat,", Q],
    v2=["The girl at the toll took mo-ney for two.", "The seat belt light says there's some-bo-dy there.", "I keep tell-ing it no.", "The road says your name", "in two pie-ces.", "Half of it's be-hind me."],
    c2=[Q, Q, "Lamp in the car,", Q, "Who left the lights on…", "I could read the map", "by you.", "Peach in the door,", Q],
    dark=["Turn your lights off.", "See if it's still there.", "There's a lamp in the car.", "Is it yours?", "There's a hole in the road", "the shape of a"],
    c3=[Q, Q, "Moon in the seat,", Q, Q, Q, "Deer in the road,", "Who left the lights on in"])
MOMENTS = [
    ("away", 0, 0, "Tyres on the joints of a concrete road. The front wheels, then the back ones. Listen to the back ones."),
    ("lock", 0, 0, "Four of them now, in the car with him."),
    ("v1", 0, 0, "The road is the drum."),
    ("v1", 6, 0, "The only clue to what he is saying."),
    ("c1", 0, 0, "The first bright chord of the song."),
    ("c1", 4, 0, "Something breaks in on the question. It happens every time, and it is a different thing every time."),
    ("clouds", 0, 0, "The bass has only ever stood still. Now it moves."),
    ("dark", 0, 0, "Lights off."),
    ("dark", 6, 2, "He asks whose it is, and the road answers."),
    ("c3", 0, 0, "Everybody."),
    ("c3", 12, 0, "This time it is real."),
    ("brake", 0, 0, "The tempo is the speed of the car, down to nothing. The front wheels go over the last joint and the back ones don't, so he only says half."),
    ("off", 0, 0, "Wait."),
]
LOOK = dict(ground="#07090d", line="#232a33", dim="#8d959c", text="#d8dcdc", bright="#fff3d6", light="#ffd88f", title="'Futura','Century Gothic','Avenir Next','URW Gothic','Liberation Sans',sans-serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
CUE = dict(beat=round(s.U, 4), joints=[round(t, 2) for t, _, w in joints() if w == "back"], still=round(STILL, 2), foot=round(FOOT, 2), lock=_go("lock"), dark=_go("dark"), lit=_go("c3"), last=round(STILL + LAST, 2), end=round(s.at(s.total), 2),
           deer=[_go("c3", 12), round(s.at(s.total), 2)], big=[[_go("c1"), _go("on1")], [_go("c2"), _go("dark")], [_go("c3"), _go("brake")]],
           notes=[[round(t, 2), round(d, 2), int(k > 0)] for _, r in TUNE for t, p, d, _, k in r])
