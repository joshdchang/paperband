"""The rehearsal score. A vowel has a target, a consonant has a run-up.
Keep time referenced to the first sample, including the short lead-in."""

import csv
import json
import struct

from soundings.midi import PPQ, _meta, _track

from .chart import (
    CHORDS,
    MOVES,
    OUT,
    SECONDS,
    SECTIONS,
    SHAPE,
    SONG,
    Q,
    at,
    frets,
    grip,
)
from .topline import LYRICS, TIDE, L, check, text

FIRST = [
    L(27, "", [3.41, 3.94, 5, 5.6, 6.55, 7.51], [57, 62, 66, 64, 62], [55, 80, 91, 59, 79], 0.8),
    L(29, "", [-0.19, 0.54, 2.06], [59, 57], [79, 64], 0.71),
]
CUES = LYRICS[:19] + FIRST + LYRICS[19:38] + TIDE + LYRICS[38:]
SECTS = {
    0: "Verse 1",
    8: "On break",
    11: "Chorus 1",
    19: "Oh, first answer",
    21: "Verse 2",
    29: "The map",
    32: "Chorus 2",
    40: "Oh, second answer",
    42: "Bridge",
    49: "Last chorus",
    57: "One more",
    59: "Coda",
}
# (last row of a breath group, short cue, one singing direction)
PRACTICE = [
    (
        1,
        "You clear the pool",
        "Come in on the “and” before the downbeat. Let POOL narrow to the L only as you start “with.”",
    ),
    (
        3,
        "A beach ball turns",
        "Make “a” almost weightless. Let TURNS carry you over the bar. Come down easily on END.",
    ),
    (
        5,
        "On the windowsill",
        "Put the top note on WHIS. Join “tle on the” in one quiet motion. Give SILL its full length.",
    ),
    (
        7,
        "Back to thirty",
        "Sing it like you’re saying it in one breath. Touch the top of TI-mer, drop to BACK, then lean on THIR.",
    ),
    (8, "It takes a storm", "Open a little on each step up. Save the R and M in STORM until the very end."),
    (
        10,
        "On break together",
        "Slip “to get us” into BOTH. Open again on BREAK and let “er” be the release. Leave the space after it empty.",
    ),
    (
        12,
        "Come on, thunder",
        "Start “come on” low, one beat early. Aim the vowel in THUN right at the kick. Let “der” fall away, then lean into THROUGH.",
    ),
    (
        14,
        "Half an hour",
        "Let “buy me” fall. Give each HALF a clean H. Keep HOUR to one long vowel, and let the second one climb before WITH YOU.",
    ),
    (
        16,
        "Every kid in town",
        "Two syllables in “every.” Sit on TOWN. Take a short breath before “wants” and open OUT only at the end.",
    ),
    (
        18,
        "Don’t let me down",
        "The second THUN is a higher note. Stay easy up there, fall to “der,” then let the soft “me” run straight into DOWN.",
    ),
    (
        20,
        "First ohs",
        "One rounded vowel per line. Start by following the high guitar. Five notes up and back, then a much quieter two-note answer. Each dot is another pitch.",
    ),
    (
        22,
        "A map",
        "Take “on the” as a pickup. Land on BACK, let the whole line fall, then jump back up on DRAW.",
    ),
    (
        24,
        "In the fall",
        "Keep “you’re off to” conversational. Let the breath open up on FALL. There’s a guitar answer after you.",
    ),
    (
        26,
        "The county line",
        "Give FAR room to ring. On the next breath keep “as the” small and head straight for COUN.",
    ),
    (
        28,
        "Off the edge",
        "Connect “when the” to PEN. Lift OFF, release, then set “the edge” down very gently.",
    ),
    (
        29,
        "So I lay my hand",
        "The first two words lean forward. Grow into HAND, hold the vowel, and touch the D at the last moment.",
    ),
    (
        31,
        "You keep drawing",
        "Come off CARD early. Climb from E on KEEP to G sharp on DRAW, then float back down to E.",
    ),
    (
        33,
        "Thunder returns",
        "Keep “come on” in speaking voice. Match the length of the first THUN, then sing THROUGH into the guitar answer.",
    ),
    (
        35,
        "Half an hour again",
        "The second HALF comes a little later here. Try the two halves on one breath. Let HOUR carry the upper note.",
    ),
    (
        37,
        "The sun",
        "Now SUN climbs as high as TOWN. Let “to come” relax before OUT comes back to the same pitch.",
    ),
    (
        39,
        "Down into the ohs",
        "Release DOWN a little sooner this time. The next pickup belongs to the answering voices.",
    ),
    (
        41,
        "The big ohs",
        "Let the lower voices hold the middle. Take the high part in two breaths. Keep one open vowel on each line and let it round as it falls.",
    ),
    (
        43,
        "A minute to go",
        "Take your volume right down. Speak the rhythm of the first sentence. Breathe, then suspend RAIN over the guitar.",
    ),
    (45, "The high dive", "Let THROWS crest above HIGH DIVE. Sing “a shadow again” in one smooth descent."),
    (
        46,
        "Did you hear that?",
        "“You say” is an aside. Give the question its own lift, with the highest note on HEAR.",
    ),
    (47, "I did", "Leave a beat of air. Answer in a lower voice, with DID on C natural. Stop the D cleanly."),
    (
        48,
        "I didn’t hear a thing",
        "Link “didn’t” in two light notes. Hold HEAR, toss off “a,” and finish THING on the hum. Wait for the pickup.",
    ),
    (
        50,
        "The last return",
        "Leave the first “come on” quiet. Take a quick breath, then open THROUGH without pushing it.",
    ),
    (
        52,
        "Half an hour with you",
        "The second HALF starts higher. Let HOUR reach A, then float down to YOU as the guitars open.",
    ),
    (
        54,
        "Every kid",
        "Aim for the wide vowel on TOWN. Take the breath before “wants,” and land SUN on the next downbeat.",
    ),
    (
        56,
        "Don’t let me down again",
        "Let the answer carry. This time “don’t let me” steps down and DOWN turns back up.",
    ),
    (
        58,
        "One more",
        "Use a lighter register on the B in THUN. Let the long THROUGH taper. Breathe before the last, quiet line.",
    ),
    (
        60,
        "I kept that hand",
        "Sing close and low again. Hold HAND until you have just enough time for a small breath. Make “out of the water” one gesture.",
    ),
    (
        61,
        "All afternoon",
        "Be patient on ALL. Let AF lift, let “ter” settle, and leave the N in NOON to resonate as long as the last chord.",
    ),
]


