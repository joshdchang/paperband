from soundings.players import ensemble as p

PLACE, TITLE, ABOUT, COLOUR = 2, "Under the window", "One warm guitar. Then the whole room.", "#a9b98a"
FORM = dict(low="low", high="open", alone="alone")
LOUD = "high"
CAPO = 5
CHORDS = {"F": (29, [57, 60, 65, 69]), "Bbmaj7": (34, [57, 58, 62, 65]), "Dm7": (26, [57, 60, 62, 65]), "C": (36, [55, 60, 64, 67]), "Csus": (36, [55, 60, 65, 67]), "Gm7": (31, [58, 62, 65, 67])}
SHAPE = {"F": "x32010", "Bbmaj7": "xx3210", "Dm7": "x02010", "C": "320003", "Csus": "320013", "Gm7": "xx0211"}
WIDE = {"F": [41, 48, 57, 60], "Bbmaj7": [46, 53, 57, 62], "Dm7": [50, 57, 60, 65], "C": [48, 55, 60, 64], "Csus": [48, 55, 60, 65], "Gm7": [43, 50, 58, 65]}


def players(s, page):
    bow = lambda k, one, off=-27: [(b, q, n, d, off + 22 * (v - .67)) for b, q, n, d, v in page.notes(k, one)]
    soft = page.strum("strum")
    return dict(fingers=lambda: p.pick(s, SHAPE, page.pick("fingers", {"C": "6", "Csus": "6", "Bbmaj7": "4", "Gm7": "4"}), CAPO, 9, "fingers"), strum=lambda: p.strum(s, SHAPE, lambda b: [(q, f * .84, *r) for q, f, *r in soft(b)], CAPO),
                ring=lambda: p.ring(s, WIDE, page.ring("ring"), 2, "warm", spread=.95, push=1, bite=.1, touch="soft"), bass=lambda: p.bass(s, page.bass("bass"), sub=.8, smooth=True), cello=lambda: p.bowed(s, bow("cello", 53), high=2300),
                violin=lambda: p.bowed(s, bow("violin", 65, -29), "vn", 180, 3600, .9), piano=lambda: p.piano(s, page.chords("piano", 65, .42)), vibes=lambda: p.vibes(s, [(b, q, n, v) for b, q, n, _, v in page.notes("vibes", 77, .4)]), drums=lambda: p.drums(s, page.drums()))


BUS = dict(drums=p.KIT | dict(kick=7.5, snare=6.5, hats=-9, over=-6, air=0, foot=4, shakes=-5), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), keys=dict(piano=0), bows=dict(cello=0, violin=-3), bells=dict(vibes=0))
PLAN = dict(drums=dict(low=(-8, -2), high=6.5), bass=dict(low=(-1, 2), high=6.5), runner=dict(low=(1, 1), high=-3, alone=(0, -2)), steel=dict(high=-3), wide=dict(high=-3), keys=dict(high=-9), bows=dict(low=(-12, -6), high=-5), bells=dict(low=-10))
FADE = dict(low=-.5, alone=-1)
PAN = dict(fingers=-.12, cello=.2, violin=-.3, vibes=.35, piano=.25)
