"""Frets are relative to the capo. Each thumb and each raked chord has a time."""
import numpy as np
from soundings import SR
from soundings.dsp import band, db, room, put
from tools.ice.maple import Pluck
from tools.sketch.resonance import render
from tools.tide.model import bell,fx,comp,shelf,level
from .desk import norm
STANDARD=(40,45,50,55,59,64)

def take(s,capo,changes,strokes,seed,wet=.44,warmth=0,pan=0,tuning=STANDARD):
    r=np.random.default_rng(seed)
    base=[k+capo for k in tuning]
    def position(shape):
        assert len(shape)==6,shape
        return tuple(n+int(f,16) if f!='x' else None for n,f in zip(base,shape))
    holds=[(s.at(when),position(shape)) for when,shape in changes]
    assert all(a[0]<b[0] for a,b in zip(holds,holds[1:]))
    events=[]
    for beat,motion,weight in strokes:
        drift=r.normal(0,.0031)
        for cell in motion.split():
            # Offset, strings from low 6 to high 1, pressure, optional damping.
            u,st,d,*p=cell.split('.')
            b=beat+int(u)/4
            t=s.at(b)
            grip=next(g for f,g in reversed(holds) if f<=t+.00001)
            path=[6-int(v) for v in st if grip[6-int(v)] is not None]
            if not path:continue
            down=path[0]<=path[-1]
            brush=len(path)>2
            press=int(d)*.01*weight
            damp=float(p[0])*.1 if p else 0
            z=t+drift+r.normal(0,.0029)+[0,.012,.003,.007][int(u)%4]
            pause=(.0061 if down else .0049)*r.uniform(.79,1.33) if brush else .00145
            for j,k in enumerate(path):
                force=press*(.89 if j else 1)*[.93,.94,1,.96,1.03,1.12][k]*r.uniform(.94,1.05)
                events.append((z,k,grip[k],down,force,damp,t))
                z+=pause*r.uniform(.71,1.17)
    events.sort()
    score=[]
    for j,(t,k,n,down,v,damp,stamp) in enumerate(events):
        release=next((a-.035 for a,shape in holds if a>stamp+.001 and shape[k]!=n),s.seconds)
        next_pluck=next((a+.004+.14*max(0,1-power/v)**2 for a,i,_,_,power,*_ in events[j+1:] if i==k),s.seconds)
        stop=min(release,next_pluck,t+(3.2 if n!=base[k] else 4.2))
        if damp:stop=min(stop,t+(.43-.32*damp)*r.uniform(.84,1.15))
        if stop<t+.024:continue
        score.append(Pluck(k,n,down,v,t,stop,.052 if damp or next_pluck<=stop else .094,damp))
    print(len(score),'plucks',flush=True)
    y=render(score,holds,[],base,round(s.seconds*SR),seed,round_pick=True)
    y=fx(band(y,77,14200),bell(105,-1.86),bell(223,.82),bell(473,.81),bell(933,-5.45,1.48),bell(1522,1.17),shelf(3300,1.56-warmth))
    y*=db(-19.44-level(y))
    y=fx(y,comp(-19,1.82,17,118),bell(751,-1.27,1.29))
    out=s.empty()
    put(out,y,0,0,pan)
    out+=wet*room(band(out,174,7890),1.31,.86,5570)
    return out
