"""The listening page: a camcorder tape of a yard at dusk. When the band freezes, so does the water."""
from .score import SCORE

at, S = SCORE.at, SCORE.S
IDEA = "The person who held the camcorder is never in the video. \"Hold still\" is what they always said to you. By the end, you're the one saying it. The voice hums the tune; the words are here to follow along."
NAMES = dict(haze="The tape", figure="Two notes", v1="Verse", p1="Lift", h1="Hold still", post="Everyone", v2="Verse", p2="Lift", h2="Hold still",
             bridge="Get in", h3="It doesn't stop", h4="Last one", out="After")
MOMENTS = [
    ("haze", 0, 0, "An old television in another room. It is playing this song's own last chorus."),
    ("figure", 0, 0, "The close guitar. Its top two strings, D and G, ring through every chord from here to the end."),
    ("v1", 4, 0, "A lawn sprinkler keeps time instead of a hi-hat."),
    ("h1", 7, 0, "The singer has said \"hold still\" three times, so the picture does. The band is caught mid-chord."),
    ("post", 3, 0, "Three chords pulled in backwards. Zoop, zoop, zoop, on the same beats the guitar has been picking."),
    ("v2", 4, 0, "\"And your shoes go by at one point.\" Everything leaves except the two notes."),
    ("bridge", 0, 0, "Three chords from outside the key. The two notes still fit, so it feels like the same room in different light."),
    ("h3", 7, 0, "Where the picture froze before. This time it doesn't."),
    ("h4", 0, 0, "Everyone who was in the video hums along. This is what the television was playing at the start."),
    ("h4", 6, 0, "\"I've almost\u2014\""),
]
TEXT = {
    "v1": ["The date's wrong in the cor-ner,", "It says nine-teen nine-ty four.", "There's a sprink-ler, there's a cou-sin,", "There's a dog at the screen door."],
    "p1": ["And some-bod-y laugh-ing", "Too close to the sound.", "You nev-er once turned it a-round."],
    "h1": ["Hold still,", "Hold still,", "Hold still,", "I've al-most got you."],
    "v2": ["You left it run-ning on the coun-ter,", "There's an ho-ur of the floor.", "And your shoes go by at one point.", "That's the part I'm look-ing for."],
    "p2": ["And some-bod-y's call-ing you", "From out on the lawn.", "You say, hang on, hang on."],
    "h2": ["Hold still,", "Hold still,", "Hold still,", "The light's a-bout to go."],
    "bridge": ["Some-bod-y should have said,", "Give it here,", "Get in,", "Get in,", "Get in."],
    "h3": ["Hold still,", "Hold still,", "Hold still,", "I've al-most got you."],
    "h4": ["Hold still,", "Hold still,", "Hold still.", "I've al-most"],
}
LOOK = dict(ground="#17201f", line="#3c4d45", dim="#9aa997", text="#dccfa9", bright="#f0dcae", light="#f0dcae", title="'Iowan Old Style','Palatino Nova','Palatino Linotype',Palatino,Georgia,serif", body="'Iowan Old Style','Palatino Nova','Palatino Linotype',Palatino,Georgia,serif")

r = lambda *a: round(at(*a), 2)
CUE = dict(freeze=[[round(r(S(k, 7)) + .1, 2), r(S(k, 8))] for k in ("h1", "h2")] + [[r(S("h4", 7)), r(S("h4", 8))]], tape=[[0, r(5)], [r(S("out")), r(S("out", 4))]])
