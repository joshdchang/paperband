"""Stereo and stripped prints, DAW tracks and an offline player for Slow Down."""

import json
import sys
import zipfile
import io
from pathlib import Path
import numpy as np
import soundfile as sf
from soundings.dsp import db, band, spread, room, put
from tools.tide.model import fx, bell, shelf, comp, level
from tools.benchmarks.publish import mp3, url, CREDIT, DEST
from .record import blank, master, DIR, SR, N, at, ROWS, TEXT
from .score import bars, tempi
from .guitar import plan
from .steel import radiation

OUT = DEST / "Slow-Down"
TRACKS = [
    "Open D",
    "Second guitar",
    "Bass",
    "Foot",
    "Surface",
    "Guitar room",
    "Bent strings",
    "Underneath",
    "Singer",
    "Reflection",
    "Doubles",
    "High part",
    "Vocal room",
]


def stems():
    def load(name):
        return np.load(DIR / ("mix-" + name + ".npy")).astype("f")

    tr = {k: load(k) for k in TRACKS}
    tr["Foot"] = fx(
        tr["Foot"], bell(1825, -2.54), shelf(3150, -3.1), comp(-20.5, 2.65, 3.25, 128)
    ) * db(-1.83)
    tr["Bass"] = band(tr["Bass"], 30, 4760) * db(0.18)
    tr["Surface"] *= db(-1.1)
    tr["Guitar room"] *= db(2.13)
    tr["Open D"] = fx(
        tr["Open D"], bell(202, -0.29), bell(316, -0.52), shelf(4180, -1.4)
    )
    warm = fx(spread(tr["Open D"], 0.85), bell(142, 1.18), shelf(2510, -1.71))
    i, j = round(SR * at(30)), round(SR * at(36))
    tr["Open D"][:i] = warm[:i]
    tr["Open D"][i:j] += (warm[i:j] - tr["Open D"][i:j]) * np.linspace(
        1, 0, j - i, dtype="f"
    )[:, None]
    tr["Open D"] = radiation(tr["Open D"], plan()[0])
    tr["Singer"] = fx(
        tr["Singer"],
        bell(1064, -1.56),
        bell(462, 0.59),
        shelf(5122, -0.92),
        comp(-19, 1.47, 21, 106),
    )
    tr["Singer"] *= db(0.58)
    tr["Reflection"] *= db(-0.63)
    tr["Doubles"] *= db(1.41)
    tr["High part"] *= db(2.14)
    tr["Underneath"] *= db(-1.27)
    tr["Bent strings"] *= db(-0.61)
    tr["Vocal room"] *= db(0.44)
    # Move the lead off the last syllable as the high voices take over.
    for i in [3, 4, 5, 6, 15, 16, 17, 18, 27, 28, 29, 30]:
        n = ROWS[i][-1]
        a = round(at(n.q) * SR)
        b = round((at(n.end) + 0.14) * SR)
        t = np.linspace(0, 1, b - a, dtype="f")
        tr["Singer"][a:b] *= np.interp(
            t, [0, 0.16, 0.57, 0.85, 1], [1, 0.95, 0.77, 0.87, 1]
        )[:, None]
        tr["High part"][a:b] *= np.interp(
            t, [0, 0.17, 0.39, 0.73, 1], [1, 1.22, 1.32, 1.25, 1]
        )[:, None]
    # An intimate echo only on the ambiguous ends of the open-tuned chords.
    outer = blank()
    for i in [1, 2, 3, 6, 7, 9, 14, 15, 18, 19, 21, 25, 27, 30, 31, 33, 34]:
        r = ROWS[i]
        st = at(r[-1].q)
        after = at(r[-1].end)
        z = blank()[: round(4.99 * SR)].copy()
        w = tr["Singer"][round((st - 0.064) * SR) : round(after * SR)].copy()
        w *= np.minimum(np.linspace(0, 5, len(w)), np.linspace(3, 0, len(w))).clip(
            0, 1
        )[:, None]
        put(z, band(w, 265, 3460), 0.2)
        tail = room(z, 3.75, 1.71, 4340)
        put(outer, tail, st - 0.14, -6.4 if i in (7, 9, 19, 21, 31, 33) else -9.37)
    tr["Vocal room"] += outer
    return tr


def mixdown(tr):
    band = sum(tr[k] for k in TRACKS[:8])
    vox = sum(tr[k] for k in TRACKS[8:])
    close = (
        tr["Open D"]
        + tr["Second guitar"] * 0.56
        + tr["Guitar room"] * 0.77
        + tr["Singer"]
        + 0.55 * tr["Reflection"]
        + 0.64 * tr["Vocal room"]
        + tr["High part"] * 0.51
        + tr["Doubles"] * 0.44
    )
    return [("Slow-Down", band + vox), ("Guitars-and-voice", close), ("Band", band)]


