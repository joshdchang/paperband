"""Write-only vocal inbox for the tailnet version of the singing room."""

import json
import os
import re
import struct
import tempfile
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
PORT = 47865
BASE = "/birds-vocals"
ORIGIN = "https://kraken.tail922cf9.ts.net"
VAULT = ROOT / "takes" / "birds"
MAX_SIZE = 44 + 2 * 192000 * 6
MAX_TAKES = 300
WAV = struct.Struct("<4sI8sIHHIIHH4sI")
LOCK = threading.Lock()


def page():
    guide = json.loads((ROOT / "build/arrival/vocals/data.json").read_bytes())
    guide["upload"] = BASE + "/take"
    template = Path(__file__).with_name("vocals.html").read_text()
    return template.replace(
        "__SESSION__", json.dumps(guide, separators=(",", ":"))
    ).encode()


def valid_audio(data):
    if not WAV.size < len(data) <= MAX_SIZE:
        return False
    fields = WAV.unpack_from(data)
    hz = fields[6]
    count = len(data) - WAV.size
    return (
        8000 <= hz <= 192000
        and count % 2 == 0
        and hz * 0.3 <= count <= hz * 12
        and fields
        == (
            b"RIFF",
            len(data) - 8,
            b"WAVEfmt ",
            16,
            1,
            1,
            hz,
            hz * 2,
            2,
            16,
            b"data",
            count,
        )
    )


def store(folder, data, uid, key, number):
    # Never trust a client filename. A repeated request with the same ID is safe
    # if the complete file matches the one already on disk.
    with LOCK:
        previous = next(folder.glob(f"*_{uid}.wav"), None)
        if previous:
            if previous.read_bytes() != data or not previous.name.endswith(
                f"_{key}_{number}_{uid}.wav"
            ):
                return 409
            return 200
        if sum(1 for _ in folder.glob("*.wav")) >= MAX_TAKES:
            return 507
        now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        dst = folder / f"{now}_{key}_{number}_{uid}.wav"
        with tempfile.NamedTemporaryFile(dir=folder, prefix=".writing-") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            f.seek(0)
            if f.read() != data:
                raise OSError("Incomplete vocal")
            os.link(f.name, dst)
        d = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(d)
        finally:
            os.close(d)
        return 201


class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    request_queue_size = 12
    permits = threading.BoundedSemaphore(8)

    def process_request(self, request, address):
        if not self.permits.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            request.settimeout(15)
            super().process_request(request, address)
        except BaseException:
            self.permits.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.permits.release()


class Room(BaseHTTPRequestHandler):
    server_version = "Soundings"
    sys_version = ""

    def log_message(self, *args):
        pass

    def reply(self, status, body=b"", content="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Permissions-Policy", "microphone=(self), camera=(), geolocation=()"
        )
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline' data:; worker-src data:; connect-src 'self' data:; media-src blob: data:",
        )
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def route(self):
        path = urlsplit(self.path).path
        if path == BASE or path.startswith(BASE + "/"):
            return path[len(BASE) :] or "/"
        return path

    def do_GET(self):
        if self.route() == "/":
            return self.reply(200, self.server.page, "text/html; charset=utf-8")
        return self.reply(404)

    do_HEAD = do_GET

    def do_POST(self):
        if self.route() != "/take":
            return self.reply(404)
        origin = self.headers.get("Origin")
        site = self.headers.get("Sec-Fetch-Site")
        mode = self.headers.get("Sec-Fetch-Mode")
        # A Firefox tab loaded under the old no-referrer policy sends a null
        # Origin. Only permit that case with both browser-set same-origin
        # signals and the recorder's custom WAV headers checked below.
        legacy = origin == "null" and site == "same-origin" and mode == "same-origin"
        if site not in (None, "same-origin") or (origin != ORIGIN and not legacy):
            return self.reply(403)
        if self.headers.get_content_type() != "audio/wav":
            return self.reply(415)
        sizes = self.headers.get_all("Content-Length", [])
        if (
            "Transfer-Encoding" in self.headers
            or len(sizes) != 1
            or not re.fullmatch(r"[0-9]{1,8}", sizes[0])
        ):
            return self.reply(400)
        n = int(sizes[0])
        if n > MAX_SIZE:
            return self.reply(413)
        uid = self.headers.get("X-Take-Id", "")
        key = self.headers.get("X-Take-Key", "")
        number = self.headers.get("X-Take-Number", "")
        if (
            not re.fullmatch("[0-9a-f]{32}", uid)
            or key not in ("C", "F")
            or not re.fullmatch("[1-9][0-9]{0,3}", number)
        ):
            return self.reply(400)
        try:
            body = self.rfile.read(n)
        except TimeoutError:
            return self.reply(408)
        if len(body) != n or not valid_audio(body):
            return self.reply(422)
        try:
            status = store(self.server.folder, body, uid, key, number)
        except OSError:
            return self.reply(503)
        if status not in (200, 201):
            return self.reply(status)
        return self.reply(status, json.dumps({"saved": uid, "bytes": n}).encode())


if __name__ == "__main__":
    os.umask(0o077)
    VAULT.mkdir(parents=True, exist_ok=True, mode=0o700)
    if VAULT.stat().st_mode & 0o077:
        raise SystemExit("Vocal directory must be private.")
    with Server(("127.0.0.1", PORT), Room) as server:
        server.page = page()
        server.folder = VAULT
        server.serve_forever()
