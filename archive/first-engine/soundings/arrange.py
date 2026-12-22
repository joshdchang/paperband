"""Build a short two-section score from a chord loop, then pass it to the writer."""

import random
from .score import chord, normalize, note
from .write import complete, SCALES


def arrange(
    chords,
    tonic,
    bpm,
    feel,
    seed,
    *,
    capo=0,
    scale="major",
    title="New take",
    lead=None,
):
    if len(chords) not in (4, 8):
        raise ValueError("Provide four or eight chord shapes")
    if scale not in SCALES:
        raise ValueError("Unknown scale")
    origin = note(tonic + "4")
    if origin > 70:
        origin -= 12
    rng = random.Random(seed)
    # The hook uses the same contour three times. The upper answer comes back lower.
    top = (
        rng.choice(("arc", "tide", "wake"))
        if feel == "folk"
        else rng.choice(("skip", "cross", "wake"))
    )
    first = rng.choice(
        ["air", "lamp", "cross"] if feel == "folk" else ["tide", "cross", "skip"]
    )
    a, b, c = [origin + d for d in [0, 4, 6]]
    lyrics = [
        (0, first, a, "a"),
        (2, "answer", b, None),
        (4, first, a, "a"),
        (6, "air", b, None),
        (8, top, c, "b"),
        (10, "lamp", b, None),
        (12, top, c, "b"),
        (14, "answer", b, None),
    ]
    acts = [
        ("verse", "hush", "pulse", 0.44),
        ("verse", "hush", "pulse", 0.53),
        ("verse", "hush", "pocket", 0.56),
        ("verse", "flow", "pocket", 0.66),
        ("turn", "hush", "pulse", 0.64),
        ("turn", "flow", "pulse", 0.68),
        ("turn", "flow", "pocket", 0.75),
        ("turn", "stop", "break", 0.68),
        ("refrain", "drive", "lift", 0.95),
        ("refrain", "flow", "pocket", 0.80),
        ("refrain", "flow", "pocket", 0.80),
        ("refrain", "drive", "pocket", 0.85),
        ("second", "drive", "lift", 0.96),
        ("second", "flow", "lift", 0.93),
        ("second", "flow", "pocket", 0.79),
        ("second", "hush", "bass", 0.59),
        ("close", "ring", "end", 0.45),
    ]
    bars = []
    for i, (section, pat, g, vel) in enumerate(acts):
        name = chords[i % len(chords)]
        chord(name, capo)
        bars.append(
            dict(chord=name, section=section, pattern=pat, groove=g, energy=vel)
        )
    song = dict(
        title=title,
        feel=feel,
        seed=seed,
        bpm=bpm,
        bars=bars,
        capo=capo,
        tail=2.5,
        lead=lead or ("wood" if feel == "folk" else "piano"),
        swells=[16, 32, 48],
        mix={
            "lead": -2.65,
            "guitar": 0.14 if feel == "folk" else -2.51,
            "drums": -2.0,
            "bass": -0.9,
            "room": -1.1,
        },
        write=dict(
            tonic=tonic,
            scale=scale,
            range=[max(50, a - 7), min(79, a + 12)],
            phrases=[
                dict(bar=bar, shape=form, center=center, recall=tag)
                for bar, form, center, tag in lyrics
            ],
        ),
    )
    # Resolve the last note to the nearest eligible member of the initial shape.
    # Its actual pitch accounts for inversions and capo.
    pcs = {p % 12 for p in chord(chords[0], capo)["voicing"] if p != -1}
    final = min((p for p in range(54, 75) if p % 12 in pcs), key=lambda p: abs(p - a))
    song["write"]["cells"] = {"hold": [[0.06, 3.8, 0, 0]]}
    song["write"]["phrases"].append(
        dict(bar=16, shape="hold", center=final, pin={"0": final})
    )
    normalize(complete(song))
    return song
