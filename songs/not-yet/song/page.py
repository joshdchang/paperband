"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import BOUNCE, CALLS, COMING, FREE, HOW, SCORE as s

IDEA = ("Every child gets called in on the same two falling notes, and doorbells ring them too. This is the answer. All of it is made from recordings of the things on that street: "
        "the sprinkler sets the speed, a screen door is the drum, a porch light is the bass. The voice is a harmonica shaped into vowels, standing in until you sing it.")
NAMES = dict(open="Opening", ride="Beat", verse="Verse 1", pre="Ice cream van", chorus="Chorus 1", coast="Coasting", verse2="Verse 2", pre2="Closer", chorus2="Chorus 2", ball="The ball", chorus3="Chorus 3",
             climb="Four houses", home="Home")
CHORUS = lambda last, why: ["Not yet, not yet,", f"the dark's on-ly up to my {last}.", "Not yet, not yet,", why, "One more house, one more hill, one more street o-ver.", "One more house, one more hill, one more street o-ver."]
TEXT = dict(
    verse=["The sprink-ler is count-ing the lawn.", "It gets to nine and it los-es its place.", "My bike's ly-ing down like a deer,", "one wheel still go-ing some-where."],
    pre=["And the ice cream's two streets o-ver.", "It's al-ways two streets o-ver."],
    chorus=CHORUS("knees", "the day left its coat in the trees."),
    verse2=["There's a moth try-ing on the porch light.", "The swing has-n't no-ticed I'm gone.", "We chalked a whole house on the road,", "and now there's a light in the door."],
    pre2=["And the ice cream's one street o-ver.", "It's nev-er been one street o-ver."],
    chorus2=CHORUS("ribs", "the crick-ets are all tell-ing fibs.")[:4] + ["One more house, one more hill, one more street, one more house,", "one more hill, one more street, one more"],
    ball=[w.split()[0].capitalize() + ("-" if w.split()[0] in ("RO", "DAN", "MAR", "SUP", "STO") else " ") + w.split()[1] + "." if w != "JUNE ~" else "June." for w in CALLS],
    chorus3=CHORUS("chin", "and no-bo-dy's call-ing me in.")[:5],
    climb=["Not yet, not yet,"] * 2 + ["Not yet, not yet, not yet, not yet,", "Not yet."],
    home=["Com-ing."])
MOMENTS = [
    ("open", 1, .5, "A real recording of somebody calling, on the two notes the song is made of."),
    ("open", 2, 0, "The screen door. From here on it is the snare drum."),
    ("verse", 3, 0, "The sprinkler loses its place when she says so."),
    ("pre", 0, 0, "An ice cream van two streets over, already playing the chorus."),
    ("chorus", 0, 0, "Not yet. Every doorbell on the street agrees."),
    ("coast", 0, 0, "Two bars of nobody pedalling."),
    ("chorus2", 8, 0, "Asking for more, a step higher each time. The ball takes the end of the sentence."),
    ("ball", 2, 0, "The ball gets away. Each bounce lights a porch and moves the song to the next house."),
    ("ball", 14, 1, "It bounces so fast that it turns into a note, and the note is the chorus."),
    ("climb", 0, 0, "The hook at all four houses."),
    ("home", 4, 2, "One word.")]
LOOK = dict(ground="#141d2b", line="#33425a", dim="#93a3b8", text="#d9dfe6", bright="#fff6e3", light="#ffc76b", title="ui-rounded, 'SF Pro Rounded', 'Arial Rounded MT Bold', 'Trebuchet MS', 'Helvetica Neue', Arial, sans-serif",
            body="'Avenir Next', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif")
_c = lambda name, q: round(s.at(s.S(name), float(q)), 3)
CUE = dict(
    dark=[[0, -.06], [_c("verse", 0), 0], [_c("chorus", 12), .27], [_c("coast", 0), .27], [_c("chorus2", 12), .62], [_c("ball", 0), .62], [_c("chorus3", 12), .84], [_c("home", 0), .86], [_c("home", 12), 1.5]],
    yes=[_c(n, b) for n in ("chorus", "chorus2", "chorus3") for b in (0, 3.5, 16, 19.5)] + [_c("climb", b) for b in (0, 3.5, 8, 11.5, 16, 17.5, 19, 20.5, 24)],
    bursts=[[_c(n, b), x, y] for n, b, x, y in (("chorus", 0, .72, .2), ("chorus", 32, .3, .26), ("chorus2", 0, .3, .2), ("chorus2", 16, .8, .28), ("chorus2", 32, .62, .16), ("chorus3", 0, .7, .18), ("chorus3", 16, .24, .24),
                                                ("chorus3", 32, .5, .14), *(("climb", 4 * i, (.2, .75, .4, .86, .3, .62, .15, .5)[i], (.2, .15, .27, .22, .13, .25, .18, .12)[i]) for i in range(8)), ("home", 0, .5, .2))],
    bounce=[round(s.at(s.S("ball"), float(q)), 3) for q in BOUNCE[:46]], calls=len(CALLS), slam=_c("open", 8), start=_c("ride", 0), verse=_c("verse", 0), ball=_c("ball", 0), back=_c("chorus3", 0),
    note=[_c("ball", 63.5), _c("ball", 66.5)], climb=_c("climb", 0), home=_c("home", 0), coming=_c("home", COMING[0]), shut=_c("home", 28), van=[[_c("pre", -8), _c("pre", 14)], [_c("pre2", -4), _c("pre2", 14)]], nine=_c("verse", 12), door=_c("verse2", 27))
