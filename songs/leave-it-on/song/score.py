"""Leave It On. A pop song about a hall light on a timer.

The kick starts under the first verse and does not let go until the bridge. Each section hands it one more thing to carry.
Every syllable is placed by hand. Capitals are the ones you would lean on if you said the line to somebody: those get the beat, the
open vowel and the length. The little words get out of the way. One thought, one breath. Concert pitch, middle C is 60.
"""
from paperband.score import L, Score
from paperband.voice import mouth

# Which vowel every syllable has here, and which words close on a hum or a stop. Decided one by one, before the package learned to guess.
mouth.own(
    vowels=mouth.EARLY_VOWELS, starts=mouth.EARLY_STARTS,
    said=dict(ee="y y's e2 ly leave hear be", ih="it e it's in ing with win click min ute fixed thinks still", eh="set lev sev area ar says ten bell", ae="have past can plant an and", ah="on lot bod", aw="'cause off gone walk",
                   uh="a en was the come up just some moved' com 've of", uu="looks look should", oo="to you moved ooh", er="your mer", ai="light's ti i i'm like fine driv my drive i'll five", ei="late", oh="know so home don't won't dows phone slow", au="down how hour"),
    whole={"hour": (0, .8, 0), "~": (0, 1, 0), "y's": (40, .4, .3), "know": (48, .62, 1), "won't": (46, .55, .7), "one": (46, .55, .7), "you": (40, .6, .5)},
    hums=["an", "can", "come", "down", "en", "fine", "gone", "home", "i'm", "in", "min", "on", "phone", "some", "ten"],
    shuts=["click", "fixed", "have", "it", "it's", "just", "late", "leave", "light's", "like", "looks", "lot", "off", "past", "plant", "set", "that", "up", "ute"])

FORM = [("intro", 4), ("v1", 12), ("p1", 4), ("c1", 8), ("t1", 4), ("v2", 8), ("p2", 4), ("c2", 8), ("t2", 4), ("bridge", 11), ("c3", 8), ("c4", 8), ("out", 5)]
# bass note, then the middle, low to high
CHORDS = {"Eb": (27, [55, 58, 63, 65]), "Cm7": (36, [55, 58, 60, 63]), "Abmaj7": (32, [56, 60, 63, 67]), "Bb": (34, [53, 58, 62, 65]), "Fm9": (29, [56, 60, 63, 65]), "Gm7": (31, [53, 58, 62, 65]),
         "Eb/G": (31, [55, 58, 63, 65]), "Bbsus": (34, [53, 58, 63, 65])}
HOOK = ["Abmaj7", "Eb", "Cm7", "Bb"]
BARS = (HOOK + ["Eb", "Eb", "Cm7", "Cm7", "Abmaj7", "Abmaj7", "Eb/G", "Bb", "Cm7", "Cm7", "Abmaj7", "Bbsus"] + ["Fm9", "Gm7", "Abmaj7", "Bb"] + HOOK * 2 + HOOK
        + ["Cm7", "Abmaj7", "Eb", "Bb", "Cm7", "Abmaj7", "Eb/G", "Bbsus"] + ["Fm9", "Gm7", "Abmaj7", "Bb"] + HOOK * 2 + HOOK
        + ["Cm7", "Cm7", "Cm7", "Abmaj7", "Abmaj7", "Eb/G", "Abmaj7", "Fm9", "Eb/G", "Abmaj7", "Bb"] + HOOK * 4 + ["Abmaj7", "Eb", "Abmaj7", "Eb", "Eb"])
SCORE = Score(110, FORM, BARS, CHORDS, lead=.5, tail=3.0)

# 3.5499 and 23.1001: a note of exactly .3 or .6 seconds is treated as short or long, and these two were on that side when it was sung.
V1 = [
    L((-.5, 58, "your"), (0, 63, "LIGHT'S"), (1.5, 62, "on"), (1.75, 62, "a"), (2, 65, "TI"), (3, 63, "mer."), 3.5499),
    L((7.5, 58, "I"), (8, 63, "KNOW,"), 9.9), L((11, 62, "'cause"), (11.5, 60, "I"), (12, 62, "SET"), (12.75, 58, "it."), 13.4),
    L((15.5, 58, "e"), (16, 63, "LEV"), (17, 63, "en"), (17.5, 62, "to"), (18, 60, "SEV"), (19, 60, "en,"), 19.6),
    L((23, 58, "so"), (23.5, 58, "it"), (24, 63, "LOOKS"), (24.75, 63, "like"), (25, 63, "SOME"), (25.5, 62, "bod"), (25.75, 60, "y's"), (26, 65, "HOME."), 29.2),
    L((31, 60, "I"), (31.25, 60, "was"), (31.5, 62, "in"), (31.75, 63, "the"), (32, 67, "AR"), (32.75, 65, "e"), (33, 63, "a."), 33.6),
    L((35, 60, "I'm"), (35.5, 62, "in"), (35.75, 63, "the"), (36, 67, "AR"), (36.75, 65, "e"), (37, 63, "a"), 37.7), L((39.5, 62, "a"), (40, 60, "LOT."), 41.2),
    L((41.5, 60, "you"), (41.75, 63, "don't"), (42, 67, "HAVE"), (43, 65, "to"), (43.5, 63, "come"), (44, 65, "DOWN."), 46.6),
]
PRE = [
    L((-.5, 60, "it's"), (0, 68, "FINE,"), 1.25), L((1.5, 65, "it's"), (2, 67, "LATE,"), 3.1),
    L((3.5, 65, "I'm"), (4, 70, "ON"), (4.5, 67, "ly"), (5, 67, "DRIV"), (5.5, 65, "ing"), (6, 67, "PAST"), 7.0),
    L((7.25, 65, "with"), (7.5, 67, "my"), (8, 72, "WIN"), (9.5, 70, "dows"), (10, 67, "DOWN,"), 11.15),
    L((11.25, 65, "so"), (11.5, 67, "I"), (11.75, 67, "can"), (12, 70, "HEAR"), (13.5, 70, "it"), (14, 65, "CLICK."), 14.35),
]


