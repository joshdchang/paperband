"""What a stem was made from, so that only what changed is played again.

While somebody plays, every function that runs, every file that is opened and every row of the song's page that is read is written down. Afterwards that list is turned into one number: the text of
those functions (remarks and explanations left out), the values of everything they mention, the date of those files, the characters in those rows, and the versions of the libraries. Next time the
number is worked out again from the same list, without a sound being made. If it is the same, so is the stem.

So a new word in the hook does not play the drums again, a better harmonica renders the songs with a harmonica in them, and rewriting a sentence like this one renders nothing.
`soundings render fresh` plays everybody whatever this says."""
import ast
import functools
import hashlib
import importlib
import importlib.metadata
import json
import os
import sys
import types
from functools import lru_cache
from pathlib import Path

from . import BUILD, ROOT, SONG

OWN = str(ROOT / "soundings/made.py"), str(ROOT / "soundings/parts.py")  # these only carry the sound
SCRATCH = {("soundings.instruments", "KNOWN")}  # fills up as instruments are asked for, and says nothing about them
LIBRARIES = "numpy scipy soxr pedalboard soundfile numba".split()
_out = None  # where the list goes while somebody plays: one small write for each thing, so several processes can share it


def seen(kind, *what):
    if _out is not None:
        os.write(_out, ("\t".join((kind, *map(str, what))) + "\n").encode())


# listening in

def listen(path):
    """From here on, everything this process and its children do is written down in that file."""
    global _out
    _out = os.open(path, os.O_CREAT | os.O_TRUNC | os.O_WRONLY | os.O_APPEND)
    ours, watch = (str(ROOT / "soundings"), str(SONG / "song"), str(ROOT / "banks")), sys.monitoring
    watch.use_tool_id(watch.PROFILER_ID, "soundings")

    def ran(code, _):
        if code.co_filename.startswith(ours) and code.co_filename not in OWN and code.co_name != "<module>":
            seen("ran", code.co_filename, code.co_firstlineno)
        return watch.DISABLE  # once is enough, and costs nothing after that
    watch.register_callback(watch.PROFILER_ID, watch.events.PY_START, ran)
    watch.set_events(watch.PROFILER_ID, watch.events.PY_START)
    watch.restart_events()

    def happened(event, args):
        if event == "open" and isinstance(args[0], (str, os.PathLike)) and not (args[2] or 0) & (os.O_WRONLY | os.O_RDWR):
            _file(args[0])
        elif event in ("os.listdir", "os.scandir") and isinstance(args[0], (str, os.PathLike)):
            seen("folder", os.path.abspath(args[0]))
    sys.addaudithook(happened)
    import soundfile
    real = soundfile.SoundFile.__init__

    def opened(self, file, mode="r", *a, **k):
        if mode == "r" and isinstance(file, (str, os.PathLike)):
            _file(file)
        return real(self, file, mode, *a, **k)
    soundfile.SoundFile.__init__ = opened


def _file(path):
    path = os.path.abspath(os.fspath(path))
    if not path.endswith((".py", ".pyc", ".so", ".nbi", ".nbc")) and not path.startswith(("/proc", "/sys", "/dev", "/etc", str(BUILD / "made"), str(ROOT / "build/remembered"))):
        seen("file", path)


# the text of the program

def short(path):
    path = Path(path)
    return next((f"{name}/{path.relative_to(home)}" for name, home in (("song", SONG / "song"), ("soundings", ROOT / "soundings"), ("banks", ROOT / "banks")) if path.is_relative_to(home)), str(path))


def long(name):
    home, _, rest = name.partition("/")
    return {"song": SONG / "song", "soundings": ROOT / "soundings", "banks": ROOT / "banks"}[home] / rest


class Text:
    """One file as its statements: which names each makes, which it mentions, and a number for what it says."""

    def __init__(self, path):
        self.rows = []
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, (ast.Import, ast.ImportFrom)) or isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                continue
            made = {node.name} if hasattr(node, "name") else {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)) else {"~"}
            first = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", ()))])
            says, inside = set(), []
            for n in ast.walk(node):
                if isinstance(n, ast.Name):
                    says.add((n.id, None))
                elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
                    says.add((n.value.id, n.attr))
                elif isinstance(n, ast.ImportFrom):
                    inside.append(("." * n.level + (n.module or ""), tuple(a.name for a in n.names)))
                body = getattr(n, "body", None)
                if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                    body[0].value.value = ""
            self.rows.append((first, node.end_lineno, made, frozenset(says), tuple(inside), hashlib.sha1(ast.dump(node).encode()).hexdigest()))

    def at(self, line):
        return next((min(made) for a, z, made, *_ in self.rows if a <= line <= z), None)

    def named(self, name):
        return [r for r in self.rows if name in r[2]]


@lru_cache(None)
def text(name):
    return Text(long(name))


@lru_cache(None)
def module(name):
    return importlib.import_module(name.removesuffix(".py").removesuffix("/__init__").replace("/", "."))


# one number for a value

