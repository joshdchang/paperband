"""The listening page: what it says and what it looks like. paperband page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = ("A bike at dusk with a playing card in the spokes. Go fast enough and the ticks turn into a note, and that note is the bass. "
        "The voice is a stand-in humming the vowels, there to be sung over.")
NAMES = dict(open="Setting off", verse="Verse", pre="Careful", chorus="Look", turn="Oh", verse2="Second verse", pre2="Careful", chorus2="Look", coast="Hands off", hill="Top of the hill", roll="Only the hill",
             chorus3="Look", last="Everybody", end="The lawn")
_wind = "and the wind is try-ing my shirt on"
_pre = ["Care-ful, says the gate.", "Care-ful, says the wall.", "There goes my left hand,", "there goes my right."]
_ch = ["Look,", "no hands, no hands, no hands", "I've got the whole road in my teeth,", "Look,", "no hands, no hands, no hands", "and I hav-en't come down yet.",
       "Look,", "no hands, no hands, no hands", "leave my sup-per on the moon,", "Look,", "no hands, no hands, no hands", "I hav-en't come down yet."]
TEXT = dict(
    verse=["The street-lights come on when I look at them,", "there's a riv-er a-sleep in the gar-den hose,", "a screen door claps", _wind + "."],
    pre=_pre, chorus=_ch,
    verse2=["The same blue fish", "is in eve-ry-one's win-dow,", "my sha-dow got tired", "and got off at the cor-ner,", "the moon has a card in its spokes."],
    pre2=_pre, chorus2=_ch,
    hill=["From up here the town is a draw-er of spoons,", "and no-bo-dy's call-ing me in.", "There's a hand in the small of my back,", "and it's on-ly the hill."],
    roll=["It's on-ly the hill,", "it's on-ly the hill,", "on-ly the hill,", "on-ly the hill,", "there goes my left hand,", "there goes my right."],
    chorus3=_ch[:6], last=[*_ch[6:]], end=["Look"])
MOMENTS = [("open", 1, 0, "The card picks up speed until it stops being ticks and turns into the bass."), ("verse", 5, 2, "A screen door claps, and that starts the clapping."),
           ("pre", 4, 1.5, "The left hand goes, and the left side of the band with it. Then the right. Best on headphones."), ("chorus", 0, 0, "Everyone claps except when there are no hands."),
           ("verse2", 5, 0, "She leaves a line empty and the swallows take it."), ("verse2", 6, 0, "The moon gets a card in its spokes too."), ("chorus2", 10, 0, "The supper goes up higher this time."), ("coast", 0, 0, "She stops pedalling, and the bass falls apart into what it was all along."),
           ("hill", 2, 0, "Nobody's calling me in."), ("hill", 4, 0, "The hand in the small of my back. From here on everything is getting faster."), ("last", 0, 0, "The first verse comes back underneath, sung by the whole street."), ("end", 4, 0, "Somebody saw.")]
LOOK = dict(ground="#1b2147", line="#454d86", dim="#a9a7cf", text="#e9e3ef", bright="#ffe9c9", light="#ffb45e", title="'Avenir Next Condensed', 'Arial Narrow', 'Liberation Sans Narrow', Impact, sans-serif", body="'Avenir Next', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
CUE = {k: [round(q, 2) for q in SCORE.edges(k)] for k in SCORE.form}
