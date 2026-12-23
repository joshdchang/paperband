"""Rooms with names. A mix sends a little of everybody into each of them, and what comes back is one more track."""
from dataclasses import dataclass, replace

from ..sound import band, room, silence

PIECE = 1 << 17  # work in pieces that stay in the cache


@dataclass(frozen=True)
class Room:
    """seconds: how long it rings. size: 1 is a hall, .4 a small room. dark: the Hz its walls begin to swallow. low, high: what is let into it. loud: how much comes back."""
    seconds: float = 1.7
    size: float = 1.0
    dark: float = 5200
    low: float = 300
    high: float = 7500
    loud: float = 1.0

    def __call__(self, x):
        y = room(band(x, self.low, self.high), self.seconds, self.size, self.dark)
        return y if self.loud == 1 else self.loud * y

    def fed(self, tracks, amounts, frames):
        """What comes back when each track goes in by its own amount: {track: factor}."""
        y = silence(frames)
        for k, much in amounts.items():
            if much and k in tracks:
                for i in range(0, frames, PIECE):
                    y[i: i + PIECE] += much * tracks[k][i: i + PIECE]
        return self(y)

    def but(self, **changed):
        return replace(self, **changed)


# the ones a song starts with, and some to ask for by name
ROOMS = dict(
    hall=Room(1.7, 1.0, 5200, 300, 7500, .8),  # far away, behind everybody
    near=Room(.38, .45, 7000, 180, 9000, .8),  # the one they are all standing in
    kitchen=Room(.3, .32, 8500, 200, 11000),
    barn=Room(2.4, 1.2, 4200, 200, 6500),
    church=Room(4.2, 1.45, 4600, 250, 7000),
    stairwell=Room(1.2, .6, 9000, 350, 12000),
)
