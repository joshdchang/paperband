"""@TITLE@. THE IDEA, IN ONE SENTENCE: (write it here before drawing anything)

Everything below is a placeholder that shows the notation. Write this film's own look, pictures, doors and colours."""
from soundings.video.stage import *
from soundings.video.crayon import render as LOOK
from soundings.video.engine import _gx,_gy
def w_ring(t,l): r=np.hypot(_gx-960,_gy-540); return World(1,(np.abs(np.sin(r/60-t))<.10).astype(f32)*.8,Door(1200,420,420,.4),ln=[('orange',ring(960,540,300+200*env('low',t),16))])
def w_page(t,l): return World(0,1-.9*full([(500,1080),(700,420),(900,1080)]),Door(700,330,360),bg=[('red',disc(1300,430,260),.93)])
def w_end(t,l): return World(1,.7*glow(960,620,300),None,wx=[('yellow',disc(960,560,150+80*env('mix',t)),.95)])
FILM=Fall([(0,w_ring),(END*.33,w_page),(END*.66,w_end)],LOOK)
LEAKS=[(b(4),.6)]                                              # (s, strength): warm light spills in, best on a section change
def grade(im,f):
    """faded colour film: grain, weave, soft highlights. Change it, or drop it, for the song"""
    t=f/24; k=max(a*np.exp(-(t-s)/1.1) if t>=s else 0. for s,a in LEAKS); return film(im,f,.05+.8*k)*ease(t/.5)*(1-ease((t-END+1.8)/1.6))
