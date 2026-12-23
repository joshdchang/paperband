"""The listening page: a street in the snow at night, and one lit window going round the block. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from . import road
from .score import SCORE as s

IDEA = "An ice-cream van goes round and round the block at night in the snow with nobody driving, and somebody on the kerb can only tell if it is coming or going by its tune: anything that passes you at 34 kilometres an hour sounds a semitone lower when it leaves. The man singing is made up, nobody was recorded; there is a hummed version beside this one, to sing over."
NAMES = dict(come="Coming", **{"pass": "Going by"}, v1="A pound says", c1="Left and left", after="Round the back", v2="What do you want for it", c2="Left and left", wheel="Lower", bridge="The one tune", half="The other half", again="Leave", back="Streets away", c3="Here you are", bet="The bet", stop="What it plays")
LEFTS = ["You left and left and left and left", "and here you are.", "You sound low-er when you leave."]
TURN = ["Low-er when you leave.", "Low-er when you leave.", "You sound low-er, low-er when you leave."]
TEXT = dict(
    v1=["I've dug you a space", "with a spoon.", "No-bod-y's driv-ing,", "it knows the way.", "A pound says you stop.", "Two says you", "won't."],
    c1=LEFTS + LEFTS[:2] + ["You sound low-er.", "Leave."],
    v2=["What do you want for it?", "What did you have?", "One glove and the door key,", "the plug from the bath.", "The snow came in,", "sat on the stairs.", "It won't say whose it is."],
    c2=LEFTS + LEFTS[:2] + TURN[2:],
    wheel=TURN + TURN[:2],
    bridge=["It on-ly knows the one tune.", "Go round a-gain,", "go round a-gain.", "I'll move the kerb.", "I've on-ly heard the half."],
    again=["Leave."],
    c3=LEFTS + LEFTS[:2] + TURN[2:] + TURN + TURN[:2],
    bet=["A pound says you stop.", "Two says you", "won't."],
    stop=["Is that how you sound?"])
MOMENTS = [
    ("come", 0, 0, "It is already playing when you notice it, a few streets off and a semitone sharp of everything that comes after."),
    ("pass", 0, 0, "It goes by your face. The tune falls a semitone into the band's key, which is what sound does at 34 kilometres an hour, and everybody falls with it."),
    ("v1", 4, 0, "The bet. Remember it."),
    ("c1", 0, 0, "Four lefts is once round the block."),
    ("half", 0, 0, "The other half of the van's tune, once. It is the first half turned over, and nobody has words for it."),
    ("again", 0, 0, "He finishes it."),
    ("back", 0, 0, "Streets away, in the wrong key. That means it is coming."),
    ("c3", 0, 0, "So this one is a semitone higher."),
    ("bet", 1, 0, "Everybody stops to see who wins."),
    ("bet", 3, 0, "It brakes. What it really plays is halfway between the two keys. Nobody on a kerb ever hears that."),
    ("stop", 2, 4, "The only thing anybody asks it."),
    ("stop", 5, 3.5, "The engine took the horn with it. This is the thing itself, a small steel comb, as far as the last word but one."),
]
LOOK = dict(ground="#0d1320", line="#26324a", dim="#8694ad", text="#dbe3ee", bright="#ffffff", light="#ffd27a", title="'Avenir Next','Futura','Century Gothic','Liberation Sans',sans-serif", body="'Avenir Next',Avenir,'Segoe UI','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
CUE = dict(passed=round(road.BY, 2), back=_go("back"), near=_go("c3"), stop=round(road.STOP, 2), off=_go("stop", 4, 2), out=_go("stop", 10))
