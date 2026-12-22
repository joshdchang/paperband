"""Independent voice paths on shared syllables. The word guides do not pronounce text."""
from dataclasses import replace
import numpy as np
from scipy.signal import sosfilt,butter,resample_poly
from soundings.dsp import band,db,room,put,trim,spread
from tools.tide.model import bell,fx,comp,shelf
from tools.sketch.afterglow import performance
from tools.sketch.round_hum import sing,blur,RATE
from .desk import blank,norm,ease,note

def shape(s,b,knots,words,open_,seed,trans=0,relax=1):
    rng=np.random.default_rng(seed)
    vals=words.split() if words else ['']*(len(knots)-1)
    assert len(vals)==len(knots)-1, (words,knots)
    t,p,w=zip(*knots[:-1])
    vals=['' if w=='~' else w for w in vals]
    times=np.array([s.at(b+u) for u in [*t,knots[-1][0]]])
    times+=rng.normal(0,.008*relax,len(times))
    start=times[0]-.136
    row=[(a,n+trans,c-a,v) for a,c,n,v in zip(times,times[1:],p,vals)]
    f=performance([row],[w],[open_],start,times[-1]-start+.163,seed,harmony=not words)
    time=start+np.arange(len(f.pitch))/RATE
    pitch=f.pitch.copy()
    pressure=f.weight.copy()
    jaw=f.mouth.copy()
    for j,(a,n,d,word) in enumerate(row):
        mark=word.strip('.,-?!“”').lower()
        z=time-a
        if j==0: pitch-=rng.uniform(.2,.61)*np.exp(-np.maximum(z,0)/.081)
        if mark in ('the','a','your','it','an','us','you','of','to','in','my','by','as'):
            pressure*=1-.16*ease(z,-.03,.018)*ease(z,d+.015,d-.04)
            jaw*=1-.29*ease(z,-.03,.015)*ease(z,d+.045,d-.081)
        if mark in ('still','sing','through','high','part','hands','low','sound','town','down','door','out'):
            pressure*=1-.36*np.exp(-((z+.025)/.031)**2)
        if mark in ('tune','sing','through','down','low','way','street','me','home','on','name'):
            jaw*=1-.62*ease(z,d*.6,d*.9)*ease(z,d+.16,d)
        if d>.64:
            pitch-=.104*np.exp(-((z-.14)/.086)**2)
            pressure*=1+.043*np.sin((z-.1)*8.27)*ease(z,0,.11)*ease(z,d,d-.13)
    return start,replace(f,pitch=blur(pitch,.004),weight=blur(pressure,.009)**.76,mouth=blur(jaw,.012))

def vowel(path,rng,size=1,amount=.93):
    """Round vowel. Shape each pulse from three moving bands. A slightly open
    glottis on the transition into a tone, no continuous synthetic air bed."""
    sr=16000
    t=np.arange(len(path.pitch))/RATE
    def drift(d):
        x=blur(rng.normal(size=len(t)),d)
        return x/max(.005,x.std())
    v=path.weight
    mouth=np.clip(.26+.92*path.mouth+.028*drift(.077),0,1)
    f=440*np.exp2((path.pitch-69+.044*drift(.083)+.015*drift(.016))/12)
    a=size*(301+351*mouth+36*v+9*drift(.066))
    b=size*(772+302*mouth+37*drift(.12))
    c=size*(2260+221*mouth+45*drift(.09))
    def expand(x):return np.interp(np.arange(len(t)*40)/40,np.arange(len(t)),x).astype('f')
    phase=np.cumsum(2*np.pi/sr*expand(f),dtype='d')+rng.uniform(0,6)
    y=np.zeros_like(phase,'f')
    harmonics=[]
    for k in range(1,min(42,1+int(6700/f.min()))):
        fq=f*k
        def glow(center,r):return 1/(1+((fq-center)/r)**2)
        h=(.071+1.04*glow(a,104)+.97*glow(b,129)+.65*glow(c,182)+.39*glow(3300*size,240)+.28*glow(4200*size,340))
        h*=k**(-1.55+.38*v+.15*mouth)
        if k==1:h+=.176
        harmonics.append(h*ease(fq,7120,6400))
    e=np.sqrt(np.sum(np.square(harmonics),axis=0))
    for k,h in enumerate(harmonics,1):
        dang=-np.arctan((k*f-a)/104)-np.arctan((k*f-b)/129)
        y+=expand(h/(.106+e)**.85)*np.sin(phase*k+expand(dang+.08*mouth*k))
    src=rng.normal(size=len(y))*(.26+.74*np.maximum(0,np.cos(phase+.27)))
    opening=np.clip((v-blur(v,.056))*.11,0,.026)
    def air(lo,hi):
        z=sosfilt(butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),src)
        return z/(z.std()+1e-9)
    y+=amount*(.005+expand(opening))*((.56*air(800,1180))+.85*air(2260,3140)+.62*air(3640,5710))
    y*=expand(v*(1+.032*drift(.011)))
    return trim(resample_poly(y,3,1).astype('f'),.01,.016)

def line(dst,s,b,knots,vol,seed,words='',pan=0,color=.6,stack='front',late=0):
    # (mouth, scale, octave, pan from centre, delay in seconds, level).
    voices={
        'front':[(0,.958,0,0,0,0),(1,1.03,0,.21,.019,-7.4),(0,.938,-12,-.17,.028,-17.81)],
        'low':[(1,.954,0,-.02,0,-5.1),(0,1.014,0,.19,.021,-.5),(1,.895,0,-.35,.016,-9.2),(0,1.102,0,-.4,.025,-5.1)],
        'high':[(0,1.08,0,0,0,-.1),(1,1.07,0,-.32,.009,-3.9),(1,1.117,0,.41,.028,-4.7)],
        'air':[(1,.978,0,-.59,.016,-1.2),(1,1.065,0,.53,-.02,-.4),(0,1,0,.02,.041,-3.8)],
        'one':[(0,.962,0,0,0,0),(1,.989,0,.05,.026,-9)],
        'bare':[(1,1.03,0,0,0,0)],
    }
    onset=s.at(b+knots[0][0])-.29
    duration=s.at(b+knots[-1][0])-onset+.3
    x=blank(duration)
    for j,(tone,size,octave,side,dt,v) in enumerate(voices[stack]):
        k=seed*521+j*19+713
        a,path=shape(s,b,knots,words,color,k,octave*12,1+.31*j)
        y=vowel(path,np.random.default_rng(k),size) if tone else sing(path,k,opening=.82,size=size,edge=.166)
        note(x,y,a-onset+dt,v,side)
    x=fx(band(x,101,7800),bell(442,-.66),bell(901,-.69),shelf(1860,1.41))
    if stack in ('low','high','air'):
        x=fx(x,bell(594,-3.65,1.23),bell(949,-2.42,1.41),shelf(2190,2.73))
        tail=np.zeros_like(x)
        for wait,level,side in [(.094,-16.1,-.52),(.178,-20.1,.69),(.315,-22.23,-.51)]:
            put(tail,x[:,::-1],wait,level,side)
        x+=band(tail,294,5320)
    note(dst,x,onset+late,vol,pan)

def place(x,ambient=.74,width=1.,rt=2.39):
    early=np.zeros_like(x)
    put(early,x[:,::-1],.041,-17.6,.65)
    put(early,x,.067,-20.6,-.46)
    wet=room(band(x+early,170,5960),rt,1.14,5440)
    return spread(x+band(early,197,5700),width)+ambient*spread(wet,1.24)
