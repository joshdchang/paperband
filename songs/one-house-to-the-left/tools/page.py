"""Writes song/song.txt. Her tune is written here the way it is said (tools/tune.py), a line at a time: a line is one whole pull of the bells, two rows of six and the gap, thirteen beats, 4 4 5."""
from pathlib import Path
from tune import rows

HEAD = """# One House to the Left. A line is thirteen beats, 4 4 5: two rows of six bells and the breath ringers leave after every second row. Written by tools/page.py.
# The bells and the two tapped guitars are not on this page. The bells ring one plain course of Plain Bob Minor, a blow a beat, from v1 to the end of c3 (song/method.py), and are home by themselves;
# the guitars ring plain hunt at twice that speed, and are home every third line (song/band.py).
bpm 172
key C
middle 60
beats 4 4 5
form open 1, rounds 6, v1 9, c1 9, v2 9, c2 9, cross 12, days 12, dodge 6, unpack 2, still 2, coat 2, yours 2, part 3, c3 15, home 6, last 3
"""
Z4, Z5 = ". . . . . . . .", ". . . . . . . . . ."
OUT = []
NAMES = {"F": "C", "F/A": "C/E", "Bb": "F", "Dm": "Am", "C": "G"}  # it was written in F, and is a fourth lower since three listeners heard an owl


def say(title, chords, tune="", other="", **players):
    """players: one row a player, bars split by |; a dict value {bar: row} leaves the others empty."""
    out = [f"\n== {title}", "chords   " + "|".join(NAMES[c] for c in chords.split())]
    if tune:
        sing, words = rows(tune, [4, 4, 5])
        out += ["sing     " + sing, "words    " + words]
    if other:
        sing, words = rows(other, [4, 4, 5])
        out += ["other    " + sing, "other:   " + words]
    if "wash" in players:  # a crash ridden with the shoulder of the stick, under the ones that are hit
        a, b = players.pop("wash").split("|"), players.get("crash2", "").split("|")
        b = b if len(b) == len(a) else ["." * len(x) for x in a]
        players["crash2"] = "|".join("".join(y if y != "." else str(int(x) - 3) if x.isdigit() else "." for x, y in zip(c.ljust(20, "."), d.ljust(20, "."))) for c, d in zip(a, b))
    for k, v in players.items():
        cells = []
        for i, c in enumerate(v.split("|")):
            n = 20 if i % 3 == 2 else 16
            assert not c[n:].strip(" ."), (title, k, i, c)
            cells.append(c[:n].ljust(n, "."))
        out.append(f"{k:8s} {'|'.join(cells)}")
    OUT.append("\n".join(out))


# drums a line at a time
def beat(n, kick, snare, last="", **more):
    """n lines of the same three bars; `last` {player: row} replaces the last line's."""
    out = {}
    for k, v in dict(kick=kick, snare=snare, **more).items():
        out[k] = "|".join([v] * n)
    for k, v in (last or {}).items():
        have = out.get(k, "|".join(["................|................|...................."] * n)).split("|")
        have[-3:] = v.split("|")
        out[k] = "|".join(have)
    return out


VERSE = dict(kick="8.....5.........|8.........6.....|8.....5.............", snare="........6.......|........6.......|........6...........", hat="5.3.4.3.5.3.4.3.|5.3.4.3.5.3.4.3.|5.3.4.3.5.3.4.3.....", tom1="................|................|................5...", floor="................|................|..................5.")
RUN = dict(kick="9.....6...8...6.|9.....6...8.....|9.....6...8...6.....", snare="........9.......|........9.......|........9...........", hat_half="6.4.6.4.6.4.6.4.|6.4.6.4.6.4.6.4.|6.4.6.4.6.4.6.4.....", crash="8...............|................|....................", tom1="................|................|................7.6.", floor="................|................|................6.8.")
HIGH = dict(RUN, crash="9...............|................|9...................", ride="5.3.5.3.5.3.5.3.|5.3.5.3.5.3.5.3.|5.3.5.3.5.3.5.3.....")
# the second time round it runs: two backbeats to a bar, and the bar of five trips over itself
FAST = dict(RUN, kick="9.....6.8.......|9...6...8.....6.|9.....6.8.......8...", snare="....9.......9...|....9.......9...|....9.......9...9...")
LAST = dict(HIGH, kick=FAST["kick"], snare=FAST["snare"])
B1 = "r---------r-----|r---------r-----|r---------r-----r-r-"

