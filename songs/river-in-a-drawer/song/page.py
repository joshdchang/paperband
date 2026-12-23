"""The listening page: a kitchen drawer with a river in it. soundings page builds and hosts it."""
from .band import GAME, MISSED
from .score import SCORE as s, SHEET, TUNE

IDEA = "Two sisters play a clapping game that gets faster every time round, until somebody misses. The rule is the hook. The voice is a stand-in that only sings the vowels; sing it over the top."
NAMES = dict(open="The game", fall="The floor", v1="A drawer", c1="The rule", v2="A button", c2="The rule", who="Who's it", v3="A sister", c3="The rule", c4="Faster", miss="The miss")
CALL, LATE, ASK, THEN, MISS, SWIM = "Don't you miss me.", "Don't you", "miss, miss, miss me. Who's it now?", "Who was it then?", "If you miss", "you have to swim."
RULE = [CALL, CALL, LATE, ASK, THEN, CALL, MISS, SWIM]
TEXT = dict(
    v1=["My mo-ther had a riv-er and she kept it in a drawer,", "she fed it with a tea-spoon and the riv-er wan-ted more.", "One for the salt and one for the door,", "and you nev-er put your hand in to see what it's for."],
    c1=RULE,
    v2=["My sis-ter had a but-ton", "off a drowned man's coat,", "she kept it in her cheek and it went down her throat.", "Two for the fer-ry and none for the boat,", "and ev-ery time she laughs you can hear some-thing float.", "Don't you"],
    c2=["Don't you", LATE, ASK, "Don't you miss me. If you", SWIM],
    who=["Say it with your hands shut.", "Say it with your mouth full.", "My hand,", "noth-ing be-tween.", "Who's it now?"],
    v3=["I had a sis-ter and my sis-ter had one too,", "One for the tea-spoon,", "one for the shoe,", "I put up my hand and your hand goes through."],
    c3=RULE[2:], c4=[*RULE[:4], *RULE[5:], "Don't you"], miss=["Don't you", "miss me."])
SUNG = {k: [r for n, r in TUNE if n == k] for k in TEXT}
_sister = lambda k: next(r for r in SHEET.sings("other") if s.section(s.where(r[0][0] + .05)[0])[0] == k)
for _k, _i, _line in (("c2", 3, THEN), ("who", 3, "your hand,")):  # what her sister says
    SUNG[_k].insert(_i, _sister(_k))
    TEXT[_k].insert(_i, _line)
MOMENTS = [("open", 0, 0, "Two pairs of hands and nothing else. Each clap comes a little sooner than the last, until it can't."), ("fall", 0, 0, "The floor goes, and the game starts again, slowly."), ("c1", 2, 0, "The hands meet on the word. Her voice is late for them."),
           ("who", 2, 2, "Her sister answers."), ("miss", 0, 0, "The word is missing. Then she asks once more, and no hand comes.")]
LOOK = dict(ground="#0b0d10", line="#2a3036", dim="#8b949b", text="#d9dcd8", bright="#ffffff", light="#d8b98a", title="'Iowan Old Style',Palatino,'Palatino Linotype',Georgia,serif", body="'Avenir Next',Avenir,'Segoe UI','Liberation Sans',sans-serif")
_claps = GAME + [(MISSED, "M", 1)] + [(s.at(e.bar, e.beat), e.what, .7) for e in SHEET.events("hands")]
CUE = dict(claps=[[round(t, 2), w] for t, w, _ in _claps], notes=[[round(t, 2), round(d, 2), p] for _, r in TUNE for t, p, d, *_ in r], fall=round(s.at(2), 2), miss=round(s.at(s.S("miss")), 2), end=round(s.at(s.total), 2))
