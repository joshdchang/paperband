"""The listening page: a building across the road, and one window on a timer."""
from paperband.page import spelled
from .score import HOW, SCORE

at, S = SCORE.at, SCORE.S
IDEA = "The hall light is on a timer. You know, because you set it. You still drive past. The voice is a stand-in that sings the vowels, so the words are here to sing along. Lean on the brighter syllables."
NAMES = dict(intro="Outside", v1="Verse", p1="Windows down", c1="Leave it on", t1="Driving", v2="Verse", p2="Windows down", c2="Leave it on", t2="Driving", bridge="Five past seven", c3="Leave it on", c4="Leave it on", out="Still on")
MOMENTS = [
    ("intro", 0, 0, "Two picked guitars and the hook."),
    ("v1", 4, 0, "The kick comes in. It stays under everything until the bridge."),
    ("p1", 3, 3, "Click."),
    ("c1", 0, 0, "Bass, strummed guitars and claps arrive on top of the same kick."),
    ("v2", 0, 0, "The guitars step back and the beat carries the words."),
    ("c2", 0, 0, "Snare, toms and electric guitars join."),
    ("t2", 0, 0, "The gliding guitar, with the hook under it."),
    ("bridge", 0, 0, "The kick stops for the first time."),
    ("bridge", 9, 0, "The timer should have gone off by now."),
    ("c3", 0, 0, "Everything back at once. Listen for the words that changed."),
    ("c4", 0, 0, "The tune goes higher, with more voices."),
    ("out", 2, 0, "This time it stays on."),
]
PRE = ["It's fine, it's late,", "I'm on-ly driv-ing past", "with my win-dows down,", "so I can hear it click."]
hook = lambda up, down, tail="home.": ["Leave it on,", up, "leave it on,", "I just like how it looks.", "Leave it on,", down, "leave it on,", "I'm on-ly driv-ing " + tail]
TEXT = dict(v1=["Your light's on a ti-mer.", "I know, 'cause I set it.", "E-lev-en to sev-en,", "so it looks like some-bod-y's home.", "I was in the ar-e-a.", "I'm in the ar-e-a a lot.", "You don't have to come down."], p1=PRE, p2=PRE,
            c1=hook("I won't come up.", "don't you look down."), c2=hook("I won't come up.", "don't you look down."), c3=hook("I'm com-ing up.", "don't you come down."), c4=hook("I'm com-ing up.", "don't you come down."),
            v2=["Some-bod-y moved the plant.", "Some-bod-y fixed the bell.", "I drive so slow", "my phone thinks I'm walk-ing.", "It says I'll be home", "in an hour and ten.", "It's a ten min-ute drive."],
            t2=["(ooh)", "(ooh)"], bridge=["It's five past sev-en.", "It should 've gone off.", "It's still on.", "It's still on.", "Some-bod-y's home."], out=["Leave it on."])
SUNG = {name: spelled(rows, TEXT[name]) for name, rows in HOW.items()}
LOOK = dict(ground="#0b0c0f", line="#2a2c33", dim="#8a8d97", text="#cfd1d8", bright="#f6efe3", light="#f0b765", title="Seravek,'Gill Sans Nova',Ubuntu,Calibri,'Segoe UI',Arial,sans-serif", body="Seravek,'Gill Sans Nova',Ubuntu,Calibri,'Segoe UI',Arial,sans-serif")

r = lambda *a: round(at(*a), 2)
CUE = dict(off=[r(S(k, 3), 3) for k in ("p1", "p2")], on=[r(S(k)) for k in ("c1", "c2")], lit=r(0), start=r(0), beat=SCORE.U, kick=[[r(S("v1", 4)), r(S("t2", 4))], [r(S("bridge", 7)), r(S("out", 2))]],
           big=[[r(S(k)), r(S(k, SCORE.form[k][1])), v] for k, v in (("c1", .55), ("t1", .5), ("v2", .15), ("c2", .75), ("t2", .75), ("c3", 1), ("c4", 1))])
