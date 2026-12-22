"""Rehearsal units shared by the lyric player and printed vocal score."""

from .full_phrasing import SUNG, notes, word
from .static_release import clock, txt

# The numbers are the syllables carrying the thought. Line numbers are zero-based in the score.
STRESSES = [
    (2, 5),
    (1, 4),
    (2, 5),
    (2,),
    (1, 3),
    (2, 4),
    (1, 2),
    (2, 4),
    (0, 3),
    (0, 3),
    (0, 3, 5, 7),
    (0, 3),
    (0, 3),
    (1, 3, 5),
    (1, 5, 6),
    (1, 3),
    (1, 3),
    (2, 5),
    (1, 3),
    (2, 5),
    (1,),
    (1, 2, 3),
    (1, 3),
    (2, 4, 5),
    (2, 3),
    (1, 3, 5),
    (1, 3, 5),
    (0, 3),
    (0, 3),
    (0, 3, 5, 7),
    (0, 3),
    (0, 3),
    (0, 1, 3, 5),
    (0, 2, 5),
    (2, 5),
    (2, 4),
    (2,),
    (0,),
    (0,),
    (0,),
    (1, 3, 5),
    (1, 2, 5),
    (0, 3),
    (0, 3),
    (0, 3, 5, 7),
    (0, 3),
    (0, 3),
    (1, 3, 5),
]

PHRASES = [
    (
        0,
        1,
        "The clock",
        "Toss “at a” into QUAR. Aim through “quarter to” at SIX. Keep the s short enough to join the next line.",
    ),
    (
        2,
        3,
        "The list",
        "Start the sk of SCHOOLS early. Link “that are” in one motion. Use CLOSED to lean into SNOW and save the w for the end.",
    ),
    (
        4,
        5,
        "Turn it up",
        "Let “you” be a pickup. Connect “turn it up” as if it were one word. Lean on ONE and WENT, then let “to” fall away.",
    ),
    (
        6,
        7,
        "The signal",
        "Start sl just before the note and let the vowel carry SLOW. Open DOWN late. Float through “where the” to SIG and GOES.",
    ),
    (
        8,
        10,
        "First refrain",
        "Put st just ahead of the pulse. Rest on the first vowel of STAY. Give STA the weight and clip the k in “tic” before TAKES. Breathe after SONG.",
    ),
    (
        11,
        13,
        "The promise",
        "Let the second STAY climb. Keep “I’ll” light. Settle into the m of HUM, hold PART, then let the n close GONE.",
    ),
    (
        14,
        14,
        "The new name",
        "Keep “call it by the” conversational. Sing NEW NAME as one sweep and let NOW settle. Take a real breath here.",
    ),
    (
        15,
        16,
        "A beat behind",
        "Keep “a” light. Land BEAT with the chord. Hold the ee, release the t, then slip “be” into HIND on the next pulse. Let the ah turn to eye near the end.",
    ),
    (
        17,
        18,
        "The hill",
        "Use the same pickup as the opening. Let FOOT go quickly to HILL. On “let me out” wait until the end of OUT to round the vowel.",
    ),
    (
        19,
        20,
        "The car",
        "Stay close on DAD. Make the second syllable of “wouldn’t” tiny. Carry the ee of SEE through to “your CAR” without taking another breath.",
    ),
    (
        21,
        22,
        "Ten steps",
        "Let COUNT, TEN and STEPS move like footfalls. Place the st early. Pull back on “then” and let ROUND fall.",
    ),
    (
        23,
        24,
        "The headlights",
        "Glide from LIGHTS through “were” to STILL ON. Touch “I’d get” lightly, then let BACK IN come close.",
    ),
    (
        25,
        25,
        "The first time",
        "Put AL on the pulse and let “ways” pass. Keep LEFT open and the ft late. Release “them” quickly into ON as the harmony changes.",
    ),
    (
        26,
        26,
        "The second time",
        "Take air before “you”. Let AL rise this time. Share the breath between LEFT and ON, then leave space for the refrain.",
    ),
    (
        27,
        29,
        "Second refrain",
        "Keep the same easy st as before. Let the third STAY rise over the band. Sing straight through “takes the” to SONG.",
    ),
    (
        30,
        32,
        "An answer",
        "The promise changes hands. Let YOU carry weight. Taper GONE before the long wordless answer.",
    ),
    (
        33,
        34,
        "The dome light",
        "Bring the voice closer. Give RA the length in “radio”. Make “and the” a pickup to LIGHT, then let HEAD settle.",
    ),
    (
        35,
        36,
        "In the snow",
        "Prepare the skw of SQUARE ahead of the note. Keep GOLD open before the ld. Return to the same SNOW as the first verse.",
    ),
    (
        37,
        39,
        "Three steps",
        "One note per bar. Close ONE gently, keep TWO rounded and let THREE rise. Leave the space after it alone.",
    ),
    (
        40,
        41,
        "The window",
        "Sing “you roll your” in one gesture. Let DOWN subside. Hold MAKE, lift off after “it”, then tuck “to” right against FOUR.",
    ),
    (
        42,
        44,
        "Last refrain",
        "Begin as quietly as speech. Keep the first two STAYs close. Save the height for SONG. Let ng come very late.",
    ),
    (
        45,
        47,
        "The last line",
        "Sing past the peak. Relax “I’ll”, give HUM the warmth and hold PART until the last small “that’s”. Let the band finish GONE.",
    ),
]
assert (
    [k for a, b, *_ in PHRASES for k in range(a, b + 1)]
    == list(range(len(STRESSES)))
    == list(range(len(SUNG)))
)


