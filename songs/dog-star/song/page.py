"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from .score import GANG, SCORE as s

IDEA = "Somebody is calling a star the way you'd call a dog. Its light left eight years ago, so it's late. The voice is a stand-in that hums the vowels; the words are here so you can sing over it."
NAMES = dict(street="Outside", riff="Door up", v1="Verse", p1="Two fingers", c1="Dog Star", t1="Riff", v2="Verse", p2="Two fingers", c2="Dog Star", ohs="Oh", bridge="Covered in dark", c3="Dog Star", c4="Everybody", home="Outside")
MOMENTS = [("street", 0, 0, "A band behind a garage door, and somebody whistling for a dog."), ("riff", 0, 0, "The door is up. The whistle turns out to be the tune."), ("v1", 8, 0, "A second, cleaner guitar starts picking behind the words."), ("p1", 6, 0, "Everything stops for the whistle."), ("c1", 0, 0, "The chorus uses the same two notes as the whistle."), ("c1", 12, 0, "Sit. Stay. Burn."), ("v2", 0, 0, "Just bass, drums, claps and voice at first."), ("ohs", 0, 0, "No words for eight bars."), ("bridge", 0, 0, "Half the speed. The street comes back."), ("c4", 0, 0, "A dance beat, claps and the whistle, all at once."), ("home", 0, 0, "The door comes down."), ("home", 4, 0, "Wait for it.")]
CH = ["Dog Star! Dog Star!", "Jump the dark like a gar-den wall.", "Dog Star! Dog Star!", "Come when you're called.", "You're eight years late and you're right on time.", "I saved you the foot of the night.", "Sit. Stay. Burn."]
TEXT = dict(v1=["I hung my shad-ow out to dry.", "It dripped a lake in the road.", "Now there's her-ons in the drive-way,", "stand-ing a-round like coats.", "Au-gust came in on its hands and knees", "and drank the bowl by the door.", "It shook, and all the gold flew off", "and stuck to the kitch-en floor."],
            p1=["Ev-ery dog on the street goes qui-et.", "Ev-ery stone in the field looks up.", "I put two fin-gers in my mouth"], p2=["I put two fin-gers in my mouth"], c1=CH, c2=CH, c3=CH,
            v2=["I wore the creek for a pair of jeans.", "It ran at both of the knees.", "The moon got in-to the but-ter a-gain", "and blamed it all on the bees."], ohs=["Oh, oh, oh, oh,", "oh, oh, oh, oh.", "Oh, oh, oh, oh,", "oh, oh, oh, oh."],
            bridge=["You set out when I was sev-en.", "You're on-ly just get-ting in.", "Look at you,", "all cov-ered in dark.", "Come in, come in,", "come in, come in!"], c4=["Dog Star! Dog Star!", "Come when you're called!", "Dog Star! Dog Star!", "Sit. Stay."])
SUNG = {k: sorted(GANG[k], key=lambda r: r[0][0]) for k in ("ohs", "c4")}
LOOK = dict(ground="#12152b", line="#343a63", dim="#a4a8c8", text="#dfe1f2", bright="#fff4d8", light="#ffd98a",
            title="Haettenschweiler,'Franklin Gothic Demi Cond','Arial Narrow Bold',Impact,'Roboto Condensed','Liberation Sans Narrow',sans-serif", body="'Trebuchet MS','Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif")

S, at = s.S, s.at
r = lambda *a: round(at(*a), 2)
STOPS = [[r(S(k, b), 1), r(S(k, b + 1))] for k in ("c1", "c2", "c3") for b in (12,)] + [[r(S(k, b)), r(S(k, b + 1))] for k, b in (("p1", 6), ("p2", 2))]
CUE = dict(beat=s.U, zero=s.lead, end=round(at(s.total) + 2, 2), herons=round(at(S('v1'), 15) + .3, 2), open=[r(S("street", 3), 2.5), r(S("riff"))], shut=[r(S("home"), 1.2), r(S("home"), 6.5)], stops=STOPS, bark=r(S("home", 4), 1), calls=[r(S("street", 1), 2), r(S("street", 4), 1.6), r(S("p1", 6)), r(S("p2", 2)), r(S("home", 1), 2.2)], half=[r(S("bridge")), r(S("bridge", 8))])
