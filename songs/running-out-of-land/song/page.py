"""The listening page: a pier at night, a boat with its lights on, and somebody running after it. paperband page builds and hosts it."""
from .score import SCORE as s, STOPS, TUNE

IDEA = "Someone on a boat that is already leaving shouts something, and all she catches is her own name. So she runs after it until the pier stops. The voice is a stand-in that only sings the vowels; sing it over the top."
NAMES = dict(far="Far out", harbour="The pier", v1="Verse", pre1="Running", h1="Say it again", after1="Breath", v2="Your coat", pre2="Shoes off", h2="Say it again", wood="Running out", water="The boat", bridge="Was it", rise="Louder", alone="Alone", h3="In the sea", last="Out of land")
SAY, LAND = "Say it a-gain,", "I'm run-ning out of land."
TEXT = dict(
    v1=["You're al-rea-dy the size of my thumb.", "Your mouth is mov-ing", "and the gulls are loud.", "You threw me a word and it fell in the sea.", "It came up the stones as salt in my mouth."],
    pre1=["I've run as far as the wood goes."],
    h1=[SAY, "a-gain,", "a-gain.", SAY, "a-gain.", "Say it a-gain.", LAND],
    v2=["I've got your coat, the rain still in it.", "The sleeves are wav-ing, they won't come down.", "The har-bour lets go of its lights one by one", "and they swim to you like they know the way."],
    pre2=["I'm tak-ing off my shoes."],
    h2=[SAY, "a-gain.", SAY, "a-gain.", "Say it a-gain.", LAND],
    wood=[LAND, "I'm run-ning out of", "I'm run-ning out", "I'm run-ning"],
    water=["What did you say?", "What did you say?"],
    bridge=["Was it wait?", "Was it stay?", "Was it on-ly the wea-ther?", "The sea has it un-der its tongue."],
    rise=["Say it a-gain.", "Say it a-gain.", "Say it a-gain.", "Say it a"],
    alone=["gain.", "I on-ly heard my name.", "Or say it with your hands."],
    h3=[SAY, SAY, "Say it a-gain.", LAND, "What did you say?", "Say it a-gain.", "I on-ly heard my name."],
    last=[LAND, "I'm run-ning out of", "I'm run-ning out", "I'm run-ning"])
MOMENTS = [
    ("far", 0, 0, "The boat blows one long note. That note is her first word, and somebody a long way out finishes the sentence."),
    ("harbour", 0, 0, "Everything far away stops, and a guitar is right beside you."),
    ("pre1", 3, 2, "The wood runs out. Nobody plays. The horn blows the first note of the hook before she sings it."),
    ("h1", 3, 2, "Half of the echo is missing, and nobody fills it."),
    ("v2", 4, 0, "The harbour lets go of its lights, and the players go out with them, one after another. Three high notes are left."),
    ("h2", 3, 2, "The same hole. This time the people at the rail are in it, on their own."),
    ("wood", 0, 0, "She loses a word each time, and they put it back for her."),
    ("water", 0, 0, "They can't hear her either. They shout the same thing back."),
    ("rise", 7, 0, "The third time she runs out of pier before the last word. She says it to herself."),
    ("h3", 8, 0, "Everybody asks at once. The snare comes twice as often, once in the song."),
    ("h3", 12, 0, "What she heard. It is the only place the tune goes dark."),
    ("last", 5, 0, "She loses the words again and nobody puts them back. The horn asks, and nobody finishes it."),
]
LOOK = dict(ground="#0a151c", line="#23404a", dim="#7f9ca3", text="#cfdfe0", bright="#fff4dc", light="#ffc979", title="Baskerville,'Libre Baskerville','Hoefler Text',Georgia,serif", body="'Gill Sans','Gill Sans Nova',Optima,'Segoe UI','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
# each sung syllable: when, how long, how high (0 to 1), how far through its line, leaned on or not
_low, _high = min(n[1] for _, r in TUNE for n in r), max(n[1] for _, r in TUNE for n in r)
CUE = dict(beat=round(s.U, 4), zero=s.lead, end=round(s.at(s.total), 2), notes=[[round(t, 2), round(d, 2), round((p - _low) / (_high - _low), 2), round(j / len(r), 2), int(k > 0)] for _, r in TUNE for j, (t, p, d, _, k) in enumerate(r)],
           far=_go("harbour"), run=_go("v1"), hold=[[round(s.at(b, q), 2), round(s.at(b, q + n), 2)] for b, q, n in STOPS], stand=_go("water"), lights=_go("v2", 4), bridge=_go("bridge"), rise=_go("rise"), alone=_go("alone"), jump=_go("h3"), name=_go("h3", 12), last=_go("last"),
           big=[[_go("h1"), _go("after1")], [_go("h2"), _go("water")], [_go("h3"), _go("last")]], call=[[_go("far", 0, 2), _go("harbour")], [_go("water"), _go("bridge")], [_go("last", 5), _go("last", 7)]])
