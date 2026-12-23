"""One command for everything: `soundings help`. Run it inside a song's folder, or name the song: `soundings -s stay-till-the-static mix`."""
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-m"]
HELP = """soundings [-s SONG] COMMAND        inside a song's folder, or with its name

start
  new "Title"                    a fresh song in songs/, from the starter
  new "Title" score              the same with nobody singing: an instrument has the lead (GUIDE.md)
  songs                          every song here, and what he said about it
  taste [...]                    what he has loved and disliked; soundings taste help

his humming and his singing
  loops [NAME ..]                play loops/NAME.txt round and round with nobody singing, and put it on the humming page
  take [NAME ..]                 what he hummed: no name lists them; a name sings it back in the program's voice and writes its notes as a page writes them
  gestures [FOLDER ..]           measure how he moves from everything he has hummed, so that any lead can move that way (gestures=Gestures)
  sung SONG [KEY]                what he sang on the singing page, the best try of every line, finished and put over the song's own band (private/sung/SONG+KEY). KEY: semitones over the song's own, as the page has it; the one he sang in last if left out

write
  read [SECTION [2-4]] ..        the song's page as it plays: her words over her notes over every player, all in the same columns
  hooks [FILE] [ask]             every hook in song/hooks.txt sung over the same small band, beside the numbers of ones he loves; ask makes the blind test
  score                          check words, breath, range, stress and chords before any sound

play
  instruments [NAME ..] [setting=value ..]   everything that can be played, how, and what it can be told; with names, a phrase on each to listen to
  render [fresh] [NAME ..]       let these players play; no names is everybody. Whoever would play what is already there is left out (made.py), unless it says fresh
  round [NAME ..]                render those, mix, run every check together, draw build/look.png
  try NAME                       a copy of the song in tries/NAME to change and mix on its own

who has the lead is one word in the song's voice.py, sung_by(WHO, s, TUNE, HOW, ..) (voice/lead.py):
  hum                            no words, only vowels: the one to sing over
  said                           the words near a whisper, on the tune; or the name of who says them (af_nicole, am_michael ..)
  tenor boy deep uncle rough him | treble girl alto high aunt gran       the words sung, by a man | by a woman who doesn't exist
  sing [SECTION ..] [who= steps=]    try somebody on a few sections, kept in build/sung; sing words: how each word will be said; sing check; sing setup

mix
  mix [final]                    mix and print the report; final also makes the band-only version
  mix pre..chorus                only that passage, to try levels (run a whole mix once first)
  mix hum                        the player called hummed where the lead stands, for somebody to sing over: SONG-hummed
  mix quick                      only the song, without the figures
  pace [final]                   where the mix spends its time

measure
  tune | rub | look | last       pitch and timing; clashes; a picture; the exact files
  records [SECTION ...]          how it is produced beside four records he sent, octave by octave, and who each gap comes from
  journey A.mp3 B.mp3            how songs travel, side by side
  alive LINE.wav [ANOTHER.wav]   one player alone, beside the figures of lines he has liked and disliked: is it steady, warm, one breath?
  space OURS.wav [RECORD.mp3]    how full the sides of a whole mix are, and when a record is fuller than ours
  mask SECTION                   who is in front of the singer
  blame SECTION [a+b only:c+d]   which sound makes a section come across the way it does
  ears | name FILE "a" "b"       what a listening model would call each section, or one sound
  names FILE ..                  what it would call each of many recordings, from a list of ordinary things

ask a listener: each of these makes unnamed clips and a brief for somebody who can hear (listen/blind.py)
  blind [OTHER.mp3 ...]          the whole song, in pieces, among pieces of others
  ends A.mp3 B.mp3 ..            only how each song begins and how it ends: which stops you, which would you skip, which two are the same trick
  audition FROM LONG A B ..      the same passage of several versions, evened, each of them twice, for ranking; "audition playing FROM .." when nobody sings, "singing" for a man alone, "finished" for how his voice is finished
  players A B ..                 one passage each: what is every instrument, is a person playing it, what gives it away
  flaws FROM TO FILE             one voice alone: every place it drops out, crackles or sounds processed
  machine LONG FILE@FROM ...     ("picked" before LONG: a guitar) one instrument bare beside a real player of it: which is the machine, and at what second
  point "WORD" FROM LONG FOLDER  he said a word about the sound: which player is it? the passage whole, and every stem in FOLDER alone

find sounds
  gather find "words" | ID ..    22,000 recordings free to use (FSD50K and two film-effects libraries): find some, fetch some
  found [look NAME ..]           what this song and the banks hold: length, loud moments, notes
  cast NAME .. | sheet OUT.png NAME.. | pitches NAME:from:to     what is in a recording
  hits NAME[:from:to] ..         every separate hit: when, how long, how bright, what notes
  tone NAME [low high] | tone NAME:from:to ..                    steady notes in a recording; the overtones of one
  split NAME FILE [from]         split 40 s of a reference for measuring (private/), then: reference NAME [bpm], singer NAME BPM

finish
  page                           build and publish the listening page
  shots W H t ..  | press        photograph the page; press its buttons
  keep "note" | deliver          put a version aside; copy the finished files to Downloads
  album albums/NAME.json         several finished songs on one page, one after the other
  film [...]                     make the music video; soundings film help
  picture VIDEO [lay]            score a video that exists: its cuts, the tempos that fit them, which bar and beat of this song each falls on; lay puts the finished mix under it

the program itself
  same OTHER [SONG ..]           after changing it: every stem and mix rendered again and compared, sample for sample, with a second checkout as it was
  guitars [FOLDER] [picked ..]   passages of our own that ask a lot of the guitars, the electric, the 12-string, the banjo and the mandolin; run it before and after changing one
  setup                          build the engine, say what is missing
  banks get [NAME ..] | pack     fetch the recorded instruments; pack them for a release
  serve                          serve the listening pages
"""


