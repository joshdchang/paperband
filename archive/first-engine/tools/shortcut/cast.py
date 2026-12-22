"""An intimate alternate performance of the complete vocal score using TIGER DS."""
from functools import lru_cache
from dataclasses import replace
from pathlib import Path
import os
import itertools
import sys
import numpy as np
import soundfile as sf
import soxr
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.signal import butter,sosfilt
from . import neural as singer
from . import neural_voice as bank
from .score import SR,DIR,N,at
from .phrasing import lines

DT=bank.DT
@lru_cache(None)
def modes():
    return np.stack([np.fromfile(bank.ACOUSTIC/f"tiger_{m}.emb",dtype="<f4") for m in ['mystic','disco','vinyl','fresh','royal','electric']])

def generate(phones,counts,melody,air,shift=0,steps=14,velocity=1.0):
    f0=(440.*np.exp2((np.asarray(melody)-69.)/12.)).astype('f')[None]
    power=np.clip(air,0.,1.)
    def control(soft,verse,middle,full):
        return np.interp(power,[0,.33,.65,1.],[soft,verse,middle,full])
    layers=np.stack([control(.91,.71,.48,.19),control(.04,.11,.13,.04),control(0,.04,.08,.16),control(0,.025,.096,.18),control(.05,.115,.21,.27),control(0,0,.004,.16)],axis=1).astype('f')
    profile=(layers@modes())[None]
    mel,=bank._graph(bank.ACOUSTIC,"acoustic").run(None,{
        "tokens":bank._tokens(bank.ACOUSTIC,phones),"durations":np.array([counts],np.int64),
        "f0":f0,"gender":np.zeros_like(f0)+np.float32(shift),
        "velocity":(velocity*(.898+.16*power)).astype('f')[None],"spk_embed":profile,
        "steps":np.array(steps,np.int64),"depth":np.array(.59,np.float32)})
    y,=bank._graph(bank.VOCODER,"tgm_hifigan").run(None,{"mel":mel,"f0":f0})
    return y[0]

