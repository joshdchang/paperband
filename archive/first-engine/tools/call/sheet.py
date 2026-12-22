"""Print the lyrics and the two-line exercise. Run after the practice room build."""

from pathlib import Path
import json
import html
from playwright.sync_api import sync_playwright
import sys
import shutil

folder = Path(__file__).resolve().parents[2] / "build/vocal"
data = json.loads((folder / "Call-Me-In-Cues.json").read_text())


def time(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def verses(part):
    out = []
    section = ""
    for row in part:
        if row["section"] != section:
            if section:
                out.append("</section>")
            section = row["section"]
            label = {
                "Lift": "Pre-chorus",
                "Lift 2": "Pre-chorus 2",
                "End": "Outro",
            }.get(section, section)
            out.append(f"<section><h2>{label} <time>{time(row['first'])}</time></h2>")
        out.append('<div class="lyric">' + html.escape(row["words"]) + "</div>")
    return "".join(out) + "</section>"


template = Path(__file__).with_name("sheet.html").read_text()
src = template.replace("__ONE__", verses(data["lyrics"][:14])).replace(
    "__TWO__", verses(data["lyrics"][14:])
)


def draw(browser_path=None):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=browser_path or shutil.which("chromium"),
            args=["--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 816, "height": 1056})
        page.set_content(src)
        page.emulate_media(media="print")
        assert page.evaluate(
            "Array.from(document.querySelectorAll('article')).every(x=>x.scrollHeight<=x.clientHeight)"
        ), "page overflow"
        assert page.evaluate(
            "Array.from(document.querySelectorAll('footer')).every(x=>x.getBoundingClientRect().top>x.previousElementSibling.getBoundingClientRect().bottom)"
        ), "content under footer"
        page.pdf(
            path=folder / "Call-Me-In-Lyrics.pdf",
            prefer_css_page_size=True,
            print_background=True,
        )
        browser.close()


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else None)
