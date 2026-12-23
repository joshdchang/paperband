"""The listening page: what it says and what it looks like. paperband page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import BE, SCORE as s

IDEA = ("Two night trains run side by side at the same speed, and somebody in the other window looks up. The beat is real wheels going over real rail joints: ours on the left, theirs on the right. "
        "They start out of step, lock for the choruses, and come apart at the end. The voice is a stand-in that hums the vowels, there to be sung over.")
NAMES = dict(open="Out of step", v1="A face in it", c1="Same speed", v2="The orange", c2="Breath on the glass", tunnel="The tunnel", c3="Already there", out="Left, and on")
SAME, MINE, HAND = "Same speed,", "your win-dow and mine,", "I put my hand on the cold of the glass"
TEXT = dict(
    v1=["There was a horse stand-ing out in the rain", "with a lamp left on for it.", "I was a-sleep on the glass of the train", "and the night had a face in it."],
    c1=[SAME, MINE, "and the whole night hold-ing still.", HAND, "and yours was al-read-y there."],
    v2=["You had an or-ange. You peeled it slow", "and you held out a piece of it.", "I o-pened my mouth like a kid in the snow", "and I swear I could taste it."],
    c2=[SAME, MINE, "and no-bo-dy else a-wake.", "I wrote my name in my breath on the glass", "and you read it back to me.", "Same speed,", "same speed."],
    tunnel=["Then the tun-nel,", "and it's on-ly me in the glass.", *["Be there,"] * (len(BE) - 1), "be there."],
    c3=[SAME, MINE, "and the whole night hold-ing still.", HAND, "and yours was al-read-y there.", "Same speed,", "same speed."],
    out=["Then your win-dow goes left", "and mine goes on."])
MOMENTS = [("open", 0, 0, "Our wheels on the left. Another train comes up on the right, out of step, and slides level."),
           ("c1", 0, 0, "The two trains lock."),
           ("v2", 0, 0, "A second guitar answers between the beats: somebody else is awake."),
           ("tunnel", 0, 0, "The band is gone. Only the wheels, the tunnel and one face."),
           ("tunnel", 4, 0, "The words take the wheels' own rhythm: be there, be there."),
           ("tunnel", 11, 2, "Out into the open. Two knocks from the right."),
           ("out", 0, 0, "The other wheels slow and drift off.")]
LOOK = dict(ground="#0b1322", line="#263653", dim="#8fa2c4", text="#d9e2f3", bright="#fff1d6", light="#f0a552", title="'Gill Sans', 'Gill Sans MT', Cabin, Carlito, 'Liberation Sans', sans-serif", body="'Gill Sans', 'Gill Sans MT', Cabin, Carlito, 'Liberation Sans', sans-serif")
T = lambda n, b=0, q=0: round(s.at(s.S(n, b), q), 3)
CUE = dict(near=T("v1"), tunnel=T("tunnel"), clear=T("tunnel", 11, 2), out=T("out"), end=T("out", 7), beat=round(2 * s.U, 4), zero=round(s.at(0), 3), home=[[T("c1"), T("v2")], [T("c2"), T("tunnel")], [T("c3"), T("out")]], orange=[T("v2"), T("c2")])