def runup(s):
    s = s.lower().strip("“”.,?!-")
    if not s:
        return 0.012
    if s in (
        "storm",
        "through",
        "clear",
        "school",
        "break",
        "throws",
        "thir",
        "thun",
        "draw",
        "sing",
        "sin",
        "shadow",
        "shal",
        "shad",
        "whis",
    ):
        return 0.076
    if s[0] in "fhsvw" or s.startswith("th"):
        return 0.053
    if s[0] in "aeiou":
        return 0.009
    if s in ("the", "a", "to", "me", "my", "on", "us"):
        return 0.024
    return 0.037


def score():
    chart = []
    ledger = []
    stress = []
    start = 0
    for i, r in enumerate(CUES):
        group = r.group()
        g = []
        push = []
        for j, (t, p, d, s) in enumerate(group):
            if r.lean[j] >= 74:
                push.append(j)
            head = max(start, t - runup(s))
            end = t + d - min(0.084, d * 0.13) if j == len(group) - 1 else t + d - runup(group[j + 1][3])
            assert end > t and end - head > 0.113 and head >= start - 0.001, (i, j, s)
            cue = s or ("Oh" if j == 0 else "·")
            g.append([round(head, 5), p, round(end - head, 5), cue])
            ledger.append([i + 1, j + 1, cue, round(head, 4), round(t, 4), round(end, 4), p, r.lean[j]])
            start = end
        chart.append(g)
        stress.append(push)
    phrases = []
    a = 0
    for b, title, tip in PRACTICE:
        end = chart[b][-1]
        stop = end[0] + end[2]
        extra = 1.49 if b == 61 else min(0.53, max(0.04, chart[b + 1][0][0] - stop - 0.066))
        phrases.append(
            dict(
                a=a,
                b=b,
                start=round(chart[a][0][0] - 0.645, 4),
                stop=round(stop + extra, 4),
                title=title,
                tip=tip,
            )
        )
        a = b + 1
    assert a == len(CUES)
    return chart, stress, phrases, ledger


def stamp(t, ms=False):
    s = round(t * 100) if ms else int(t) * 100
    return f"{s // 6000:02d}:{s % 6000 // 100:02d}" + (f".{s % 100:02d}" if ms else "")


def instrument(c, mode):
    return SHAPE[c][mode]


