"""Stay Till the Static, Recut. The song says "stay till the static takes the song, I'll hum the part that's gone", so that is what happens:
the band is lost down a car radio, she hums what is missing, and the last time everybody hums it and the band comes back at a walk.

The opening, the guitars, the strings, the tune and the ending are the ones he liked, cut to a new length. New: who sings and how, the second
verse, the ten steps, the interruption before the last chorus, and everything after it.

Beats are eighths, six to a bar. Middle C is 60. It sounds in D flat."""
from soundings.voice import mouth
from soundings.score import L, Score  # noqa: F401

SAY = {"quar": "aw", "read": "ee", "names": "ei", "schools": "oo", "closed": "oh", "one": "uh", "sig": "ih", "nal": "uh", "goes": "oh", "sta": "ae", "tic": "ih", "takes": "ei", "part": "ah", "that's": "ae", "gone": "aw", "call": "aw",
       "name": "ei", "beat": "ee", "be": "ee", "hind": "ai", "foot": "uu", "hill": "ih", "you'd": "oo", "out": "au", "dad": "ae", "would": "uu", "n't": "ih", "see": "ee", "car": "ah", "i'd": "ai", "count": "au", "steps": "eh", "round": "au",
       "lights": "ai", "on": "ah", "get": "eh", "back": "ae", "al": "aw", "ways": "ei", "left": "eh", "ra": "ei", "di": "ih", "o's": "oh", "off": "aw", "o": "oh", "ver": "er", "head": "eh", "leaves": "ee", "square": "eh", "gold": "oh",
       "three": "ee", "roll": "oh", "win": "ih", "dow": "oh", "make": "ei", "hum": "uh", "song": "aw", "six": "ih", "till": "ih", "they're": "eh"}
mouth.SAID.update(SAY)

FORM = [("open", 5), ("guitar", 6), ("v1", 8), ("c1", 8), ("name", 4), ("answer", 2), ("v2", 8), ("lamps", 4), ("c2", 8), ("they hum", 8), ("bridge", 4), ("steps", 5), ("c3", 8), ("everyone", 8), ("home", 4)]
CHORDS = {"Gb": (30, [54, 58, 61, 65]), "Gbadd9": (30, [54, 58, 61, 68]), "Db/F": (29, [56, 61, 65, 68]), "Bbm7": (34, [53, 56, 61, 65]), "Ab": (32, [56, 60, 63, 68]), "Ab6": (32, [56, 60, 63, 65]), "Ebm7": (27, [54, 58, 61, 63]), "Absus": (32, [56, 61, 63, 68]),
          "Dbadd9": (37, [56, 61, 63, 65]), "Gb6": (30, [54, 58, 61, 63]), "F7": (29, [57, 60, 63, 65]), "Gbm/A": (33, [57, 61, 66, 69]), "Fm/Ab": (32, [53, 56, 60, 65]), "Bbm7/Ab": (32, [53, 56, 58, 61]), "Db/Ab": (32, [56, 61, 65, 68]), "Bbm": (34, [53, 58, 61, 65]), "Db": (37, [56, 61, 65, 68])}
HUMS = "Gbadd9 Ab Bbm7 Fm/Ab Gb Db/F Ebm7 Absus"
BARS = (f"Gb Db/F Bbm7 Ab Gb  Gb Gb Bbm7 Absus Gb Db/F  Bbm7 Ab6 Gb Db/F Ebm7 Bbm7 Absus Ab  Gb Gb Db/F Dbadd9 Gb Gb6 F7 Bbm7  Gb Gbm/A Ebm7 Absus  Gb Db/F  Bbm7 Ab6 Gb Db/F Ebm7 Bbm7 Absus Ab  Gb Gbm/A Db/Ab Absus"
        f"  Gb Gb Db/F Dbadd9 Ebm7 Gb6 F7 Bbm7  {HUMS}  Bbm7 Bbm7/Ab Gb Db/F  Ebm7 Gbm/A Db/Ab Gb Ebm7  Gb Gb Db/F Dbadd9 Ebm7 Gb F7 Bbm  {HUMS}  Gb Db Gb Db").split()