def vocal(i,row,prev,mode,steps,rng):
    main=mode in ('lead','focus')
    quiet=i in (0,1,2,3,4,5,13,14,15,16,17,18,26,27,42,43)
    line=singer.schedule(row,prev,rng)
    tone=singer.pitch_curve(line,rng,14)
    t=np.arange(len(tone))*DT
    a=np.cumsum(line.frames)[:-1]*DT
    start=a[0]
    stop=line.vowel_end*DT
    d=stop-t
    drive=line.drive*.82-(.20 if quiet else .1)+(.12 if i in [24,30,31,33,36,37,40] else 0)
    if not main: drive-=.16
    dyn=np.ones(len(t))
    # Let a few stressed syllables rise from below, then thin the last vowel.
    for j,(on,n) in enumerate(zip(a,row)):
        length=line.frames[j+1]*DT
        accent=n.v
        rel=t-on
        depth=(1.05 if j==0 else .64)*rng.uniform(.71,1.2)
        if length>.275 and (j==0 or n.v>.76):
            tone-=depth*np.exp(-.5*((rel+.023)/.049)**2)
        if length>.39:
            u=(rel>0)&(rel<=length)
            drift=np.interp(rel[u]/length,[0,.16,.37,.72,1],[0,.15,.08,-.065,-.12])
            tone[u]+=drift
            if n.v>.73:
                dyn[u]*=np.interp(rel[u]/length,[0,.14,.40,.71,1],[.92,1,1,.85,.73])
            if length>.66:
                tone[u]+=.127*np.clip((rel[u]-.25)*3,0,1)*np.sin(2*np.pi*(rng.uniform(4.4,5.12)*rel[u]+.23*rel[u]**2))
        target={1:-.41,3:-.54,5:-2.16,7:-1.93,9:-.6,12:-.59,18:-2.09,20:-2,25:-1,28:-.65,31:-3,33:-3.2,38:-2,41:-2.08}
        if j==len(row)-1 and i in target and length>.72:
            bend=np.clip((rel/length-.47)*3.27,0,1)
            tone+=target[i]*(.5-.5*np.cos(bend*np.pi))
        if n.word=='know':
            tone+=.54*np.exp(-.5*((rel-.135)/.085)**2)
    tone-=np.clip(1.-d/.21,0,1)**1.7*(1.51 if quiet else 1.01)
    tone+=smooth(rng.normal(0,.115,len(t)),2)
    drive+=np.interp(d,[0,.25,.5],[-.38,-.126,0])
    tone=smooth(tone,.008/DT)
    shift=(-.05 if main else -.21)+rng.normal(0,.044)
    if mode in ('focus','wing'):
        profile=np.clip(.86*line.drive-.06-(.16 if quiet else 0.)-(.21 if not main else 0),.03,.95)
        if mode=='focus':
            # Clear articulation in front, less vibrato and a little of each slide.
            tone=.70*tone+.30*singer.pitch_curve(line,rng,14)
        y=bank.perform(line.phones,line.ph_frames,tone,profile,steps=steps,depth=.55,shift=0. if main else .036)
    else:
        y=generate(line.phones,line.ph_frames,tone,drive,shift,steps,.978 if main else .942)
    env=np.clip(.88+.35*(line.drive-.65),.58,1.)*smooth(dyn,2.4)
    env*=np.interp(d,[-.15,0,.115,.26,.49],[.56,.57,.67,.89,1])
    for j,(p,(s,e)) in enumerate(zip(line.phones,itertools.pairwise(np.r_[0,np.cumsum(line.ph_frames)]))):
        if p=='AP':env[s:e]*=(.33 if i in [0,6,13,32,26,42] else .10) if main else .01
        if p=='SP':env[s:e]*=.07
    env=smooth(env,.019/DT)
    y=y*np.interp(np.arange(len(y))/bank.HOP,np.arange(len(env)),env)
    y=sosfilt(butter(2,74,fs=bank.RATE,btype='highpass',output='sos'),y)
    y[:800]*=np.linspace(0,1,800)
    y[-1200:]*=np.linspace(1,0,1200)
    return line.origin,soxr.resample(y,bank.RATE,SR)

def render(mode,subset=None,steps=12,seed=4252):
    rows=lines()
    z=np.zeros(N,'f')
    harmonies={
        5:[48,52,54,55],
        7:[48,50,54,55], 9:[50,54,52], 12:[48,52,52],
        18:[48,52,54], 19:[48,52,52,55,52], 20:[59,60,62,62], 21:[55,54,54],22:[50,54,55],
        23:[52,52,55,55,52],25:[52,55,54], 28:[47,47,52,55,54,52,52],
        30:[54,57,55,54],31:[52,55,55,57],
        32:[52,55,52,55,52],33:[52,54,57,59],34:[55,54,57],35:[50,54,52],
        36:[52,52,55,55,55],37:[47,52,52,54,55,59],38:[52,57,59],
        39:[50,55,54,52,55],40:[52,55,55,52,52],41:[50,54,55,54]}
    if mode=='wing':
        subset=harmonies
        for i,ps in harmonies.items():
            assert len(ps)==len(rows[i])
            rows[i]=[replace(n,pitch=p) for n,p in zip(rows[i],ps)]
    for i,row in enumerate(rows):
        if subset is not None and i not in subset:continue
        bank.ort.set_seed(seed+i)
        rng=np.random.default_rng(seed+i*11)
        prev=0 if not i else at(rows[i-1][-1].end)
        pos,x=vocal(i,row,prev,mode,steps,rng)
        k=round(pos*SR)
        z[k:k+len(x)]+=x
        print(i,round(x.std(),4),flush=True)
    assert np.isfinite(z).all()
    goal=DIR/f'cast-{mode}'
    np.save(goal,z)
    sf.write(goal.with_suffix('.wav'),z/max(abs(z))*.84,SR,'PCM_24')
    return z
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'lead'
    render(mode,steps={'focus':21,'wing':13}.get(mode,12),seed={'focus':10873,'wing':5536}.get(mode,4252))
