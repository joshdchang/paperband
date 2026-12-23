"""Several songs on one page, and the server that hands out their sound a piece at a time."""
import json
import re
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from paperband.page import album, serve

SOUND = bytes(range(256)) * 4


@pytest.fixture
def ask(tmp_path, monkeypatch):
    (tmp_path / "album").mkdir()
    (tmp_path / "album/a-song.mp3").write_bytes(SOUND)
    (tmp_path / "album/notes.txt").write_text("no")
    monkeypatch.setattr(serve, "PAGES", tmp_path)
    monkeypatch.setattr(serve, "LOOPS", tmp_path / "hum")
    server = ThreadingHTTPServer(("127.0.0.1", 0), serve.Pages)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def get(path, **headers):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{server.server_port}/paperband/{path}", headers=headers), timeout=5) as r:
                return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers
    yield get
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize("wanted, first, last", [("bytes=0-99", 0, 99), ("bytes=1000-", 1000, 1023), ("bytes=-24", 1000, 1023), ("bytes=900-9999", 900, 1023)])
def test_a_phone_gets_the_piece_it_asks_for(ask, wanted, first, last):
    code, body, headers = ask("album/a-song.mp3", Range=wanted)
    assert (code, body, headers["Content-Range"]) == (206, SOUND[first: last + 1], f"bytes {first}-{last}/{len(SOUND)}")


def test_whole_past_the_end_and_nothing_else(ask):
    assert ask("album/a-song.mp3")[:2] == (200, SOUND)
    assert ask("album/a-song.mp3", Range="bytes=5000-")[0] == 416
    assert [ask(p)[0] for p in ("album/notes.txt", "album/..%2falbum%2fa-song.mp3", "album/none.mp3")] == [404, 404, 404]


def test_a_film_goes_out_in_pieces_too(ask, tmp_path):
    film = SOUND * 3000  # longer than one block
    (tmp_path / "film").mkdir()
    (tmp_path / "film/a.mp4").write_bytes(film)
    code, body, headers = ask("film/a.mp4", Range="bytes=700-")
    assert (code, body == film[700:], headers["Content-Type"]) == (206, True, "video/mp4")
    assert ask("film/a.mp4")[1] == film


def test_the_page_has_every_song_and_each_its_own_scene(tmp_path, monkeypatch):
    def about(song):
        return song | dict(title=song["slug"].title(), look=dict(ground="#000", light="#fff"), cue={"at": 1}, beat=.5, zero=0., rows=[[[[1., 1.4, "hey</script>"]]]], long=61., sound="album/x.mp3", scene=f"function scene() {{ return '{song['slug']}' }}")
    monkeypatch.setattr(album, "about", about)
    monkeypatch.setattr(album, "PAGES", tmp_path)
    (tmp_path / "a.json").write_text(json.dumps(dict(title="Two & two", slug="two", songs=[dict(slug=s, of="this & that", about="It's so.") for s in ("one", "other")])))
    album.build(tmp_path / "a.json")
    page = (tmp_path / "two.html").read_text()
    assert not re.search(r"\{\{[A-Z]+\}\}", page) and page.count("</script>") == 1
    assert page.count("return scene })()") == 2 and page.count('class="song"') == 2 and "1:01" in page and "Two &amp; two" in page