def run(pack=False):
    OUT.mkdir(parents=True, exist_ok=True)
    tr = stems()
    for name, x in mixdown(tr):
        y = master(x, -15.38 if name == "Slow-Down" else -16.52)
        sf.write(OUT / (name + ".flac"), y, SR, subtype="PCM_24")
        mp3(
            OUT / (name + ".mp3"),
            y,
            name.replace("-", " "),
            CREDIT if name != "Band" else "Modeled instruments. Soundings.",
            320,
        )
        print(name, round(level(y), 1), round(float(abs(y).max()), 3), flush=True)
    if pack:
        archive(tr)
        player()


def archive(tr):
    gain = 0.84 / max(
        0.84, np.max(abs(sum(tr.values()))), *(np.max(abs(y)) for y in tr.values())
    )
    with zipfile.ZipFile(OUT / "Slow-Down-Session.zip", "w") as z:
        for i, (name, y) in enumerate(tr.items()):
            f = io.BytesIO()
            sf.write(f, y * gain, SR, format="FLAC", subtype="PCM_24")
            z.writestr(f"{i + 1:02} {name}.flac", f.getvalue())
        z.writestr(
            "Note.txt",
            f"""Slow Down
Start all tracks together from zero, 48 kHz stereo 24-bit. First downbeat at 0.285 s.
Leave automatic time stretching off. The click follows the tempo map.
The guitar is tuned D A D G A D. All parts are printed before the stereo bus.
Shared gain on all tracks is {gain:.6f}. Use unity faders, stereo pan center.
Tracks 01 to 08 are instruments. Mute tracks 09 to 13 to sing over them.
All five vocal channels use the TIGER DS v106 singing voice by tigermeat / neutrogic.
Private noncommercial test. No recorded vocal or reference samples used in this original.
""",
        )
        z.writestr("Chart.json", json.dumps(chart(), indent=2))
        z.writestr("Lyrics.txt", words())
        from .midi import midi

        z.writestr("Slow-Down.mid", midi())


def chart():
    return dict(
        tempo=[
            dict(start=at(i * 4), bpm=p, chord=b.name)
            for i, (b, p) in enumerate(zip(bars, tempi))
        ],
        lines=[
            dict(
                text=text,
                start=at(row[0].q),
                end=at(row[-1].end),
                notes=[
                    dict(word=n.word, begin=at(n.q), end=at(n.end), pitch=n.pitch)
                    for n in row
                ],
            )
            for text, row in zip(TEXT, ROWS)
        ],
    )


def words():
    headings = {
        0: "Verse",
        3: "Refrain",
        7: "",
        11: "Verse",
        15: "Refrain",
        19: "",
        23: "Bridge",
        27: "Refrain",
        31: "",
        34: "Coda",
    }
    lines = ["SLOW DOWN", ""]
    for i, line in enumerate(TEXT):
        if i in headings and headings[i]:
            lines += ["", headings[i], ""]
        if line not in ["Ooh", "Oh"]:
            lines.append(line)
    return "\n".join(lines) + "\n"


def player():
    mixes = [
        dict(name=label, audio=url(OUT / (name + ".mp3")))
        for label, name in [
            ("Full song", "Slow-Down"),
            ("Band only", "Band"),
            ("Guitar + voice", "Guitars-and-voice"),
        ]
    ]
    sections = [
        {"name": label, "start": max(0, at(b * 4) - 0.28 if b else 0)}
        for b, label in [
            (0, "Intro"),
            (2, "Verse"),
            (8, "Hook"),
            (16, "Turn"),
            (20, "Verse II"),
            (28, "Hook II"),
            (36, "Turn II"),
            (40, "Bridge"),
            (48, "Final hook"),
            (56, "Outro"),
        ]
    ]
    lines = chart()["lines"]
    payload = {
        "title": "Slow Down",
        "duration": N / SR,
        "mixes": mixes,
        "sections": sections,
        "lines": lines,
    }
    html = (Path(__file__).parents[1] / "shortcut" / "room.html").read_text()
    html = (
        html.replace("Shortcut · Soundings", "Slow Down · Soundings")
        .replace(">Shortcut<", ">Slow Down<")
        .replace("/i know a shortcut/i", "/every time i pass/i")
    )
    html = html.replace(
        "Select a line to hear it.",
        "Select a line to hear it. TIGER DS by tigermeat · Private demo.",
    )
    text = html.replace(
        "__SHORTCUT__",
        json.dumps(payload, separators=(",", ":")).replace("<", "\\u003c"),
    )
    (OUT / "Listen.html").write_text(text)
    (OUT / "Lyrics.txt").write_text(words())


if __name__ == "__main__":
    run("--session" in sys.argv)