say("open 1", "F")
EMPTY = "................|................|...................."


def lay(*lines):
    """Lines of three bars, one after another, for every player any of them has."""
    return {k: "|".join(q.get(k, "................|................|....................") for q in lines) for k in dict.fromkeys(k for q in lines for k in q)}


def hush(rows, bars):
    """The first bars without a drummer: the second verse starts with the guitars and the bass by themselves."""
    return {k: "|".join(["." * len(c) if n < bars and not (n == bars - 1 and k in ("tom1", "floor")) else c for n, c in enumerate(v.split("|"))]) for k, v in rows.items()}


# Nobody settles the question for her: a bell, one guitar that is home, one that isn't yet, and no drummer until she has asked whose coat it is.
say("rounds 1-6", "F F F Dm Dm Dm", f"{Z4} | {Z4} | {Z5} | {Z4} | {Z4} | . . . . . . . . . 1:i",
    bass="................|................|....................|r---------------|----------------|--------------------")
say("v1 1-9", "Dm Bb Dm Bb Bb F/A Dm Bb C", """3:WOKE - 2:up 1:ONE - 3:HOUSE - 2:to | 1:the 6,:LEFT - - . . 5,:whose 1:COAT | - 2:is 3:THIS - . 2:it 5:FITS - . 3:the |
 5:DOG - 3:looked 2:UP - 3:and 1:LET - | 2:me - . . 1:your 2:KNIFE - 3:is | 5:STILL - 3:in 2:the 6,:BUT - 1:ter - . . |
 3:MON - 5:day . 3:i 2:was 3:SOME - | 1:bo 2:dy's 6:MOTH - 5:er - . . | . 1:i 2:was 3:GOOD - 2:at 1:it - . .""", **hush(beat(3, **VERSE, last=dict(snare="........6.......|........6.......|........6...5.6.7.8.", tom1="................|................|....................")), 3), bass="|".join(["................|................|....................", "r---------------|................|r-------------------", "r---------------|r---------------|r-------------------"]))
