"""Writing a tune by lengths instead of counting dashes: bar("6:4 3':8 .:4") is one bar of the page. python song/pen.py FILE turns lines of `hook name / # note / chords / bars / words` into a hooks page."""
import sys


def bar(text):
    out = ""
    for x in text.split():
        p, d = x.split(":")
        out += "." * int(d) if p == "." else p + "-" * (int(d) - len(p))
    assert len(out) in (16, 32), (text, len(out))
    return out


def row(text):
    return "|".join(bar(b) if ":" in b else b.strip() for b in text.split("|"))


if __name__ == "__main__":
    blocks = [b.strip().splitlines() for b in open(sys.argv[1]).read().split("\n\n") if b.strip()]
    head, blocks = blocks[0], blocks[1:]
    out, form = [], []
    for name, note, chords, bars, *words in blocks:
        bars = row(bars)
        n = bars.count("|") + 1
        form.append(f"{name} {n}")
        c = (chords.split("|") * n)[:n]
        out += [f"# {note}", f"== {name} 1-{n}", "chords   " + "|".join(c), "sing     " + bars, "words    " + " ".join(words), ""]
    print("\n".join([*head, "form " + ", ".join(form), "", *out]))
