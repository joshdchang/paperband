"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import HOW, SCORE  # noqa: F401

IDEA = ("A dance record from 1923 sticks one bar before its tune gets home, the way you stay out in the last of the light while somebody calls that supper's almost ready. "
        "They call from a porch; she keeps answering, not yet. The singers are stand-ins humming the vowels, so you can sing over them.")
NAMES = dict(open="The record", drop="It sticks", verse1="Verse 1", pre1="One more", chorus1="Supper's almost", turn="Never tire", verse2="Verse 2", pre2="One more", chorus2="Supper's almost",
             spring="The spring runs down", wind="Wound up", last="Tighter", home="Ready")
CHANT = "Sup-per's al-most, sup-per's al-most,"
PRE = ["Bats are sew-ing the dark to the trees.", "One more,", "one more.", "Hold the light by the sleeve.", "One more, one more, one more."]
CHORUS = [CHANT, "and no-bod-y's found me yet.", CHANT, "there's a riv-er in my shoe.", CHANT, "and the sun's got jam on its hands.", CHANT, "leave me a light on the stairs."]
TEXT = dict(
    verse1=["The road is still warm as a loaf of bread.", "My shad-ow got home with-out me.", "There's a moon in the bird-bath, no-bod-y's washed it,", "and a swal-low's un-do-ing the street.",
            "Some-bod-y's moth-er is call-ing a name", "and it is-n't mine.", "No, it is-n't mine."],
    pre1=PRE, chorus1=CHORUS,
    verse2=["The hose is a snake.", "There's a bee in my bell.", "The trees ate our ball,", "and the gate says good-night.",
            "Some-bod-y's fath-er is call-ing a name", "and it's al-most mine.", "Oh, it's al-most mine."],
    pre2=PRE[3:], chorus2=[CHANT, "and no-bod-y's found me yet.", CHANT, "and the sun's got jam on its hands."],
    spring=["Some-bod-y's call-ing a name", "and it's mine."], wind=["One more,", "one more, one more."],
    last=[*CHORUS[:5], "and the porch light says my name.", CHANT, "sup-per's al-most"],
    home=["read-y.", "Sup-per's al-most", "read-y.", "Oh."])
MOMENTS = [
    ("open", 0, 0, "Somebody winds a gramophone and puts on a marimba band from 1923."),
    ("open", 3, 0, "It sticks, and a phonograph from 1906 starts talking: “…soft memories of youthful days.”"),
    ("drop", 0, 0, "One turn of the stuck record is exactly two beats, so the scratch sets the speed of the song."),
    ("verse1", 0, 0, "The hi-hat is a garden sprinkler. The rope keeps time and a ball comes down on the beat."),
    ("chorus1", 0, 0, "Somebody calls from a porch, on the record's own notes. She answers."),
    ("turn", 0, 0, "“I never get tired, and you will never tire of me.”"),
    ("verse2", 4, 0, "The ball goes off down the road, and a gate shuts, a few houses away."),
    ("chorus2", 4, 0, "A brass band's record of the same tune, from 1914, answers the marimbas."),
    ("spring", 0, 0, "The spring runs down. The phonograph talks about people who are far away."),
    ("wind", 0, 0, "Wound up again. She starts a long way off and comes back with it."),
    ("last", 0, 0, "This time she is the one calling."),
    ("last", 4, 0, "And the porch calls back."),
    ("last", 14, 0, "The stuck bar gets cut in half, then in quarters."),
    ("home", 0, 0, "The needle lets go. The record finally plays the note it wanted for three minutes. The child who calls out is on that note too."),
]
LOOK = dict(ground="#161430", line="#3a3563", dim="#b3a9cf", text="#e9e2f2", bright="#fff6e4", light="#ffb648", title="Futura, 'Century Gothic', 'URW Gothic', 'Avenir Next', 'Trebuchet MS', sans-serif",
            body="'Avenir Next', Avenir, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif")
at = lambda name, bar=0, beat=0: round(SCORE.at(SCORE.S(name, bar), beat), 3)
# Every time the needle jumps back: once a bar, then twice, then four times
HOPS = [at("drop", k) for k in range(SCORE.S("spring") - SCORE.S("drop"))] + [at("last", k) for k in range(14)] + [at("last", 14, 0), at("last", 14, 2)] + [at("last", 15, q) for q in range(4)]
CUE = dict(hops=HOPS, drop=at("drop"), verse=[at("verse1"), at("pre1"), at("verse2"), at("pre2")], bats=[at("pre1"), at("chorus1"), at("pre2"), at("chorus2")], bird=at("verse1", 6),
           big=[[at("chorus1"), at("turn")], [at("chorus2"), at("spring")], [at("last"), at("home")]], spring=at("spring"), wind=at("wind"), last=at("last"), porch=at("last", 10, 1.5),
           home=at("home"), lit=[0, 0, at("chorus1", 12), at("chorus2"), at("chorus2", 4), at("spring", 4), at("last"), at("last", 4), at("last", 8)], end=round(SCORE.at(SCORE.total), 2))
