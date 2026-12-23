"""Same Speed. Two night trains run side by side for a couple of minutes at the same speed, and somebody in the other window looks up.

What it is for: she wants the other window to still be there. Ours and theirs are two real sets of wheels, one left and one right. They start out of
step, lock when the chorus comes, and come apart at the end. The two knocks of a wheel over a rail joint are the heartbeat of the song and, in the
tunnel, the only words left: be THERE, be THERE.
Fast (150) and pretty at once: the hands and wheels are quick, the tune over them is long. Plain triads and added seconds. Middle C is 60."""
from paperband.voice import mouth
from paperband.score import L, Score

SAY = {"al": "aw", "ange": "ih", "nel": "uh", "o": "oh", "peeled": "ee", "pened": "uh", "tun": "uh"}
mouth.SAID.update(SAY)
FORM = [("open", 4), ("v1", 8), ("c1", 12), ("v2", 8), ("c2", 16), ("tunnel", 12), ("c3", 16), ("out", 8)]
CHORDS = {"F#m": (30, [57, 61, 66]), "D": (38, [57, 62, 66]), "A": (33, [57, 61, 64]), "A/C#": (37, [57, 61, 64]), "E": (28, [56, 59, 64]), "Bm": (35, [59, 62, 66])}
V = "F#m F#m D D A A E E "
C = "D D A/C# A/C# F#m F#m E E D D A/C# A/C# Bm Bm E E "
BARS = ("F#m F#m D E " + V + C[: C.index("Bm")] + V + C + "F#m F#m F#m F#m F#m F#m D D A/C# A/C# E E " + C + "D D A A D D A A").split()
SCORE = Score(150, FORM, BARS, CHORDS, lead=.12, tail=2.5)
S = SCORE.S


def line(words, notes, stop):
    """The words, then beat:note for each syllable, then where she lets go."""
    w, n = words.split(), notes.split()
    assert len(w) == len(n), (words, len(w), len(n))
    return L(*((float(q), int(p), x) for x, (q, p) in zip(w, (a.split(":") for a in n))), stop)


V1 = [line("there was a HORSE stand ing OUT in the RAIN", "-1.5:57 -1:57 -.5:59 0:61 1:59 1.5:57 2:59 3:57 3.5:56 4:54", 6.2),
      line("with a LAMP left ON for it.", "6.5:54 7:56 7.5:57 8.5:57 9:59 10:57 10.5:54", 12.8),
      line("I was a SLEEP on the GLASS of the TRAIN", "14.5:57 15:57 15.5:59 16:61 17:59 17.5:57 18:64 19:61 19.5:59 20:61", 22.2),
      line("and the NIGHT had a FACE in it.", "22.5:59 23:57 23.5:59 24.5:59 25:57 25.5:64 26.5:61 27:59", 29.2)]
V2 = [line("you had an OR ange. you PEELED it SLOW", "-1.5:57 -1:57 -.5:59 0:61 1:59 1.5:57 2:59 3:57 3.5:54", 6.2),
      line("and you HELD out a PIECE of it.", "6.5:54 7:56 7.5:57 8.5:57 9:57 9.5:59 10.5:57 11:54", 13),
      line("I O pened my MOUTH like a KID in the SNOW", "14.5:57 15.5:61 16.5:61 17:61 17.5:64 18.5:61 19:61 19.5:66 20.5:64 21:61 21.5:64", 23.8),
      line("and I SWEAR I could TASTE it.", "24.5:59 25:59 25.5:64 26.5:61 27:61 27.5:64 28.5:59", 30.2)]


def chorus(three, four, five, last=False):
    return [line("SAME SPEED,", "0:66 1.5:64", 5.2),
            line("your WIN dow and MINE,", "7:61 7.5:64 8.5:64 9:61 9.5:64", 13.2),
            three, four, five,
            line("SAME SPEED ~", "48:66 49.5:64 51:62", 54.4),
            line("SAME SPEED.", "56:66 57.5:64", 62)]


STILL = line("and the WHOLE night HOLD ing STILL.", "14.5:61 15:61 15.5:66 17:64 17.5:66 18.5:64 19.5:61", 24)
AWAKE = line("and NO bo dy ELSE a WAKE.", "15:61 15.5:66 16.5:64 17:64 17.5:66 18.5:64 19.5:61", 24)
HAND = line("I put my HAND on the COLD of the GLASS", "29.5:61 30:61 30.5:64 31:66 32.5:64 33:62 33.5:66 34.5:64 35:62 35.5:64", 38.6)
NAME = line("I wrote my NAME in my BREATH on the GLASS", "29.5:61 30:61 30.5:64 31:66 32.5:64 33:62 33.5:66 34.5:64 35:62 35.5:64", 38.6)
THERE = line("and YOURS was al READ y THERE.", "39:61 39.5:69 41:66 41.5:64 42:66 43:64 43.5:61", 47.4)
BACK = line("and YOU read it BACK to ME.", "39:61 39.5:69 41:66 41.5:64 42:66 43:64 43.5:61", 47.4)
STILL_THERE = line("and YOURS was al READ y THERE.", "39:61 39.5:69 41:66 41.5:64 42:66 43:68 43.5:69", 47.6)
BE = [(16, 61, 18.4), (20, 61, 22.4), (24, 62, 25.2), (26, 62, 27.2), (28, 62, 29.2), (30, 62, 31.2), (32, 64, 33.2), (34, 64, 35.2), (36, 64, 37.2), (38, 64, 39.2), (40, 68, 41.2), (42, 68, 43.2), (44, 71, 46)]
low = {61: 57, 62: 57, 64: 61, 68: 64, 71: 64}
HOW = dict(
    v1=V1, c1=chorus(STILL, HAND, (*THERE[:-1], 45.9))[:5], v2=V2, c2=chorus(AWAKE, NAME, BACK),
    tunnel=[line("then the TUN nel,", "1.5:57 2.5:57 3:61 4.5:57", 6.6), line("and it's ON ly ME in the GLASS.", "7:54 7.5:57 8:59 8.5:57 9:61 10.5:59 11:57 11.5:54", 14.8)] +
           [line("be THERE,", f"{q - .5}:{low[p]} {q}:{p}", z) for q, p, z in BE],
    c3=chorus(STILL, HAND, STILL_THERE),
    out=[line("then your WIN dow goes LEFT", ".5:61 1:61 1.5:64 2.5:64 3:61 3.5:62", 7), line("and MINE goes ON.", "8.5:59 9:61 10.5:59 11:57", 15.4)])
TUNE = SCORE.tune(HOW)
STOPS = [(S("v1", 7), 2.6, 1.35), (S("v2", 7), 2.6, 1.35), (S("tunnel", 11), 2, 1.95)]
