"""Serve the listening pages and the humming page, and nothing else in this folder: paperband serve [port].

album/          the sound of a page with several songs on it (album.py)
film/           a film a page plays, and its stills
hum/            the page somebody hums into (hum.html), its loops, and what the program sang back
sing            the page a song is sung on, a line at a time (sing.html): /soundings/sing#song
POST hum/take   one recording, kept in private/takes. It is measured (voice/take.py) and never leaves this machine or goes into a song
POST sing/take  the tries at one line, with when each of them began. Kept in the same place, and read by person/follow.py"""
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
OWN = {"hum": "hum.html", "sing": "sing.html", "tape.js": "tape.js"}
KINDS = {".js": "text/javascript; charset=utf-8", ".html": "text/html; charset=utf-8", ".json": "application/json", ".mp3": "audio/mpeg", ".flac": "audio/flac", ".mp4": "video/mp4", ".jpg": "image/jpeg"}
BIGGEST = 260 << 20  # bytes in one recording: 45 minutes of the widest phone microphone. It is read to disk, never held
NAME = re.compile(r"[0-9]{8}T[0-9]{6}-[0-9a-f]{8}--[a-z0-9-]{1,40}")
ONE = threading.Semaphore(1)  # answers are sung one after another; each takes two cores for some seconds


def sing_back(name):
    with ONE:
        env = os.environ | dict(OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", MALLOC_ARENA_MAX="1")
        got = subprocess.run([sys.executable, "-m", "paperband.voice.take", name], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    if got.returncode or not (OUT / f"{name}.json").exists():
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.json").write_text(json.dumps(dict(take=name, notes=[], failed=got.stderr[-400:] if got.returncode else "nobody was singing")))


class Pages(BaseHTTPRequestHandler):
    def where(self):
        return urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).strip("/").removeprefix("paperband").strip("/")

    def do_GET(self):  # noqa: N802
        name = self.where()
        if not name:
            rows = "".join(f'<li><a href="{urllib.parse.quote(p.name)}">{html.escape(p.stem.replace("-", " "))}</a></li>' for p in sorted(PAGES.glob("*.html"), key=lambda p: -p.stat().st_mtime))
            return self.send(200, f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><base href='/soundings/'><title>Paper Band</title><style>body{{font:18px/1.6 system-ui;margin:40px auto;max-width:34em;padding:0 16px;color-scheme:light dark}}li{{list-style:none}}ul{{padding:0}}</style><h1>Paper Band</h1><ul>{rows}</ul>".encode())
        if name in OWN:
            return self.send(200, Path(__file__).with_name(OWN[name]).read_bytes(), KINDS[Path(OWN[name]).suffix])
        folder, _, leaf = name.rpartition("/")
        page = {"": PAGES, "album": PAGES / "album", "film": PAGES / "film", "hum": LOOPS, "hum/answers": OUT}.get(folder)
        page = page and page / leaf
        if not page or page.suffix not in (KINDS if folder else (".html",)) or page.parent not in (PAGES, PAGES / "album", PAGES / "film", LOOPS, OUT) or not page.is_file():
            return self.send(404, b"no such page")
        size, part = page.stat().st_size, re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if not part or part[0] == "bytes=-" or not size:
            return self.send(200, (page, 0, size), KINDS[page.suffix])
        first = int(part[1]) if part[1] else max(0, size - int(part[2]))  # an iPhone plays nothing it can't ask for in pieces
        last = min(int(part[2]) if part[1] and part[2] else size - 1, size - 1)
        if first > last:
            return self.send(416, b"", KINDS[page.suffix], {"Content-Range": f"bytes */{size}"})
        self.send(206, (page, first, last + 1 - first), KINDS[page.suffix], {"Content-Range": f"bytes {first}-{last}/{size}"})

    def do_POST(self):  # noqa: N802
        if self.where() not in ("hum/take", "sing/take"):
            return self.send(404, b"no such place")
        root = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(LINK))
        if self.headers.get("Origin") != root and not (self.headers.get("Origin") or "").startswith("http://127.0.0.1:"):
            return self.send(403, b"not from the humming page")
        loop, size = self.headers.get("X-Loop", ""), int(self.headers.get("Content-Length") or 0)
        try:
            about = dict(loop=loop, late=float(self.headers.get("X-Late", 0)), headphones=self.headers.get("X-Headphones") == "1")
            if self.where() == "hum/take":
                about["at"] = float(self.headers.get("X-At", 0))
            else:
                line = json.loads(self.headers.get("X-Turns", ""))
                about |= dict(up=int(self.headers.get("X-Up", 0)), unit=int(line["unit"]), turns=[[float(v) for v in t] for t in line["turns"]])  # [seconds into the recording, into the song, how long]
        except (ValueError, KeyError, TypeError):
            return self.send(400, b"what loop was it?")
        name = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{os.urandom(4).hex()}--{loop}"
        if not NAME.fullmatch(name) or not any((LOOPS / f"{loop}{end}.flac").exists() for end in ("", "+0")):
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
        (TAKES / f"{name}.json").write_text(json.dumps(about))
        part.rename(TAKES / f"{name}.wav")
        if "at" in about:
            threading.Thread(target=sing_back, args=(name,), daemon=True).start()
        self.send(201, json.dumps(dict(take=name, bytes=size)).encode(), "application/json")

    def send(self, code, body, kind="text/html; charset=utf-8", more=()):
        """body: bytes, or (file, from where, how many) for something too big to hold, which goes out a block at a time"""
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(body[2] if isinstance(body, tuple) else len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Accept-Ranges", "bytes")
        for k, v in dict(more).items():
            self.send_header(k, v)
        self.end_headers()
        if not isinstance(body, tuple):
            return self.wfile.write(body)
        path, first, left = body
        try:
            with path.open("rb") as f:
                f.seek(first)
                while left and (block := f.read(min(left, 1 << 20))):
                    self.wfile.write(block)
                    left -= len(block)
        except (BrokenPipeError, ConnectionResetError):  # a player that skips ahead hangs up on what it no longer wants
            self.close_connection = True

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    PAGES.mkdir(parents=True, exist_ok=True)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8797
    print(f"pages on http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Pages).serve_forever()
