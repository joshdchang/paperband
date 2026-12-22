"""The same syllable onsets drive the player, LRC, lead sheet, and MIDI."""

import csv
import json
import struct

from soundings.midi import PPQ, _meta, _track

from .chart import BPM, CH, HEAD, MOVES, OUT, SECTIONS, SH, TITLE, Q, at, s
from .words import BOOK, ROWS, verify


def clock(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def entry(word):
    w = word.strip(".,!?-").lower()
    if w.startswith(("thr", "cl", "cr", "bl", "sp", "dr", "st", "sh", "fl", "ch")):
        return 0.068
    if w.startswith(("s", "f", "th", "wh", "h")):
        return 0.052
    if w[0] in "tkpbdg":
        return 0.036
    if w[0] in "mwynrl":
        return 0.029
    return 0.008


def score():
    chart = []
    stress = []
    table = []
    for i, line in enumerate(ROWS):
        ps = line.points()
        group = []
        on = [round(t - min(entry(token), d * 0.33), 4) for t, _, d, _, token in ps]
        for j, ((t, p, d, w, token), a) in enumerate(zip(ps, on)):
            off = round(on[j + 1] if j + 1 < len(ps) else t + d - min(d * 0.15, 0.056), 4)
            assert a <= t < off and off - a > 0.065
            group.append([a, p, round(off - a, 4), token])
            table.append([i + 1, j + 1, token, a, round(t, 4), off, p, w])
        chart.append(group)
        stress.append([j for j, item in enumerate(ps) if item[3] >= 74])
    assert all(a[5] <= b[3] for a, b in zip(table, table[1:]))
    return chart, stress, table


def phrases(chart):
    groups = []

    def group(a, b, title, tip):
        assert a == (groups[-1]["b"] + 1 if groups else 0) and b >= a
        z = chart[b][-1]
        groups.append(
            dict(
                a=a,
                b=b,
                title=title,
                tip=tip,
                start=round(chart[a][0][0] - 0.53, 4),
                stop=round(
                    min(
                        chart[b + 1][0][0] - 0.03 if b + 1 < len(chart) else s.seconds,
                        z[0] + z[2] + (0.92 if b != 75 else 4),
                    ),
                    4,
                ),
            )
        )

    def refrain(i, n):
        suffix = f" · {n}"
        group(
            i,
            i + 1,
            "Tell the crows" + suffix,
            [
                "Let “what did you” tumble out. Plant TELL on the kick. Close the Z of “crows” late, then let “about me” fall.",
                "Keep the question light. A quick breath after “me” gives you room to let the second “crows” hang.",
                "Start over the silence. The band catches up on “crows”. On the repeat, sing “the” higher and take “crows” up one more step.",
            ][n - 1],
        )
        group(
            i + 2,
            i + 4,
            "Two little notes" + suffix,
            "One breath. Land on TWO, WHIS and TEETH. Let “little” go by in a flick of the tongue. Give the two notes of the whistle room to answer.",
        )
        group(
            i + 5,
            i + 5,
            "Down cold" + suffix,
            [
                "Open on “down”, then sing an easy, round “cold”. Close just before the snap.",
                "Come off the D of “cold” cleanly so the bass can take the next two beats.",
                "The answering voices go up while you come down. Hold the low A until just before the snap.",
            ][n - 1],
        )
        group(
            i + 6,
            i + 7,
            ("Face and clothes" if n == 2 else "Hair and coat") + suffix,
            "Each “I” is a pickup. Put the lift on the last word each time. Let the second peak sit a step lower.",
        )
        group(
            i + 8,
            i + 9,
            "Across the road" + suffix,
            "Same timing twice. Let “they” take a little more weight than “I”. Cut the D off as soon as the snare hits.",
        )
        group(
            i + 10,
            i + 12,
            "They know" + suffix,
            "Let “what you” slide past. Take a quick breath after the first “know”. The last “oh” is higher, then the line drops home.",
        )

    group(
        0,
        1,
        "Six fifteen",
        "Come in just ahead of the chord. Put the S out early, lean into TEEN. The higher note comes back on “crows”.",
    )
    group(
        2,
        3,
        "Same time",
        "Shape “turn their heads” like “six fifteen”. Start “at the” early, then stretch TIME into the gap.",
    )
    group(
        4,
        5,
        "One drops a ring",
        "Take a breath after “ring”. Sing “in the” as a pickup. PARK and ME land clearly. Swallow the unstressed endings.",
    )
    group(
        6,
        7,
        "One laughs twice",
        "Let the melody tip up on “twice”. Pull it right back down to say “I know that laugh”.",
    )
    group(
        8,
        9,
        "Count to five",
        "Start both lines on B. The first jumps to F sharp, the second to E. Float those notes in the same breath.",
    )
    group(10, 11, "On the inside", "Stretch “blue”. Sing “on the” as two quick pickups, then lean on IN.")
    group(
        12,
        13,
        "At every window",
        "Take one breath before “there’s”. Sound “every” in two syllables. Spend the rest of your air on SIDE.",
    )
    group(
        14,
        14,
        "Five taps",
        "Two taps, a space, then three. The fifth one drops. Leave the next beat for the drums.",
    )
    refrain(15, 1)
    group(
        28,
        29,
        "Black sun",
        "Start while the first chorus is dying away. A small leap to “sun”, then let “in the” carry you to SYC.",
    )
    group(
        30,
        31,
        "I clap once",
        "CLAP hits first. The handclap is on ONCE. Let it ring for a moment, then sing “look at it” in one quick gesture.",
    )
    group(
        32,
        33,
        "Hand, horse, spiral",
        "Separate “hand” and “horse”. The two syllables of “spiral” tumble down. Breathe before the phrase.",
    )
    group(
        34,
        35,
        "Open mouth",
        "Keep “then it’s the” quick and easy. Let “shape” ring. Make the whole last word out of one vowel, then just touch the TH.",
    )
    group(
        36,
        37,
        "A little late",
        "Same two rising shapes as “I shut my eyes”. Lean on LIT and leave the little ending loose.",
    )
    group(38, 39, "My last name", "Let “say” float, then let “last name” fall back into speaking range.")
    group(
        40,
        41,
        "Above the gate",
        "A good breath before “there’s”. Give HUN, SIT, HEEL and GATE the weight. The little words can almost disappear.",
    )
    group(
        42,
        42,
        "Head cocked",
        "Repeat the two clipped notes twice, then let WAIT fall. The high voice in the gap is the reply.",
    )
    refrain(43, 2)
    group(
        56,
        56,
        "Mouth shut",
        "Come in on the space after the riff. Land on KEEP, then bring your lips together early on “mouth”.",
    )
    group(
        57,
        59,
        "Can you",
        "Raise the second note of each question by another step or leap. Keep the first two short and let the third one out.",
    )
    group(
        60,
        62,
        "Blue",
        "After “tongues”, make the first three blues short and level. The last blue jumps up a fourth to G sharp. Leave the rest empty.",
    )
    refrain(63, 3)
    assert groups[-1]["b"] == len(ROWS) - 1
    for c in groups:
        last = chart[c["b"]][-1]
        assert c["start"] < chart[c["a"]][0][0] and c["stop"] >= last[0] + last[2] - 1e-5
    return groups


def changes(i):
    return [(0, CH[i]), *MOVES.get(i, [])]


def chords():
    lines = [
        TITLE,
        "",
        f"F♯ minor   ·   {BPM} bpm   ·   4/4   ·   beat one at {HEAD:.3f} s",
        "Concert chords. Each group is one bar. Parentheses mark the next chord’s beat within that bar.",
        "The two acoustic hands use capos at frets 2 and 4. The second hand often plays only the high strings.",
        "",
    ]
    for i, (name, seq) in SECTIONS.items():
        lines.append(f"{clock(at(i))}   {name}")
        bars = [
            "  ".join(SH[c][0] + (f" ({1 + u / 4:g})" if u else "") for u, c in changes(j))
            for j in range(i, i + len(seq.split()))
        ]
        for k in range(0, len(bars), 4):
            lines.append("   |  " + "  |  ".join(bars[k : k + 4]) + "  |")
        lines.append("")
    lines += [
        "Concert     Capo 2    Capo 4",
        "Frets from string 6 to 1, relative to each capo. The two hands share some chord tones.",
    ]
    for c, (label, _, a, b) in SH.items():
        if any(c == chord for i in range(len(CH)) for _, chord in changes(i)):
            lines.append(f"{label:<12}{a:<10}{b}")
    return "\n".join(lines) + "\n"


def midi(chart):
    def tick(t):
        return round(t * PPQ / Q)

    conductor = [
        (0, 0, _meta(3, TITLE)),
        (0, 1, b"\xff\x51\x03" + round(Q * 1e6).to_bytes(3, "big")),
        (0, 2, b"\xff\x58\x04\x04\x02\x18\x08"),
        (0, 3, b"\xff\x59\x02\x03\x01"),
    ]
    for bar, (label, _) in SECTIONS.items():
        conductor.append((tick(at(bar)), 4, _meta(6, label)))
    tracks = [conductor] + [
        [(0, 0, _meta(3, name)), (0, 1, bytes([192 + j, program]))]
        for j, (name, program) in enumerate(
            [("Lead and lyrics", 53), ("Capo 2 chords", 25), ("Bass roots", 33)]
        )
    ]

    def event(track, t, end, p, v):
        tracks[track].extend(
            [(tick(t), 3, bytes([143 + track, p, v])), (tick(end), 1, bytes([127 + track, p, 0]))]
        )

    for group, row in zip(chart, ROWS, strict=True):
        for (t, p, d, w), (_, _, _, accent, _) in zip(group, row.points(), strict=True):
            tracks[1].append((tick(t), 2, _meta(5, w)))
            event(1, t, t + d, p, 41 + int(accent * 0.54))
    for i, c in enumerate(CH):
        event(3, at(i), at(i + 1), SH[c][1], 67)
        voicings = changes(i) + [(16, None)]
        for (u, k), (z, _) in zip(voicings, voicings[1:]):
            pitches = {n + int(f) for n, f in zip([42, 47, 52, 57, 61, 66], SH[k][2]) if f != "x"}
            for p in pitches:
                event(2, at(i, u / 4), at(i, z / 4), p, 54 if not u else 47)
    return struct.pack(">4sIHHH", b"MThd", 6, 1, len(tracks), PPQ) + b"".join(
        _track(track, tick(s.seconds)) for track in tracks
    )


def save():
    verify()
    OUT.mkdir(exist_ok=True, parents=True)
    chart, stress, table = score()
    groups = phrases(chart)
    lyrics = [TITLE]
    lrc = ["[ti:" + TITLE + "]", "[ar:Soundings]"]
    names = ["Verse 1", "Lift", "Chorus", "Verse 2", "Lift", "Chorus", "Bridge", "Last chorus"]
    i = 0
    for (_, section), name in zip(BOOK, names, strict=True):
        lyrics.extend(["", name, ""])
        for j, r in enumerate(section):
            if (
                (len(section) == 13 and j in (2, 6, 10))
                or (len(section) == 8 and j == 4)
                or (len(section) == 7 and j == 4)
            ):
                lyrics.append("")
            txt = r.display()
            lyrics.append(txt)
            u = round(chart[i][0][0] * 100)
            lrc.append(f"[{u // 6000:02d}:{u // 100 % 60:02d}.{u % 100:02d}]" + txt)
            i += 1
    notes = [
        TITLE,
        "",
        "F♯3 to G♯4. Move the whole tune by an octave if useful.",
        "Uppercase marks a place to put weight. A slash separates lines. Use the vowel as the pitch target.",
        "The guide is wordless. These consonant leads and breath points are suggestions for singing the words.",
    ]
    for item in groups:
        lines = []
        for j in range(item["a"], item["b"] + 1):
            lines.append(
                " ".join(
                    c[3].upper() if k in stress[j] else c[3].lower() for k, c in enumerate(chart[j])
                ).replace("- ", "")
            )
        notes += ["", clock(chart[item["a"]][0][0]) + "   " + item["title"], " / ".join(lines), item["tip"]]
    for path, words in [("Singing-notes.txt", notes), ("Lyrics.txt", lyrics), ("Lyrics.lrc", lrc)]:
        (OUT / path).write_text("\n".join(words) + "\n")
    (OUT / "Chords.txt").write_text(chords())
    (OUT / "Score.json").write_text(json.dumps(chart, ensure_ascii=False, indent=1) + "\n")
    (OUT / "Melody-and-chords.mid").write_bytes(midi(chart))
    with (OUT / "Syllables.csv").open("w", newline="") as f:
        csv.writer(f).writerows(
            [["line", "note", "text", "entry_s", "vowel_s", "release_s", "midi", "weight"], *table]
        )
    print(len(groups), "practice groups")
    print([(j, c["title"]) for j, c in enumerate(groups) if c["a"] in (15, 17, 28, 30, 56, 63)])


if __name__ == "__main__":
    save()