CH = "Bb Bb F/A Dm Bb F/A C Bb C"
# "un" is thrown away and there is a hole before "pack": a slide across that leap was heard as a yodel
CALL = "5:DON'T - 3:un/. 6:PACK - - . ."
LIFT = "6:DON'T - 5:un/. 6:PACK - - . ."
HIGHER = "5:DON'T - 3:un/. 1':PACK - - . ."
LOW = ". . . . 1:i'm 2:ONE 3:HOUSE - | 5:to 3:the 2:LEFT - - . . . . ."
UP = ". . . . 1:i'm 2:ONE 3:HOUSE - | 5:to 3:the 6:LEFT - - - . . . ."
TILL = ". . . 3:you're 5:ON 6:ly 5:THERE - | 3:till 2:THURS - 1:day - . . . . ."
BOTH = "5:DON'T - 3:un 6:PACK - - 5:DON'T - | 3:un/. 1':PACK - - - - . ."
# the one next door says it back: through the wall the second time, out loud the last time
BACK = f". . . . . 5:DON'T . 3:un/. | 6:PACK - - . . . . . | {Z5}"
BACK2 = f". . . . . 5:DON'T . 3:un/. | 1':PACK - - . . . . . | {Z5}"
YET = ". . 1:is 2:it 5:YOU - 2:yet . . ."  # and time to breathe before the next line starts
C1 = f"{CALL} | {LOW} | {LIFT} | {UP} | {BOTH} | {YET}"
C2 = f"{CALL} | {TILL} | {Z4} | {UP} | {BOTH} | {YET}"  # the second time the one next door says it first, and she answers
say("c1 1-9", CH, C1.replace("yet . . .", "yet . . 1:there's"), **beat(3, **RUN), bass="|".join([B1] * 3), ring="|".join(["8---------------|8---------------|8-----------------.."] * 3))
say("v2 1-9", "F F Dm Bb F/A C Dm Bb C", f"""3:NO - 2:bo 1:dy 3:PAST - 2:the 1:last | 6,:HOUSE - - . . . 1:you 3:WAIT | - 2:a 3:DAY - . 3:you 5:COME - 3:BACK 5:i |
 1':RAN - 6:all 1':NIGHT - - - . | . . 3:it 2:was 1:ONE - 6,:HOUSE - | - - . . . . . . 1:are 2:they |
 5:KIND - - 3:to 5:you - . . | . . 1:do 2:they 6:SALT - 5:it 3:e | 2:NOUGH - - . . . . . . .""", **hush(beat(3, **VERSE, last=dict(kick="8.....5.........|8.........6.....|8...................", hat="5.3.4.3.5.3.4.3.|5.3.4.3.5.3.4.3.|5...................", snare="........6.......|........6.......|....................", tom1="................|................|....................", floor="................|................|....................")), 3),
    bass="1-------5,--6,--|6,------1---2---|3-------2---1---5,--|r---------------|r-----------6,--|r---------------....|r---------------|r---------------|r-------............")
say("c2 1-9", CH, C2.replace("yet . . .", "yet . . 1:you"), f"{BACK} | 5:DON'T - 3:un/. 6:PACK - - . . | {Z4} | {Z5} | {Z4} | {Z4} | {Z5}",
    **lay(FAST, dict(kick="9.....6.........|8.....6.........|8.....6.....7.7.8...", floor="7...5...6...5...|7...5...6...5...|7...5...6...8...8...", tom1="....4.......4...|....4.......4.5.|....4.......6...6...", snare="................|................|............5.6.7.8."), FAST),
    bass="|".join([B1] * 3), ring="|".join(["8---------------|8---------------|8-----------------..", EMPTY, "9---------------|9---------------|9-----------------.."]))
# They go by each other twice in here, at rows 27 and 33, and the tower rings those eight rows at double speed: four rows to a line instead of two. The band arrives on the first of them, and her "name" is on the second.
WASH = dict(kick="9.....6.8.......|9...6...8.......|9.....6.8.......8...", snare="....9.......9...|....9.......9.6.|....9.......9...9...", wash="8...7...8...7...|8...7...8...7...|8...7...8...7...8...", crash="9...............|................|9...................", tom1="................|................|................7.6.", floor="................|................|................6.8.")
R3 = "9---------------|9---------------|9-----------------.."
say("cross 1-12", "Dm Dm Bb Bb Bb F/A Dm Dm Bb Bb F/A C", f"""5:WENT - - 3:BY - - 2:in 1:the | 3:NIGHT - - - . 1:i 2:had 3:my | 6:HAND - 5:UP - - - . . . . | {Z4} | {Z4} | {Z5} |
 . . . . . . 1:i - | 3:SAID - - 2:your 5:NAME - - - | - - . . . . . . . . | . . . 1:and 2:the 3:DOG - 2:CAME | - - - - . . . . | {Z5}""",
    **lay(dict(kick="9...............|................|....................", crash="7...............|................|....................", snare="................|................|............5.6.7.8.", floor="................|................|................7.8.", tom1="................|................|............5.6....."),
          WASH, dict(WASH, crash="9...............|........9.......|9...................", snare="....9.......9...|....9...9.......|....9.......9.7.8.9."),
          dict(kick="9...............|................|....................", crash="9...............|................|....................", snare="9...............|................|....................")),
    bass="|".join([EMPTY.replace("................", "r---------------", 1), B1, B1, "r-------........|................|...................."]), ring="|".join([EMPTY, R3, R3, "9-------........|................|...................."]))
