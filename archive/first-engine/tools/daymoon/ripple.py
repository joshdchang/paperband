"""A nylon touch, the shadow it casts, and the bent note coming back."""
import json
import sys
from functools import lru_cache
import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from soundings import SR, ASSETS
from soundings.dsp import band, db, put, room, spread, trim, auto
from tools.tide.model import bell, shelf, fx, comp
from tools.halflight.desk import norm, note, shift, ease
from tools.halflight.colors import bend
from .arc import s, air

bank=ASSETS/'front'
info=json.loads((bank/'bank.json').read_text())

@lru_cache(32)
def string(course,p):
    md=info[f"{course}_{p}_1"]
    x,sr=sf.read(bank/md['file'],dtype='float32')
    assert sr==SR
    return x[max(0,md['attack_sample']-round(.002*SR)):],md['offset_cents']

def finger(n,j,d,r,glide=0,speed=1,attack=.0038):
    x,delta=string(j,n)
    t=np.arange(round(d*SR))/SR
    motion=r.uniform(-.024,.024)-.01*delta
    drift=.032*np.sin(22*t+r.uniform(0,6.28))*ease(t,.24,.69)
    slide=glide*ease(t,.076,0)+.053*np.exp(-t/.091)
    grid=np.cumsum(2**((drift+motion+slide)/12))*speed
    y=np.interp(grid,np.arange(len(x)),x,right=0)
    return trim(y,attack,min(d*.37,.22))

def tide():
    y=s.empty()
    z=s.empty()
    shadow=s.empty()
    r=np.random.default_rng(311)
    def hit(b,n,d,g,j,p=.08,glide=0,high=-16,a=.0048):
        du=s.span(b,d)
        t=s.at(b)
        x=finger(n,j,du,r,glide,attack=a)
        note(y,x,t,g,p)
        note(z,finger(n,j,du+.29,r,glide*.8,2,.016),t+.013,g+high,-.26)
        i=4 if n>=59 else 3 if n>=55 else 2
        x=finger(n,i,du+.41,r,glide*.7,1,.056)
        note(shadow,x,t+.019,g,-.33)

    for b,alt in [(0,0),(8,1),(48,0),(56,1)]:
        hit(b-1.981,57,.694,-24.23,3,-.18,-.13,-11)
        hit(b-1.195,58 if alt else 59,.469,-25.37,3,-.09,-.17,-13,.0082)
        hit(b-.771,57,.601,-27.26,3,-.1,.23,-14,.0096)
        hit(b+.018,64,1.52,-22.04,4,.02,-.19,-15.3,.0062)
        hit(b+1.497,62,2.31,-23.36,4,.07,.29,-18,.014)
        if not alt:
            hit(b+3.326,57,.426,-29.86,3,-.1,.26,-16,.01)
            hit(b+3.896,54,1.71,-29.3,2,.14,.11,-12)
        else:
            hit(b+3.524,61,.466,-29.4,4,.1,-.14,-15,.008)
            hit(b+4.036,62,2.12,-26.14,4,.08,-.33,-13,.0086)
    hit(63.192,57,.56,-27.94,3,-.12,.033,-15)
    hit(64.13,64,4.59,-24.43,4,.16,-.23,-12)
    y=fx(band(y,112,6240),bell(265,-.86),bell(433,-1.33),shelf(1560,-2.16),comp(-23,1.71,17,166))
    z=band(z,409,4820)
    s.write('Nylon',y)
    s.write('Glass',z)
    h=band(shadow,187,1210)
    s.write('Hollow',h)
    x=shift(y+.33*h+z,.00178,141)
    s.write('Echo',x+air(x))

def bend_line():
    r=np.random.default_rng(550)
    y=s.empty()
    def sing(b,marks,n,g,side,start=.29,end=.46):
        d=[s.span(b,a) for a in marks]
        a=bend(n,d,r,start,end)
        note(y,band(a,171,2730),s.at(b),g,side)
    for b,alt in [(0,0),(8,1),(48,0),(56,1)]:
        sing(b-.52,[0,.41,.58,.95,1.74,2.01,2.34,4.31 if not alt else 3.85],
          [62,63.38,63.93,64.06,64,62.76,61.88,62.03],-26.42,-.31,.49,.72)
        if not alt:
            sing(b+2.93,[0,.38,.91,1.36,2.46,3.1,3.6,4.42,5.13],
              [68.5,69.07,69.02,68.97,68.84,69.06,69.02,70.09,69.13],-31.22,.41,.59,.54)
        else:
            sing(b+2.91,[0,.54,.87,1.36,2.93,3.5,4.31],
              [69.47,69,68.96,69.03,69,67.13,66.16],-28.66,.37,.41,.77)
    x=fx(y,shelf(1321,-1.21),bell(780,-2.16),comp(-22,1.64,21,241))
    s.write('Sway',x+1.16*air(x,.6))

def tests():
    f=s.part('Figure')
    low=s.part('Low')
    e=s.part('Echo')
    h=s.part('Sway')
    x=band(low,100,5940)
    x=fx(x,bell(424,-1.74),bell(973,-2.43),shelf(2220,-1.77))
    x+=.48*air(x)
    for title,y in [('Rose',e+.46*x+.65*h),('Stem',.38*e+.66*x+1.32*h+.21*f),('Leaf',.73*x+.55*e+.29*f+.29*h)]:
        a=trim(y[:round(9.34*SR)],.034,.61)
        sf.write(s.dir/(title+'.wav'),norm(a,-14.9),SR)

if __name__=='__main__':
    if 'notes' in sys.argv:tide()
    if 'reach' in sys.argv:bend_line()
    if 'ears' in sys.argv:tests()
