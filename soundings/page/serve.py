"""Serve the listening pages and the humming page, and nothing else in this folder: soundings serve [port].

hum/            the page somebody hums into (hum.html), its loops, and what the program sang back
POST hum/take   one recording, kept in private/takes. It is measured (voice/take.py) and never leaves this machine or goes into a song"""
import html
import json
import os
import re
import subprocess
import sys
import threading
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .. import LINK, PAGES, ROOT
from ..voice.take import OUT, TAKES

LOOPS = PAGES / "hum"
KINDS = {".html": "text/html; charset=utf-8", ".json": "application/json", ".mp3": "audio/mpeg", ".flac": "audio/flac"}
BIGGEST = 260 << 20  # bytes in one recording: 45 minutes of the widest phone microphone. It is read to disk, never held
NAME = re.compile(r"[0-9]{8}T[0-9]{6}-[0-9a-f]{8}--[a-z0-9-]{1,40}")
ONE = threading.Semaphore(1)  # answers are sung one after another; each takes two cores for some seconds


def sing_back(name):
    with ONE:
        env = os.environ | dict(OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", MALLOC_ARENA_MAX="1")
        got = subprocess.run([sys.executable, "-m", "soundings.voice.take", name], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    if got.returncode or not (OUT / f"{name}.json").exists():
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.json").write_text(json.dumps(dict(take=name, notes=[], failed=got.stderr[-400:] if got.returncode else "nobody was singing")))


class Pages(BaseHTTPRequestHandler):
    def where(self):
        return urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).strip("/").removeprefix("soundings").strip("/")

    def do_GET(self):  # noqa: N802
        name = self.where()
        if not name:
            rows = "".join(f'<li><a href="{urllib.parse.quote(p.name)}">{html.escape(p.stem.replace("-", " "))}</a></li>' for p in sorted(PAGES.glob("*.html"), key=lambda p: -p.stat().st_mtime))
            return self.send(200, f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><base href='/soundings/'><title>Soundings</title><style>body{{font:18px/1.6 system-ui;margin:40px auto;max-width:34em;padding:0 16px;color-scheme:light dark}}li{{list-style:none}}ul{{padding:0}}</style><h1>Soundings</h1><ul>{rows}</ul>".encode())
        if name == "hum":
            return self.send(200, Path(__file__).with_name("hum.html").read_bytes())
        folder, _, leaf = name.rpartition("/")
        page = {"": PAGES, "hum": LOOPS, "hum/answers": OUT}.get(folder)
        page = page and page / leaf
        if not page or page.suffix not in (KINDS if folder else (".html",)) or page.parent not in (PAGES, LOOPS, OUT) or not page.is_file():
            return self.send(404, b"no such page")
        self.send(200, page.read_bytes(), KINDS[page.suffix])

    def do_POST(self):  # noqa: N802
        if self.where() != "hum/take":
            return self.send(404, b"no such place")
        root = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(LINK))
        if self.headers.get("Origin") != root and not (self.headers.get("Origin") or "").startswith("http://127.0.0.1:"):
            return self.send(403, b"not from the humming page")
        loop, size = self.headers.get("X-Loop", ""), int(self.headers.get("Content-Length") or 0)
        try:
            about = {k: float(self.headers.get(f"X-{k}", 0)) for k in ("At", "Late")}
        except ValueError:
            return self.send(400, b"what loop was it?")
        name = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{os.urandom(4).hex()}--{loop}"
        if not NAME.fullmatch(name) or not (LOOPS / f"{loop}.flac").exists():
            return self.send(400, b"what loop was it?")
        if not 1000 < size <= BIGGEST:
            return self.send(413, b"that recording is empty, or too long to keep")
        TAKES.mkdir(parents=True, exist_ok=True)
        part, left = TAKES / f".{name}.part", size
        with part.open("wb") as f:
            while left and (block := self.rfile.read(min(left, 1 << 20))):
                f.write(block)
                left -= len(block)
        if left:
            part.unlink()
            return self.send(422, b"it stopped arriving half way")
        (TAKES / f"{name}.json").write_text(json.dumps(dict(loop=loop, at=about["At"], late=about["Late"], headphones=self.headers.get("X-Headphones") == "1")))
        part.rename(TAKES / f"{name}.wav")
        threading.Thread(target=sing_back, args=(name,), daemon=True).start()
        self.send(201, json.dumps(dict(take=name, bytes=size)).encode(), "application/json")

    def send(self, code, body, kind="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    PAGES.mkdir(parents=True, exist_ok=True)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8797
    print(f"pages on http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Pages).serve_forever()