say("days 1-12", "Dm Dm Dm Bb Bb Bb F/A F/A F/A Bb C C", f"""3:TUES - 2:day 1:i 2:BAKE - 1:the 3:BREAD | - - . . . . . . | {Z5} |
 5:WEDNES - 3:day 2:i'm 3:a 6:WI - 5:dow | - - . . 3:it's 2:QUI - 1:et | - - - - . . . . . 3:i |
 5:LEAVE - 3:the 6:KEY - 5:in 3:the 5:DOOR | - - . . 1:for 2:who 5:EV - | 3:er 2:I - 3:AM - - - . . . |
 5:THREE - 3:WALLS - - . . . | . . . . 6:TWO - 5:WALLS - | - - - . . . . . . 5:it's""",
    kick="................|................|....................|6...............|6...............|6...................|7.......6.......|7.......6.......|7.......6...........|................|................|....................",
    floor="................|................|....................|................|................|....................|4.3.3.4.3.3.4.3.|4.3.3.4.3.3.4.3.|4.3.3.4.3.3.4.......|................|................|....................",
    snare="................|................|....................|................|................|....................|................|................|....................|................|................|....................",
    bass="................|................|....................|r---------------|----------------|--------------------|r---------------|----------------|--------------------|r---------------|r---------------|r-------------------")
say("dodge 1-6", "Dm Bb F F F F/A", f"""6:THURS - - 5:day - - . . | . . . . 1':ONE - - - | 6:WALL - - - - - . . . . |
 . . . 1:i 2:can 3:HEAR - 2:you | 1:RUN - 2:the 5:BATH - - - . | . . . . . . . . 5:un -""")
# The pattern stops for the two of them, side by side. Four square bars, the only ones, and all six bells struck together: ringers call it firing, and do it at weddings.
say("unpack 1-2", "Bb C", "1':PACK - - - - - . . | . . . . . . 5:un -", "1':PACK - - - - - . . | . . . . . . 5:un -",
    kick="9...............|9...............", crash="9...............|9...............", crash2="9...............|................", floor="9...............|8.......5.6.7.8.", snare="8.......9.......|8.......9.......", wash="....7...8...7...|8...7...8...7...", bass="r---------------|r---------------", ring="9---------------|9---------------")
say("still 1-2", "Dm F", "3:PACK - - - 2:~ - - - | 1:~ - - - - - . .", "3:PACK - - - 2:~ - - - | 1:~ - - - - - . .",
    kick="9...............|9...............", crash="9...............|9...............", crash2="................|9...............", floor="8...............|9...............", snare="8.......9.......|8...............", wash="8...7...8...7...|................", bass="r---------------|r---------------", ring="9---------------|9---------------")
