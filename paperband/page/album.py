"""Several songs on one page, one after the other, each with its own scene, colours and words: paperband album albums/NAME.json

The file says the album's title, its slug and its songs in order: {"slug", "of": what it is made of, "about": one sentence}. Everything else is taken from each song's own page, so a song is finished first (paperband mix final, paperband page).
The sound isn't inside this page as it is in a song's: eight songs would be 80 MB before the first note. It is beside it, in site/album/."""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .. import LINK, PAGES, ROOT

HERE = """
import json
from song import TITLE, page as p
from song.score import SCORE as s
from paperband.page import maker
print("ALBUM" + json.dumps(dict(title=TITLE, look=p.LOOK, cue=p.CUE, beat=s.U, zero=s.lead, rows=[line for _, line in maker.words()])))
"""


def about(song):
    """What a song's own page knows about it, asked from inside the song."""
    home = ROOT / "songs" / song["slug"]
    env = os.environ | dict(PAPERBAND_SONG=str(home), PYTHONPATH=f"{home}:{ROOT}")
    done = subprocess.run([sys.executable, "-c", HERE], cwd=home, env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, f"{song['slug']}: {done.stderr[-600:]}"
    mp3 = home / "build/print" / f"{song['slug']}.mp3"
    (PAGES / "album").mkdir(parents=True, exist_ok=True)
    shutil.copy2(mp3, PAGES / "album" / mp3.name)
    long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True, check=True).stdout)
    said = json.loads(next(row for row in done.stdout.splitlines() if row.startswith("ALBUM"))[5:])
    return song | said | dict(long=long, sound=f"album/{mp3.name}?{int(mp3.stat().st_mtime)}", scene=(home / "song/scene.js").read_text())


def build(file):
    album = json.loads(Path(file).read_text())
    with ThreadPoolExecutor(3) as crew:
        songs = list(crew.map(about, album["songs"]))
    scenes = ",\n".join(f"(() => {{ {s.pop('scene')}\nreturn scene }})()" for s in songs)  # each in a room of its own: they all call themselves scene
    clock = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
    rows = "".join(f'<li><button class="song" data-n="{i}"><b>{html.escape(s["title"])}</b><time>{clock(s["long"])}</time><span class="of">{html.escape(s["of"])}</span><span class="about">{html.escape(s["about"], quote=False)}</span></button>'
                   f'<a href="{s["slug"]}.html">All its words, and the band alone</a></li>' for i, s in enumerate(songs))
    fill = dict(TITLE=html.escape(album["title"]), SONGS=json.dumps(songs, ensure_ascii=False).replace("</", "<\\/"), SCENES=scenes, ROWS=rows, LOOK=" ".join(f"--{k}:{v};" for k, v in songs[0]["look"].items()))
    out = PAGES / f"{album['slug']}.html"
    out.write_text(re.sub(r"\{\{([A-Z]+)\}\}", lambda m: fill[m[1]], Path(__file__).with_name("album.html").read_text()))
    print(f"{LINK}/{out.name}", f"{len(songs)} songs, {clock(sum(s['long'] for s in songs))}")


if __name__ == "__main__":
    build(sys.argv[1])
