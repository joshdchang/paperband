"""The listening page: a blackbird on a branch at first light. Whatever is being sung comes out of him."""
from soundings.page import spelled
from .score import HOW, SAYS, SCORE, TUNE

# His phrase, as he sang it: (seconds, midi).
SHAPE = [[-0.004, 74.97], [0.009, 74.77], [0.022, 74.15], [0.035, 73.79], [0.049, 73.53], [0.062, 73.3], [0.075, 73.07], [0.088, 72.89], [0.101, 72.98], [0.115, 73.61], [0.128, 73.42], [0.141, 73.53], [0.154, 73.17], [0.168, 75.53], [0.181, 74.37], [0.194, 74.21], [0.207, 74.36], [0.221, 73.13], [0.234, 73.02], [0.247, 73.52], [0.26, 73.74], [0.274, 72.78], [0.287, 73.49], [0.3, 73.85], [0.313, 73.12], [0.326, 72.26], [0.34, 71.33], [0.353, 70.41], [0.366, 69.48], [0.379, 68.55], [0.393, 68.71], [0.406, 69.16], [0.419, 69.09], [0.432, 69.07], [0.446, 69.68], [0.459, 70.3], [0.472, 70.93], [0.485, 71.56], [0.499, 72.15], [0.512, 72.39], [0.525, 72.27], [0.538, 72.19], [0.551, 76.18], [0.565, 76.32], [0.578, 76.16], [0.591, 76.05], [0.604, 76.04], [0.618, 76.13], [0.631, 75.99], [0.644, 75.95], [0.657, 75.99], [0.671, 76.07], [0.684, 76.01], [0.697, 76.02], [0.71, 75.98], [0.724, 75.99], [0.737, 75.7], [0.75, 75.85], [0.763, 75.9], [0.776, 76.03], [0.79, 75.87]]

at, S = SCORE.at, SCORE.S
IDEA = "A blackbird in a garden sings one phrase over and over. Slowed down four times, it is the chorus. The voice is a stand-in that only sings vowels, so the words are here to sing yourself. Lean on the brighter syllables. The lines in brackets belong to somebody else."
NAMES = dict(intro="Kitchen", v1="Verse", p1="Hold still", c1="Gold", t1="Oh", v2="Verse", p2="Hold still", c2="Stars and eels", t2="Oh", bridge="Slower", c3="All of it", out="Kitchen")
MOMENTS = [
    ("intro", 0, 0, "Somebody stirring a cup, and a blackbird a long way down the garden."),
    ("intro", 1, 1, "A piano in the next room tries to work out what he sang. It gets half of it. He sings it again, and then it has it."),
    ("v1", 1, 2.5, "Somebody else finishes the thought while she is still letting go of it."),
    ("p1", 5, 0.5, "The real bird, at his own speed."),
    ("c1", 0, 0, "His phrase, sung four times slower."),
    ("c1", 4, 0, "The same phrase a little lower, coming home."),
    ("t1", 0, 0, "His other favourite phrase. No words."),
    ("v2", 0, 1.5, "She does not tell it the same way twice. One low note, then the moon."),
    ("v2", 4, 2.25, "The joke."),
    ("p2", 5, 0.5, "This time it is the piano that answers."),
    ("bridge", 0, 0, "The bird at an eighth and a sixteenth of his speed, underneath her."),
    ("c3", 0, 0, "The last chorus starts as quietly as the bridge ended."),
    ("c3", 8, 0, "Then everybody."),
    ("c3", 12, 0, "She holds the word. Everybody else sings his other phrase underneath it."),
    ("c3", 16, 0, "He always leaves his phrase hanging. This once, she brings it home."),
    ("out", 4, 2, "Her, then him."),
]
PRE = lambda last: ["Hold still.", "Still-er.", last, "Lis-ten."]
NOBODY, MORE = "and no-bod-y told me.", "and no-bod-y, no-bod-y told me."
GOLD = "Gold, gold in the throat."
WROTE = dict(v1=["A snail wrote my name on the back of a leaf,", "The pears have been prac-tis-ing fall-ing all night.", "There's a door in the hedge and a door in the wren.", "I put my ear to it, I put my eye to it, I put my whole face in."],
            v2=["A hare's got the moon by the scruff of the neck.", "I swal-lowed a seed and it's tell-ing me jokes.", "There's a knock", "from the in-side of ev-er-y egg.", "I gave it wa-ter, I gave it weath-er, I gave it the whole sky too."],
            p1=PRE("Still as the in-side of milk."), p2=PRE("Still as the moon in a spoon."),
            c1=["Gold, gold in the throat,", f"and it's morn-ing {NOBODY}", "Bees, bees in the coat,", f"and they're sing-ing {NOBODY}", "Salt, salt in the oak,", f"and it's rain-ing all up-ward {MORE}", GOLD, "No-bod-y told me."],
            c2=["Gold, gold in the throat,", f"and it's morn-ing {NOBODY}", "Stars, stars in the soap,", f"and they're sing-ing {NOBODY}", "Eels, eels in the smoke,", f"and they're climb-ing like lad-ders {MORE}", GOLD, "No-bod-y told me."],
            t1=["Oh, oh, oh, oh, oh, oh, oh."], t2=["Oh, oh, oh, oh, oh, oh, oh."], bridge=["Slow-er.", "Slow as a root.", "Say it to me", "like I'm new."], out=["There's a door in the hedge and a door in the wren.", "Oh, oh, oh, oh, oh."])
