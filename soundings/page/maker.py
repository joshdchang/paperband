"""The listening page: one file with the song inside it. Words light up as they are sung. soundings page"""
import base64
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from song import SLUG, TITLE, page as p
from song import score
from song.score import SCORE as s
from .. import BUILD, PAGES, SONG
from ..voice.mouth import word

PRINT = BUILD / "print"
clock = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"


def words():
    """[(section, [[(from, to, written syllable), ...] for each word])], and a complaint if the page and the score disagree."""
    out, sung = [], {}
    others = getattr(p, "SUNG", {})  # a section where the page shows what the others sing too
    said = s.tune(score.HOW | others) if hasattr(score, "HOW") else [*(r for r in score.TUNE if r[0] not in others), *s.tune(others)]  # a song on one page (sheet.py) has only a tune
    for name, line in said:
        sung.setdefault(name, []).extend(line)
    spelt = getattr(score, "SPELT", {})  # a word the score writes the way it is sung: {"ohn": "on"}
    for name, notes in sung.items():
        syl = []
        for t, _, d, w, _ in notes:
            if word(w) == "~":
                syl[-1][1] = t + d
            else:
                syl.append([t, t + d, w])
        i = 0
        for text in p.TEXT.get(name, []):
            line = []
            for w in text.split():
                bits = w.split("-")
                for j, x in enumerate(bits):
                    assert i + j < len(syl) and word(x) == spelt.get(word(syl[i + j][2]), word(syl[i + j][2])), f"{name}: the page says \"{x}\" in \"{text}\", the score sings {[q[2] for q in syl[i:i + 4]]}"
                line.append([(round(syl[i + j][0], 2), round(syl[i + j][1], 2), x) for j, x in enumerate(bits)])
                i += len(bits)
            out.append((name, line))
        assert i == len(syl), f"{name}: {len(syl) - i} sung syllables are not on the page, from {[q[2] for q in syl[i:i + 5]]}"
    return sorted(out, key=lambda r: r[1][0][0][0])


def lyrics(rows):
    out, last = [], None
    for name, line in rows:
        if last and name != last:
            out.append("")
        last = name
        out.append(" ".join("".join(x for *_, x in w) for w in line))
    return "\n".join(out) + "\n"


def sound(name, rate):
    small = PRINT / f"{name}-page.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(PRINT / f"{name}.wav"), "-b:a", rate, str(small)], check=True, timeout=90)
    return "data:audio/mpeg;base64," + base64.b64encode(small.read_bytes()).decode()


def build():
    rows, verses, last = words(), "", None
    for name, line in rows:
        if name != last:
            verses += ("</section>" if last else "") + "<section>"
            last = name
        verses += f'<p data-t="{line[0][0][0]}">' + " ".join('<span class="w">' + "".join(f'<span data-a="{a}" data-b="{b}">{html.escape(x, quote=False)}</span>' for a, b, x in w) + "</span>" for w in line) + "</p>"
    called = lambda k: html.escape(p.NAMES.get(k, k))
    parts = "".join(f'<button class="part" data-t="{s.at(b):.2f}" style="flex:{n}" aria-label="{called(k)}, {clock(s.at(b))}"><i></i><b>{called(k)}</b></button>' for k, (b, n) in s.form.items())
    moments = "".join(f'<li><button data-t="{max(0, s.at(s.S(k, b), q) - .4):.2f}"><time>{clock(s.at(s.S(k, b), q))}</time><span>{html.escape(text, quote=False)}</span></button></li>' for k, b, q, text in p.MOMENTS)
    two = (PRINT / f"{SLUG}-band-only.wav").exists()
    with ThreadPoolExecutor(2) as crew:
        song, band = crew.submit(sound, SLUG, "224k"), crew.submit(sound, SLUG + "-band-only", "144k") if two else None
        song, band = song.result(), band.result() if two else ""
    fill = dict(TITLE=html.escape(TITLE), IDEA=html.escape(p.IDEA, quote=False), LOOK=" ".join(f"--{k}:{v};" for k, v in p.LOOK.items()), VERSES=verses + ("</section>" if last else ""), PARTS=parts, MOMENTS=moments,
                CUE=json.dumps(p.CUE), BEAT=str(s.U), ZERO=str(s.lead), END=f"{s.at(s.total) + 1.5:.2f}", SCENE=(SONG / "song/scene.js").read_text(), SONG=song, BAND=band)
    page = re.sub(r"\{\{([A-Z]+)\}\}", lambda m: fill[m[1]], Path(__file__).with_name("page.html").read_text())
    PAGES.mkdir(parents=True, exist_ok=True)
    out = PAGES / f"{SLUG}.html"
    out.write_text(page)
    (PRINT / "Lyrics.txt").write_text(f"{TITLE}\n\n" + lyrics(rows))
    if "PLACEHOLDER" in fill["SCENE"]:
        print("note: song/scene.js is still the empty placeholder (fine for an early listen)")
    print(out, f"{out.stat().st_size / 1e6:.1f} MB", "" if two else "(no band-only version: run soundings mix final)")


if __name__ == "__main__":
    build()
