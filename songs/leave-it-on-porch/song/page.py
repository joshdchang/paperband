"""The listening page: a building across the road, and one window on a timer."""
from .mix import STOPS
from .score import SCORE

at, S = SCORE.at, SCORE.S
IDEA = "The hall light is on a timer. You know, because you set it. You still drive past. The voice hums the tune; the words are here to follow along."
NAMES = dict(intro="Outside", v1="Verse", p1="Windows down", c1="Leave it on", v2="Verse", p2="Windows down", c2="Leave it on", bridge="Eleven to seven", c3="Leave it on", c4="Just the words", out="Off")
MOMENTS = [
    ("intro", 0, 0, "One guitar, and a soft piano playing the hook."),
    ("v1", 0, 0, "Bass, shaker and a cello under the words. The guitar doesn't stop again until the end."),
    ("v1", 7, 0, "The singer stops. The cello and a sliding guitar finish the thought."),
    ("p1", 3, 3, "One small click, with the room still ringing."),
    ("c1", 0, 0, "The whole band. The chords keep climbing instead of going round."),
    ("v2", 0, 0, "Two guitars now, one on each side."),
    ("c2", 0, 0, "A second voice over the tune, and the slide guitar in the gaps."),
    ("bridge", 0, 0, "The drums leave. The cello sings back between the lines."),
    ("c3", 0, 0, "Everyone, as full as it gets."),
    ("c4", 0, 0, "Just the three words, with the band filling the space."),
    ("out", 3, 3, "The timer goes off."),
]
TEXT = {
    "v1": ["Your light's on a ti-mer.", "I know, I set it up.", "E-lev-en to sev-en,", "So it looks like some-bod-y's home.", "I was in the ar-e-a.", "I'm in the ar-e-a a lot.", "You don't have to come down."],
    "p1": ["It's fine, it's late,", "I'm on-ly driv-ing past", "With my win-dows down", "So I can hear it click."],
    "c1": ["Leave it on,", "Leave it on,", "I won't come up.", "Leave it on,", "Leave it on,", "I just like how it looks.", "Leave it on,", "Leave it on,", "Don't you look down.", "Leave it on,", "Leave it on,", "I'm on-ly driv-ing home."],
    "v2": ["Some-bod-y moved the plant.", "Some-bod-y fixed the bell.", "I drive so slow", "My phone thinks I'm walk-ing.", "It says I'll be home", "In an ho-ur and ten.", "It's a ten min-ute drive."],
    "p2": ["It's fine, it's late,", "I'm on-ly driv-ing past", "With my win-dows down", "So I can hear it click."],
    "c2": ["Leave it on,", "Leave it on,", "I won't come up.", "Leave it on,", "Leave it on,", "I just like how it looks.", "Leave it on,", "Leave it on,", "Don't you look down.", "Leave it on,", "Leave it on,", "I'm on-ly driv-ing home."],
    "bridge": ["E-lev-en to sev-en.", "E-lev-en to sev-en.", "You nev-er changed it.", "I nev-er changed mine.", "E-lev-en to sev-en.", "E-lev-en to sev-en."],
    "c3": ["Leave it on,", "Leave it on,", "I won't come up.", "Leave it on,", "Leave it on,", "I just like how it looks.", "Leave it on,", "Leave it on,", "I won't come up.", "Leave it on,", "Leave it on,", "I'm on-ly driv-ing home."],
    "c4": ["Leave it on,", "Leave it on,", "Leave it on,", "Leave it on,", "Leave it on,", "Leave it on,", "Leave it on,", "Leave it on,", "I'm on-ly driv-ing home."],
    "out": ["Leave it on."],
}
LOOK = dict(ground="#0b0c0f", line="#2a2c33", dim="#8a8d97", text="#cfd1d8", bright="#f6efe3", light="#f0b765", title="Seravek,'Gill Sans Nova',Ubuntu,Calibri,'Segoe UI',Arial,sans-serif", body="Seravek,'Gill Sans Nova',Ubuntu,Calibri,'Segoe UI',Arial,sans-serif")

r = lambda *a: round(at(*a), 2)
CUE = dict(off=[r(k, b) for k, b in STOPS], on=[r(k) for k, _ in STOPS], lit=r(0), end=r(S("out", 3), 3), start=r(0), beat=SCORE.U,
           big=[[r(S(k)), r(S(k, 8)), v] for k, v in (("c1", .55), ("c2", .75), ("c3", 1), ("c4", 1))])
