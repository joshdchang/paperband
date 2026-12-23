"""The parts of the program that have broken before."""
import ast
import json
import types
from importlib import import_module
from importlib.util import resolve_name
from pathlib import Path

import numpy as np

from soundings.find import gather
from soundings.voice import mouth, singer

ROOT = Path(__file__).parent.parent


def test_marks_are_not_part_of_the_word():
    """"GAIN<" once had no vowel, and "~_" was sung as a new word instead of carrying the last one on."""
    for w in ("GAIN!", "GAIN<", "GAIN_", "GAIN^", "GAIN=", "/GAIN", "gain,"):
        assert mouth.word(w) == "gain"
    assert mouth.word("~_") == "~"


def test_new_options_leave_old_songs_alone():
    """An option on the shared singer has to change nothing until a song asks for it."""
    line = [[(0.5, 62, .4, "SAY", 2), (.9, 60, .2, "it", 0), (1.1, 65, 1.2, "OH", 2)]]
    mouth.SAID.update(say="ei", it="ih", oh="oh")
    plain, asked, near = (singer.performance(line, 0, 3, 1, vary=.4, **k) for k in ({}, dict(shake="little", reach=.075), dict(reach=.03)))
    assert np.array_equal(plain.force, asked.force) and np.array_equal(plain.pitch, asked.pitch)
    assert not np.allclose(plain.pitch, near.pitch)


def test_the_list_of_recordings_is_open_and_finds_whole_words(capsys):
    assert len(gather.listed()) > 20000
    gather.find("lapping")
    said = capsys.readouterr().out
    assert "Water Lapping" in said and "Clapping" not in said


def test_every_pack_is_in_the_book():
    book = json.loads((ROOT / "banks/manifest.json").read_text())
    named = {row.split("`")[1] for row in (ROOT / "banks/README.md").read_text().splitlines() if row.startswith("| `") and row.count("|") > 3}
    assert not (gone := {n for n in named if "/" not in n and (ROOT / "banks" / n).is_dir()} - set(book)), f"in the README but never packed: {gone}"


def test_whatever_is_asked_of_a_module_is_there():
    """An instrument that moved leaves callers behind which only fail when their song is rendered, a minute in: a name that is gone, or a module called as if it were the function in it."""
    wrong = []
    for f in [*(p for p in ROOT.glob("soundings/**/*.py") if "video" not in p.parts), *ROOT.glob("songs/*/song/*.py"), *ROOT.glob("starter/song/*.py"), *ROOT.glob("starter-score/song/*.py"), *ROOT.glob("banks/tools/*.py"), *ROOT.glob("songs/*/tools/*.py")]:
        tree, home, seen = ast.parse(f.read_text()), ".".join(f.relative_to(ROOT).parent.parts), {}
        for n in ast.walk(tree):
            if not isinstance(n, ast.ImportFrom) or (n.level and home.split(".")[0] != "soundings"):
                continue
            name = resolve_name("." * n.level + (n.module or ""), home) if n.level else n.module
            if name.split(".")[0] == "soundings" and n.names[0].name != "*":
                try:
                    module = import_module(name)
                except ModuleNotFoundError as e:
                    assert e.name == "song", f"{f.relative_to(ROOT)}:{n.lineno} {e}"  # it only opens inside a song
                    continue
                for a in n.names:
                    got = getattr(module, a.name) if hasattr(module, a.name) else import_module(f"{name}.{a.name}")
                    if isinstance(got, types.ModuleType):
                        seen[a.asname or a.name] = got
        for name in {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)} | {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}:
            seen.pop(name, None)  # the same word for something of its own
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in seen:
                wrong.append(f"{f.relative_to(ROOT)}:{n.lineno} {n.func.id} is a module")
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in seen and not hasattr(seen[n.value.id], n.attr):
                wrong.append(f"{f.relative_to(ROOT)}:{n.lineno} no {n.value.id}.{n.attr}")
    assert not wrong, "\n".join(wrong)
