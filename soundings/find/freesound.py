"""Freesound recordings, CC0 only. Each one's own page is read for its licence before anything is fetched.

soundings free find "swing squeak" ...     what there is, CC0 only
soundings free get 610413 ...              the public high-quality preview into found/, with a line in found/SOURCES.tsv"""
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from .. import SONG

FOUND = SONG / "found"
CC0 = "creativecommons.org/publicdomain/zero/1.0"


def read(url, limit=20_000_000):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40) as r:
                return r.read(limit), r.url
        except OSError as e:
            bad = e
            time.sleep(1.5 * (k + 1))
    raise SystemExit(f"{url}: {bad}")


def find(words):
    t = read("https://freesound.org/search/?" + urllib.parse.urlencode(dict(q=words, f='license:"Creative Commons 0"')))[0].decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'data-sound-id="(\d+)"(.{0,1500})', t, re.S):
        g = lambda k: html.unescape((re.search(k + r'="([^"]*)"', m[2]) or [None, ""])[1])
        out.append(f"   {m[1]:>7}  {float(g('data-duration') or 0):6.1f}s  {g('data-title')[:80]}")
    return f"== {words}\n" + "\n".join(dict.fromkeys(out))


def get(name):
    page, url = read(f"https://freesound.org/s/{name}/")
    t = page.decode("utf-8", "replace")
    assert CC0 in t, f"{name} is not CC0: left alone"
    who = (re.search(r"/people/([^/]+)/sounds/", url) or re.search(r"/people/([^/]+)/sounds/" + name, t))[1]
    title = html.unescape(re.search(r"<title>(.*?)</title>", t, re.S)[1]).replace("Freesound - ", "").strip()
    small = re.search(r'(https://cdn\.freesound\.org/previews/\d+/' + name + r'_\d+)-[lh]q\.(?:mp3|ogg)', t)[1]
    data = read(small + "-hq.ogg", 30_000_000)[0]
    assert data[:4] == b"OggS", f"{name} is not a recording"
    (FOUND / f"{name}.ogg").write_bytes(data)
    have = (FOUND / "SOURCES.tsv").read_text() if (FOUND / "SOURCES.tsv").exists() else ""
    if not re.search(rf"^{name}\t", have, re.M):
        with open(FOUND / "SOURCES.tsv", "a") as f:
            f.write(f"{name}\t{title}\t{who}\t{url}\tCC0 1.0\n")
    return f"{name}  {len(data) / 1e6:.1f} MB  {title} by {who}"


if __name__ == "__main__":
    FOUND.mkdir(exist_ok=True)
    what, *names = sys.argv[1:]
    with ThreadPoolExecutor(3) as crew:
        for r in crew.map(find if what == "find" else get, names):
            print(r, flush=True)
