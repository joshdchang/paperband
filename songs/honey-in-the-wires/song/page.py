"""The listening page: telephone wires at dusk. The tune runs along them, one drop of honey a syllable."""
from paperband.page import spelled
from .score import HOW, SCORE, TAPES, TUNE, tape

at, S = SCORE.at, SCORE.S
IDEA = "A phone is ringing in a field at night. The voice is a stand-in that only sings vowels, so the words are here to sing yourself. Lean on the brighter syllables."
NAMES = dict(intro="The field", v1="Verse", p1="Ringing", c1="Honey", t1="Oh", v2="Verse", p2="Ringing", c2="Fox", t2="Oh", bridge="Salt and rope", c3="Honey and fox", t3="Oh", out="The field")
MOMENTS = [
    ("intro", 0, 0, "A phone in a field. Its bell is E flat and G, which are also the first two notes of the chorus."),
    ("intro", 1, 0, "Footsteps in long grass. They keep the tempo until the drum does."),
    ("intro", 3, 1, "Somebody picks it up. The chorus is already inside."),
    ("v1", 4, 0, "The kick takes over from the footsteps."),
    ("p1", 1, 0, "The guitar plays the phone."),
    ("c1", 0, 0, "The tune from the receiver, full size."),
    ("t1", 0, 0, "No words. The guitar and the voice sing the same line."),
    ("c2", 0, 3.5, "Real thunder under the word thunder."),
    ("t2", 4, 0, "Everybody on the line comes in."),
    ("bridge", 6, 3.5, "She asks for rain and gets it."),
    ("c3", 8, 0, "\u201cCall me\u201d turns into \u201cI\u2019ll call you\u201d."),
    ("out", 4, 0, "It rings again. This time you know what it's going to say."),
]
PRE = lambda where, whose: [f"Some-thing's ring-ing in the {where},", "ring-ing,", "ask-ing for the name I had", f"when I was {whose}."]
SAY, CALL = "Say my name the way the rain does.", "Call me, call me, call me home."
HONEY, FOX = ["Oh, there's hon-ey in the wires,", "and there's snow in-side the phone."], ["There's a fox be-hind the thun-der.", "There's an or-chard in the stone."]
OH = ["Oh, oh, oh, oh, oh.", "Oh, oh, oh, oh, oh."]
TEXT = dict(v1=["The dark is warm as a horse.", "The stars come down to drink.", "I left my shoes be-side the riv-er", "and the riv-er put them on.", "Au-gust left its teeth in the ap-ples.", "A her-on walks the hall at dawn."], p1=PRE("grass", "small"), p2=PRE("rye", "yours"),
            c1=[*HONEY, SAY, CALL], c2=[*FOX, SAY, CALL], c3=[*HONEY, SAY, CALL, *FOX, "I'll say your name the way the rain does.", "I'll call you, call you, call you home."], t1=OH, t2=OH * 2, t3=OH,
            v2=["You've got swal-lows up your sleeves.", "You smell like match-es and the sea.", "I put my ear a-gainst the hill-side,", "it was hum-ming in its sleep.", "The moon came in with-out its shoes."],
            bridge=["I was a deer once.", "You were the salt.", "I was a bell once.", "You were the rope.", "Next time be rain.", "I'll be the roof.", "I'll be the roof."], out=["The dark is warm as a horse.", "The riv-er's still got my shoes on."])
SUNG = {name: spelled(rows, TEXT[name]) for name, rows in HOW.items()}
LOOK = dict(ground="#10161c", line="#2c3740", dim="#8d9a9f", text="#cdd3d1", bright="#f7efdf", light="#eab25a", title="'Iowan Old Style','Palatino Nova','Palatino Linotype',Palatino,Georgia,serif", body="'Iowan Old Style','Palatino Nova','Palatino Linotype',Palatino,Georgia,serif")

r = lambda *a: round(at(*a), 2)
U = SCORE.U
_notes = [[round(t, 2), m, round(d, 2), k, 0] for _, line in TUNE for t, m, d, w, k in line] + [[round(t, 2), m, round(d, 2), k, 1] for where in TAPES for line in tape(where) for t, m, d, w, k in line]
CUE = dict(notes=sorted(_notes), start=r(0), beat=U, kick=[[r(S("v1", 4)), r(S("bridge"))], [r(S("bridge", 8)), r(S("out", 3))]], ring=[[r(S("intro"), 1.5), r(S("intro", 1), .5)], [r(S("intro", 2), 1.5), r(S("intro", 3), 1)], [r(S("out", 4)), r(S("out", 4), 3.3)]], rain=[r(S("bridge", 6), 3.5), r(S("bridge", 11), 2)],
           big=[[r(S(k)), r(S(k, SCORE.form[k][1])), v] for k, v in (("c1", .55), ("t1", .6), ("v2", .2), ("p2", .3), ("c2", .75), ("t2", .85), ("bridge", .1), ("c3", 1), ("t3", 1))])
