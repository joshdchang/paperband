"""The listening page: what it says and what it looks like. paperband page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s

IDEA = ("Half past four in a milking barn. One of them has just come in from dancing and the other has been up since four. The eight milking machines, switched on one stall at a time, are the sequencer of a trance record; "
        "a pedal steel already has the tune the dancer came in humming. She only wants to know one thing. The singer is made up: nobody was recorded. There is a hummed version beside this one, to sing over.")
NAMES = dict(row="The machines", lean="Steel", floor="The floor", v1="Smoke", pre1="", c1="Was it loud", go="", v2="The stamp", pre2="", c2="Was it loud", ask="Hum it", hum="", open="Tomorrow", rise="On again", bed="", c3="Was it loud", sky="Hands up", c4="", off="Off")
HOOK = ["Was it loud?", "Was it loud?", "Did an-y-bo-dy ask", "where I was?", "Loud."]
TEXT = dict(  # a word before the bar line belongs to the section it leads into
    v1=["You smell like oth-er peo-ple's smoke.", "Shut the door, you're let-ting the dark in.", "Those are not boots.", "Hold this.", "No, with both hands.", "She won't give to stran-gers."],
    pre1=["It's still last night on you.", "There's glit-ter in the milk."], c1=HOOK,
    v2=["That stamp's come off on my hand.", "Does it mean I was there?", "Lay your head on her side.", "It's loud-er in there than where you were."],
    pre2=["The truck comes at six.", "By noon it's in ev-ery-one."], c2=HOOK,
    ask=["What did they fin-ish on?", "Hum it."], hum=["Low-er, she's lis-ten-ing."], open=["It's been to-mor-row in here for hours."], bed=["Go to bed.", "No."],
    c3=HOOK, c4=["It's still last night on you.", "There's glit-ter in the milk.", "Was it loud?", "Was it loud?"], off=["Drink that."])
MOMENTS = [("row", 0, 0, "The big door hits its post. Then the machines, one stall at a time, each at its own speed. None of them agree."), ("row", 3, 0, "The eighth is switched on, and they lock."), ("lean", 0, 0, "A steel has the tune before she does. It is what the other one came in humming."),
           ("floor", 0, 0, "The floor they came from, arriving in a barn."), ("c1", 5, 0, "She doesn't ask it a third time. The steel does."), ("v2", 5, 3, "Your ear is on the cow."),
           ("c2", 5, 0, "This time the one who was there hums it, and doesn't know."), ("open", 0, 0, "Everything that was switched on is off."), ("rise", 0, 0, "One stall at a time, and somebody opens up the pump."), ("c3", 0, 0, "So this is what it was like."), ("sky", 4, 0, "The steel goes over the top of it like a second singer."), ("off", 4, 0, "The steel asks it for her."), ("off", 4, 2, "The pump stops. It has been going since the first second."), ("off", 5, 0, "Somebody opens the door. It is letting the light in.")]
LOOK = dict(ground="#0b0d12", line="#2a2f38", dim="#98a0ab", text="#e6e4dc", bright="#ffffff", light="#ffd9a0", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")


def _t(section, beat=0):
    return round(s.at(s.S(section), 0) + beat * s.U, 3)


CUE = dict(on=[_t("row", b) for b in (0, .9, 1.7, 2.9, 4.3, 6.1, 8.2, 12)], rest=[_t("ask", 7 - j + 1) for j in range(8)], again=[_t("rise", 2 * j) for j in range(8)], off=[_t("off", 2 * (7 - j)) for j in range(8)],
           beat=s.U, start=_t("row"), floor=_t("floor"), ask=_t("ask"), open=_t("open"), rise=_t("rise"), bed=_t("bed"), back=_t("c3"), cut=_t("off", 18), day=_t("off", 20), loud=[[_t(a), _t(b)] for a, b in (("floor", "v1"), ("c1", "v2"), ("c2", "ask"), ("c3", "off"))])
