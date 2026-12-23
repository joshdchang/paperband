"""Who sings. She is close and low while she talks to herself on the land, and stands up in front of the band to shout. The others are the people at the rail of the boat: they
have the end of her sentence, "again", and later the words she drops. All of them are only vowels until somebody real sings it."""
from soundings.sound import band, room
from soundings.voice import close
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat). The hum from v5: a new singer with more edge and clearer consonants was made for
# this version, and three listeners who heard them side by side, not knowing which was which, took this one for the more human.
HOW = {"v1": (.24, .9, 2.4, .16, .002), "pre1": (.36, .94, 1.9, .18, 0), "h1": (.42, .95, 1.8, .2, .002), "v2": (.26, .9, 2.3, .16, .003), "pre2": (.4, .95, 1.8, .2, 0), "h2": (.5, .97, 1.5, .24, -.002),
       "wood": (.36, .94, 1.9, .2, 0), "water": (.42, .95, 1.8, .22, 0), "bridge": (.18, .87, 2.8, .16, .012), "rise": (.42, .96, 1.7, .2, 0), "alone": (.22, .9, 2.5, .16, .006), "h3": (.56, .98, 1.4, .28, -.004), "last": (.3, .9, 2.3, .16, .004)}
# How hard, line by line: 1 is singing out, .5 is saying it to herself. The first chorus asks, the second wants an answer, the third has stopped being polite.
HARD = dict(v1=(.8, .7, .85, .95, .78, .86), pre1=(1,), h1=(.8, .7, .72, .84, .76, .95, .78), v2=(.85, .72, .8, .95), pre2=(1,), h2=(.95, .84, .97, .86, 1.05, .9), wood=(.8, .72, .64, .56), water=(.85, 1), bridge=(.7, .6, .72, .66), rise=(.68, .82, 1, 1.08),
            alone=(.5, .6, .62), h3=(1, 1.02, 1.06, 1, .92, .96, .98), last=(.95, .85, .72, .6))


RAIL = close.CROWD + [(77, .25, .045, 1.08, -12), (78, -.25, .035, .9, 0), (79, .95, .06, 1.12, -12)]


def lead():
    """She goes straight to the high note. Sliding up into it was heard as a cartoon."""
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def others():
    """Everybody at the rail, from the second time on: her last two notes, given back, and in the end the whole question."""
    rows = page.sings("crowd")
    place = lambda r: s.section(s.where(r[0][0] + .05)[0])
    last = [r for r in rows if place(r)[0] == "h3"]
    hole = [r for r in rows if place(r) == ("h2", 3)]  # alone where the band stops: close and dry, two quick notes were "a toy horn", so there are more of them, further off
    alone = close.many(s, hole, RAIL, .3, 1.9)
    alone = .55 * alone + .95 * room(band(alone, 160, 3400), 2.2, 1.1, 3600)
    return alone + close.many(s, [r for r in rows if r not in hole], close.CROWD, .45, 1.0) + close.many(s, last, close.CROWD[:4], .45, 1.0, move=s.above, vol=-27)


def boat():
    """The same people from a long way out: they finish what the horn starts."""
    rows = page.sings("boat")
    y = band(close.many(s, rows, close.CROWD, .5, .9) + close.many(s, rows[1:], close.CROWD[:4], .45, .9, move=s.above, vol=-26), 220, 4200)
    return .7 * y + .9 * room(y, 2.6, 1.1, 3800)


def joiners():
    """Two of them are already holding her note when she lets go of it."""
    want = {"v1": (0, 5), "v2": (3,), "pre1": (0,), "h1": (5,), "h2": (4,), "bridge": (3,), "h3": (6,)}
    return close.joiners(s, TUNE, lambda name, k: k in want.get(name, ()), 2.0)


PLAYERS = dict(lead=lead, others=others, boat=boat, joiners=joiners)
