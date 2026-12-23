"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .band import rung, where
from .method import AT, ROUNDS
from .score import SCORE

IDEA = "Everybody on the street wakes up one house further along, every day. English church bells ring the pattern it follows, a Midwest emo band lives in it, and once in the whole song the two of them are next door. The voice is a stand-in humming the vowels."
NAMES = dict(open="Look to", rounds="Rounds", v1="Monday", c1="Don't unpack", v2="The last house", c2="Don't unpack", cross="Passing", days="Counting walls", dodge="One wall", unpack="Next door", still="Unpack", coat="Your coat", yours="Your coat", part="They part", c3="Don't unpack", home="That's all", last="Stand")
TEXT = dict(
    v1=["I woke up one house to the left.", "Whose coat is this?", "It fits.", "The dog looked up and let me.", "Your knife is still in the but-ter.", "Mon-day I was some-bo-dy's moth-er.", "I was good at it."],
    c1=["Don't un-pack.", "I'm one house to the left.", "Don't un-pack.", "I'm one house to the left.", "Don't un-pack. Don't un-pack.", "Is it you yet?"],
    v2=["There's no-bo-dy past the last house.", "You wait a day.", "You come back.", "I ran all night.", "It was one house.", "Are they kind to you?", "Do they salt it e-nough?"],
    c2=["Don't un-pack.", "You're on-ly there till Thurs-day.", "I'm one house to the left.", "Don't un-pack. Don't un-pack.", "Is it you yet?"],
    cross=["You went by in the night.", "I had my hand up.", "I said your name", "and the dog came."],
    days=["Tues-day I bake the bread.", "Wednes-day I'm a wi-dow.", "It's qui-et.", "I leave the key in the door", "for who-ev-er I am.", "Three walls.", "Two walls."],
    dodge=["It's Thurs-day.", "One wall.", "I can hear you run the bath."],
    unpack=["Un-pack."],
    still=["Un-pack."],
    coat=["That's your coat."],
    c3=["Don't un-pack.", "You're on-ly there till Thurs-day.", "Don't un-pack.", "I'm one house to the left.", "That was you.", "That was you.", "Don't un-pack. Don't un-pack.", "I'm one house to the left."],
    home=["That's all.", "There's one house be-tween us."],
    last=["Whose coat is this"])
MOMENTS = [("rounds", 0, 0, "Six bells come down the scale. One guitar says the same six notes back; the other says the note each bell hides inside its own, a minor third over it, and is not home yet."), ("c1", 0, 0, "Every line is two rows of six bells and the breath the ringers leave after them: thirteen beats."),
           ("unpack", 0, 0, "The one place in the whole pattern where the two of them are side by side. It stops for them. All six bells are struck together, the two voices sing the same thing, and for eight bars the song has a one."), ("home", 0, 0, "The bells have come back into order by themselves. She is not next door.")]
LOOK = dict(ground="#1a1d1f", line="#3a4144", dim="#98a19f", text="#e6e4da", bright="#ffffff", light="#f3c969", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")


def _rows():
    """Every row the tower rings: when it starts, who is in which house, and how long a blow is."""
    r, h = SCORE.S("rounds"), SCORE.S("home")
    out = [[SCORE.at(*where(b, q)), list(ROUNDS), 60 / 172] for b, q in ((r, 0), (r + 3, 0), (h, 0), (h, 6), (h + 3, 0))]
    out += [[t[0], list(row), t[1] - t[0]] for k in AT for row, t, _ in rung(k)]
    return sorted([round(a, 2), row, round(b, 3)] for a, row, b in out)


CUE = dict(first=SCORE.at(SCORE.S("v1")), beat=60 / 172, rows=_rows(), near=[SCORE.at(SCORE.S("dodge")) + 2, SCORE.at(SCORE.S("part"), 6)], fire=[SCORE.at(SCORE.S(k, b)) for k in ("unpack", "still", "coat", "yours") for b in (0, 1)])
