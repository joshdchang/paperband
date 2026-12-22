"""soundings [-s SONG] film [-f NAME] COMMAND

  new                            a film folder in this song, from the starter
  new "Title" song.wav [stems]   the same for a song that is only audio: makes songs/<title>/ for it
  listen [bpm beats first]       the song as numbers and a picture; from its score when it has one, else measured (give the tempo if you know it)
  licence ID ...                 which Mixkit clips are free to use
  clip NAME FILE [--person] [--crop x y w] [--from s] [--long s]    trace a clip; look at film/plates/NAME.jpg

  sets [workers] [PLACE ..]      build and light the 3D places in film/sets/places.py; draws what isn't drawn yet
                                 (a place with a car twice: PLACE is its light, PLACE_id which parts are the car)
  sets PLACE:24 ..               one still of each, one second in, to look at first, in film/sets/still/

  peek COLS t t t ...            those moments side by side in film/out/peek.jpg
  render [workers] [t0 t1]       draw what isn't drawn yet
  redo t0 t1                     forget those seconds, so render draws them again
  strip | check                  a still every 0.75 s; missing, black, frozen or flashing frames
  encode [version]               full size and 720p in Downloads, with the song; older files are kept
  finish [workers] [version]     render, check, strip, encode
  keep "what changed"            put this version's drawing code aside

  setup [sets]                   make the paper and wax, say what is missing; with sets, fetch Blender (1 GB) for lit places

-f NAME works on film/NAME.py instead of film/film.py: another version of the film in the same folder, with its own frames."""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):  # each worker draws alone; set before numpy is read
    os.environ[k] = "1"


def new(args):
    from .. import ROOT, SONG
    from ..cli import folder

    home, title, audio = SONG, "", None
    if args:
        title, audio = args[0], Path(args[1]) if len(args) > 1 else sys.exit('soundings film new "Title" song.wav [stems folder]')
        if not audio.is_file():
            sys.exit(f"no such song: {audio}")
        home = ROOT / "songs" / folder(title).lower()
        if (home / "song/score.py").exists():
            sys.exit(f"{home.name} has a score: cd {home} && soundings film new")
    elif not (home / "song/score.py").exists():
        sys.exit('run this inside a song\'s folder, or: soundings film new "Title" song.wav [stems folder]')
    film = home / "film"
    if film.exists():
        sys.exit(f"{film} already exists. Carry on in that folder")
    if not title:
        scope = {}
        exec((home / "song/__init__.py").read_text(), scope)
        title = scope["TITLE"]
    shutil.copytree(Path(__file__).with_name("starter"), film, ignore=shutil.ignore_patterns("__pycache__"))
    for p in film.iterdir():
        p.write_text(p.read_text().replace("@TITLE@", title))
    if audio:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-ar", "48000", "-c:a", "pcm_s24le", str(film / "song.wav")], check=True, timeout=120)
        (film / "song.json").write_text(json.dumps(dict(title=title)))
        if len(args) > 2:
            (film / "stems").symlink_to(Path(args[2]).resolve())
        if words := sorted(audio.resolve().parent.glob("*.lrc")):
            shutil.copy2(words[0], film / "words.lrc")
    setup([])
    print(f"{film} is ready. film.py is a placeholder.")
    return again(home, "listen")


def again(home, *args):
    """Run another film command, on a song that was not there when this one started."""
    return subprocess.run([sys.executable, "-m", "soundings.video", *args], env=os.environ | dict(SOUNDINGS_SONG=str(home), PYTHONPATH=str(home))).returncode


BLENDER = "bpy==5.3.1"


def setup(args):
    from .. import MODELS
    from . import BANK, MATTE, engine, wax

    if "sets" in args and not (MODELS / "blender/bin/python").exists():
        for cmd in (["uv", "venv", "-q", "-p", "3.13", str(MODELS / "blender")], ["uv", "pip", "install", "-q", "-p", str(MODELS / "blender"), BLENDER, "numpy", "--extra-index-url", "https://download.blender.org/pypi/"]):
            subprocess.run(cmd, check=True, timeout=1800)

    if not (BANK / "tex/grain.npy").exists():
        print("making the paper, wax and grain, once")
        engine.build()
    if not (BANK / "tex/crayon3.npy").exists():
        print("rubbing the crayon sheets, once")
        wax.build()
    for p in (MATTE, BANK / "fonts/ReenieBeanie.ttf"):
        if not p.exists():
            print(f"missing: {p} (banks/README.md says where it comes from)")
    return 0


