"""The listening page: a kitchen drawer with a river in it. paperband page builds and hosts it."""
from .band import GAME, MISSED
from .score import SCORE as s, SHEET, TUNE

IDEA = "Two sisters play a clapping game that gets faster every time round, until somebody misses. The rule is the hook. The voice is made up, nobody was recorded; there is a hummed one to sing over."
NAMES = dict(open="The game", fall="The floor", v1="A drawer", c1="The rule", v2="A button", c2="The rule", who="Who's it", v3="A sister", c3="The rule", c4="Faster", miss="The miss")
CALL, LATE, ASK, THEN, MISS, SWIM = "Don't you miss me.", "Don't you", "miss, miss, miss me. Who's it now?", "Who was it then?", "If you miss", "you have to swim."
RULE = [CALL, CALL, LATE, ASK, THEN, CALL, MISS, SWIM]
TEXT = dict(
    v1=["My mo-ther had a riv-er and she kept it in a drawer,", "she fed it with a tea-spoon and the riv-er wan-ted more.", "One for the salt and one for the door,", "and you nev-er put your hand in to see what it's for."],
    c1=RULE,
    v2=["My sis-ter had a but-ton", "off a drowned man's coat,", "she kept it in her cheek and it went down her throat.", "Two for the fer-ry and none for the boat,", "and ev-ery time she laughs you can hear some-thing float.", "Don't you"],
    c2=["Don't you", LATE, ASK, CALL, "If you", SWIM],
    who=["Say it with your hands shut.", "Say it with your mouth full.", "My hand,", "noth-ing be-tween.", "Who's it now?"],
    v3=["I had a sis-ter and my sis-ter had one too,", "One for the tea-spoon,", "one for the shoe,", "I put up my hand and your hand goes through."],
    c3=[*RULE[2:], LATE], c4=[LATE, ASK, CALL, MISS, SWIM, LATE], miss=["Don't you miss me?"])


def _beats(row, name):
    """A line in seconds, as beats from where its section begins; a run up to it is before nought."""
    first = s.S(name)
    beat = lambda t: 4 * (s.where(t)[0] - first) + s.where(t)[1]
    return (*((beat(t), p, w) for t, p, d, w, _ in row), beat(row[-1][0] + row[-1][2]))


SUNG = {}  # where the page shows what her sister says too, each line where it falls
SAYS = dict(c2={0: THEN}, who={0: "your hand,", 1: "You.", 2: "Me."}, v3={0: "one of them was fast-er and the oth-er one was you."}, c3={0: CALL, 1: "You.", 2: "Me."}, c4={0: "miss me.", 1: CALL, 2: "You.", 3: "Me."})
for _k, _lines in SAYS.items():
    _hers = [r for r in SHEET.sings("other") if s.section(s.where(r[0][0] + .05)[0])[0] == _k]
    _rows = sorted([(r, x) for r, x in zip([r for n, r in TUNE if n == _k], TEXT[_k])] + [(_hers[i], x) for i, x in _lines.items()], key=lambda q: q[0][0][0])
    SUNG[_k], TEXT[_k] = [_beats(r, _k) for r, _ in _rows], [x for _, x in _rows]
MOMENTS = [("open", 0, 0, "Two pairs of hands and nothing else. Each clap comes a little sooner than the last, until it can't."), ("fall", 0, 0, "The floor goes, and the game starts again, slowly."), ("c1", 2, 0, "The hands meet on the word. Her voice is late for them."),
           ("who", 2, 2, "Her sister answers."), ("miss", 0, 0, "The word is missing. Then somebody asks, and no hand comes.")]
LOOK = dict(ground="#0b0d10", line="#2a3036", dim="#8b949b", text="#d9dcd8", bright="#ffffff", light="#d8b98a", title="'Iowan Old Style',Palatino,'Palatino Linotype',Georgia,serif", body="'Avenir Next',Avenir,'Segoe UI','Liberation Sans',sans-serif")
_claps = GAME + [(MISSED, "M", 1)] + [(s.at(e.bar, e.beat), e.what, .7) for e in SHEET.events("hands")]
CUE = dict(claps=[[round(t, 2), w] for t, w, _ in _claps], notes=[[round(t, 2), round(d, 2), p] for _, r in TUNE for t, p, d, *_ in r], fall=round(s.at(2), 2), miss=round(s.at(s.S("miss")), 2), end=round(s.at(s.total), 2))
