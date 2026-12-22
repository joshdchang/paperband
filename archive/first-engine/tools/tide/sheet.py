"""Typeset the lyric and the studio entrance times from the performed score."""

from html import escape
from pathlib import Path
import sys
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
studio = ROOT / "build/tide_v/studio"
dest = studio.parent / "All-the-Birds-Go-White"
rows = json.loads((studio / "Song.json").read_text())["lyrics"]


def time(i):
    t = rows[i]["notes"][0][0]
    return f"{int(t // 60)}:{t % 60:04.1f}"


def section(title, a, b, comment=None):
    return (
        "<section><h2>"
        + title
        + "<span>"
        + time(a)
        + "</span></h2>"
        + "".join(
            ("<br>" if i == 11 else "") + "<p>" + escape(rows[i]["words"]) + "</p>"
            for i in range(a, b)
        )
        + (f"<i>{comment}</i>" if comment else "")
        + "</section>"
    )


left = section("Verse 1", 0, 5) + section("Lift", 5, 7) + section("Chorus", 7, 16)
right = (
    section("Verse 2", 16, 21)
    + section("Lift", 21, 22)
    + section("Chorus", 22, 22, "Repeat the refrain.")
    + section("Bridge", 31, 38)
    + section("Last chorus", 38, 38, "Repeat the refrain.")
    + section("Coda", 47, 48)
)
src = (
    """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>All the Birds Go White</title><style>
@page{size:letter;margin:0}*{box-sizing:border-box}
body{margin:0;font-family:"Liberation Sans",sans-serif;color:#203c43}
main{padding:52px 57px 46px;height:11in;width:8.5in;position:relative}
header,article,footer,.line{display:flex;align-items:center;justify-content:space-between}
header{padding:0 0 16px;border-bottom:1.4px solid #203c43}h1,h2,p{margin:0}
h1{font:italic 57px/1.12 "Liberation Serif",serif;letter-spacing:-2.4px}
small,h2,footer{font:bold 11.5px/1.3 "Liberation Sans",sans-serif;letter-spacing:1.75px;text-transform:uppercase}
small{color:#aa401e}svg{width:102px}
article{align-items:flex-start;gap:33px;margin:27px 0 24px}article>div{flex:1}
section+section{margin-top:20px}h2{color:#a63b1c;margin-bottom:6px}
span{padding-left:12px;color:#526a6d;font:normal 13px "Liberation Mono",monospace;letter-spacing:0}
p,i{font:22px/1.29 "Liberation Serif",serif;letter-spacing:-.39px}i{font-style:italic;color:#546868}
aside{padding:17px 0 0;border-top:1px solid #bbc7c5}aside p{font:italic 19px/1.3 "Liberation Serif",serif;letter-spacing:-.14px}
footer{position:absolute;bottom:39px;left:57px;right:57px;border-top:1.35px solid #203c43;color:#52676a;padding-top:13px;font-size:10.5px}
</style></head><body><main><header><div><small>Soundings &nbsp; / &nbsp; Lyric sheet</small>
<h1>All the Birds Go White</h1></div>"""
    + Path(__file__)
    .with_name("rehearsal.html")
    .read_text()
    .split("<svg", 1)[1]
    .split("</svg>", 1)[0]
    .join(("<svg", "</svg>"))
    + """</header>
<article><div>"""
    + left
    + """</div><div>"""
    + right
    + """</div></article>
<aside><p>Let “sea” and “breathe” run into the guitar. Leave space after “They get as far as…” for the piano. At the bridge, catch a breath after “houses” and sing straight through the second “half”.</p></aside>
<footer>F major &nbsp; / &nbsp; 106 BPM &nbsp; / &nbsp; 4–4 <div>Vocal line &nbsp; C3–A3 &nbsp; · &nbsp; 2:38</div></footer>
</main></body></html>"""
)


def draw(exe=None):
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=exe)
        page = br.new_page(viewport={"width": 816, "height": 1056})
        page.set_content(src)
        page.emulate_media(media="print")
        gap = page.evaluate(
            "document.querySelector('footer').getBoundingClientRect().top-document.querySelector('aside').getBoundingClientRect().bottom"
        )
        print("Clearance", gap)
        assert gap > 10
        page.pdf(
            path=dest / "Lyrics.pdf", prefer_css_page_size=True, print_background=True
        )
        br.close()


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else None)
