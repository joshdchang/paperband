"""The mixer: everything between the stems and the finished file.

    from paperband.mixer import Desk, Room
    DESK = Desk(score, BUS, PLAN, sing=SING, ...)       tables: how loud each group is against the singer, section by section (desk.py)
    DESK.out(SLUG, TITLE)                               mix it, write it, say how it came out

desk.py     Desk: a song gives tables and it finds the levels. Where a new song starts. simply() is one for a sketch.
hand.py     Hand: every level drawn as a line a thousandth of a second at a time, for a mix that is all windows opening and tapes stopping.
console.py  what both are made with: lines (ride, bend, by_section, by_bar, follow), lay, give_way, total, finish, export.
rooms.py    Room, and the rooms that have names.

For anything only one song does, Desk takes treat=, a function handed every track and the desk, once the levels are set; moves.py has the usual ones."""
from .console import export, finish, lay, load, loudly, total
from .desk import GONE, WAY, Desk, simply
from .hand import Hand
from .rooms import ROOMS, Room

__all__ = ["GONE", "ROOMS", "WAY", "Desk", "Hand", "Room", "export", "finish", "lay", "load", "loudly", "simply", "total"]
