"""Fetches banks/marching, which instruments/marching.py plays: python banks/tools/marching.py. What is there already is left alone. All CC0, nothing to credit:
  Versilian Community Sample Library, https://github.com/sgossner/VCSL        drums, cymbals, whistle
  VSCO 2 Community Edition, https://github.com/sgossner/VSCO-2-CE              brass (its file names are an octave low, all but the old trombone's)
  Frankensnare by Karoryfer, https://github.com/sfzinstruments/karoryfer.frankensnare     the tight snares
No free library of a real drumline was found in December 2026: these are single drums, and the line is made in instruments/marching.py."""
import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path(__file__).resolve().parents[1] / "marching"
WANT = {
    "sgossner/VCSL/master": [("drum3_marching", "snare_marching"), ("tenor_higher", "tenor_high"), ("tenor_lower", "tenor_low"), ("Clash Cymbals", "clash"), ("Struck Membranophones/Bass Drum 1/", "bass1"), ("Bass Drum 2/.*hit", "bass2"),
                             ("Struck Membranophones/Tom 1", "tom1"), ("Struck Membranophones/Tom 2", "tom2"), ("Ball Whistle", "whistle")],
    "sgossner/VSCO-2-CE/master": [("Trumpet/stac", "trumpet"), ("Tenor Trombone/stac", "trombone"), ("Tuba/stac", "tuba"), ("Tuba/sus", "tuba_long"), ("Trumpet/sus/", "trumpet_long"), ("Tenor Trombone/sus", "trombone_long"), ("F Horn/sus", "horn_long"),
                                  ("F Horn/stac", "horn"), ("OldTrombone/Short", "oldtrombone")],
    "sfzinstruments/karoryfer.frankensnare/main": [("Samples/13b_(basic|rimshot)/(top|btm)", "snare_13"), ("Samples/14a_rimshot/(top|btm)", "snare_14")]}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "song-sample-fetch/1.0"}), timeout=60).read()


def jobs():
    for repo, rows in WANT.items():
        name, _, branch = repo.rpartition("/")
        for q in json.loads(get(f"https://api.github.com/repos/{name}/git/trees/{branch}?recursive=1"))["tree"]:
            folder = next((to for pat, to in rows if re.search(pat, q["path"])), None)
            if folder and re.search(r"\.(wav|flac)$", q["path"]):
                yield f"https://raw.githubusercontent.com/{repo}/{urllib.parse.quote(q['path'])}", HOME / folder / Path(q["path"]).name


def fetch(job):
    url, to = job
    if not to.exists():
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(get(url))


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as crew:
        print(len(list(crew.map(fetch, jobs()))), "recordings in", HOME)
