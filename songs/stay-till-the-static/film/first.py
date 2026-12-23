"""Film 1: a pencil drawing that static rubs out, and what you hum back comes back in crayon, not quite right. Its pictures are in scenes.py."""
from paperband.video import song; song.use("first")
from film import scenes
class Shots:
    """one drawing for two film frames; the camera is inside the pictures"""
    def draw(s,f): return scenes.draw(f//2)
    def glide(s,f): return None
FILM=Shots(); grade=scenes.finish
