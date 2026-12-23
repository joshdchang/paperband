from soundings.players import ensemble as p

PLACE, TITLE, ABOUT, COLOUR = 3, "Heartbeat", "A pulse in the dark. Then enormous.", "#c98a9b"
FORM = dict(low="low", lift="climbing", high="open", alone="alone")
LOUD = "high"
CAPO = 1
CHORDS = {"Ab": (32, [56, 60, 63, 67]), "Eb": (27, [58, 63, 67, 70]), "Bb": (34, [58, 62, 65, 70]), "Cm7": (36, [58, 60, 63, 67]), "Bbsus": (34, [58, 63, 65, 70])}
SHAPE = {"Ab": "320003", "Eb": "xx0232", "Bb": "x02220", "Cm7": "022030", "Bbsus": "x02230"}
WIDE = {"Ab": [44, 51, 60, 63], "Eb": [51, 58, 63, 67], "Bb": [46, 53, 62, 65], "Cm7": [48, 55, 58, 63], "Bbsus": [46, 53, 63, 65]}


def players(s, page):
    soft, palm = page.strum("strum"), {}
    for b, q, n, _, v in page.notes("mutes", 51, .5):
        palm.setdefault(b, []).append((q, n - 12 if n > 55 else n, v, .95 if page.name(b) != "high" else .7))  # the palm stays down: a riff that speaks up is a tune, and nobody hums over a tune
    return dict(mutes=lambda: p.mutes(s, lambda b: palm.get(b, []), drive=1.2), fingers=lambda: p.pick(s, SHAPE, page.pick("fingers", {"Eb": "4", "Ab": "6", "Cm7": "6"}), CAPO, 6, "fingers"),
                strum=lambda: p.strum(s, SHAPE, lambda b: [(q, f * .84, *r) for q, f, *r in soft(b)], CAPO), ring=lambda: p.ring(s, WIDE, page.ring("ring"), 2, "warm", spread=.98, push=1, bite=.12, touch="soft"),
                bass=lambda: p.bass(s, page.bass("bass"), sub=.9, smooth=True), piano=lambda: p.piano(s, page.chords("piano", 75, .45)), drums=lambda: p.drums(s, page.drums()))


BUS = dict(drums=p.KIT | dict(kick=8.5, snare=7, toms=6, hats=-10, over=-7, clap=-4, air=1, foot=7), bass=dict(bass=0), pulse=dict(mutes=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), keys=dict(piano=0))
PLAN = dict(drums=dict(low=(-4, -3), lift=(-2, 3), high=7.5, alone=-5), bass=dict(low=(-3, 0), lift=(1, 3), high=7.5), pulse=dict(low=(-5, -4), lift=(-4, -1), high=-7, alone=(-5, -7)), runner=dict(low=(-1, 1), lift=0, alone=0), steel=dict(lift=-6, high=-3), wide=dict(high=-1),
            keys=dict(low=-8, high=-9))
FADE = dict(low=-.5, alone=-1)
PAN = dict(fingers=.15, piano=.15)
HALL = dict(piano=.2)
