from soundings.players import ensemble as p

PLACE, TITLE, ABOUT, COLOUR = 1, "Long way home", "Quick guitar, slow drums. Windows down.", "#e8a15b"
FORM = dict(low="low", lift="climbing", high="open", alone="alone")
LOUD = "high"
CAPO = 2
CHORDS = {"Dadd9": (38, [57, 62, 64, 69]), "A": (33, [57, 61, 64, 69]), "F#m7": (30, [57, 61, 64, 66]), "E": (28, [56, 59, 64, 68]), "Bm7": (35, [57, 62, 66, 69]), "Esus": (28, [57, 59, 64, 69])}
SHAPE = {"Dadd9": "x32033", "A": "320033", "F#m7": "022033", "E": "xx0232", "Bm7": "x02010", "Esus": "xx0233"}
WIDE = {"Dadd9": [50, 57, 62, 64], "A": [45, 52, 57, 64], "F#m7": [42, 49, 57, 64], "E": [40, 47, 56, 64], "Bm7": [47, 54, 57, 62], "Esus": [40, 47, 57, 64]}


def players(s, page):
    soft = page.strum("strum")
    return dict(fingers=lambda: p.pick(s, SHAPE, page.pick("fingers", {"A": "6", "F#m7": "6", "E": "4", "Esus": "4"}), CAPO, 4, "fingers"), strum=lambda: p.strum(s, SHAPE, lambda b: [(q, f * .84, *r) for q, f, *r in soft(b)], CAPO),
                ring=lambda: p.ring(s, WIDE, page.ring("ring"), 2, "warm", spread=.95, push=1, bite=.15, touch="soft"), bass=lambda: p.bass(s, page.bass("bass"), sub=.7, smooth=True),
                cello=lambda: p.bowed(s, [(b, q, n, d, -27 + 22 * (v - .67)) for b, q, n, d, v in page.notes("cello", 45)], high=2300), piano=lambda: p.piano(s, page.chords("piano", 69, .45)), vibes=lambda: p.vibes(s, [(b, q, n, v) for b, q, n, _, v in page.notes("vibes", 69, .45)]),
                drums=lambda: p.drums(s, page.drums()))


BUS = dict(drums=p.KIT | dict(kick=8, snare=8, hats=-9, over=-6, clap=-5, air=0, foot=4, shakes=-3), bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), keys=dict(piano=0), bows=dict(cello=0), bells=dict(vibes=0))
PLAN = dict(drums=dict(low=(-6, -3), lift=(-3, 3), high=7, alone=-3), bass=dict(lift=(-2, 3), high=7), runner=dict(low=(0, 1), lift=-1, alone=(-1, -2)), steel=dict(lift=(-9, -3), high=-2), wide=dict(high=-2), keys=dict(low=-9, lift=-8, alone=-7), bows=dict(low=(-13, -7), lift=(-7, -3), high=-7), bells=dict(high=-10))
FADE = dict(low=-1, alone=-1.5)
PAN = dict(fingers=-.2, cello=.18, piano=-.15, vibes=.35)
