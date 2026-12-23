"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s, SHEET as page

IDEA = ("Two people are out in the middle of a frozen lake at night. The ice is making a noise, and one of them says it only does that when it's holding. One guitar, one voice, and a drum machine that is the lake: every electronic sound is a crack heard from some way off, "
        "the real lake at Yellowstone, or a synthesiser sent through a few metres of ice. Both singers are made up: neither of them exists. There is a hummed version beside this one, to sing over.")
NAMES = dict(ice="The lake", cabin="Guitar", v1="Ten feet", pre1="The good noise", h1="Chorus", after1="Machines", v2="Something heavy", h2="Chorus", bridge="Nearer", h3="Last chorus", end="Quiet")
HOOK = ["Lie down.", "Put your ear on it.", "Lie down.", "Put your ear on it.", "It on-ly sings,", "it on-ly sings", "when it's hold-ing."]
TEXT = dict(
    v1=["Stay ten feet off me.", "It is-n't that.", "Two of us stand-ing is one too man-y.", "Walk like you've al-read-y left.", "There's a horse on the bot-tom", "still stand-ing up.", "No-bod-y's on it.", "I'd say."],
    pre1=["That's the good noise.", "Take your hat off."], h1=HOOK,
    v2=["Say some-thing hea-vy.", "See if it minds.", "I-da drove a pi-an-o o-ver.", "It hard-ly cleared its throat.", "You're hold-ing your breath.", "That's its job.", "Don't thank it.", "It'll ask what for."], h2=HOOK,
    bridge=["Near-er.", "You're al-lowed now.", "Ly-ing down we hard-ly weigh.", "It can't tell which is which of us.", "Don't you tell it."],
    h3=HOOK[:4] + HOOK[:3] + ["I on-ly sing", "when I'm hold-ing."], end=["When did you last hear it?", "Say some-thing"])
MOMENTS = [("ice", 0, 3, "A crack runs the whole width of the lake, from one ear to the other, and the far shore gives it back."), ("cabin", 0, 0, "The cracks turn out to be in time. The guitar was waiting for them."),
           ("pre1", 0, 0, "It cracks right under them, and he says what it was as if it were the weather."), ("h1", 6, 2, "He says it only sings when it's holding. Everything stops, and the lake answers."), ("h2", 6, 2, "He says it again, low, and it doesn't."),
           ("bridge", 0, 0, "Lying flat is the only way two people can be near each other out there."), ("h3", 9, 0, "It isn't about the ice any more."), ("h3", 12, 0, "He has stopped. The other one tells him what he told them."), ("end", 5, 2, "The guitar leaves the same hole it left at the start. Nothing falls into it.")]
LOOK = dict(ground="#070b10", line="#22303b", dim="#8497a3", text="#d7e3ea", bright="#ffffff", light="#cfeaff", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")


def _hits():
    """Every crack loud enough to leave a line: [seconds, how hard, kind]."""
    out = [[s.at(1, 0), 1.6, 2], [s.at(s.S("h1")) - .5, 1.6, 2], [s.at(s.S("pre1")), .8, 1]]
    for k, kind in (("pew", 1), ("tom", 1)):
        out += [[round(s.at(b, q), 2), round(v, 2), kind] for b, q, _, _, v in page.notes(k, 50, .7)]
    out += [[round(s.at(e.bar, e.beat), 2), .4, 0] for e in page.events("snare")]
    return sorted(out)


CUE = dict(hits=_hits(), near=s.at(s.S("bridge")), gone=s.at(s.S("end", 5), 2), step=s.at(s.S("end", 10), 0), end=s.at(s.S("end")))