THATS, COAT = ". . . . 6:THAT'S - 5:your -", "1':COAT - - - - - 6:~ -"
FULL = dict(kick="9.......9.......|9.......9...8...", snare="8...7...9.......|8...7...9...7.9.", crash="9.......9.......|9.......9.......", crash2="....8.......8...|....8.......8...", floor="9...............|9.............8.", bass="r-------r-------|r-------r-------", ring="9-------9-------|9-------9-------")
say("coat 1-2", "Dm Bb", f"{THATS} | {COAT}", f"{THATS} | {COAT}", **FULL)
say("yours 1-2", "C F", "5:~ - - - 2:~ - - - | 1:~ - - - - - . .", "5:~ - - - 2:~ - - - | 1:~ - - - - - . .", **dict(FULL, kick="9.......9.......|9...............", snare="8...7...9.......|8...............", crash="9.......9.......|9...............", crash2="....8.......8...|9...............", floor="9...............|9...............", bass="r-------r-------|r---------------", ring="9-------9-------|9---------------"))
say("part 1-3", "Dm Bb C")
# the last time it begins with nobody but her and the tower: the band stops dead on "don't", and falls back in a line later
ALONE = dict(kick="8...............|................|............6...8.9.", crash="9...............|................|....................", floor="................|................|............6.7.8.8.", snare="................|................|................8.9.", bass="r---------------|----............|....................")
say("c3 1-15", "Bb Bb F/A Dm Bb F/A Bb F/A C Bb Bb F/A Dm Bb C", f"""{CALL} | {TILL} | {HIGHER} | {UP.replace("- . . . .", ". . . . .")} |
 1':THAT - - 6:was 5:YOU - - . | . . . . 1':THAT - - 6:was | 3:YOU - - - - . . . . . | {BOTH} | . . 1:i'm 2:ONE 3:HOUSE - 5:to 3:the 2:LEFT - |
 - - . . . . . . | {Z4} | {Z5}""".rsplit("|", 3)[0],
    "|".join([BACK, *[Z4, Z4, Z5] * 4]),
    **lay({k: v for k, v in ALONE.items() if k != "bass"},
          dict(kick="9.....6.8.......|9...6...8.....6.|9.....6.8...8...8...", snare="....9.......9...|....9.......9...|....9.......9.7.9.9.", wash="9...8...9...8...|9...8...9...8...|9...8...9...8...9...", crash="9...............|................|9...................", tom1="................|................|................7.6.", floor="................|................|................6.8."),
          dict(kick="9.....8.....8...|9.....8.....8...|9...9...9...9...9...", snare="....9.......9.6.|....9.......9.6.|....9.7.9...9.7.9.9.", wash="9...9...9...9...|9...9...9...9...|9...9...9...9.......", crash="9...............|9...............|9...............9...", crash2="........8.......|........8.......|........8...........", floor="................|................|................9.9."),
          dict(kick="9...8...9...8...|9...8...9...8...|9.8.....9.8.....9...", snare="....9.......9.7.|....9.......9...|....9.......9.7.9.9.", wash="9...9...9...9...|9...9...9...9...|9...9...9...9...9...", crash="9.......8.......|9.......8.......|9.......8...........", tom1="................|................|................8.8.", floor="..............7.|................|................8.9."),
          dict(kick="9...9...9...9...|9.......9.......|9...9...9...9...9.9.", snare="....9...7.9.9.7.|9.7.9.9.7.9.7.7.|9.9.7.7.9.9.9.9.9.9.", wash="9...9...9...9...|9...9...9...9...|9...9...9...........", crash="9.......9.......|9.......9.......|9...9...9...9...9...", crash2="....8.......8...|....8.......8...|....8.......8.......", tom1="................|........9.9.....|....9.9.............", tom2="................|............9.9.|........9.9.........", floor="................|..............9.|............9.9.9.9.")),
    bass="|".join([ALONE["bass"], *[B1] * 4]), ring="|".join([EMPTY, *["9---------------|9---------------|9-----------------.."] * 4]))
say("home 1-6", "F F F F F F", f"""- - . . . . 3:that's 5:ALL | - - - . . . . . | . . . 1:there's 3:ONE - 2:HOUSE - 1:be 2:TWEEN |
 - - 1:us - - - . . | . . . . . . . . | {Z5}""", kick="9...............|................|....................|................|................|....................", crash="9...............|................|....................|................|................|....................", bass="r---------------|----------------|....................|................|................|....................", ring="9---------------|----------------|----................|................|................|....................")
say("last 1-3", "F F F", f". . . . 5,:whose 1:COAT - 2:is | 3:THIS - - - . . . . | {Z5}")
Path("song/song.txt").write_text(HEAD + "\n".join(OUT) + "\n")