def sets(args):
    """Each place is one process with two threads: building it costs more than drawing one frame of it."""
    from concurrent.futures import ThreadPoolExecutor

    from .. import MODELS
    from . import HERE

    python, places = MODELS / "blender/bin/python", HERE / "sets/places.py"
    if not places.exists():
        sys.exit("no lit places in this film: film/sets/places.py. The Static film has thirty to look at")
    if not python.exists():
        sys.exit("Blender isn't here yet: soundings film setup sets")
    workers = int(args.pop(0)) if args and args[0].isdigit() else 6
    every = re.findall(r"(\w+)=", re.search(r"^SETS=dict\((.*?)\*\*", places.read_text(), re.M)[1]) if not args else args
    if not args:  # families of places, like prints2 to prints10
        for stem, numbers in re.findall(r"f'(\w+)\{n\}':\w+\(n\) for n in \(([\d,]+)\)", places.read_text()):
            every += [stem + n for n in numbers.split(",")]
    env = os.environ | dict(PLACES=str(places), TH="2", LD_LIBRARY_PATH=str(MODELS / "blender/x11"))  # x11: the window libraries a server lacks

    def one(job):
        name, _, k = job.partition(":")
        out = HERE / ("sets/still" if k else "sets/out")
        r = subprocess.run([str(python), str(Path(__file__).with_name("lit.py")), str(out), name, *([k, str(int(k) + 1)] if k else [])], env=env, capture_output=True, text=True, timeout=3600)
        good = r.returncode == 0 and f"SET {name}" in r.stdout
        print(name, "ok" if good else "FAILED\n" + "\n".join((r.stderr or r.stdout).splitlines()[-6:]), flush=True)
        return good

    with ThreadPoolExecutor(workers) as crew:
        return not all(list(crew.map(one, every)))


def licence(args):
    """Read each clip's own licence label, slowly, because the site refuses bursts."""
    from . import HERE

    d = HERE / "ref/lic"
    d.mkdir(parents=True, exist_ok=True)
    for i in args:
        p = d / f"{int(i)}.html"
        if not p.exists() or not p.stat().st_size:
            subprocess.run(["curl", "-sL", "--max-time", "20", "-A", "Mozilla/5.0", f"https://mixkit.co/free-stock-video/clip-{int(i)}/", "-o", str(p)])
            time.sleep(2.5)
        label = re.search(r'data-license="([A-Za-z]*)"', p.read_text(errors="ignore") if p.exists() else "")
        print(i, label[1] if label else f"UNKNOWN: treat as not allowed; delete {p} and try again")
    return 0


def encode(args):
    from .. import DOWNLOADS, SONG
    from ..cli import folder
    from . import check, draw

    draw.load()
    if gone := [f for f in range(draw.song.N) if not draw.name(f).exists()]:
        sys.exit(f"{len(gone)} frames are missing, the first at {gone[0] / 24:.1f} s: soundings film render")
    title = folder(draw.song.S["title"])
    out, audio = DOWNLOADS / title / "Video", SONG / draw.song.S["audio"]
    if not audio.exists():
        sys.exit(f"the song isn't there: {audio}")
    version = args[0] if args else "" if draw.WHICH == "film" else draw.WHICH
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for size, crf, scale, sound, threads in (("", "18", "", "320k", "6"), ("-720p", "25", "1280:720:", "192k", "4")):
        to = out / f"{title}{'-' + version if version else ''}{size}.mp4"
        part = to.with_suffix(".part.mp4")
        cap = [] if size else ["-maxrate", "24M", "-bufsize", "48M"]
        cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", str(draw.FRAMES / "%05d.jpg"), "-i", str(audio), "-c:v", "libx264", "-preset", "medium", "-crf", crf, *cap]
        cmd += ["-vf", f"scale={scale}out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
        jobs.append((to, part, subprocess.Popen([*cmd, "-c:a", "aac", "-b:a", sound, "-movflags", "+faststart", "-threads", threads, str(part)])))
    if any([job.wait() for *_, job in jobs]):
        return 1
    for to, part, _ in jobs:
        if to.exists():
            (out / "earlier").mkdir(exist_ok=True)
            to.replace(out / "earlier" / f"{to.stem}-{time.strftime('%m-%d-%H%M%S')}.mp4")
        part.replace(to)
    return check.videos([to for to, *_ in jobs])


def finish(args):
    """Start this in the background. A film that fails its check is not encoded."""
    from . import check, draw

    if draw.render(args[:1] or ["8"]):
        return 1
    bad = check.frames()
    draw.strip([])
    return bad or encode(args[1:])


def keep(args):
    from . import HERE

    n = len(list((HERE / "versions").glob("v*"))) + 1
    d = HERE / f"versions/v{n}"
    shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("versions", "out", "plates", "ref", "stems", "__pycache__", "*.wav"))
    (d / "what-changed.txt").write_text(" ".join(args) + "\n")
    print("kept as", d)
    return 0


def main(args):
    if args[:1] == ["-f"]:
        os.environ["SOUNDINGS_FILM"], args = args[1].removesuffix(".py"), args[2:]
    what, *rest = args or ["help"]
    here = dict(new=new, setup=setup, sets=sets, licence=licence, encode=encode, finish=finish, keep=keep)
    if what not in (*here, "listen", "clip", "peek", "render", "redo", "strip", "check"):
        print(__doc__)
        return what not in ("help", "-h", "--help")
    from .. import BUILD
    from . import HERE

    if what not in ("new", "setup") and not HERE.is_dir():
        sys.exit("no film here. Run this inside a song's folder that has one, name the song with -s, or start one: soundings film new")
    os.nice(10)
    if HERE.is_dir():
        os.environ.setdefault("NUMBA_CACHE_DIR", str(BUILD / "numba"))
    if what in here:
        return here[what](rest)
    from . import check, clip, draw, listen

    return dict(listen=listen.main, clip=clip.main, peek=draw.peek, render=draw.render, redo=draw.redo, strip=draw.strip, check=lambda _: check.frames())[what](rest)


if __name__ == "__main__":
    sys.exit(int(main(sys.argv[1:]) or 0))
