"""Build a fully offline Web Audio listening desk from the released performances."""

import base64
import json
from pathlib import Path
import soundfile as sf
import numpy as np

root = Path(__file__).resolve().parents[1]
release = root / "build" / "Listening"
cache = root / "build" / "web"
data = {}
sets = []


def wave(x):
    fps = 440
    peak = np.max(abs(x[: len(x) // fps * fps]).reshape(fps, -1), axis=1)
    return np.rint(255 * (peak / peak.max()) ** 0.69).astype(int).tolist()


def table(
    tab, title, tag, intro, label, blurb, tracks, pick=0, mixer=False, chapters=None
):
    s = dict(
        tab=tab,
        title=title,
        tag=tag,
        intro=intro,
        label=label,
        blurb=blurb,
        tracks=tracks,
        pick=pick,
        mixer=mixer,
        chapters=chapters,
        loop=not mixer,
        wave=[],
    )
    for entry in tracks:
        key = entry[0]
        src = cache / (key + ".mp3")
        data[key] = base64.b64encode(src.read_bytes()).decode("ascii")
        a, r = sf.read(src, dtype="float32")
        s["d"] = min(s.get("d", 1e6), len(a) / r)
        if not mixer:
            s["wave"].append(wave(a))
    if mixer:
        s["wave"] = [
            wave(sf.read(release / "Breakwater" / "mix.wav", dtype="float32")[0])
        ]
    sets.append(s)


table(
    "Breakwater",
    "Breakwater",
    "Session 01  /  113 BPM  /  D major",
    "A harbor at dusk. The guitar comes into focus, the band gathers around it, and the tide returns.",
    "Inside the mix",
    "M mutes a part. S lets you hear one or more parts on their own. Try the high guitar bend in Distance, then bring in Acoustic and Lead.",
    [
        ("guitar", "Acoustic"),
        ("lead", "Lead"),
        ("distance", "Distance"),
        ("bass", "Bass"),
        ("drums", "Drums"),
        ("strings", "Strings"),
        ("bed", "Keys & swells"),
        ("room", "Room & delay"),
        ("reverse", "Reverse"),
    ],
    mixer=True,
    chapters=[
        (0, "Harbor"),
        (8.36, "Guitars"),
        (12.61, "Verse"),
        (25.37, "Band"),
        (33.85, "Lift"),
        (42.37, "Shore"),
    ],
)
table(
    "Four guitars",
    "The same notes",
    "Test 01  /  matched at −20 LUFS",
    "A short phrase with four different attacks. Listen to what happens between the first three notes.",
    "Choose a recording",
    "The sound changes while the phrase keeps playing. Each take loops every six seconds.",
    [
        (
            "Source Electric",
            "Electric",
            "The original bright electric source in isolation.",
        ),
        ("Source Steel", "Steel strings", "More edge on the front of each note."),
        (
            "Source Pick",
            "Nylon with a pick",
            "A firmer attack with the high end rounded off.",
        ),
        (
            "Source Finger",
            "Nylon with fingers",
            "A softer transient and a fuller low middle.",
        ),
    ],
    3,
)
table(
    "Right hand",
    "Across six strings",
    "Test 02  /  matched at −19 LUFS",
    "The same five shapes move from simultaneous notes to two independently played hands and a recorded strumming gesture.",
    "Choose a performance",
    "Switch while the chord rings to hear what the next downstroke changes.",
    [
        (
            "Strum plain",
            "On the grid",
            "Same attack level throughout. All strings arrive together.",
        ),
        (
            "Strum strings",
            "Moving hands",
            "Two takes, individual note lengths and different pick directions.",
        ),
        (
            "Strum natural",
            "Full strum",
            "Recorded hand movement, fret changes and ringing strings.",
        ),
    ],
    2,
)
table(
    "Melody",
    "Passing the note",
    "Test 03  /  matched at −19 LUFS",
    "The first verse of Breakwater, with the accompaniment removed. The open-string take lets notes ring across neighboring strings.",
    "Choose a touch",
    "Try switching between fingers and open strings before a note ends.",
    [
        ("Melody plain", "Plain", "Fixed dynamics for comparison."),
        ("Melody pick", "Light pick", "A firmer edge under the fingertip."),
        ("Melody finger", "Fingers", "Shorter and more intimate."),
        (
            "Melody wood",
            "Open strings",
            "Resonance and overlapping notes in the final arrangement.",
        ),
        (
            "Melody electric",
            "Electric",
            "Clean electric notes, shaped by a dark amp and speaker model.",
        ),
    ],
    3,
)
table(
    "Bass",
    "Under the beat",
    "Test 04  /  matched at −20 LUFS",
    "One four-note gesture on five bass recordings. The shortest take and the longer fingered take serve different arrangements.",
    "Choose a bass",
    "These are dry samples. The full band adds measured attack offsets and mutes, with the bass and kick sharing a single pulse.",
    [
        ("Bass Round", "Big Little", "Short, rounded notes used in the pop groove."),
        ("Bass Yamaha finger", "Yamaha finger", "Strong upper harmonics."),
        ("Bass Yamaha pick", "Yamaha pick", "A harder strike."),
        (
            "Bass Black and Blue",
            "Black & Blue",
            "Fingered notes with longer sustain, used in Breakwater.",
        ),
        ("Bass Fashion", "Fashionbass", "More pronounced string sound."),
    ],
    3,
)
html = (root / "tools" / "deck.html").read_text()
(root / "build" / "Listening room.html").write_text(
    html.replace("__SETS__", json.dumps(sets, ensure_ascii=False)).replace(
        "__AUDIO__", json.dumps(data, separators=(",", ":"))
    )
)
print(len(data), "clips", len(sets), "tabs")