WROTE["c3"] = [*WROTE["c1"][:6], "Gold", "in the throat.", "And no-bod-y told me."]
REPLY = dict(v1=["(spelled right.)", "(go in.)"], v2=["(let go.)", "(come out.)"], out=["(go in.)"])


def _both(name):
    """What she sings and what the others put in, in the order they start."""
    rows = [q for how, wrote in ((HOW, WROTE), (SAYS, REPLY)) if name in how for q in zip(spelled(how[name], wrote[name]), wrote[name])]
    return zip(*sorted(rows, key=lambda q: q[0][0][0]))


SUNG, TEXT = {}, {}
for _name in HOW:
    SUNG[_name], TEXT[_name] = _both(_name)
LOOK = dict(ground="#0e1512", line="#2b3831", dim="#90a096", text="#cbd5cc", bright="#f6f2e2", light="#f0b32e", title="'Iowan Old Style','Palatino Nova','Palatino Linotype',Palatino,Georgia,serif", body="'Iowan Old Style','Palatino Nova','Palatino Linotype',Palatino,Georgia,serif")

r = lambda *a: round(at(*a), 2)
U, TOTAL = SCORE.U, SCORE.total
_notes = [[round(t, 2), m, round(d, 2), k, who, 0 if j else 1] for who, tune in enumerate((TUNE, SCORE.tune(SAYS))) for _, line in tune for j, (t, m, d, w, k) in enumerate(line)]
CUE = dict(notes=sorted(_notes), shape=SHAPE, birds=[[r(0, 1.5), 1], [r(1, 3.75), 1], [r(4), 4], [r(6), 4], [r(S("p1", 5), .5), 1], [r(S("bridge", 8)), 4], [r(S("out", 4), 2), 1]], start=r(0), beat=U, end=round(at(TOTAL), 1), kick=[[r(S("v1")), r(S("p1", 4))], [r(S("c1")), r(S("p2", 4))], [r(S("c2")), r(S("bridge"))], [r(S("c3", 4)), r(S("out", 1))]], stir=[[r(0), r(3, 1.4)], [r(4), r(S("v1", 1), 1.6)], [r(S("v1", 2)), r(S("p1"))], [r(S("out")), r(S("out", 1), 1.6)]],
           door=[[r(S(k, 4)), r(S(k, 4), 24)] if k == "v1" else [r(S(k)), r(S(k), 30)] for k in ("v1", "out")], up=[[r(S(k, 8), 7.5), r(S(k, 12))] for k in ("c1", "c3")], big=[[r(S(k)), r(S(k, SCORE.form[k][1])), v] for k, v in (("v1", .15), ("c1", .6), ("t1", .6), ("v2", .25), ("c2", .8), ("t2", .85), ("bridge", .15), ("c3", .9))])
