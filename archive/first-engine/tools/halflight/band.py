"""A few flesh and wood sounds. No cymbal bed."""
import numpy as np
from soundings.dsp import band,db,trim,room,put,SR,spread
from tools.band import keys,kit
from tools.tide.model import fx,bell,comp,shelf,level
from .desk import note,norm,shift
from .colors import scatter,pick,bend,bows
def bottom(s,notes,kicks,seed=109,roundness=.43):
    rng=np.random.default_rng(seed)
    raw=[(s.at(b)+rng.uniform(.008,.025),p,s.span(b,d),v) for b,p,d,v in notes]
    low=keys.play('bass_electric',raw,s.seconds,seed)
    deep=keys.play('sub_synth',[(a+.006,p,min(d,1.87),v*.91) for a,p,d,v in raw if d>.54],s.seconds)
    low=fx(band(low,35,2020),bell(176,-1.68),bell(585,.73),shelf(833,-5.53),comp(-20,2.83,21,147))
    low=norm(low,-18)+roundness*norm(deep,-18)
    y=band(low,31,2110)
    for b in kicks:
        i=round((s.at(b)-.009)*SR)
        t=np.arange(13000)/SR
        y[i:i+len(t)]*=(1-.36*np.minimum(1,t/.012)*np.exp(-12*t))[:,None]
    return y

def drum(s,kicks,hits,seed=672):
    rng=np.random.default_rng(seed)
    x=s.empty();z=s.empty();low=s.empty()
    t=np.arange(round(SR*.364))/SR
    thump=trim(np.sin(2*np.pi*(55*t+1.38*(1-np.exp(-57*t))))*np.exp(-16.1*t),.003,.115)
    for b,v in kicks:
        n=s.at(b)+rng.uniform(-.005,.003)
        force=np.clip(.64+.026*(v+22),.34,.91)
        a=kit.hit('kick_soft',force,rng)
        a=trim(a[:17000],.001,.19)
        note(x,a,n,v-.28)
        note(x,thump,n+.004,v-6.82)
        a=trim(kit.hit('kick',force*.9,rng)[:9300],.0005,.1)
        note(x,a,n-.001,v-8.4)
    x=fx(band(x,34,4570),bell(208,-1.86),shelf(850,-2.41),comp(-14,1.8,15,86))
    for b,v,style in hits:
        t0=s.at(b)+.012+rng.normal(0,.0043)
        if style=='roll':
            a=trim(kit.hit('tom',rng.uniform(.47,.76),rng)[:51000],.001,.39)
            note(low,a,t0-.009,v,rng.uniform(-.27,.25))
            continue
        for k,p,dt,g,d in {
            'edge':[('rim',.17,-.009,-3,.108),('snare_low',-.08,0,-10,.136),('snap',-.55,.014,-11,.117)],
            'hand':[('rim',.185,-.008,-5,.121),('snare_low',0,0,-3.16,.218),('clap_dry',-.52,.015,-5,.139),('clap_group',.44,.022,-9,.24)],
            'skin':[('snare_low',.01,.001,-1,.286),('rim',-.22,-.007,-5,.083),('clap_group',.36,.016,-8,.233)],
            'snap':[('snap',.53,-.009,-3,.113),('clap_dry',-.43,.009,-4,.095)],
            'wood':[('rim',.34,0,0,.072)]}[style]:
            a=trim(kit.hit(k,rng.uniform(.5,.78),rng)[:round(SR*d)],.00046,d*.6)
            note(z,a,t0+dt+rng.uniform(-.003,.003),v+g,p)
    low=band(low,45,2400)
    z=fx(band(z,133,10350),bell(298,.8),bell(3200,-1.88),shelf(5480,-1.23),comp(-19,2.04,11,127))
    return x+z+.54*room(z,.78,.72,5540)+low+.71*room(band(low,85,1750),2.21,1.21,2420)

def bowed(s,seq,seed=218):
    rng=np.random.default_rng(seed)
    x=s.empty()
    for b,p,d,v,pan in seq:
        dur=s.span(b,d)+.246
        y=bows(p,dur,rng)
        note(x,y,s.at(b)-min(.17,.23*dur),v,pan+rng.uniform(-.078,.086))
    x=fx(x,bell(785,-1.34),shelf(2570,-2.44))
    return x+.91*room(band(x,141,4980),2.44,1.09,5310)
def singing_wire(s,seq,echo=.48,seed=61):
    x=s.empty()
    rng=np.random.default_rng(seed)
    for b,n,p,d,climb,v,pan in seq:
        dur=s.span(b,d)
        t=s.span(b,climb)
        a=bend([n-.06,n+.08,p+.117,p-.04,p], [0,.38*t,t,t+.24*(dur-t),dur],rng,attack=min(.74,t*.66),tail=.83)
        note(x,a,s.at(b),v,pan)
    x=fx(x,bell(740,-.8),shelf(2770,-.46))
    return scatter(x,[(echo,-13.24,.51),(echo*2.04,-17.52,-.48)],3.06,1.24,1.19)
