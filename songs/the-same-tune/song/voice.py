"""Whoever is singing it: paperband.voice.lead has hum and the made-up singers, and every instrument that knows how to sing. SINGS=cello paperband render lead"""
import os

from paperband.voice.lead import sung_by
from .score import SCORE as s, TUNE

HOW = dict(verse=(.16, .86, 2.9, .13, .012), lift=(.24, .9, 2.4, .15, .002), end=(.16, .86, 2.9, .13, .012))


def lead(who=os.environ.get("SINGS", "hum")):
    return sung_by(who, s, TUNE, HOW)


PLAYERS = dict(lead=lead)
