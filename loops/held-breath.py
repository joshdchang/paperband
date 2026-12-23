from soundings.players import ensemble as p

PLACE, TITLE, ABOUT, COLOUR = 4, "Held breath", "Barely there, very close. Then it drops.", "#8fb7c9"
FORM = dict(low="low", lift="climbing", high="open", alone="alone")
LOUD = "high"
CHORDS = {"Em9": (28, [59, 62, 66, 67]), "Cmaj7": (36, [59, 60, 64, 67]), "G/B": (35, [59, 62, 67, 71]), "Dsus": (26, [57, 62, 67, 69]), "D": (26, [57, 62, 66, 69]), "Am9": (33, [59, 60, 64, 67])}
SHAPE = {"Em9": "022032", "Cmaj7": "x32000", "G/B": "x20033", "Dsus": "xx0233", "D": "xx0232", "Am9": "x02410"}
WIDE = {"Em9": [40, 47, 59, 62], "Cmaj7": [48, 55, 59, 64], "G/B": [47, 55, 62, 67], "Dsus": [50, 57, 62, 67], "D": [50, 57, 62, 66], "Am9": [45, 52, 59, 60]}
STOPS = [("lift", 3, 2, 2)]


def players(s, page):
    soft = page.strum("strum")
    return dict(fingers=lambda: p.pick(s, SHAPE, page.pick("fingers", {"Em9": "6", "Dsus": "4", "D": "4"}), 0, 7, "fingers"), strum=lambda: p.strum(s, SHAPE, lambda b: [(q, f * .84, *r) for q, f, *r in soft(b)], 0),
                ring=lambda: p.ring(s, WIDE, page.ring("ring"), 2, "warm", spread=.98, push=1, bite=.1, touch="soft"), bass=lambda: p.bass(s, page.bass("bass", 28), sub=1.0, smooth=True),
                cello=lambda: p.bowed(s, [(b, q, n, d, -27 + 22 * (v - .67)) for b, q, n, d, v in page.notes("cello", 43)], high=2200), piano=lambda: p.piano(s, page.chords("piano", 67, .45)), drums=lambda: p.drums(s, page.drums()))


BUS = dict(drums=p.KIT | dict(kick=8.5, snare=6, hats=-9, over=-7, clap=-3, air=1, foot=6, shakes=-4), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), keys=dict(piano=0), bows=dict(cello=0))
PLAN = dict(drums=dict(low=(-7, -4), lift=(-4, 0), high=7, alone=-7), bass=dict(low=(-2, 0), lift=(0, 3), high=7.5), runner=dict(low=(0, 1), lift=0, alone=(0, -1)), steel=dict(lift=-6, high=-3), wide=dict(lift=-10, high=-1.5), keys=dict(low=(-10, -7), high=-8, alone=-7), bows=dict(high=-9))
FADE = dict(low=-.5, alone=-1)
PAN = dict(fingers=-.12, cello=.15, piano=.15)
HALL = dict(piano=.2, foot=.05)
