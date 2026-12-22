"""A self-contained, local WAV recorder with word cues and playback in four keys."""

import base64
import json
from pathlib import Path
from soundings import score, SR
from soundings.export import attribution
from soundings.midi import PPQ, _meta, _track
import struct
from .line import KEYS, OUT, chart, song, flat, BPM


def identity():
    s = chart()
    at = score.clock(s)
    length = round(SR * (at(256) + s["tail"])) / SR
    data = []
    for section in song():
        for line in section["lines"]:
            syllables = []
            for beat, note, duration, word in line["notes"]:
                syllables.append(
                    [round(at(beat), 4), round(at(beat + duration), 4), word, note]
                )
            data.append(
                dict(
                    section=section["label"],
                    words=line["words"],
                    notes=syllables,
                    first=syllables[0][0],
                    end=syllables[-1][1],
                )
            )
    parts = []

    def part(name, a, b, note, whole=False):
        t = data[a]["first"]
        parts.append(
            dict(
                name=name,
                a=a,
                b=b,
                start=0 if whole else round(t - 4 * 60 / BPM - 0.16, 4),
                end=length
                if whole or b == len(data)
                else round(data[b - 1]["end"] + 0.45, 4),
                note=note,
            )
        )

    part(
        "First two lines",
        6,
        8,
        "Hum along once. Try the words on the second pass. If “call” feels high, move one key to the left.",
    )
    part(
        "First chorus",
        6,
        10,
        "Breathe after “in” and “late”. Let “blue” open up. Ease back on “name”.",
    )
    part(
        "Verse 1",
        0,
        6,
        "Start close to speaking. If “frame” disappears at the bottom, try the key to the right.",
    )
    part(
        "Verse 2",
        10,
        15,
        "Sing to one person. Let “painted out my height” catch you a little by surprise.",
    )
    part(
        "Second chorus",
        15,
        19,
        "Give “hear” a little more weight. Save the widest sound for the last chorus.",
    )
    part(
        "Bridge",
        19,
        22,
        "Take your time on “older now”. Get a full breath after “tape” and connect the last two lines.",
    )
    part(
        "Last chorus",
        22,
        len(data),
        "Start lightly over the gap. Let the band carry “call”. The last “Call me in” is almost spoken.",
    )
    part(
        "Whole song",
        0,
        len(data),
        "Four taps cue your first entrance. The piano follows the words. Use the slider to fade it out when you’re ready.",
        True,
    )
    assert (
        len(data) == 27
        and data[6]["words"] == data[22]["words"]
        and data[19]["section"] == "Bridge"
    )
    return dict(
        lyrics=data,
        sections=parts,
        keys=[k for k, _ in KEYS],
        bpm=BPM,
        seconds=length,
        credits=attribution(s)
        + " Opening strum by deadrobotmusic, CC0. https://freesound.org/s/610011/",
    )


def midi():
    at = score.clock(chart())
    # Use performance times so the DAW import works on a fixed 106 BPM clock.
    tempo = round(60e6 / BPM)

    def ticks(beat):
        return round(1e6 * at(beat) * PPQ / tempo)

    conductor = [
        (0, 0, _meta(3, "Call Me In")),
        (0, 1, b"\xff\x51\x03" + tempo.to_bytes(3, "big")),
        (0, 2, b"\xff\x58\x04\x04\x02\x18\x08"),
    ]
    events = [(0, 0, _meta(3, "Vocal melody in D")), (0, 1, bytes([192, 0]))]
    for sec in song():
        conductor.append((ticks(flat([sec])[0][0]), 2, _meta(6, sec["label"])))
        for line in sec["lines"]:
            for j, (q, p, d, w) in enumerate(line["notes"]):
                a, b = ticks(q), ticks(q + d)
                events += [
                    (
                        a,
                        2,
                        _meta(
                            5,
                            ("\r" if j == 0 else "")
                            + w.replace("-", "")
                            + ("" if w.endswith("-") else " "),
                        ),
                    ),
                    (a, 3, bytes([144, p, 83 if d > 0.85 else 72])),
                    (b, 1, bytes([128, p, 0])),
                ]
    length = round(1e6 * identity()["seconds"] * PPQ / tempo)
    data = (
        b"MThd"
        + struct.pack(">IHHH", 6, 1, 2, PPQ)
        + _track(conductor, length)
        + _track(events, length)
    )
    (OUT / "Call-Me-In-Melody.mid").write_bytes(data)


def page():
    data = identity()
    (OUT / "Call-Me-In-Cues.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2)
    )
    src = Path(__file__).with_name("sing.html").read_text()
    tracks = [
        [
            base64.b64encode((OUT / f"room/{role}{i}.mp3").read_bytes()).decode()
            for role in ("band", "line")
        ]
        for i in range(len(KEYS))
    ]
    doc = src.replace("__SONG__", json.dumps(data, ensure_ascii=False)).replace(
        "__TRACKS__", json.dumps(tracks)
    )
    (OUT / "Call-Me-In.html").write_text(doc)


if __name__ == "__main__":
    midi()
    page()
