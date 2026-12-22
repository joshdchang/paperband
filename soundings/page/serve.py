"""Serve the listening pages, and nothing else in this folder: soundings serve [port]."""
import html
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .. import PAGES


class Pages(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        name = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).strip("/").removeprefix("soundings").strip("/")
        if not name:
            rows = "".join(f'<li><a href="{urllib.parse.quote(p.name)}">{html.escape(p.stem.replace("-", " "))}</a></li>' for p in sorted(PAGES.glob("*.html"), key=lambda p: -p.stat().st_mtime))
            return self.send(200, f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><base href='/soundings/'><title>Soundings</title><style>body{{font:18px/1.6 system-ui;margin:40px auto;max-width:34em;padding:0 16px;color-scheme:light dark}}li{{list-style:none}}ul{{padding:0}}</style><h1>Soundings</h1><ul>{rows}</ul>".encode())
        page = PAGES / name
        if page.suffix != ".html" or page.parent != PAGES or not page.is_file():
            return self.send(404, b"no such page")
        self.send(200, page.read_bytes())

    def send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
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