def song_home(name=None, film=False):
    """The song's folder. A film can also belong to a song that is only audio, with no score here."""
    there = lambda d: (d / "song/score.py").is_file() or (film and (d / "film/film.py").is_file())
    if name:
        home = next((p for p in (Path(name), ROOT / "songs" / name) if there(p)), None)
        return home.resolve() if home else sys.exit(f"no song called {name}; there is: {' '.join(sorted(p.parent.parent.name for p in ROOT.glob('songs/*/song/score.py')))}")
    here = Path.cwd()
    return next((d for d in (here, *here.parents) if there(d)), None)


class Song:
    """A song's folder and the commands that work on it."""

    def __init__(self, home):
        self.home = home
        self.build = home / "build"
        self.print = self.build / "print"
        self.log = self.build / "log"
        for d in (self.print, self.log):
            d.mkdir(parents=True, exist_ok=True)
        says = (home / "song/__init__.py").read_text()
        scope = {}
        exec(says, scope)  # two plain strings
        self.title, self.slug = scope["TITLE"], scope["SLUG"]
        self.env = os.environ | dict(
            SOUNDINGS_SONG=str(home), PYTHONPATH=str(home), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", NUMBA_CACHE_DIR=str(ROOT / "build/numba"),
            # On a busy machine a mix spent 95% of its time asking for fresh memory. Keep what it has and skip huge pages: ten times less of that.
            MALLOC_ARENA_MAX="1", MALLOC_MMAP_MAX_="0", MALLOC_TRIM_THRESHOLD_="9000000000", MALLOC_TOP_PAD_="200000000", NUMPY_MADVISE_HUGEPAGE="0")

    def run(self, module, *args, timeout=170, out=None, quiet=False):
        """Run a module of the package on this song. Its own process, so songs and settings never mix. Returns the exit code."""
        cmd = ["nice", "-n", "5", *PY, module, *map(str, args)]
        try:
            if out:
                with open(self.log / f"{out}.txt", "w") as f:
                    return subprocess.run(cmd, cwd=self.home, env=self.env, timeout=timeout, stdout=f, stderr=subprocess.DEVNULL if quiet else subprocess.STDOUT).returncode
            return subprocess.run(cmd, cwd=self.home, env=self.env, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            print(f"{module} was stopped after {timeout} s", file=sys.stderr)
            return 1

    def tail(self, name, n=40):
        p = self.log / f"{name}.txt"
        print("\n".join(p.read_text().splitlines()[-n:]) if p.exists() else f"(nothing from {name})")

    def heard(self, *args):
        """The listening model prints a lot of its own; keep only its answers."""
        code = self.run("soundings.check.ears", *args, out="heard-all", quiet=True)
        rows = [r[1:] for r in (self.log / "heard-all.txt").read_text().splitlines() if r.startswith("%")]
        (self.log / "heard.txt").write_text("\n".join(rows) or "(the listening model said nothing: is it installed? soundings setup)")
        return code


def render(s, args):
    code = s.run("soundings.parts", *args, timeout=6 * 3600, out="render")
    s.tail("render", 200)
    return code


def mix(s, args):
    return s.run("song.mix", *args, timeout=560)


def round_(s, args):
    if (args or not (s.build / "parts").is_dir()) and render(s, args):
        return 1
    if mix(s, ["final"]):
        return 1
    wav, mp3, band = (str(s.print / f"{s.slug}{x}") for x in (".wav", ".mp3", "-band-only.mp3"))
    jobs = [lambda: s.run("soundings.check.tune", out="tune"), lambda: s.run("soundings.check.rub", out="rub"), lambda: s.run("soundings.check.look", wav, s.build / "look.png", out="look"),
            lambda: s.run("soundings.check.last", mp3, band, out="last"), lambda: s.heard("song", wav)]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda j: j(), jobs))
    for name in ("tune", "rub", "look", "last", "heard"):
        print("---", name)
        s.tail(name)
    return 0


