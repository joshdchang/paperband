"""The listening page: the same house painted twice, once with the porch light off and once with it on."""
from .mix import STOPS
from .score import SCORE, SLAM

at, S = SCORE.at, SCORE.S
IDEA = "You're parked outside the house you grew up in. Someone else lives there now, and the porch light is on for them. The voice hums the tune; the words are here to follow along."
NAMES = dict(intro="Outside", land="Light on", v1="Verse", p1="Lift", c1="Leave it on", post="Feet and hands", v2="Verse", p2="Lift", c2="Leave it on",
             bridge="The wall", c3="Voices, then all", c4="Both hooks", out="Light off")
MOMENTS = [
    ("intro", 0, 0, "The last chorus, heard from across the street. It opens right up to the switch."),
    ("p1", 3, 2, "Everything stops but the singer. The porch light clicks, then the drop."),
    ("post", 0, 0, "Feet and hands on every beat, and a hook with no words."),
    ("c2", 0, 0, "The second chorus doubles: a harmony, a wall of guitars, and the violins start to sing."),
    ("bridge", 4, 0, "The low drums start climbing with the tune."),
    ("c3", 0, 0, "Three semitones higher, and only voices."),
    ("c3", 4, 0, "Everybody."),
    ("c4", 0, 0, "Both hooks at once."),
    ("c4", 6, 0, "The band is gone, and the last line is sung quietly."),
    ("out", 4, 2, "The switch."),
]
TEXT = {
    "v1": ["They paint-ed the door.", "It's a bet-ter green than ours.", "There's a bike on its side in the yard", "Where we used to leave the car."],
    "p1": ["And I know that it's strange,", "To be parked here this late,", "With the en-gine still run-ning"],
    "c1": ["Leave it on,", "Leave it on,", "Leave it on,", "I know it's not for me."],
    "v2": ["The third stair sings", "If you're com-ing in late.", "You'll learn to step o-ver it."],
    "p2": ["And the gate nev-er shuts", "Till you lift it up,", "Like you're car-ry-ing some-thing sleep-ing"],
    "c2": ["Leave it on,", "Leave it on,", "Leave it on,", "Just a min-ute more for me."],
    "bridge": ["Does the rain still come in", "By the kit-chen sink?", "Are there still", "Lit-tle lines", "On the wall", "Where I grew?"],
    "c3": ["Leave it on,", "Leave it on,", "Leave it on,", "Some-bod-y's com-ing home."],
    "c4": ["Leave it on,", "Leave it on,", "Leave it on.", "I know it's not for me."],
}
LOOK = dict(ground="#0e1420", line="#2b3547", dim="#8b98ae", text="#d5dbe6", bright="#fff1d6", light="#ffce85", title="Charter,'Bitstream Charter','Sitka Text',Cambria,serif", body="Seravek,'Gill Sans Nova',Ubuntu,Calibri,'Segoe UI',Arial,sans-serif")

r = lambda *a: round(at(*a), 2)
CUE = dict(on=[r(S("intro", 3), 3.5)] + [r(S(k, 3), 3.5) for k in ("p1", "p2")] + [r(S("bridge", 7), 3.5)], off=[r(k, b) for k, b in STOPS[1:4]], end=r(S("out", 4), 4.75),
           windows=[[r(S(a)), r(S(*b))] for a, b in (("v2", ("out", 1)), ("c2", ("out", 3)))] + [[r(SLAM), r(S("out", 2))], [r(S("c4")), r(S("c4", 6))]], rain=[r(S("bridge")), r(S("bridge", 7))],
           door=[r(S("c3", 6)), r(S("c4", 6))], start=r(0), beat=SCORE.U)
