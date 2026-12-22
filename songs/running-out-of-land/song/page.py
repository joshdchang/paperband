"""The listening page: a pier at night, a boat with its lights on, and somebody running after it. soundings page builds and hosts it."""
from .score import HOW, SCORE as s, STOPS, TUNE

IDEA = "Someone on a boat that is already leaving shouts something, and all she catches is her own name. So she runs after it until the pier stops. The voice is a stand-in that only sings the vowels; sing it over the top."
NAMES = {"far": "Far out", "harbour": "The pier", "v1": "Verse", "pre1": "Running", "h1": "Say it again", "after1": "Breath", "v2": "Your coat", "pre2": "Shoes off", "h2": "Say it again", "over the water": "Over the water", "bridge": "Was it", "rise": "Louder", "alone": "Alone",
         "h3": "In the sea", "last": "My name"}
AGAIN = "Say it a-gain,"
HOOK = [AGAIN, "the wa-ter's get-ting wide.", AGAIN, "say it with your hands.", AGAIN, "I'm run-ning out of land.", "I on-ly heard my name."]
HOOK2 = [AGAIN, "wa-ter's get-ting wide.", AGAIN, *HOOK[4:]]
TEXT = {
    "v1": ["You're al-rea-dy the size of my thumb.", "Your mouth is mov-ing", "and the gulls are loud.", "You threw me a word and it fell in the sea.", "It came up the stones as salt in my mouth."],
    "pre1": ["I've run as far as the wood goes."],
    "h1": HOOK,
    "v2": ["I've got your coat, the rain still in it.", "The sleeves are wav-ing.", "They won't come down.", "The har-bour lets go of its lights one by one", "and they swim to you like they know the way."],
    "pre2": ["I'm tak-ing off my shoes."],
    "h2": HOOK2,
    "over the water": ["Oh, oh.", "Oh, oh."],
    "bridge": ["Was it wait?", "Was it stay?", "Was it on-ly the wea-ther?", "The sea has it un-der its tongue."],
    "rise": ["Say it a-gain.", "Say it a-gain.", "Say it a-gain."],
    "alone": [AGAIN, "wa-ter's get-ting wide.", AGAIN, "say it with your hands."],
    "h3": [AGAIN, "I'm run-ning out of land.", "I on-ly heard my name.", AGAIN, "wa-ter's get-ting wide.", AGAIN, "say it with your hands.", AGAIN, AGAIN, "I'm run-ning out of land.", "I on-ly heard my name."],
    "last": ["So say my name."],
}
MOMENTS = [
    ("far", 0, 0, "A boat's horn, small waves, and a man saying something you can't quite make out. He is real, from an old film crew's tape. The cello comes out of the horn on the same note."),
    ("harbour", 0, 0, "Everything far away stops, and a guitar is right beside you."),
    ("pre1", 3, 2, "The wood runs out. Everybody stops but the sea, and \"say\" is left standing on its own."),
    ("v2", 0, 0, "The guitars leave her alone with a drum and a piano nobody has heard yet."),
    ("pre2", 2, 0, "It runs out a bar early this time, and nobody stops."),
    ("h2", 2, 3.5, "She doesn't finish it this time. A violin says the line for her."),
    ("over the water", 0, 0, "The people on the boat shout it back. All she gets is vowels."),
    ("alone", 2, 1.5, "Her voice breaks on it."),
    ("h3", 0, 0, "She goes under for a beat and a half, and comes up into all of it."),
    ("h3", 9, 0, "She stops after the third one, and they answer from the boat."),
    ("h3", 12, 0, "Her name. The only place the tune goes dark, and the highest note in the song."),
]
LOOK = dict(ground="#0a151c", line="#23404a", dim="#7f9ca3", text="#cfdfe0", bright="#fff4dc", light="#ffc979", title="Baskerville,'Libre Baskerville','Hoefler Text',Georgia,serif", body="'Gill Sans','Gill Sans Nova',Optima,'Segoe UI','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
# each sung syllable: when, how long, how high (0 to 1), how far through its line, leaned on or not
_low, _high = min(n[1] for _, r in TUNE for n in r), max(n[1] for _, r in TUNE for n in r)
CUE = dict(beat=round(s.U, 4), zero=s.lead, end=round(s.at(s.total), 2), notes=[[round(t, 2), round(d, 2), round((p - _low) / (_high - _low), 2), round(j / len(r), 2), int(k > 0)] for _, r in TUNE for j, (t, p, d, _, k) in enumerate(r)],
           far=_go("harbour"), run=_go("v1"), hold=[[round(s.at(b, q), 2), round(s.at(b, q + n), 2)] for b, q, n in STOPS], stand=_go("over the water"), lights=_go("v2", 4), bridge=_go("bridge"), rise=_go("rise"), alone=_go("alone"), jump=_go("h3"), name=_go("h3", 12), last=_go("last"),
           big=[[_go("h1"), _go("after1")], [_go("h2"), _go("bridge")], [_go("h3"), _go("last")]], call=[[_go("far", 0, 2), _go("harbour")], [_go("over the water"), _go("bridge")], [_go("h3", 9), _go("h3", 10)]])
