"""The listening page: a dark bedroom, a window, and sixty lanterns coming over the hill. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s, SHEET

IDEA = "After a quarrel, somebody taps on the pillow to find out if the other one is awake. A town nine miles off answers instead, and starts walking. Every word is whispered an inch from your ear, with a low stand-in voice underneath to hold the tune. The words are here to sing over it."
NAMES = dict(open="Knock", v1="An inch away", c1="Over the hill", v2="Down the lane", c2="At the gate", stairs="On the stairs", c3="In the room", wall="In the room", hush="Say something", lean="An inch", stay="Awake")
HOOK = ["Knock twice", "if you're a-wake.", "Once", "if you're a-sleep.", "They came nine miles in the dark.", "I came an inch."]
AH = ["Ah, ee, oh,", "they learned your name.", "Ah, ee, oh,", "but on-ly the vow-els."]
TEXT = dict(
    open=["That was-n't me."],
    v1=["I on-ly touched the pil-low.", "You're breath-ing like some-bo-dy count-ing.", "I can hear your eyes are o-pen.", "You said good-night like shut-ting a drawer.", "There's a drum on the hill."],
    c1=HOOK + AH,
    v2=["That's Ruth in her night-gown", "with no shoes on.", "They've put out ev-ry light.", "Who told them where we sleep?", "Wipe your feet.", "Hats off.", "No-bo-dy knock."],
    c2=HOOK + AH,
    stairs=["Mind the third stair,", "it tells on you.", "Six-ty peo-ple", "hold-ing their breath.", "Don't turn o-ver,", "they'll take it for a yes.", "Say some-thing.", "They've come such a long way."],
    c3=HOOK + AH,
    hush=["Say some-thing.", "Or say no-thing."],
    lean=[HOOK[4], "You come an inch."])
MOMENTS = [
    ("open", 0, 0, "Two taps and a whisper. Then you wait."),
    ("open", 2, 0, "On the far side of the field, a drumline plays back exactly what was whispered, and knocks twice. You hear it again off the front of a house."),
    ("c1", 1, 0, "There is a hole after \"awake\" with room for two knocks, and the town always fills it. The hole after \"asleep\" stays empty."),
    ("c1", 3, 3, "\"Inch\" is one knock."),
    ("c1", 4, 0, "They have learned the name, but only the vowels."),
    ("v2", 5, 2, "They do."),
    ("stairs", 0, 0, "Sticks on the rims, one foot each. Sixty people trying to be quiet."),
    ("c3", 0, 0, "The door. It is the same band it has been all along, and now it is in the room. She whispers two lines; the rest is theirs."),
    ("wall", 0, 0, "What was whispered at the start, played by all of them from no distance at all. Then sixty people breathe in, and hold it."),
    ("lean", 0, 0, "They lean over the bed: sticks on rims, one boot, lips. This time it is \"you\" who come an inch."),
    ("stay", 0, 0, "They stop, and they are still there."),
    ("stay", 4, 3, "From the other side of the bed."),
]
LOOK = dict(ground="#0b0d14", line="#262b3a", dim="#8389a0", text="#d9d6cf", bright="#fff3d6", light="#ffbe62", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif", body="'Avenir Next',Avenir,'Segoe UI','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
CUE = dict(beat=round(s.U, 4), zero=s.lead, answer=_go("open", 2), v1=_go("v1"), c1=_go("c1"), v2=_go("v2"), c2=_go("c2"), stairs=_go("stairs"), door=_go("c3"), stop=_go("wall", 0, 1.4), dark=_go("v2", 3), stay=_go("stay"), hold=_go("stay", 3, 3.2), tap=_go("stay", 4, 3.5), out=_go("stay", 5),
           taps=[round(s.at(e.bar, e.beat), 2) for e in SHEET.events("tap")], big=[round(s.at(e.bar, e.beat), 2) for e in SHEET.events("basses") if e.what == "u"])
