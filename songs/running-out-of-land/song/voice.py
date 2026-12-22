"""Who sings. She is close and low while she talks to herself on the land and opens as she shouts. The others are the people at the rail of the boat: they have the
three words and nothing else, and "over the water" they are all she gets, which is only vowels."""
from soundings.sound import band, room
from soundings.voice import close
from soundings.voice.mouth import word
from .score import SAY, SCORE as s, TUNE, moved

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW_SHE_SINGS = {"v1": (.24, .9, 2.4, .16, .002), "pre1": (.36, .94, 1.9, .18, 0), "h1": (.46, .96, 1.6, .22, -.002), "v2": (.26, .9, 2.3, .16, .003), "pre2": (.4, .95, 1.8, .2, 0), "h2": (.5, .97, 1.5, .24, -.004), "over the water": (.4, .95, 1.8, .22, 0),
                 "bridge": (.18, .87, 2.8, .16, .012), "rise": (.42, .96, 1.7, .2, 0), "alone": (.22, .9, 2.5, .16, .006), "h3": (.56, .98, 1.4, .28, -.004), "last": (.18, .87, 2.9, .16, .012)}


# How hard, line by line. 1 is singing out, .5 is saying it to herself.
HOW_HARD = dict(v1=(.78, .7, .85, 1, .88), pre1=(1,), h1=(1, .8, .9, .75, 1.06, .8, .95), v2=(.85, .72, .85, 1, 1), pre2=(1,), h2=(1, .85, 1, 1.06, .85, 1), bridge=(.7, .6, .72, .64), rise=(.72, .88, 1.05), alone=(.5, .48, .7, .56),
                h3=(1.06, .85, 1, 1, .85, 1, .8, 1.06, 1.1, .9, 1), last=(.6,))


def lead():
    """She goes straight to the high note. Sliding up into it was heard as a cartoon."""
    return close.lead(s, TUNE, HOW_SHE_SINGS, vary=.55, reach=.032, touch={(k, j): v for k, row in HOW_HARD.items() for j, v in enumerate(row)})


def rows(name):
    return [r for k, r in TUNE if k == name]


def others():
    """Everybody at the rail, from the second time on."""
    h3 = [r for r in rows("h3") if word(r[0][3]) == "say"]
    y = close.many(s, [r for r in rows("h2") if word(r[0][3]) == "say"] + h3, close.CROWD, .42, 1.1)
    return y + close.many(s, h3[1:], close.CROWD[:4], .42, 1.1, move=s.above, vol=-26)


def boat():
    """The same shout from out there: once before anything else happens, all through the middle, and once more in the hole she leaves for it at the end."""
    got = [r for _, r in s.tune({"far": [moved(2, SAY(65))], "over the water": [moved(a, SAY(top)) for a, top in ((0, 65), (8, 67), (16, 65), (24, 67))], "h3": [moved(36, SAY(65))]})]
    got = [[(t, p, d * (1.9 if word(w) == "gain" and j not in (0, 5) else 1), w, k) for t, p, d, w, k in r] for j, r in enumerate(got)]
    y = close.many(s, got, close.CROWD, .5, .9) + close.many(s, got[2:], close.CROWD[:4], .45, .9, move=s.above, vol=-26)
    y = band(y, 220, 4200)
    return .7 * y + .9 * room(y, 2.6, 1.1, 3800)


def joiners():
    """Two of them keep her note when she lets go of it: the end of each verse, and her own name."""
    want = {"v1": (3, 4), "v2": (3, 4), "pre1": (0,), "pre2": (0,), "h1": (6,), "h2": (2, 5), "h3": (2, 10), "bridge": (3,)}
    return close.joiners(s, TUNE, lambda name, k: k in want.get(name, ()), 2.0)


PLAYERS = dict(lead=lead, others=others, boat=boat, joiners=joiners)