def split(s, args):
    name, path, start = args[0], args[1], args[2] if len(args) > 2 else "0"
    d = s.home / "private" / name
    d.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", start, "-t", "40", "-i", path, "-vn", "-ar", "44100", "-ac", "2", "-c:a", "pcm_f32le", str(d / "mix.wav")], check=True, timeout=90)
    code = s.run("soundings.check.split", d, timeout=400, out="split")
    s.tail("split", 3)
    return code


def link(s):
    from . import LINK
    return f"{LINK}/{s.slug}.html"


def page(s, args):
    if not (s.print / f"{s.slug}-band-only.wav").exists() and mix(s, ["final"]):
        return 1
    if s.run("soundings.page.maker"):
        return 1
    from . import PAGES
    got = subprocess.run(["curl", "-s", "--max-time", "20", link(s)], capture_output=True).stdout
    here = got == (PAGES / f"{s.slug}.html").read_bytes()  # any other app at that address would answer too
    print(link(s), "is up" if here else "IS NOT THIS PAGE: is the page server running? soundings serve")
    return not here


def browser(s, width):
    def ask(*args):
        got = subprocess.run(["agent-browser", "--session", f"{s.slug}-{width}", *map(str, args)], capture_output=True, text=True, timeout=40)
        return (got.stdout + got.stderr).strip()
    return ask


def shots(s, args):
    w, h, *times = args
    ask, out = browser(s, w), s.build / "shots"
    out.mkdir(exist_ok=True)
    ask("set", "viewport", w, h, 2), ask("open", link(s))
    for t in times:
        print(ask("eval", f"new Promise(r=>{{a.pause();a.currentTime={t};setTimeout(()=>r('at '+a.currentTime+' s, page '+document.documentElement.scrollWidth+' wide in a window of '+innerWidth),700)}})"))
        ask("screenshot", out / f"{w}-{t}.png")
    ask("screenshot", "--full", out / f"{w}-whole.png")
    print(ask("errors"))
    ask("close")
    print(*sorted(map(str, out.glob(f"{w}-*"))), sep="\n")
    return 0


PRESS = (
    "['playing',!a.paused,'at',a.currentTime.toFixed(1),'of',full.duration.toFixed(1)].join(' ')",
    "(()=>{const p=[...document.querySelectorAll('#words p')].pop();if(!p)return 'no words';p.click();return new Promise(r=>setTimeout(()=>r(['clicked the last line, at',a.currentTime.toFixed(1),document.querySelector('#line').textContent].join(' ')),900))})()",
    "(()=>{const b=document.querySelector('#band');if(!b)return 'no band-only version';b.click();return new Promise(r=>setTimeout(()=>r(['band only',a===band,!band.paused,full.paused,a.currentTime.toFixed(1)].join(' ')),900))})()",
    "document.querySelector('[data-mark=good]').click();['marks',document.querySelector('#marks').children.length,'copy shown',!document.querySelector('#copy').hidden].join(' ')")