def chords():
    lines = [
        SONG,
        "D major   /   4/4   /   104 bpm",
        "First downbeat at 0.320 s. One bar per line.",
        "Read the first symbol on beat 1. Later changes show the beat, then the chord.",
        "Count each beat as 1 e + a. The plus falls halfway through the beat.",
        "",
    ]
    for i, c in enumerate(CHORDS):
        if i in SECTIONS:
            lines += ["", SECTIONS[i][0].upper()]
        changes = "    ".join(
            f"{1 + u // 4}{['', 'e', '+', 'a'][u % 4]} {instrument(k, 0)}" for u, k in MOVES.get(i, [])
        )
        lines.append(f"{stamp(at(i))}  {i + 1:2}    {instrument(c, 0):12} {changes}".rstrip())
    lines += [
        "",
        "Voicings from low to high. X mutes a string.",
        "Low guitar in drop D. High guitar in standard tuning with capo 2.",
        "Numbers are relative to the capo. The picked figure also uses passing notes.",
        "",
        "Concert       Drop D       Capo 2",
    ]
    used = set(CHORDS) | {k for pairs in MOVES.values() for _, k in pairs}
    for name, low, high, _ in sorted(SHAPE[k] for k in used):
        lines.append(f"{name:12}  {low:11}  {high}")
    (OUT / "Chords.txt").write_text("\n".join(lines) + "\n")


def midi(chart):
    def tick(t):
        return round(t * PPQ / Q)

    head = [
        (0, 0, _meta(3, SONG)),
        (0, 1, b"\xff\x51\x03" + round(Q * 1e6).to_bytes(3, "big")),
        (0, 2, b"\xff\x58\x04\x04\x02\x18\x08"),
        (0, 3, b"\xff\x59\x02\x02\x00"),
    ]
    for bar, (label, _) in SECTIONS.items():
        head.append((tick(at(bar)), 4, _meta(6, label)))
    tracks = [head] + [
        [(0, 0, _meta(3, name)), (0, 1, bytes([192 + j, patch]))]
        for j, (name, patch) in enumerate(
            [("Lead and lyrics", 53), ("Wordless melody", 54), ("Drop D chords", 25), ("Bass roots", 33)]
        )
    ]

    def onoff(k, t, end, p, v):
        a, b = tick(t), tick(end)
        tracks[k].extend([(a, 3, bytes([143 + k, p, v])), (b, 1, bytes([127 + k, p, 0]))])

    for row, r in zip(chart, CUES, strict=True):
        k = 1 if r.words else 2
        for (t, p, d, s), accent in zip(row, r.lean, strict=True):
            tracks[k].append((tick(t), 2, _meta(5, s)))
            onoff(k, t, t + d, p, 46 + int(0.46 * accent))
    for i, c in enumerate(CHORDS):
        onoff(4, at(i), at(i + 1), SHAPE[c][3], 62)
        changes = grip(i) + [(16, None)]
        for (u, s), (z, _) in zip(changes, changes[1:]):
            for p in set(frets(s)) - {None}:
                onoff(3, at(i, u / 4), at(i, z / 4), p, 60 if u == 0 else 46)
    data = struct.pack(">4sIHHH", b"MThd", 6, 1, len(tracks), PPQ) + b"".join(
        _track(t, tick(SECONDS)) for t in tracks
    )
    (OUT / "Melody-and-chords.mid").write_bytes(data)


def commit():
    check()
    chart, stress, phrases, ledger = score()
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "Score.json").write_text(json.dumps(chart, ensure_ascii=False, indent=1) + "\n")
    with (OUT / "Syllables.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "note", "text", "entry_s", "vowel_s", "release_s", "midi", "weight"])
        w.writerows(ledger)
    lyrics = [SONG]
    lrc = ["[ti:" + SONG + "]", "[ar:Soundings]"]
    for i, r in enumerate(CUES):
        if i in SECTS:
            lyrics += ["", SECTS[i].upper()]
        words = text(r) if r.words else "Oh…"
        lyrics.append(words)
        lrc.append("[" + stamp(chart[i][0][0], True) + "]" + words)
    lrc += ["[" + stamp(chart[-1][-1][0] + chart[-1][-1][2] + 0.1, True) + "]"]
    (OUT / "Lyrics.txt").write_text("\n".join(lyrics) + "\n")
    (OUT / "Lyrics.lrc").write_text("\n".join(lrc) + "\n")
    notes = [
        SONG,
        "104 bpm  /  D major  /  4 beats to the bar  /  F♯3 to B4",
        "Use the full mix for the tune. Sing along leaves you the wordless replies.",
        "The capitals mark weight. The slashes join lines within each practice loop.",
        "Times point to entries. Allow space for the first consonant before the vowel.",
        "",
    ]
    for ph in phrases:
        words = []
        for i in range(ph["a"], ph["b"] + 1):
            words.append(
                " ".join(
                    s.upper() if j in stress[i] else s for j, (_, _, _, s) in enumerate(chart[i])
                ).replace("- ", "")
            )
        notes += [stamp(chart[ph["a"]][0][0]) + "    " + " / ".join(words), ph["tip"], ""]
    (OUT / "Singing-notes.txt").write_text("\n".join(notes) + "\n")
    midi(chart)
    chords()
    print(len(chart), "lines", len(phrases), "phrases", len(ledger), "notes")


if __name__ == "__main__":
    commit()
