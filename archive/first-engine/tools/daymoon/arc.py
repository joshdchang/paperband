"""The open string on 'solve' hangs over two different chords."""
import numpy as np
from soundings import SR
from soundings.dsp import band, db, room, put, spread, trim
from tools.halflight.desk import Reel, note, ease, shift, norm
from tools.halflight.noon import string
from tools.tide.model import bell, shelf, fx, comp
from .strings import ring

s=Reel("arc",68,[(-4,103),(-1,108),(3,109),(7,112),(9,113),(13,110),(14,107),
      (16,113),(23,116),(28,117),(31,115),(34,118),(38,114),(40,109),
      (42,112),(45,109),(46,114),(48,118),(53,119),(59,118),
      (62,113),(64,101),(69,98),(76,96)],1.305,1.64)

def air(x,pan=-.6):
    # Give the three pickup notes a single answer. A different reflection
    # catches the held note across the bar.
    sides=s.empty()
    put(sides,x[:,::-1],.029,-14.71,pan)
    put(sides,x,.052,-17.34,-pan)
    put(sides,shift(x,.00238,344),.406,-17.95,-pan)
    put(sides,x,.815,-22.61,pan)
    out=band(sides,218,4590)
    return out+1.04*spread(room(band(x+.83*out,193,4130),2.65,1,3840),1.27)

def head():
    r=np.random.default_rng(181)
    pluck=s.empty()
    high=s.empty()
    quiet=s.empty()
    def p(b,m,d,v,slide=0,touch=.5,top=-17):
        t=s.at(b)
        du=s.span(b,d)
        x=string(m,du,r,touch,slide)
        note(pluck,x,t,v,-.074)
        a=ring(5 if m>=62 else 4,m,du,.47,r,.005)
        note(quiet,a,t+.007,v,.12)
        a=ring(5,m+12,du+.16,.39,r,.03,True)
        note(high,a,t+.017,v+top,.34)
    for b,alt in [(0,0),(8,1),(48,0),(56,1)]:
        p(b-1.984,57,.766,-22.75,-.038,.71,-16.31)
        p(b-1.233,58 if alt else 59,.484,-24.28,.13,.35,-15)
        p(b-.773,57,.829,-26.38,-.14,.31,-17)
        p(b+.004,64,1.563,-20.68,.24 if not alt else .04,.64,-14.08)
        p(b+1.498,62,2.457,-22.07,-.143,.45,-17.41)
        if not alt:
            p(b+3.314,57,.63,-28.64,.13,.26,-24)
            p(b+3.887,54,2.315,-24.77,.02,.43,-18.4)
            p(b+4.775,57,1.078,-29.01,-.14,.251,-24)
        else:
            p(b+3.546,61,.492,-27.41,.07,.3,-18.9)
            p(b+4,62,2.33,-23.75,.07,.57,-16.1)
    p(63.22,57,.94,-28.23,0,.62,-18)
    p(64,64,3.74,-27.27,.032,.61,-15)
    pluck=fx(pluck,bell(395,-1.91),bell(875,-1.39),shelf(2230,-3.33),comp(-23,2.1,21,145))
    quiet=fx(quiet,bell(646,-1.86),shelf(2270,-2.19))
    h=band(high,388,3690)
    for k,x in [('Call',pluck),('Wood',quiet),('Oct',h)]:
        s.write(k,x)
    x=shift(pluck+.41*quiet+.82*h,.00142,823)
    s.write('Figure',x+air(x))

def floor():
    r=np.random.default_rng(215)
    y=s.empty()
    def p(b,m,d,v):
        a=string(m,s.span(b,d),r,.398,0)
        note(y,a,s.at(b),v,.18)
    for b in [0,48]:
        p(b,43,4.09,-22.77)
        p(b+.49,50,3.94,-27.56)
        p(b+1.031,59,2.32,-28.54)
        p(b+2.79,57,1.29,-30.21)
        p(b+4.01,42,3.25,-22.86)
        p(b+4.53,50,3.26,-26.38)
        p(b+5.26,57,2.51,-29.38)
        p(b+8.01,46,4.02,-23.71)
        p(b+8.53,50,3.36,-26.75)
        p(b+9.05,55,3.07,-28.28)
        p(b+10.66,52,1.31,-30.11)
        p(b+12,45,3.89,-23.03)
        p(b+12.514,52,3.49,-27.23)
        p(b+13.33,54,2.41,-26.46)
    y=band(y,72,2010)
    s.write('Thumb',y+.51*air(y,.38))

if __name__=='__main__':
    head()
    floor()
    print([round(s.at(k),3) for k in range(-2,69,2)])
