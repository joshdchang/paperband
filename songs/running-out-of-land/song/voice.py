"""Who sings. She is close and low while she talks to herself on the land and opens as she shouts. The others are the people at the rail of the boat: they have the
three words and nothing else, and "over the water" they are all she gets, which is only vowels."""
from soundings.sound import band, room
from soundings.voice import close
from .score import SAY, SCORE as s, TUNE, moved

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW_SHE_SINGS = {"v1": (.3, .92, 2.2, .16, .004), "pre1": (.42, .95, 1.7, .18, 0), "h1": (.56, .97, 1.4, .2, -.002), "v2": (.34, .92, 2.0, .18, .002), "pre2": (.46, .95, 1.6, .2, 0), "h2": (.6, .97, 1.3, .22, -.004), "over the water": (.45, .96, 1.7, .22, 0),
                 "bridge": (.22, .88, 2.7, .16, .014), "rise": (.5, .97, 1.5, .2, 0), "run": (.3, .92, 2.3, .16, .006), "h3": (.64, .98, 1.2, .26, -.004), "last": (.2, .88, 2.8, .16, .012)}


def lead():
    return close.lead(s, TUNE, HOW_SHE_SINGS)


def rows(name):
    return [r for k, r in TUNE if k == name]


def others():
    """Everybody at the rail."""
    h1, h2, h3 = rows("h1"), rows("h2"), rows("h3")
    known = [h1[7], h1[9], h1[11]] + [r for k, r in enumerate(h2) if len(r) in (4, 5) and r[0][3] == "SAY"] + [r for r in h3 if r[0][3] == "SAY"]
    y = close.many(s, known, close.CROWD, .5, 1.0)
    return y + close.many(s, [r for k, r in enumerate(h3) if k >= 3 and r[0][3] == "SAY"], close.CROWD[:4], .5, 1.0, move=s.above, vol=-26)


def boat():
    """The same shout from out there. The first two times nobody has told her what it is."""
    got = [r for _, r in s.tune({"over the water": [moved(a, SAY(top)) for a, top in ((0, 69), (8, 71), (16, 69), (24, 71))]})]
    got = [[(t, p, d * (1.9 if w == "GAIN" else 1), w, k) for t, p, d, w, k in r] for r in got]
    y = close.many(s, got, close.CROWD, .62, .8) + close.many(s, got[1:], close.CROWD[:4], .55, .8, move=s.above, vol=-26)
    y = band(y, 260, 5200)
    return .7 * y + .9 * room(y, 2.6, 1.1, 4200)


def joiners():
    """Two of them keep her note when she lets go of it: the end of each verse, and her own name."""
    want = {"v1": (3, 4), "v2": (3, 4), "pre1": (0,), "pre2": (0,), "h1": (6, 13), "h2": (6, 13), "h3": (2, 9), "bridge": (3,)}
    return close.joiners(s, TUNE, lambda name, k: k in want.get(name, ()), 2.0)


PLAYERS = dict(lead=lead, others=others, boat=boat, joiners=joiners)