def number(v, into, been):
    """Feeds a value to a hash. Things that can't be told apart by looking (a function, a module) are told apart by name; what a function says is counted when it runs."""
    say = lambda *w: into.update(("\0".join(map(str, w)) + "\1").encode())
    if v is None or isinstance(v, (bool, int, float, complex, str, bytes, range, slice)):
        return say(type(v).__name__, repr(v))
    if id(v) in been:
        return say("again", been[id(v)])
    been[id(v)] = len(been)
    if type(v).__module__ == "numpy" and hasattr(v, "tobytes"):
        say("array", v.dtype, v.shape)
        into.update(v.tobytes())
    elif isinstance(v, (tuple, list)):
        say(type(v).__name__, len(v))
        for q in v:
            number(q, into, been)
    elif isinstance(v, dict):
        say("dict", len(v))
        for k, q in v.items():
            number(k, into, been)
            number(q, into, been)
    elif isinstance(v, (set, frozenset)):
        say("set", sorted(map(repr, v)))
    elif isinstance(v, types.FunctionType):
        say("function", v.__module__, v.__qualname__)
        number([v.__defaults__, v.__kwdefaults__, [c.cell_contents for c in v.__closure__ or () if c != types.CellType()]], into, been)
    elif isinstance(v, functools.partial):
        number([v.func, v.args, v.keywords], into, been)
    elif isinstance(v, Path):
        say("path", v)
    elif isinstance(v, types.ModuleType):
        say("module", v.__name__)
    elif isinstance(v, type):
        say("class", v.__module__, v.__qualname__)
        if v.__module__.startswith(("soundings", "song.")) and v.__module__ != "soundings.made":
            for r in text(short(sys.modules[v.__module__].__file__)).named(v.__qualname__.split(".")[0]):
                say(r[5])
    elif hasattr(v, "asked_for") and not isinstance(v, type):  # a song's page: only its rows count, and those are asked for by name
        say("page")
        number([v.score, v.tonic, v.middle, v.first], into, been)
    elif hasattr(v, "bit_generator"):
        say("chance", v.bit_generator.state)
    elif hasattr(v, "__dict__") and not hasattr(v, "__wrapped__"):
        say(type(v).__module__, type(v).__qualname__)
        number(vars(v), into, been)
    else:
        say("thing", getattr(v, "__module__", ""), getattr(v, "__qualname__", type(v).__name__))


def _statement(name, what, into, done):
    """What a statement says, and the values of all it mentions."""
    home, own = module(name), None
    for _, _, _, says, inside, says_so in text(name).named(what):
        into.update(says_so.encode())
        for word, more in sorted(says, key=str):
            if (name, word, more) in done or word not in vars(home) or (home.__name__, word) in SCRATCH:
                continue
            done.add((name, word, more))
            v = vars(home)[word]
            if isinstance(v, types.ModuleType) and more:
                if not v.__name__.startswith(("soundings", "song", "banks")):
                    continue
                v = getattr(v, more, None)
            elif more and not isinstance(v, types.ModuleType):
                continue  # the thing itself is in the list as well
            into.update(f"{word}.{more}".encode())
            number(v, into, {})
        for where, names in inside:
            try:
                own = importlib.import_module(where, home.__package__)
            except ImportError:
                continue
            if own.__name__.startswith(("soundings", "song")):
                number([getattr(own, n, None) for n in names], into, {})


@lru_cache(1)
def machine():
    engine = next((ROOT / "native/target/release").glob("libsoundings.*[!d]"), None)
    return json.dumps([sys.version_info[:2], [importlib.metadata.version(n) for n in LIBRARIES], hashlib.sha1(engine.read_bytes()).hexdigest() if engine else None])


def worth(what, pages, player):
    """The number for a list of what was seen: {"ran": [[file, name]], "file": [[path, size, date]], "folder": [..], "row": [..]}."""
    into, done = hashlib.sha1(machine().encode()), set()
    number(player, into, {})  # what the function was given when it was made
    for name, word in what["ran"]:
        into.update(f"{name} {word}".encode())
        _statement(name, word, into, done)
    for path, *_ in what["file"]:
        at = os.stat(path)
        into.update(f"{path} {at.st_size} {at.st_mtime_ns}".encode())
    for path in what["folder"]:
        into.update(repr((path, sorted(os.listdir(path)))).encode())
    for page in pages:
        for row in what["row"]:
            into.update(repr((row, page.row(row))).encode())
    return into.hexdigest()


# the record of one player

def record(name):
    return BUILD / f"made/{name}.json"


def write(name, player, log, stems, took, began, pages):
    """From a process that has not played anything, so that every value is what the program made it and not what playing left behind."""
    what = {k: [] for k in ("ran", "file", "folder", "row")}
    for line in sorted(set(log.read_text().splitlines())):
        kind, *q = line.split("\t")
        what[kind].append(q)
    if any(Path(f).stat().st_mtime > began for f, _ in what["ran"]):
        return record(name).unlink(missing_ok=True)  # somebody rewrote it while it was being played
    what["ran"] = sorted({(short(f), text(short(f)).at(int(line)) or "~") for f, line in what["ran"]})
    made = {str(BUILD / f"parts/{s}.wav") for s in stems}
    what["file"] = [[f] for (f,) in what["file"] if f not in made and os.path.exists(f)]
    what["folder"] = [f for (f,) in what["folder"] if os.path.isdir(f) and f.startswith((str(ROOT), str(SONG))) and not f.startswith(str(BUILD))]
    what["row"] = [r for (r,) in what["row"]]
    record(name).write_text(json.dumps(what | dict(stems=stems, took=round(took, 1), worth=worth(what, pages, player))))


def still(name, player, pages):
    """Is what this player rendered last time what it would render now?"""
    try:
        was = json.loads(record(name).read_text())
        return all((BUILD / f"parts/{s}.wav").exists() for s in was["stems"]) and not (BUILD / f"parts/{name}.unfinished").exists() and worth(was, pages, player) == was["worth"]
    except (OSError, ValueError, KeyError, AttributeError, ImportError):
        return False


def took(name):
    """Seconds of work it was last time, so that the longest can go first. Not by the clock: that says how busy the machine was."""
    try:
        return json.loads(record(name).read_text())["took"]
    except (OSError, ValueError, KeyError):
        return 1e9