def cues():
    rows = notes()
    result = []
    for a, b, title, tip in PHRASES:
        onset = rows[a][0][0]
        end = rows[b][-1][0] + rows[b][-1][2]
        stop = min(end + 0.55, rows[b + 1][0][0] - 0.034) if b + 1 < len(rows) else end + 0.75
        start = onset - 1.04
        if a:
            last = rows[a - 1][-1]
            # Enter on the release of the preceding lyric when possible.
            start = min(onset - 0.22, max(start, last[0] + last[2] + 0.035))
        result.append(dict(a=a, b=b, title=title, tip=tip, start=round(start, 4), stop=round(stop, 4)))
    return result


def marked(i):
    line = []
    for k, (_, _, _, s) in enumerate(SUNG[i][0]):
        line.append((0, 0, 0, s.upper() if k in STRESSES[i] else s.lower()))
    return txt(line)


def write(folder):
    import csv

    from .full_phrasing import ATTACK

    song = notes()
    lines = [
        "STAY TILL THE STATIC    /    Singing notes",
        "",
        "6/8    ·    two big pulses per bar    ·    56 dotted quarters per minute",
        "The guide hums F3 to B♭4. Try any comfortable octave.",
        "",
        "First, say a line to one person. Keep its natural stresses when you sing it.",
        "Use the capitals below as places to lean. Keep the other words connected",
        "and light. The slash means keep going through the line break. Plan a breath",
        "between groups. Use the same air for each little word on the way to a vowel.",
        "",
        "Sing each group on one vowel once, then add the words. Start a consonant",
        "a little before its note. Let the vowel arrive with the instrument. Keep a",
        "diphthong open, turning the vowel and closing the word near the release.",
        "",
        "The player follows the syllables. Select a phrase to hear its pickup.",
        "Loop it with the Guide, then choose Instrumental and sing through the same bars.",
    ]
    for c in cues():
        a, b = c["a"], c["b"]
        lines.extend(
            ["", clock(song[a][0][0]) + "   " + " / ".join(marked(i) for i in range(a, b + 1)), c["tip"]]
        )
    lines.extend(
        [
            "",
            "A BEAT BEHIND    /    slow practice",
            "",
            "Count       1     2     3     4     5     6",
            "Pickup   a  BEAT            be-HIND",
            "The little “a” starts half an eighth before 1. The next “be” is the",
            "last half of 3. The vowel of HIND lands on 4. Count it twice, then",
            "let the numbers go and sing it as the end of “you say the old one”.",
        ]
    )
    (folder / "Singing-notes.txt").write_text("\n".join(lines) + "\n")
    with (folder / "Syllables.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "Line",
                "Syllable",
                "Pitch",
                "Start_s",
                "Vowel_s",
                "Release_s",
                "Lead_ms",
                "Stress",
                "Breath_group",
            ]
        )
        names = "C Db D Eb E F Gb G Ab A Bb B".split()
        for j, ((g, _), cue) in enumerate(zip(SUNG, song, strict=True)):
            for k, ((v, p, d, s), (t, _, dur, _)) in enumerate(zip(g, cue, strict=True)):
                w.writerow(
                    [
                        j + 1,
                        s,
                        names[p % 12] + str(p // 12 - 1),
                        round(t, 4),
                        round(v, 4),
                        round(t + dur, 4),
                        ATTACK[word(s)],
                        int(k in STRESSES[j]),
                        next(i + 1 for i, (a, b, *_) in enumerate(PHRASES) if a <= j <= b),
                    ]
                )
