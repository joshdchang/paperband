"""Static, faster. A test: the tune, the slow chords and the hum of Stay Till the Static with something running underneath.

Her lines were written in bars of six. A bar of six becomes a bar of four, and her syllables land almost exactly on straight eighths:
0 1.63 2.19 3.03 4.57 of six is 0 2 3 4 6 of eight. The chords still change once a bar and the snare comes once a bar, every 1.67 seconds.

Beats are quarters, four to a bar. Middle C is 60. It sounds in D flat."""
from soundings.voice import mouth
from soundings.score import L, Score  # noqa: F401

SAY = {"quar": "aw", "read": "ee", "names": "ei", "schools": "oo", "closed": "oh", "one": "uh", "sig": "ih", "nal": "uh", "goes": "oh", "sta": "ae", "tic": "ih", "takes": "ei", "part": "ah", "that's": "ae", "gone": "aw", "call": "aw",
       "name": "ei", "beat": "ee", "be": "ee", "hind": "ai", "foot": "uu", "hill": "ih", "you'd": "oo", "out": "au", "dad": "ae", "would": "uu", "n't": "ih", "see": "ee", "car": "ah", "i'd": "ai", "count": "au", "steps": "eh", "round": "au",
       "lights": "ai", "on": "ah", "get": "eh", "back": "ae", "al": "aw", "ways": "ei", "left": "eh", "ra": "ei", "di": "ih", "o's": "oh", "off": "aw", "o": "oh", "ver": "er", "head": "eh", "leaves": "ee", "square": "eh", "gold": "oh",
       "three": "ee", "roll": "oh", "win": "ih", "dow": "oh", "make": "ei", "hum": "uh", "song": "aw", "six": "ih", "till": "ih", "they're": "eh"}
mouth.SAID.update(SAY)

FORM = [("open", 4), ("v1", 8), ("c1", 8), ("they hum", 8), ("c3", 8), ("home", 2)]
CHORDS = {"Gb": (30, [54, 58, 61, 65]), "Gbadd9": (30, [54, 58, 61, 68]), "Db/F": (29, [56, 61, 65, 68]), "Bbm7": (34, [53, 56, 61, 65]), "Ab": (32, [56, 60, 63, 68]), "Ab6": (32, [56, 60, 63, 65]), "Ebm7": (27, [54, 58, 61, 63]), "Absus": (32, [56, 61, 63, 68]),
          "Dbadd9": (37, [56, 61, 63, 65]), "Gb6": (30, [54, 58, 61, 63]), "F7": (29, [57, 60, 63, 65]), "Gbm/A": (33, [57, 61, 66, 69]), "Fm/Ab": (32, [53, 56, 60, 65]), "Bbm7/Ab": (32, [53, 56, 58, 61]), "Db/Ab": (32, [56, 61, 65, 68]), "Bbm": (34, [53, 58, 61, 65]), "Db": (37, [56, 61, 65, 68])}
HUMS = "Gbadd9 Ab Bbm7 Fm/Ab Gb Db/F Ebm7 Absus"
BARS = (f"Gb Db/F Bbm7 Ab  Bbm7 Ab6 Gb Db/F Ebm7 Bbm7 Absus Ab  Gb Gb Db/F Dbadd9 Gb Gb6 F7 Bbm7  {HUMS}  Gb Gb Db/F Dbadd9 Ebm7 Gb F7 Bbm  Gb Db").split()
SCORE = Score(144, FORM, BARS, CHORDS, meter=4, lead=.3, tail=3.2)


def straight(q, words):
    """Beats of six to eighths of four: each syllable gets the nearest eighth, no two the same, and keeps a quarter of how far off it was."""
    x = [v * 8 / 6 for v in q]
    lo, hi = int(min(x)) - 4, int(max(x)) + 4
    best = {None: (0.0, [])}
    for v, w in zip(x, words):
        lean = w.strip(".,").isupper()
        new = {}
        for g in range(lo, hi):
            c, row = min((r for p, r in best.items() if p is None or p < g), key=lambda r: r[0], default=(1e9, []))
            new[g] = (c + (g - v) ** 2 + (.12 if lean and g % 2 else 0), row + [g])
        best = new
    row = min(best.values(), key=lambda r: r[0])[1]
    return [(g + .25 * max(-.4, min(.4, v - g))) / 2 for g, v in zip(row, x)]


def at(bar, words, *row, stop):
    q, p = zip(*[[float(x) for x in r.split(":")] for r in row])
    w = words.split()
    assert len(w) == len(q), words
    return L(*[(4 * bar + a, int(b), c) for a, b, c in zip(straight(q, w), p, w)], 4 * bar + stop * 4 / 6)


def breathe(rows):
    """Nobody starts a line before the last one has been let go."""
    return [L(*r[:-1], min(r[-1], n[0][0] - .22) if n else r[-1]) for r, n in zip(rows, [*rows[1:], None])]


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

OPEN = [
    line(0, "oh OH oh OH oh OH oh OH", "-.59:58 .11:65 1.72:63 2.79:61 4.46:58 5.94:58 8.77:63 10.28:60", 11.3),
    line(2, "OH OH oh OH OH", "-.17:61 2.69:65 3.67:63 5.73:60 8.72:56", 10.32),
    line(4, "oh OH oh OH oh OH oh oh", "-.84:61 .04:68 1.67:65 2.54:63 4.42:61 6.04:65 8.12:68 9.21:65", 10.41),
    line(6, "OH oh OH oh OH OH", "-.12:63 2.24:61 3.02:58 4.23:61 5.94:63 8.25:60", 10.36),
]
HOW = {"v1": breathe(V1), "c1": breathe(chorus()), "c3": breathe(chorus(last=True))}
TUNE = SCORE.tune(HOW)
HUM = SCORE.tune({"they hum": breathe(OPEN)})
STOPS = []

if __name__ == "__main__":
    for k, rows in HOW.items():
        for r in rows:
            print(k, " ".join(f"{w}@{2 * q:.1f}" for q, _, w in r[:-1]), "| stop", round(2 * r[-1], 1))
