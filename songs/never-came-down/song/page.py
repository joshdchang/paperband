"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = ("Two of us on the swings at dusk. You kicked off a shoe, and we waited for the sound. "
        "The voice is a stand-in humming the vowels, so there is room to sing it.")
NAMES = dict(open="Opening", verse="Verse 1", hook="Hook", ohs="Ohs", two="Verse 2", pre="Climb", hook2="Hook 2", push="Higher", hang="Over the bar", inside="Up there", spiral="The fall",
             hook3="Hook 3", coda="Coda", end="End")
_HOOK = ["It nev-er came down.", "You nev-er came down.", "Out past the porch light, out past the pines,", "out where the map runs out of lines.", "It nev-er came down.", "You nev-er came down.",
         "There's a shoe go-ing round the moon", "and I've still got the oth-er one."]
TEXT = dict(
    verse=["My hands smell like pen-nies,", "the dark comes out from un-der the slide.", "Some-bod-y's cous-in went o-ver the bar", "and came home in-side out.", "You kicked off a shoe", "and we wait-ed for the sound."],
    hook=_HOOK, hook2=_HOOK, hook3=_HOOK, ohs=["Oh oh oh oh.", "Oh oh oh oh."],
    two=["The moths go to church in the park-ing lot light.", "The ice cream truck went down in the lake", "Some-bod-y's moth-er is sing-ing a name,", "it is-n't yours yet."],
    pre=["Kick, and the street goes small.", "Lean, and the trees let go.", "Kick, and the poles come up."],
    push=["Kick, and the roofs come off.", "Lean, and the stars come loose.", "Kick, and the chains go slack"],
    inside=["The barn's in the owl.", "The pond's in the frog.", "The light's in the moth.", "The moon's in the shoe."],
    spiral=["The sea's in the shell", "and the shell's in the coat", "and the coat's in the tree and the tree's in the bird", "and the bird's in the bell and the bell's in the sound,"],
    coda=["It nev-er came down,", "nev-er came down,", "nev-er came down."],
    end=["You nev-er came down."])
MOMENTS = [
    ("open", 0, 0, "A real swing. Out and back is two bars, so it is already the tempo."),
    ("verse", 8, 1.5, "The shoe goes up. Listen for it to land."),
    ("hook", 0, 0, "Every \"down\" goes up, and lands on the sad chord."),
    ("two", 3, 2.5, "An ice cream truck at the bottom of a lake, still playing the hook."),
    ("push", 4, 0, "The last kick, and the chains go slack."),
    ("inside", 0, 0, "The top. The band is still going, a long way down, and the hook is at half its speed."),
    ("spiral", 0, 0, "The same chords again, twice as fast, and the ground comes up."),
    ("hook3", 0, 0, "Both sides of the bar at once: one voice leaps, the other falls."),
    ("end", 3, 3, "There it is."),
]
LOOK = dict(ground="#10131f", line="#343a55", dim="#a3a9c2", text="#dfe2ee", bright="#fff6e6", light="#f3a45f", title="Futura, 'Century Gothic', 'URW Gothic', 'Avenir Next', sans-serif", body="'Avenir Next', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
_s = lambda n, b=0, q=0: round(SCORE.at(SCORE.S(n, b), q), 3)
CUE = dict(t=[round(float(q), 3) for q in SCORE._t], shoe=_s("verse", 8, 1.5), hook=_s("hook"), ohs=_s("ohs"), two=_s("two"), pre=_s("pre"), hook2=_s("hook2"), push=_s("push"), hang=_s("hang"), inside=_s("inside"),
           spiral=_s("spiral"), hook3=_s("hook3"), coda=_s("coda"), end=_s("end"), land=round(SCORE.at(SCORE.total, 2.5), 3), verse=_s("verse"))