def press(s, args):
    """Press the page's real buttons and read back what happened."""
    ask = browser(s, "press")
    ask("set", "viewport", 1280, 850), ask("open", link(s)), ask("click", "#play"), ask("wait", 1500)
    for what in PRESS:
        print(ask("eval", what))
    print(ask("errors"))
    ask("close")
    return 0


def attempt(s, args):
    d = s.home / "tries" / (args[0] if args else sys.exit("which name?"))
    if d.exists():
        sys.exit(f"{d} is already there")
    (d / "build").mkdir(parents=True)
    shutil.copytree(s.home / "song", d / "song")
    for name in ("found", "private"):
        if (s.home / name).is_dir():
            (d / name).symlink_to(s.home / name)
    if (s.build / "parts").is_dir():  # links; rendering a player there replaces only the link
        shutil.copytree(s.build / "parts", d / "build/parts", copy_function=lambda a, b: Path(b).symlink_to(a))
    if (s.build / "notes").is_dir():
        shutil.copytree(s.build / "notes", d / "build/notes")
    print(f"change {d}/song, then: cd {d} && soundings round lead")
    return 0


def keep(s, args):
    from . import PAGES
    n = len(list((s.home / "versions").glob("v*"))) + 1
    d = s.home / f"versions/v{n}"
    d.mkdir(parents=True)
    for p in (s.print / f"{s.slug}.mp3", s.print / f"{s.slug}-band-only.mp3", PAGES / f"{s.slug}.html"):
        if p.exists():
            shutil.copy2(p, d)
    shutil.copytree(s.home / "song", d / "song")
    (d / "what-changed.txt").write_text(" ".join(args) + "\n")
    print("kept as", d)
    return 0


def deliver(s, args):
    """Copies for him, with whatever he already had put aside first."""
    from . import DOWNLOADS
    files = [s.print / f"{s.slug}.mp3", s.print / f"{s.slug}.wav", s.print / f"{s.slug}-band-only.mp3", s.print / "Lyrics.txt"]
    if gone := [p.name for p in files if not p.exists()]:
        sys.exit(f"missing {gone}: run soundings mix final and soundings page first")
    d = DOWNLOADS / folder(s.title)
    if had := [p for p in d.glob("*") if p.is_file()]:
        old = d / "earlier" / time.strftime("%m-%d-%H%M")
        old.mkdir(parents=True, exist_ok=True)
        for p in had:
            shutil.copy2(p, old)
    d.mkdir(parents=True, exist_ok=True)
    for p in files:
        shutil.copy2(p, d)
    keep(s, ["delivered", time.strftime("%b %d %H:%M")])
    s.run("soundings.check.last", d / f"{s.slug}.mp3", d / f"{s.slug}-band-only.mp3")
    print(*sorted(d.glob("*.*")), sep="\n")
    return 0


def folder(title):
    return re.sub(r"[^A-Za-z0-9]+", "-", re.sub(r"['’]", "", title)).strip("-")


def new(args):
    from . import PAGES
    title = args[0] if args else sys.exit('soundings new "Title", or soundings new "Title" score when nobody sings')
    slug = folder(title).lower()
    home = ROOT / "songs" / slug
    if home.exists() or (PAGES / f"{slug}.html").exists():
        sys.exit(f"there is already a {slug}: pick another title")
    for start in ("starter", *(["starter-score"] if "score" in args[1:] else [])):  # a score is a song whose lead is an instrument: only what differs is kept twice
        shutil.copytree(ROOT / start, home, ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)  # compiled files are not text
    for p in home.rglob("*"):
        if p.is_file() and "@" in (t := p.read_text()):
            p.write_text(t.replace("@TITLE@", title).replace("@SLUG@", slug))
    print(f"{home} is ready. Its words, tune, players and page are placeholders.\ncd {home} && soundings score")
    return 0


def setup(args):
    """Build the engine and say what is missing, without fetching anything large on its own."""
    from . import BANKS, MODELS, engine
    from .person import engine as person
    subprocess.run(["cargo", "build", "--release"], cwd=ROOT / "native", check=True, timeout=600)
    engine.library()
    print("engine: built")
    needed = {
        "ffmpeg": shutil.which("ffmpeg"),
        "banks (soundings banks get)": (BANKS / "band/kick_soft/index.json").exists(),
        "somebody to sing the words (soundings sing setup, 1.5 GB)": person.here(),
        "somebody to say the words (python -m soundings.voice.whisper, 90 MB)": (MODELS / "kokoro/model_quantized.onnx").exists(),
        "listening model (uv sync --extra listen, then soundings ears once with HF_HUB_OFFLINE=0)": (MODELS / "hf").exists(),
        "page pictures: agent-browser": shutil.which("agent-browser")}
    for what, there in needed.items():
        print(("have     " if there else "missing  ") + what)
    return 0