SCORE = Score(168, FORM, BARS, CHORDS, meter=6, lead=.35, tail=3.94)


def at(bar, words, *row, stop):
    """One line: the bar it starts in, the words, then beat:note for each, and where she lets go."""
    row = [tuple(float(x) for x in r.split(":")) for r in row]
    return L(*[(6 * bar + q, int(p), w) for w, (q, p) in zip(words.split(), row, strict=True)], 6 * bar + stop)


def line(bar, words, notes, stop):
    return at(bar, words, *notes.split(), stop=stop)


V1 = [
    line(0, "at a QUAR ter to SIX,", "-1.06:56 -.58:58 .04:61 1.24:60 1.77:58 2.32:65", 4.51),
    line(1, "they're READ ing the NAMES", "-.74:63 .03:61 1.18:60 1.88:58 2.49:60", 4.16),
    line(2, "of the SCHOOLS that are CLOSED", "-.91:56 -.46:58 .14:61 1.99:60 2.48:61 3.08:65", 4.68),
    line(3, "for the SNOW.", "-.74:63 -.34:61 .12:56", 3.9),
    line(4, "you TURN it UP", "-.51:58 .06:63 1.61:61 2.19:58", 4.57),
    line(5, "for the ONE we WENT to.", "-.91:56 -.47:58 .06:61 1.38:60 2.08:58 3.46:56", 4.48),
    line(6, "you SLOW DOWN", "-.41:58 .15:63 2.73:65", 4.35),
    line(7, "where the SIG nal GOES.", "-1.16:63 -.48:61 .07:60 1.29:58 1.91:56", 4.22),
]


def chorus(second=False, last=False):
    """Three stays, two stays. Each time round the tail of 'static' has learned to go up."""
    up = 65 if second or last else 61
    return [
        line(0, "STAY till the STA tic,", "0:65 1.63:63 2.19:61 3.03:58 4.57:61", 5.27),
        line(1, "STAY till the STA tic,", f"-.12:61 1.61:58 2.16:61 2.96:63 4.52:{up}", 5.3),
        line(2, "STAY till the STA tic TAKES the SONG.", f"0:68 1.78:65 2.29:63 3.03:61 4.53:63 5.98:65 7.54:{65 if last else 63} 8.16:{70 if last else 61}", 10.65 if last else 10.26),
        line(4, "STAY till the STA tic,", f"{'-.02' if last else '-.24'}:{65 if last else 61} 1.61:{63 if last else 58} 2.19:61 3.02:63 4.55:{up}", 5.36),
        line(5, "STAY till the STA tic.", f"0:{68 if last else 65} 1.69:{65 if last else 63} 2.28:{63 if last else 61} 3.04:68 4.42:65", 5.06),
        line(6, ("YOU" if second else "I'LL") + " HUM the PART that's GONE.", "-.51:65 .04:63 1.96:61 2.61:60 5.11:57 6.02:58", 10.71 if last else 10.14),
    ]


