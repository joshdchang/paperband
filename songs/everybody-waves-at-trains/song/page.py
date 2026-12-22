"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import HOW, SCORE as s

IDEA = ("A fast song on an evening train, made entirely of recordings: freight cars for drums, a struck rail, crossing bells, a diesel's horn, boats' steam whistles. "
        "The singer is one of those whistles with the shape of a mouth put on it, a stand-in to sing over. You only hear the song in tune while you're on board.")
NAMES = dict(open="The crossing", verse="Verse", pre="You", chorus="So long", turn="Horns", verse2="Verse", pre2="You", chorus2="So long", post="Everybody", fall="It goes by", field="The field", near="The rails", chorus3="So long", last="Everybody", away="Gone", end="The crossing")
TEXT = dict(
    verse=["I got the seat that fa-ces back-wards", "Ev-ery-thing I know gets small", "The wires go up and up and up", "And a pole knocks them down", "There's a riv-er swim-ming through my face in the glass"],
    pre=["And you", "You in the long grass", "With your whole arm up"],
    chorus=["So long, so long", "Ev-ery-bo-dy waves at trains", "So long, so long", "No-bo-dy gets your name", "So long, so long", "I was al-read-y small"],
    verse2=["Some-bo-dy's kitch-en, one sec-ond long", "Yel-low, and ev-ery-bo-dy laugh-ing", "The moon's been run-ning since the sta-tion", "And it is-n't e-ven tired", "There's a horse that thinks I called it"],
    chorus2=["So long, so long", "E-ven the wash-ing waves at trains", "So long, so long", "You're a thumb, then a pin, then a light", "So long, so long", "I was al-read-y small"],
    field=["E-lev-en yel-low win-dows", "You were in the ninth", "The grass lies down", "The grass gets up", "And the rails start to hum"],
    last=["So long, so long", "So long, so long"])
TEXT |= dict(pre2=TEXT["pre"], chorus3=[*TEXT["chorus"][:3], "I waved with my whole arm", *TEXT["chorus"][4:]])
MOMENTS = [
    ("open", 0, 0, "A crossing bell, and a diesel far off blowing long, long, short, long. That's the hook."),
    ("verse", 0, 0, "The train reaches you, drops into tune, and you're on it."),
    ("chorus", 10, 3.5, "On the word \"small\", everything on board gets small."),
    ("chorus2", 6, 0, "Somebody waving, three sizes smaller."),
    ("fall", 0, 0, "The whole song goes past without her and falls out of tune, the way a train does."),
    ("field", 0, 0, "What's left in the grass."),
    ("near", 0, 0, "The rails pick up the note she's humming, and bring it back."),
    ("chorus3", 0, 0, "She's on it again, and so is everybody else."),
    ("end", 0, 0, "The horn once more, a long way away: long, long, short."),
]
LOOK = dict(ground="#101c26", line="#2c4150", dim="#8fa9b5", text="#d3dee0", bright="#fff6df", light="#ffcb52", title="'Gill Sans', 'Gill Sans MT', 'Gill Sans Nova', Cabin, 'Trebuchet MS', sans-serif",
            body="'Gill Sans', 'Gill Sans MT', 'Gill Sans Nova', Cabin, 'Trebuchet MS', sans-serif")
at = lambda name, bar=0, q=0.0: round(s.at(s.S(name, bar), q), 2)
CUE = dict(
    zero=s.at(0), beat=s.U,
    aboard=[[at("verse"), at("fall")], [at("chorus3"), at("away")]],
    small=[[at(k, s.form[k][1] - 2, 3.5), at(k, s.form[k][1])] for k in ("chorus", "chorus2", "chorus3")],
    you=[[at(k, 0, 1), at(k, 4)] for k in ("pre", "pre2")],
    wave=[[at(k), at(k, s.form[k][1])] for k in ("chorus", "chorus2", "post", "chorus3", "last")],
    kitchen=at("verse2", 0, .5), washing=[at("chorus2", 1, 3), at("chorus2", 4)], shrink=[at("chorus2", 6), at("chorus2", 6, 2), at("chorus2", 7), at("chorus2", 7, 3)], moon=at("verse2", 3), river=[at("verse", 6, 1.5), at("pre")],
    fall=at("fall"), field=at("field"), down=at("field", 4, 1.5), up=at("field", 6), hum=at("field", 7, 3.5), near=at("near"), away=at("away"), end=at("end"),
    ding=[round(s.at(b, q), 2) for k in ("open", "fall", "field", "near", "away", "end") for b in range(s.S(k), s.S(k) + s.form[k][1]) for q in range(4)])
