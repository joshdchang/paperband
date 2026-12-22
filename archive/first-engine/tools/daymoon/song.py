"""Daymoon. Bring the high turn of the opening to the held vowels."""
import sys
from dataclasses import replace
import numpy as np
from soundings import SR
from soundings.dsp import band, put, db, room, spread, trim
from tools.halflight.desk import blank, note, ease, norm
from tools.sketch.afterglow import performance,close_lead
from tools.sketch.round_hum import RATE,blur,sing
from tools.tide.model import fx, bell, comp, shelf
from .arc import s

# The time of the vowel is the anchor. A dash joins syllables. A tilde
# keeps the same vowel moving through the next note.
LINES=[
 ("All af- ter- noon, ~",[14.03,14.795,15.24,15.962,17.54,18.87],[57,59,57,64,62],[65,91,41,96,71],.415),
 ("the moon’s been out.",[19.21,19.86,20.82,21.32,22.67],[57,62,61,57],[36,87,45,89],.39),
 ("White as a pill",[23.014,23.72,24.041,24.53,26.31],[62,61,59,57],[92,45,33,92],.39),
 ("in the back of your mouth.",[26.7,27.027,27.495,28.132,28.466,28.95,29.83],[54,57,62,61,59,57],[48,38,96,44,48,88],.476),
 ("Let it dis- solve. ~ ~",[30.028,30.773,31.22,31.952,33.51,34.145,35.42],[57,59,57,66,64,62],[86,55,65,106,71,72],.601),
 ("Let it dis- solve. ~",[37.973,38.783,39.246,39.955,41.54,43.27],[57,58,57,64,62],[79,44,57,98,76],.455)]
ALT=[
 ([57,59,57,64,62],[14.026,14.802,15.234,15.946,17.404,18.67]),
 ([59,57,54,57],[18.991,19.574,20.766,21.26,22.51]),
 ([57,59,57,62],[23.101,23.802,24.128,24.55,26.38]),
 ([61,59,62,61,59,57],[26.64,26.973,27.51,28.069,28.37,28.87,29.81]),
 ([57,59,57,64,62,59],[30.046,30.797,31.27,31.93,33.403,34.638,35.89]),
 ([57,57,57,66,64],[37.966,38.698,39.127,39.735,40.262,43.31])]
ATTACK={"all":15,"af":13,"ter":42,"noon":69,"the":39,"moon’s":56,"been":43,"out":26,"white":63,
 "as":11,"a":8,"pill":61,"in":14,"back":47,"of":16,"your":35,"mouth":51,"let":48,"it":14,"dis":47,"solve":87}

def textpart(v):
    return v.strip('.,-').lower()

def row(i,ver=0):
    words,beats,pitches,w,op=LINES[i]
    if ver==1:pitches,beats=ALT[i]
    return [(s.at(u),p,s.span(u,v-u),token if token!='~' else '') for u,v,p,token in zip(beats[:-1],beats[1:],pitches,words.split(),strict=True)]

def line(i,ver=0,seed=15,other=False,interval=None):
    pts=row(i,ver)
    if interval:
        pts=[(t,m+trans,d,w) for (t,m,d,w),trans in zip(pts,interval,strict=True)]
    t0=pts[0][0]-.18
    dur=pts[-1][0]+pts[-1][2]+.49-t0
    a=performance([pts],[LINES[i][3]],[LINES[i][4]],t0,dur,seed+17*i,harmony=other)
    t=t0+np.arange(len(a.pitch))/RATE
    pitch=a.pitch.copy()
    p=a.weight.copy()
    u=a.mouth.copy()
    for j,(on,m,d,token) in enumerate(pts):
        w=textpart(token)
        x=t-on
        phase=ease(x,-.012,.016)*ease(x,d+.015,d-.023)
        if w:
            lead=.001*ATTACK[w]
            depth=.6 if w in ('ter','noon','been','pill','back','dis','solve','moon’s') else .23
            p*=1-depth*np.exp(-((x+.26*lead)/(.018+.26*lead))**2)
            if w in ('a','it','the','as','your','in','of','ter','been'):
                p*=1-.21*phase
                u*=1-.23*phase
            if w in ('let','white','moon’s','back','pill','solve','noon'):
                pitch-=.23*np.exp(-((x+.015)/.078)**2)
            if w=='it':
                p*=1-.79*ease(x,.103,.185)*ease(x,d+.004,d-.034)
        if w in ('noon','solve'):
            p*=1-.26*np.exp(-((x-.01)/.092)**2)
            pitch-=.13*np.exp(-((x-.068)/.106)**2)
            u*=1-.41*phase*ease(x,.47*d,.94*d)
        if j==len(pts)-1:
            p*=1-.27*phase*ease(x,d*.48,d*.93)
            u*=1-.38*phase*ease(x,d*.49,d*.85)
            pitch-=.19*phase*ease(x,d-.216,d-.018)
    path=replace(a,weight=blur(p,.008),pitch=blur(pitch,.006),mouth=blur(u,.013))
    return path,t0

def singer(ver=0):
    front=s.empty()
    second=s.empty()
    for i in range(6):
        a,t=line(i,ver,733)
        x=close_lead(a,[.216,.19,.163,.187,.139,.22][i],.69,.158)
        note(front,x,t,[-20.61,-20.93,-20.12,-19.86,-18.92,-20.52][i])
        b,_=line(i,ver,111)
        x=sing(replace(b,weight=b.weight**.702),1823+i,size=.958,edge=.119,opening=.73)
        note(second,x,t,[-20.61,-20.93,-20.12,-19.86,-18.92,-20.52][i])
    suffix=str(ver)
    s.write('Lead'+suffix,fx(front,bell(322,-.66),bell(946,-1.64),shelf(2019,-1.24)))
    s.write('One'+suffix,fx(second,bell(317,-.41),bell(967,-.96),shelf(1890,-.72)))

def listen():
    y=s.part('Low')*.77+.78*s.part('Roots')
    y+=.46*room(band(y,179,5560),1.28,.82,4250)
    for v in [0,1]:
        x=y+s.part('Lead'+str(v))
        import soundfile as sf
        sf.write(s.dir/f'Tune{v}.wav',norm(x,-14.67),SR)

if __name__=='__main__':
    for i in [0,1]:
        if str(i) in sys.argv:singer(i)
    if 'listen' in sys.argv:listen()
