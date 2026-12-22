"""The tail of a pluck, in close harmony with the next one."""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve
from soundings import SR
from soundings.dsp import band, db, put, room, spread, trim, auto
from tools.band import keys
from tools.tide.model import bell, shelf, fx, comp
from tools.halflight.desk import norm,note,shift,ease
from tools.halflight.colors import bend
from .arc import s, air

def hover():
    r=np.random.default_rng(118)
    y=s.empty()
    def ch(a,b,n,g,p,peak,tail):
        d=s.span(a,b-a)
        x,j=keys.note('strings',n,d+.22,.19,0)
        x=x[round(j*SR):round((j+d)*SR)]
        x=trim(x,s.span(a,peak-a),s.span(b-tail,tail))
        note(y,x,s.at(a),g,p)
    # One pitch held while the bass shifts. Each answer comes to rest
    # where the next picked note is about to sound.
    for a,n in [(0,0),(48,1)]:
        ch(a-2.24,a+3.68,62,-34.5,.39,a-.44,3.3)
        ch(a-2.28,a+1.74,69,-33.6,-.45,a-.61,1.71)
        ch(a-.64,a+4.63,47,-32.7,-.25,a+1.59,2.44)
        ch(a+.026,a+4.93,66,-33.15,.41,a+3.56,1.32)
        ch(a+2.11,a+6.71,62,-32.06,-.16,a+4.34,2.63)
        ch(a+4.9,a+8.67,57,-33.81,.37,a+7.87,1.42)
        ch(a+7.27,a+12.17,58,-31.86,-.4,a+8.7,3.21)
        ch(a+8.03,a+12.17,55,-34.32,.4,a+10.56,1.52)
        ch(a+9.62,a+14.36,62,-32.23,-.36,a+12.42,2.05)
        ch(a+10.74,a+14.79,69,-34.36,.43,a+13.48,1.29)
    s.write('Bows',y+1.12*spread(room(y,2.86,1.11,3870),1.18))

def cloud():
    # Send an octave of the actual pickup back through itself. Only
    # carry over the release, so the hand remains in front of the echo.
    a=s.part('Glass')
    a=band(a,477,2960)
    ref=room(a[::-1].copy(),3.28,1.13,3550)[::-1].copy()
    cut=spread(room(a,3.41,1.18,3460),1.44)
    x=shift(1.46*ref+.91*cut,.0034,553)
    y=fx(x,bell(873,-3.18),bell(1470,-1.84),shelf(2101,-4))
    s.write('Trail',norm(y,-24))

def roots():
    notes=s.empty()
    for i,(b,n,d,v) in enumerate([(0,31,3.99,-27.7),(4,30,3.81,-28.2),
            (8,34,3.96,-25.51),(12,33,2.53,-27.67),(20,30,3.92,-28.56),
            (24,35,3.65,-26.87),(28,33,1.94,-26.47),
            (32,31,3.98,-23.58),(36,30,2.65,-24.96),(40,34,3.96,-26.2),(44,38,2.42,-23.83),
            (48,31,3.91,-22.32),(52,30,3.8,-23.11),(56,34,3.97,-22.06),(60,33,2.32,-22.88),
            (62.26,33,1.11,-26.8),(64,38,5.8,-26.63)]):
        t=s.at(b)
        dur=s.span(b,d)
        x,j=keys.note('bass_electric',n,dur+.36,.53,i%2)
        x=x[round(j*SR):round((j+dur)*SR)]
        x=trim(band(x,35,628),.054 if b<=8 else .014,min(.26,dur*.36))
        note(notes,x,t+.01,v)
    x=fx(notes,bell(103,.76),bell(234,-1.83),comp(-23,2.05,32,161))
    s.write('Roots',x)

def bench():
    y=s.part('Low')
    x=fx(band(y,98,8980),bell(370,-1.63),bell(1012,-1.81),shelf(3179,-.22))
    x+=.49*air(x)
    a=s.part('Echo')
    b=s.part('Glass')
    c=s.part('Trail')
    h=s.part('Sway')
    f=s.part('Bows')
    z=s.part('Roots')
    for name,src in [('Dusk',.6*x+.78*a+1.31*b+.8*c+.47*h+1.06*f+.95*z),
       ('Dust',.54*x+.42*a+2.53*b+1.24*c+.62*h+.69*f+1.19*z),
       ('Silt',.53*x+.79*a+.82*b+.37*c+.36*h+.64*f+.93*z)]:
        out=norm(trim(src[:round(9.36*SR)],.061,.76),-14.76)
        sf.write(s.dir/(name+'.wav'),out,SR)
if __name__=='__main__':
    if 'bows' in sys.argv:hover()
    if 'trail' in sys.argv:cloud()
    if 'roots' in sys.argv:roots()
    if 'tests' in sys.argv:bench()
