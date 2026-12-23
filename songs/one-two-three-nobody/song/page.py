"""The listening page: what it says and what it looks like. paperband page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s

IDEA = ("The kitchen clock has lost its fourth tick, so nobody in the house can finish counting until Four comes home. Alt pop at 140: two electric guitars, straight eighths on the bass, "
        "claps, and a count that lands on the chorus. The voice is a stand-in that hums the vowels, there to be sung over.")
NAMES = dict(open="Count", v1="The limp", c1="Four", v2="The search", c2="Four, gold", bridge="One. Two. Three.", c3="Everybody", tag="Danced", end="Three again")
SNOW = ["Four came in, cold as a spoon,", "and sat down be-tween us", "and no-bo-dy moved.", "Four shook the snow out of its hair,", "and the ket-tle hummed,"]
TEXT = dict(
    v1=["One, two, three,", "and no-bo-dy.", "The clock has a stone in its shoe.", "It limps down the hall with its hat in its hand", "and it looks in on you.", "One, two, three,"],
    c1=[*SNOW, "and no-bo-dy moved."],
    v2=["I looked in the bread and the drawer.", "I put out some milk in the lid of a jar", "and I left it the door.", "One, two, three,"],
    c2=["Four came home, gold as a pear,", "and sat in the win-dow", "and no-bo-dy moved.", "Three stood up, two took its cold hand,", "and one lit the stove,", "and no-bo-dy moved."],
    bridge=["One.", "Two.", "Three."],
    c3=[*SNOW, "and ev-ery-bo-dy"],
    tag=["danced!"],
    end=["One, two, three."])
MOMENTS = [("open", 0, 0, "The hook is a count with a hole in it: guitar, stamps and claps on one, two, three."),
           ("v1", 0, 3, "Nobody plays the fourth beat. The kick leaves it out for the whole verse."),
           ("c1", 0, 0, "\"One, two, three\" and the chorus lands on the word Four. Now the fourth beat is there."),
           ("v2", 1, 1, "The house answers: nobody."),
           ("bridge", 0, 0, "The count again, one number to a bar."),
           ("tag", 0, 0, "Everybody danced. The hook finally has its fourth note."),
           ("end", 0, 3, "She counts to three. The clock says the rest.")]
LOOK = dict(ground="#17245a", line="#33448a", dim="#a9b6e6", text="#e6ebff", bright="#fff3cf", light="#ff8f45", title="'Gill Sans', 'Gill Sans MT', Cabin, Carlito, 'Liberation Sans', sans-serif", body="'Gill Sans', 'Gill Sans MT', Cabin, Carlito, 'Liberation Sans', sans-serif")
HOME = ("c1", "c2", "c3", "tag")


def ticks():
    """[(seconds, which spoon 0-3)] for every beat of the song."""
    out = []
    for bar in range(s.total):
        name, k = s.section(bar)
        out += [(round(s.at(bar, q), 3), q) for q in range(4 if name in (*HOME, "end") else 3) if not (name == "bridge" and k > 2 and q != 2)]
    return out


CUE = dict(home=[[round(s.at(s.S(n)), 3), round(s.edges(n)[1], 3)] for n in HOME], last=s.at(s.S("end"), 3), ticks=ticks())
