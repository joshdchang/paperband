"""The listening page: a hollow square from above, three sides full and one not. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s, SHEET

IDEA = "Three sides of a hollow square sing, and the bass side is empty chairs. She is asking somebody on it to come in on time. The singer is made up: she doesn't exist, and neither do they. There is a hummed version beside this one, to sing over."
NAMES = dict(open="A chair", square="Three sides", v1="Shoes", pre1="Who sits where", c1="Come in", after1="In shapes", v2="Cold or low", pre2="The door", c2="Come in", floor="Under the floor", window="Nobody", c3="It asks her", shapes="Everybody", out="One side at a time", dead="The dead", last="Your turn")
CHORUS = ["Come in,", "come in,", "the dead sing bass.", "Don't get up,", "don't get up!", "I kept the low one warm.", "Come in,", "the dead come in from un-der-neath.", "I've got your note", "in my teeth."]
TEXT = dict(
    v1=["Take your shoes off the ta-ble.", "Leave a chair with no-bo-dy in it.", "Come in when I put my foot down."],
    pre1=["Tre-ble by the win-dow,", "al-to by the stove,", "ten-or with your back to the door."],
    c1=CHORUS,
    v2=["Is it cold or on-ly", "Some-thing's brea-thing on the spoons.", "You were late to your own wed-ding,", "you're in be-fore the tune."],
    pre2=["Win-dow's o-pen.", "Stove's gone out.", "Some-bo-dy get the door."],
    c2=[*CHORUS[:2], "the dead sing", *CHORUS[3:]],
    floor=["Who's that keep-ing time un-der the floor?", "I put my foot down", "and some-bo-dy put it back."],
    window=["No-bo-dy at the win-dow", "or the stove.", "Don't get up,", "I'll get the door."],
    c3=["Come in,", "the dead sing bass.", *CHORUS[3:5], "You kept the low one warm.", *CHORUS[6:]],
    out=["Come in,", "the dead sing", "Come in,", "the dead"])
MOMENTS = [("open", 0, 0, "Somebody puts a chair down on the right. Nobody sits on it."), ("square", 1, 0, "A hole the size of an answer. Only their feet are in it."), ("square", 3, 0, "Now something else is in it, and it fits between their feet."),
           ("c1", 3, 0, "The low note. The floor has been humming it, too quietly to hear, since the chair."), ("c1", 9, 0, "One of them can't wait."), ("v1", 3, 2, "Somebody on that side breathes in, and doesn't sing."), ("pre1", 1, 0, "Each side answers from where it sits when she names it. One of them she doesn't name."), ("v2", 1, 0, "Low. He says her last word for her."), ("c2", 3, 0, "She leaves them the word, and they have it."), ("v2", 5, 0, "They are at the end of the tune before she is."), ("shapes", 8, 0, "Each side sings a line, and the empty one sings last."), ("window", 2, 0, "Nobody at the stove, she says, and somebody right beside you hums."), ("floor", 4, 2, "She puts one foot down. The answer comes from underneath."),
           ("c3", 0, 0, "This time it asks and she comes in."), ("dead", 0, 0, "The living have stopped."), ("last", 0, 0, "The side nobody has heard. The hole after it is yours.")]
LOOK = dict(ground="#17120e", line="#3a2e24", dim="#a3917d", text="#eadfce", bright="#fff8ea", light="#f0b35a", title="'Big Caslon','Caslon Antique',Baskerville,'Libre Baskerville',Georgia,serif", body="'Gill Sans','Gill Sans MT',Cabin,'Liberation Sans',sans-serif")


def _notes(name, base):
    return [[round(s.at(b, q), 2), round(d * s.U, 2), p] for b, q, p, d, _ in SHEET.notes(name, base)]


def _hits(name):
    return [round(s.at(e.bar, e.beat), 2) for e in SHEET.events(name)]


CUE = dict(under=_hits("under"), treble=_notes("treble", 56), alto=_notes("alto", 56), tenor=_notes("tenor", 56), basses=sorted(_notes("basses", 44) + _notes("dead", 44) + _notes("early", 44)), sub=_notes("sub", 32), feet=_hits("feet"), below=_hits("below"), brk=_hits("brk"), stab=_hits("stab"), sit=round(s.at(s.S("gap"), 1.3), 2), end=round(s.at(s.total), 2))