NAME = [
    line(0, "they CALL it by the NEW NAME NOW.", "-.56:58 .05:61 1.14:58 1.65:56 2.28:58 2.95:65 4.3:63 6.13:61", 9.53),
    line(2, "you SAY the OLD one", "-.68:56 .05:61 1.28:60 1.82:63 3.23:58", 4.58),
    line(3, "a BEAT be HIND.", "-.49:58 .04:61 2.47:63 3.04:68", 5.26),
]
# The second verse goes downhill where the first one climbed. The ten steps are on one note, and they are the beat the song ends on.
V2 = [
    line(0, "at the FOOT of the HILL,", "-1.05:61 -.54:63 .06:65 1.39:63 1.88:61 2.47:56", 4.9),
    line(1, "you'd LET me OUT", "-.68:56 .02:60 1.4:58 2.1:63", 4.3),
    line(2, "so my DAD would n't SEE", "-1.01:58 -.5:58 .07:61 1.3:61 1.8:63 2.4:66", 4.9),
    line(3, "your CAR.", "-.48:65 .04:61", 4.1),
    line(4, "I'd COUNT TEN STEPS,", "-.52:58 0:63 1.5:63 3:63", 4.4),
    line(5, "then TURN a ROUND.", "-.57:61 .05:65 1.97:63 2.5:61", 4.5),
    line(6, "if your LIGHTS were STILL ON,", "-1.06:56 -.54:58 .05:63 1.4:61 1.95:63 3.0:68", 5.0),
    line(7, "I'd GET BACK IN.", "-.5:65 .04:63 1.27:61 2.6:60", 4.4),
]
LAMPS = [
    line(0, "you AL ways LEFT them ON.", "-.64:58 .05:65 1.69:63 2.89:61 5.26:58 5.95:61", 9.79),
    line(2, "you AL ways LEFT them ON.", "-.89:61 -.1:68 1.48:65 2.65:63 5.18:61 5.94:60", 10.23),
]
BRIDGE = [
    line(0, "now the RA di o's OFF", "-1.35:56 -.49:58 .12:61 1.41:60 1.97:58 3.02:56", 4.68),
    line(1, "and the LIGHT o ver HEAD", "-.9:53 -.49:56 .05:61 1.68:60 2.31:58 3.06:56", 3.9),
    line(2, "leaves a SQUARE of GOLD", "-1.36:56 -.48:58 .07:61 2.33:63 2.98:65", 4.61),
    line(3, "in the SNOW.", "-.85:63 -.43:61 .12:56", 4.2),
]
# She never gets to four.
STEPS = [
    line(0, "ONE.", ".05:58", 3.0),
    line(1, "TWO.", ".05:61", 3.2),
    line(2, "THREE.", ".05:65", 3.4),
    line(3, "you ROLL your WIN dow DOWN.", "-1.95:63 -1.23:61 -.14:58 .44:61 1.73:63 3:65", 4.79),
    line(4, "I don't MAKE it to", "-.45:61 .11:63 1.48:65 3.03:63 4.3:61", 5.55),
]
EVERY = [line(0, "STAY.", "0:68", 10.6), line(2, "STAY. ~", "0:70 6:68", 10.9), line(4, "STAY.", "0:73", 10.8), line(6, "STAY. ~", "0:73 9:72", 11.6)]
HOW = {"v1": V1, "c1": chorus(), "name": NAME, "v2": V2, "lamps": LAMPS, "c2": chorus(second=True), "bridge": BRIDGE, "steps": STEPS, "c3": chorus(last=True), "everyone": EVERY}
TUNE = SCORE.tune(HOW)
# What nobody has words for. She stops on "YOU" in the second chorus and the others sing this instead; at the end everybody does, over the long STAYs.
OPEN = [
    line(0, "oh OH oh OH oh OH oh OH", "-.59:58 .11:65 1.72:63 2.79:61 4.46:58 5.94:58 8.77:63 10.28:60", 11.3),
    line(2, "OH OH oh OH OH", "-.17:61 2.69:65 3.67:63 5.73:60 8.72:56", 10.32),
    line(4, "oh OH oh OH oh OH oh oh", "-.84:61 .04:68 1.67:65 2.54:63 4.42:61 6.04:65 8.12:68 9.21:65", 10.41),
    line(6, "OH oh OH oh OH OH", "-.12:63 2.24:61 3.02:58 4.23:61 5.94:63 8.25:60", 10.36),
]
HUM = SCORE.tune({"they hum": OPEN, "everyone": OPEN})
# The words are "I'll hum the part that's gone". From the third note she shuts her mouth and does it.
HUMMED = [r for k, r in TUNE if k == "c1" and r[1][3] == "HUM"]
HANDOVER = next(r for k, r in TUNE if k == "c2" and r[0][3] == "YOU")
LOST = [("c1", 6)]  # two bars when the band is only a small guitar, a long way off. Once: a second time it stopped the last chorus from running into the end
STEPS_AT = [(SCORE.S("v2", 4 + j // 4), 1.5 * (j % 4)) for j in range(10)]  # "I'd count ten steps": ten
STOPS = []
