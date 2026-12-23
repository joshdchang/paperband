"""The listening page: a street with the power gone, everybody outside, and two people getting nearer. soundings page builds and hosts it."""
from .score import SCORE as s, SHEET as page, TUNE

IDEA = "The power goes out on a whole street and everybody comes outside in their socks. She has until it comes back to say something to one person. The voice is a stand-in that only sings the vowels; sing it over the top."
NAMES = dict(kitchen="Kitchen", dark="Dark", v1="Verse", pre1="One match", h1="Come on", after1="The street", v2="The river", pre2="Every clock", h2="Come on", after2="The street", bridge="Tomorrow", flicker="Lights", h3="Come on", h4="Higher", last="Nearly", home="Lights")
COME, LIGHTS = "Come on,", "be-fore the lights"
HOOK = [COME, "come on,", LIGHTS, "come on.", COME, "come on,", LIGHTS, "come on."]
TEXT = dict(
    v1=["The kitch-en stopped talk-ing.", "The street came out in its socks.", "Some-bo-dy's moth-er was giv-ing the ice cream a-way", "and the moths don't know who to love."],
    pre1=["You lit one match", "and you looked at me first."],
    v2=["It turns out you can hear", "the riv-er from here.", "The moon had to do the whole town on its own.", "The ice cream was cold", "and it tast-ed of blue."],
    pre2=["Ev-ery clock in the house", "let go."],
    bridge=["To-mor-row we'll go round the house", "and set all the clocks.", "You'll be late and you'll be some-one else.", "But lis-ten,", "what I mean is"],
    after2=["Come on,", "come on,", "come on,", "come on."],
    last=["Come on,", "come on,", "be-fore the lights", "come"],
    h4=["Come on, come on, be-fore the lights", "come on.", "Come on, come on, be-fore the lights", "come on.", COME, "come on,", LIGHTS, "come on."],
    **{k: HOOK for k in ("h1", "h2", "h3")})
MOMENTS = [
    ("kitchen", 0, 0, "A fridge hums and she hums along with it. The light goes on the note where the word \"lights\" will be."),
    ("dark", 0, 0, "The motor runs down to one low note and a guitar is standing on it."),
    ("v1", 4, 0, "Somebody's mother talks in threes, across the beat."),
    ("h1", 3, 0, "She leaves a hole. Nobody fills it."),
    ("after1", 0, 0, "The guitar's line from the dark. Now the street has words for it."),
    ("h2", 3, 1, "The same hole. Somebody answers."),
    ("after2", 0, 0, "Two tunes at once: she calls it long, they say it quick."),
    ("bridge", 6, 2, "She is about to say it."),
    ("flicker", 0, 0, "The kitchens come back on, and everybody stops."),
    ("h3", 0, 0, "And it goes again."),
    ("h4", 0, 0, "They change places: the street has her tune and she has theirs."),
    ("h4", 6, 0, "The last \"on\" goes up to the note the fridge was humming, and stays there."),
    ("home", 0, 0, "She never gets to the last word. The lights say it for her."),
]
LOOK = dict(ground="#070b16", line="#26304a", dim="#8d9abb", text="#d8def0", bright="#fff6e2", light="#ffcf86", title="'Iowan Old Style','Palatino Linotype',Palatino,'URW Palladio L',Georgia,serif", body="'Avenir Next',Avenir,'Segoe UI','Helvetica Neue','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
_say = lambda w, n, k: round(s.at(*page.when(w, n, k)[:2]), 2)
_low, _high = min(n[1] for _, r in TUNE for n in r), max(n[1] for _, r in TUNE for n in r)
# notes: each sung syllable: when, how long, how high (0 to 1), how far through its line, leaned on or not, which line
CUE = dict(beat=round(s.U, 4), zero=s.lead, end=round(s.at(s.total), 2), out=[_go("kitchen", 1, 1), _go("flicker", 1, 1)], back=[_go("flicker"), _go("home")], match=_say("match", 0, "pre1"), first=_say("first", 0, "pre1"),
           moths=_say("moths", 0, "v1"), moon=_say("moon", 0, "v2"), bridge=_go("bridge"), big=[[_go("h1"), _go("v2")], [_go("h2"), _go("bridge")], [_go("h3"), _go("last")]],
           notes=[[round(t, 2), round(d, 2), round((p - _low) / (_high - _low), 2), round(j / len(r), 2), int(k > 0), i] for i, (_, r) in enumerate(TUNE) for j, (t, p, d, _, k) in enumerate(r)])
