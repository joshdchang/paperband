"""Where it happens. PLACEHOLDER: silence. Use soundings.players.field.found() for real recordings; soundings found lists what is on the machine.

The place should share the song's notes or its pulse, so that the band arrives inside it instead of after it."""
from soundings.players.field import found  # noqa: F401
from soundings.sound import band, fx, put, room, silence, trim  # noqa: F401
from .score import SCORE


def place():
    return silence(SCORE.N)


PLAYERS = dict(place=place)
