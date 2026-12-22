"""The train as other people hear it: the same players at the same speed, mixed once, to be driven past the field by song/world.py.

`soundings render` makes it when it is not there. After a change to the band, delete that file and: soundings render train."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf

from soundings import BUILD
from soundings.desk import Desk
from . import band, voice
from .score import REEL

HERE, REELS = BUILD / "reel", BUILD / "reel.wav"


def people(score):
    return dict(people=voice.reel())


WHO = dict(drums=band.drums, iron=band.iron, bass=band.bass, rail=band.rail, whistles=band.whistles, horn=band.horn, roar=band.roar, people=people)


class Shed(Desk):
    def load(self, name):
        y = sf.read(HERE / f"{name}.wav", dtype="float32", always_2d=True)[0]
        return self.tone[name](y) if name in self.tone else y


def mix():
    from .mix import DUCK, TONE
    full = lambda v: {k: v for k in REEL.form}
    bus = dict(drums=dict(kick=0, door=9, joint=-2, chain=3, clink=4, puff=0, flap=1), bass=dict(bass=0), rails=dict(rail=0), pads=dict(whistles=0, roar=-5), high=dict(steam=0), horns=dict(horn=0), voice=dict(people=0))
    plan = dict(drums=full(6), bass=full(2), rails=full(-6) | dict(coming=-14), pads=full(-6), high=full(-7), horns=full(-1))
    d = Shed(REEL, bus, plan, lead="people", tone=TONE, loud="going", throw=None, duck=DUCK, goal=-11, crew=(), hall=dict(people=.12, horn=.1), near=dict(rail=.1))
    d.memory = HERE / "held.json"  # the song keeps its own
    d.build()
    y = d.master(d.total())
    sf.write(REELS, y, 48000, subtype="FLOAT")
    d.report(y)


def make():
    """Everybody plays it once more, two at a time, and it is mixed into build/reel.wav."""
    HERE.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as crew:
        list(crew.map(stems, WHO))
    mix()


def stems(who):
    for k, y in WHO[who](REEL).items():
        y = np.pad(y, ((0, max(0, REEL.N - len(y))), (0, 0)))[: REEL.N]
        sf.write(HERE / f"{k}.wav", y, 48000, subtype="FLOAT")


def heard():
    if not REELS.exists():
        make()
    return sf.read(REELS, dtype="float32", always_2d=True)[0]