def songs(args):
    from .taste import ledger
    said = ledger.by_song()
    for home in sorted(p.parent.parent for p in ROOT.glob("songs/*/song/__init__.py")):
        scope = {}
        exec((home / "song/__init__.py").read_text(), scope)
        rows = said.get(scope["SLUG"], [])
        print(f"{home.name:28s} {scope['TITLE']:32s} " + (f"\"{rows[-1]['words'][:90]}\"" if rows else "not heard yet"))
    return 0


ALONE = dict(new=new, setup=setup, songs=songs)
MACHINE = dict(album="soundings.page.album", same="soundings.check.same", alive="soundings.check.alive", space="soundings.check.space", instruments="soundings.instruments.hear", guitars="soundings.instruments.guitar.bench", loops="soundings.loops", take="soundings.voice.take", sung="soundings.person.himself", gestures="soundings.voice.gesture", taste="soundings.taste", banks="soundings.banks", serve="soundings.page.serve", film="soundings.video", picture="soundings.cuts", journey="soundings.check.journey")
SONGS = {"render": render, "mix": mix, "round": round_, "split": split, "page": page, "shots": shots, "press": press, "try": attempt, "keep": keep, "deliver": deliver}
CHECKS = "score tune rub look last mask records reference singer sheet pitches pace".split()
LISTEN = "blind ends audition players flaws machine point".split()
FIND = dict(found="soundings.world.field", gather="soundings.find.gather", cast="soundings.find.cast", hits="soundings.find.hits", tone="soundings.find.tone")


def main():
    args = sys.argv[1:]
    name = None
    if args[:1] == ["-s"]:
        name, args = args[1], args[2:]
    what, *rest = args or ["help"]
    if what in ("help", "-h", "--help"):
        print(HELP)
        return 0
    if what in ALONE:
        return ALONE[what](rest)
    if what == "sing" and rest[:1] == ["setup"]:
        return subprocess.run([*PY, "soundings.person.engine", "setup"]).returncode
    home = song_home(name, film=what == "film")
    if what in MACHINE:
        env = os.environ | (dict(SOUNDINGS_SONG=str(home), PYTHONPATH=str(home)) if home else {})
        return subprocess.run([*PY, MACHINE[what], *rest], env=env).returncode
    if home is None:
        sys.exit("which song? Run this inside a song's folder, or: soundings -s NAME " + what)
    s = Song(home)
    if "tries" in home.parts and what in ("page", "deliver", "keep"):
        sys.exit("this is a try. Copy what won into the song first")
    if what in SONGS:
        return SONGS[what](s, rest)
    if what in CHECKS:
        wav = s.print / f"{s.slug}.wav"
        rest = rest or {"last": [wav, wav.with_suffix(".mp3")], "look": [wav, s.build / "look.png"]}.get(what, [])
        return s.run(f"soundings.check.{what}", *rest)
    if what in FIND:
        return s.run(FIND[what], *(rest or ["look"] if what == "found" else rest), timeout=900)
    if what in ("read", "hooks"):
        return s.run("soundings.sheet" if what == "read" else "soundings.hooks", *rest)
    if what == "sing":
        return s.run("soundings.person.engine", *rest, timeout=6 * 3600)  # he takes about eight times as long as the song, and waits his turn
    if what in LISTEN:
        return s.run("soundings.listen.blind", what, *rest)
    if what in ("ears", "name", "names", "blame"):
        if what == "blame" and s.run("soundings.check.blame", *rest):
            return 1
        code = s.heard(*{"ears": ["song", s.print / f"{s.slug}.wav"], "name": ["name", *rest], "names": ["names", *rest], "blame": ["blame"]}[what])
        s.tail("heard")
        return code
    sys.exit(f"no command called {what}\n\n{HELP}")


if __name__ == "__main__":
    sys.exit(main())
