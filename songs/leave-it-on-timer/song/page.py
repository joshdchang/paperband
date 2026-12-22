"""The listening page: a building across the road, and one window on a timer."""
from .mix import STOPS
from .score import SCORE

at, S = SCORE.at, SCORE.S
IDEA = "The hall light is on a timer. You know, because you set it. You still drive past. The voice hums the tune; the words are here to follow along."
NAMES = dict(intro="Outside", v1="Verse", p1="Windows down", c1="Leave it on", v2="Verse", p2="Windows down", c2="Leave it on", bridge="Eleven to seven", c3="Leave it on", c4="Just the words", out="Off")
MOMENTS = [
    ("intro", 0, 0, "The hook on its own, through a wall."),
    ("v1", 0, 0, "Close and dry. The beat leads: a heartbeat, a restless bass, the timer ticking."),
    ("p1", 3, 2, "Everything stops. One small click."),
    ("c1", 0, 0, "The bass goes from tapping to one long note a bar, under a dark synth."),
    ("c1", 1, 2, "Backwards chords in the gaps."),
    ("v2", 0, 0, "Same loop, with one quiet guitar in it."),
    ("c2", 0, 0, "The same voice on both sides now, and a busier kick."),
    ("bridge", 0, 0, "No drums or bass to speak of. Almost whispered."),
    ("c3", 0, 0, "The biggest it gets: wide and low, not loud and high."),
    ("c4", 0, 0, "Only the three words, with cut-up pieces of the voice in the holes."),
    ("out", 3, 2, "The timer goes off."),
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
CUE = dict(off=[r(k, b) for k, b in STOPS[1:]], on=[r(k) for k, _ in STOPS[1:]], lit=r(0), end=r(S("out", 3), 2), start=r(0), beat=SCORE.U,
           big=[[r(S(k)), r(S(k, 8)), v] for k, v in (("c1", .55), ("c2", .75), ("c3", 1), ("c4", 1))])