def chorus(second=False, lifted=False, home=32):
    """Down, then up, then down, then up and over. After each hook, something offhand."""
    up = (("I'm", "COM", "ing", "UP."), (67, 70, 67, 67)) if second else (("I", "WON'T", "come", "UP."), (67, 70, 67, 67))
    a = [(0, 72, "LEAVE"), (1.5, 70, "it"), (2, 67, "ON,")] if not lifted else [(0, 75, "LEAVE"), (1.5, 74, "it"), (2, 72, "ON,"), (3.25, 70, "~")]
    b = [(8, 72, "LEAVE"), (9.5, 74, "it"), (10, 75, "ON,"), (11.5, 74, "~")] if not lifted else [(8, 75, "LEAVE"), (9.5, 74, "it"), (10, 70, "ON,")]
    rows = [L(*a, 4.15), L(*[(q, p, w) for q, p, w in zip((4.5, 5, 5.5, 6), up[1], up[0])], 7.3),
            L(*b, 12.1), L((12.5, 67, "I"), (12.75, 67, "just"), (13, 70, "LIKE"), (13.5, 70, "how"), (13.75, 67, "it"), (14, 65, "LOOKS."), 15.3),
            L((16, 72, "LEAVE"), (17.5, 70, "it"), (18, 67, "ON,"), 20.1), L((21, 70, "DON'T"), (21.5, 70, "you"), (21.75, 67, "come" if second else "look"), (22, 63, "DOWN."), 23.4),
            L((24, 72, "LEAVE"), (25.5, 74, "it"), (26, 75, "ON,"), (27.5, 74, "~"), 28.1), L((28.5, 70, "I'm"), (29, 74, "ON"), (29.5, 72, "ly"), (30, 70, "DRIV"), (31.5 if home == 32 else 30.5, 68, "ing"), (home, 67, "HOME."), home + (2.6 if home == 32 else .75))]
    return rows


V2 = [
    L((0, 63, "SOME"), (.5, 63, "bod"), (.75, 62, "y"), (1, 63, "MOVED"), (1.75, 62, "the"), (2, 67, "PLANT."), 3.2),
    L((4, 63, "SOME"), (4.5, 63, "bod"), (4.75, 62, "y"), (5, 63, "FIXED"), (5.75, 65, "the"), (6, 67, "BELL."), 7.2),
    L((7.5, 63, "I"), (8, 67, "DRIVE"), (9, 65, "so"), (9.5, 65, "~"), (10, 63, "SLOW"), 11.15),
    L((11.5, 60, "my"), (12, 65, "PHONE"), (13, 63, "thinks"), (13.5, 62, "I'm"), (14, 65, "WALK"), (14.75, 62, "ing."), 15.25),
    L((15.5, 60, "it"), (16, 63, "SAYS"), (17, 63, "I'll"), (17.5, 65, "be"), (18, 67, "HOME"), 19.2),
    L((19.5, 63, "in"), (19.75, 63, "an"), (20, 67, "HOUR"), (21.5, 65, "and"), (22, 63, "TEN."), 23.1001),
    L((23.5, 63, "it's"), (23.75, 63, "a"), (24, 70, "TEN"), (25, 67, "min"), (25.5, 65, "ute"), (26, 67, "DRIVE."), (27.75, 65, "~"), 29.4),
]
OOH = [L((5, 70, "ooh"), (5.5, 72, "~"), (6, 75, "~"), (7.75, 74, "~"), (8.5, 72, "~"), 10.3), L((10.75, 70, "ooh"), (11, 72, "~"), (12, 70, "~"), 14.6)]
BRIDGE = [
    L((3.5, 58, "it's"), (4, 63, "FIVE"), (5.5, 62, "past"), (6, 63, "SEV"), (7, 60, "en."), 7.6),
    L((11.5, 58, "it"), (12, 63, "SHOULD"), (12.75, 62, "'ve"), (13, 60, "gone"), (14, 63, "OFF."), 15.6),
    L((19.5, 63, "it's"), (20, 65, "STILL"), (21.75, 65, "~"), (22, 67, "ON."), 25.6),
    L((27.5, 65, "it's"), (28, 68, "STILL"), (29.75, 68, "~"), (30, 70, "ON."), 34.2),
    L((36, 72, "SOME"), (37, 72, "bod"), (37.5, 70, "y's"), (38, 75, "HOME."), (40, 74, "~"), 41.9),
]
OUT = [L((8, 67, "LEAVE"), (9.5, 65, "it"), (10, 63, "ON."), 14.6)]
HOW = dict(v1=V1, p1=PRE, c1=chorus(), v2=V2, p2=PRE, c2=chorus(), t2=OOH, bridge=BRIDGE, c3=chorus(True, home=31), c4=chorus(True, True), out=OUT)
TUNE = SCORE.tune(HOW)
# The figure the guitars keep coming back to: the hook, played by somebody who is thinking about something else.
RIFF = [(0, 72, 1.5), (1.5, 70, .5), (2, 67, 1.5), (3.5, 70, 1), (4.5, 72, .5), (5, 70, .5), (5.5, 67, 1), (6.5, 63, 1.5), (8, 72, 1.5), (9.5, 74, .5), (10, 75, 1.5), (11.5, 74, 1), (12.5, 72, .5), (13, 70, 1), (14, 65, 2)]
