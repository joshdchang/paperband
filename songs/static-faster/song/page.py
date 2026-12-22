"""The listening page: a car at the foot of a hill, its lights on, in the snow. soundings page builds and hosts it."""
from .score import HOW, LOST, SCORE as s, STEPS_AT  # noqa: F401

IDEA = "The same song, cut again. The opening, the guitars, the strings, the tune and the words are the ones you know. This time, when the words say the static takes the song, it does. The voice is a stand-in that only sings the vowels."
NAMES = {"open": "Opening", "guitar": "Guitar", "v1": "Verse", "c1": "Stay", "name": "New name", "answer": "Strings", "v2": "Ten steps", "lamps": "Lights", "c2": "Stay", "they hum": "They hum", "bridge": "Snow", "steps": "One, two, three", "c3": "Stay", "everyone": "Everyone", "home": "Home"}
STAY = ["Stay till the sta-tic,", "stay till the sta-tic,", "stay till the sta-tic takes the song.", "Stay till the sta-tic,", "stay till the sta-tic."]
TEXT = {
    "v1": ["At a quar-ter to six,", "they're read-ing the names", "of the schools that are closed", "for the snow.", "You turn it up", "for the one we went to.", "You slow down", "where the sig-nal goes."],
    "c1": [*STAY, "I'll hum the part that's gone."],
    "name": ["They call it by the new name now.", "You say the old one", "a beat be-hind."],
    "v2": ["At the foot of the hill,", "you'd let me out", "so my dad would-n't see", "your car.", "I'd count ten steps,", "then turn a-round.", "If your lights were still on,", "I'd get back in."],
    "lamps": ["You al-ways left them on.", "You al-ways left them on."],
    "c2": [*STAY, "You hum the part that's gone."],
    "bridge": ["Now the ra-di-o's off", "and the light o-ver-head", "leaves a square of gold", "in the snow."],
    "steps": ["One.", "Two.", "Three.", "You roll your win-dow down.", "I don't make it to"],
    "c3": [*STAY, "I'll hum the part that's gone."],
    "everyone": ["Stay.", "Stay.", "Stay.", "Stay."],
}
MOMENTS = [
    ("open", 0, 0, "The opening you called so so pretty. It is the same recording, untouched."),
    ("c1", 6, 0, "The static takes the song. One small guitar is left, further off with every bar, and she hums what is missing."),
    ("v2", 3, 1.5, "A violin answers her. Nobody did that in the first verse."),
    ("v2", 4, 0, "The band stops to let her count. Ten steps in the snow."),
    ("c2", 6, 0, "She starts the line and stops. The others hum the rest."),
    ("they hum", 4, 0, "They open their mouths, and she comes back in over the top."),
    ("steps", 0, 0, "One, two, three. She never gets to four."),
    ("c3", 6, 0, "This time nothing is lost. She sings the line right through."),
    ("everyone", 0, 0, "Everybody hums the missing part, at the speed of her walking back to the car, and she holds one word over all of it."),
]
LOOK = dict(ground="#0f1626", line="#2c3850", dim="#8f9db8", text="#d5dcea", bright="#fff6df", light="#ffd27a", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif", body="'Avenir Next',Avenir,'Segoe UI','Liberation Sans',sans-serif")
_go = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 2)
CUE = dict(lost=[[_go(n, b, -.5), _go(n, b + 2)] for n, b in LOST], steps=[round(s.at(b, q), 2) for b, q in STEPS_AT], back=[_go("steps", b, 1.5 * j) for b in range(3) for j in range(4)], turn=_go("v2", 6, 3), lamps=_go("lamps"), name=_go("name"), bridge=_go("bridge"), count=_go("steps"),
           c3=_go("c3"), all=_go("everyone"), home=_go("home"), end=round(s.at(s.total), 2), guitar=_go("guitar"), v1=_go("v1"), v2=_go("v2"),
           stay=[round(s.at(s.S(n), r[0][0]), 2) for n in ("c1", "c2", "c3", "everyone") for r in HOW[n][: 5 if n != "everyone" else 4]])
