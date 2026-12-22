"""Make the offline sing-back exercise and a MIDI guide with lyric events."""

from pathlib import Path
import base64
import json
import struct
import numpy as np
from soundings.midi import PPQ, _meta, _track
from .lines import vocals, cues
from .model import OUT, at, SR, N, limit, level, db
from .render import audio, DEST


def midi():
    t = round(60e6 / 106)

    def tick(q):
        return round(1e6 * at(q) * PPQ / t)

    conductor = [
        (0, 0, _meta(3, "All the Birds Go White")),
        (0, 1, b"\xff\x51\x03" + t.to_bytes(3, "big")),
        (0, 2, b"\xff\x58\x04\x04\x02\x18\x08"),
    ]
    v = [(0, 0, _meta(3, "Melody in F")), (0, 1, bytes([192, 0]))]
    for sec in vocals():
        conductor.append(
            (tick(sec["lines"][0]["notes"][0][0]), 2, _meta(6, sec["label"]))
        )
        for line in sec["lines"]:
            for j, (q, p, d, w) in enumerate(line["notes"]):
                text = (
                    ("\r" if j == 0 else "")
                    + w.replace("-", "")
                    + ("" if w.endswith("-") else " ")
                )
                v.extend(
                    [
                        (tick(q), 2, _meta(5, text)),
                        (tick(q), 3, bytes([144, p, 82 if d > 0.72 else 69])),
                        (tick(q + d), 1, bytes([128, p, 0])),
                    ]
                )
    end = round(N * 1e6 / SR * PPQ / t)
    raw = (
        b"MThd"
        + struct.pack(">IHHH", 6, 1, 2, PPQ)
        + _track(conductor, end)
        + _track(v, end)
    )
    (OUT / "studio/Melody.mid").write_bytes(raw)


def data():
    lines = cues()
    parts = []

    def add(name, a, b, tip):
        start = lines[a]["notes"][0][0] - 0.095
        end = lines[b - 1]["notes"][-1][1] + 0.36
        if b < len(lines):
            end = min(end, lines[b]["notes"][0][0] - 0.012)
        parts.append(dict(name=name, a=a, b=b, start=start, end=end, tip=tip))

    add(
        "Hook",
        7,
        10,
        "Let “move” hang. Come back in lightly on “and all the”, then let “birds” open up.",
    )
    add(
        "First turn",
        10,
        11,
        "Let “I never see” tumble out together. Ease off on “turn”.",
    )
    add(
        "The room",
        11,
        16,
        "Give the first “little” a quick catch. Stretch the next one into “while”.",
    )
    add(
        "Window",
        0,
        2,
        "Keep it close to speech. There’s a beat to yourself before “You get your shoulder”.",
    )
    add(
        "Low tide",
        2,
        5,
        "Sing through “walking his bike”. Let the vowel of “sea” fade instead of cutting it short.",
    )
    add(
        "Through glass",
        5,
        7,
        "Leave the full gap between “breathe” and “on the glass”.",
    )
    add(
        "Downstairs",
        16,
        19,
        "Make it sound like you stopped talking to listen at the end of the line.",
    )
    add(
        "Your turn",
        19,
        22,
        "Give “that” a light landing. Take a real breath before starting the next line.",
    )
    add("Ferry", 31, 35, "Speak the first pass in rhythm. Lean on “school” and “pool”.")
    add(
        "An inch and a half",
        35,
        38,
        "Sing the little climbing phrase twice. Let the second “half” lead straight into “the window opens”.",
    )
    add(
        "Bridge",
        31,
        38,
        "Try the two shorter bridge phrases first. On the way through, sneak a breath after “houses”.",
    )
    add("Coda", 47, 48, "This last “once” lands higher. Let it float.")
    for label, start in [
        ("First chorus", 7),
        ("Second chorus", 22),
        ("Final chorus", 38),
    ]:
        add(
            label,
            start,
            start + 9,
            "Let the two “You move” phrases feel related. Leave a little air after each one.",
        )
    return dict(rows=lines, parts=parts, keys=["F"])


def build():
    g = np.load(OUT / "cue.npy")
    f = audio(OUT, "Practice-line", limit(g * db(-18.11 - level(g)), -2.2), 96)
    html = Path(__file__).with_name("rehearsal.html").read_text()
    html = html.replace("__SCORE__", json.dumps(data(), ensure_ascii=False)).replace(
        "__CUE__", base64.b64encode(f.read_bytes()).decode("ascii")
    )
    (DEST / "Sing.html").write_text(html)
    midi()


if __name__ == "__main__":
    build()
