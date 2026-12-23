"""A tune written the way it is said: one token an eighth, "6:YOU" a note and its word, - holds, . is nothing, a/b two sixteenths. Prints rows for the page, so nobody counts columns."""


def rows(text, beats):
    cells, words = [], []
    for i, bar in enumerate(text.replace("\n", " ").split("|")):
        got = bar.split()
        need = 2 * beats[i % len(beats)]
        assert len(got) == need, f"bar {i + 1} has {len(got)} eighths, not {need}: {bar}"
        out = ""
        for t in got:
            two = t.split("/")
            if len(two) == 2 and t != "/":
                for h in two:
                    n, _, w = h.partition(":")
                    assert len(n) == 1
                    out += n
                    words += [w] if w else []
                continue
            n, _, w = t.partition(":")
            words += [w] if w else []
            out += n + ("" if len(n) == 2 else "." if n == "." else "-")
        cells.append(out)
    return "|".join(cells), " ".join(words)
