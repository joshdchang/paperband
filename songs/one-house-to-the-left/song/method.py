"""Plain Bob Minor, one plain course, exactly as a band of six would ring it, and where two of the people in it are.

The treble plain hunts: out to the back one place at a time, and home again. Everybody else would do the same and come home after twelve, except that whenever the treble leads, whoever is in second
place makes a place there and the pairs behind it take one step back: they dodge. Five leads of twelve and the bells are in rounds again by themselves: 60 rows, none of them twice.
Each two of the five working bells dodge with each other exactly once in the whole course. ME and YOU do it at the end of the fourth lead, at the back: rows 46 to 49. Every other
time they meet they cross in one blow and move apart."""
ROUNDS = (1, 2, 3, 4, 5, 6)
ME, YOU = 3, 5


def change(row, places):
    """Everybody not making a place swaps with the neighbour."""
    row, i = list(row), 0
    while i < 6:
        if i + 1 in places:
            i += 1
        else:
            row[i], row[i + 1] = row[i + 1], row[i]
            i += 2
    return tuple(row)


def course(leads=5):
    """x 16 x 16 x 16 x 16 x 16 x 12, five times. Row 0 is rounds, row 60 is rounds."""
    out = [ROUNDS]
    for _ in range(leads):
        for n in range(12):
            out.append(change(out[-1], () if n % 2 == 0 else (1, 6) if n < 11 else (1, 2)))
    return out


def hunt():
    """Plain hunt on six: twelve changes and home."""
    out = [ROUNDS]
    for n in range(12):
        out.append(change(out[-1], () if n % 2 == 0 else (1, 6)))
    return out


ROWS = course()
beside = lambda row, a=ME, b=YOU: abs(row.index(a) - row.index(b)) == 1
first = lambda row, a=ME, b=YOU: row.index(a) < row.index(b)

if __name__ == "__main__":
    assert ROWS[-1] == ROUNDS and len(set(ROWS[:-1])) == 60 and hunt()[-1] == ROUNDS
    for k in range(0, 60, 2):
        a, b = ROWS[k + 1], ROWS[k + 2]
        mark = lambda i: ("+" if beside(ROWS[i]) else " ") + ("x" if i and first(ROWS[i]) != first(ROWS[i - 1]) else " ")
        print(f"lead {k // 12 + 1} line {k % 12 // 2 + 1}   {''.join(map(str, a))}{mark(k + 1)}  {''.join(map(str, b))}{mark(k + 2)}")

# Rows of the course to each line of the song, from the first verse until it comes home. Two is a whole pull and a line's length; where the pattern runs, four rows go by in one line, twice as fast:
# from the second chorus's end (23) until they are next door (46). Eight go by in one line three times: when they pass each other at night (27 to 34), while she leaves the key in the door (35 to 42), and after the two of them have been pulled apart (51 to 58).
RUNS = dict(v1=(2, 2, 2), c1=(2, 2, 2), v2=(2, 2, 2), c2=(2, 2), cross=(4, 8), days=(8,), dodge=(4, 2), part=(2,), c3=(8,), home=(2, 0))
AT, _k = {}, 1
for _name, _rows in RUNS.items():
    AT[_name] = ROWS[_k: _k + sum(_rows)]
    _k += sum(_rows)
assert _k == 61 and AT["home"][-1] == ROUNDS and all(map(beside, ROWS[46:50])) and not beside(ROWS[45]) and not beside(ROWS[50])
# the square bars between rows 48 and 49, where it stands still for them
HEART = dict(unpack=2, still=2, coat=2, yours=2, you=2, again=2, hold=2, there=2)
SQUARE = [(k, b) for k, n in HEART.items() for b in range(n)]
