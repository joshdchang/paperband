"""Small common recording desk. Beats can move without breaking the part writing."""
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from soundings import ROOT, SR, ASSETS
from soundings.dsp import db, band, room, trim, put, spread, auto, limit, strongest
from tools.tide.model import fx, bell, shelf, comp, level
from tools.sketch.static_mix import export

BUILD=ROOT/'build'/'halflight'
OUT=Path.home()/'Downloads'/'Three-Openings'
def blank(seconds):return np.zeros((round(seconds*SR),2),'f')
def norm(x,v):return x*(db(v)/max(1e-9,strongest(x,.135)))
def note(y,x,t,v,pan=0):
    top=strongest(x,.138)
    if top<.000001:raise ValueError(t)
    put(y,x,t,v-20*np.log10(top),pan)
def read(file):
    x,s=sf.read(file,dtype='float32')
    assert s==SR
    return x
def held(a,lo,hi):
    return np.clip((a-lo)/(hi-lo),0,1)
def ease(a,lo,hi):return np.sin(.5*np.pi*held(a,lo,hi))**2
def shift(x,depth=.001,seed=18):
    # fractional speed change, common across stereo pair
    rng=np.random.default_rng(seed)
    p=rng.random(4)*np.pi*2
    y=np.empty_like(x)
    grid=np.arange(len(x))
    t=grid/SR
    val=np.zeros(len(t))
    for f,g,c in zip([.209,.492,1.46,5.42],[.87,.46,.12,.062],p):
        val+=np.sin(2*np.pi*f*t+c)*(g*depth*SR/(2*np.pi*f))
    for j in [0,1]:y[:,j]=np.interp(grid+val,grid,x[:,j])
    return y

class Reel:
    def __init__(self,slug,beats,tempo,head,tail,seed=871):
        self.name=slug
        self.dir=BUILD/slug
        self.dir.mkdir(parents=True,exist_ok=True)
        if isinstance(tempo,(float,int)):
            self.tempo=tempo
            self.at=lambda b: head+b*60/tempo
        else:
            first,points=tempo[0][0],np.arange(tempo[0][0],tempo[-1][0]+.03125,.03125)
            pace=PchipInterpolator(*zip(*tempo))(points)
            stamps=np.cumsum(60/(32*pace))
            self.clock=PchipInterpolator(points,stamps-stamps[round(-first*32)]+head)
            self.at=lambda b:float(self.clock(b))
        self.seconds=self.at(beats)+tail
        self.seed=seed
    def empty(self):return blank(self.seconds)
    def span(self,b,d):return self.at(b+d)-self.at(b)
    def cut(self,x,b,e):return x[round(self.at(b)*SR):round(self.at(e)*SR)]
    def ride(self,x,points):
        return auto(x,[(self.at(b),g) for b,g in points])
    def write(self,label,y):
        path=self.dir/(label+'.wav')
        assert len(y)==round(self.seconds*SR) and np.isfinite(y).all()
        sf.write(path.with_suffix('.tmp.wav'),y,SR,subtype='FLOAT')
        path.with_suffix('.tmp.wav').replace(path)
        print(label,round(20*np.log10(strongest(y)),2),flush=True)
    def part(self,label):
        y=read(self.dir/(label+'.wav'))
        assert len(y)==round(self.seconds*SR)
        return y
    def mix(self,tracks):
        y=self.empty()
        for k,g in tracks.items():
            a=self.part(k)
            if isinstance(g,list):self.ride(a,g)
            else:a*=db(g)
            y+=a
        return y
    def demo(self,label,y,goal=-15.8,title=None,tail=1.4,store=None):
        x=fx(band(y,31,17400),bell(295,-.94),bell(1730,.44),shelf(6900,1.7),comp(-16,1.58,23,182))
        x+=.157*fx(band(x,88,10200),comp(-25,3.4,18,152))
        x=trim(x,.045,tail)
        x*=db(goal-level(x))
        x=limit(1.55*np.tanh(x/1.55),-1.45,.004,.132)
        if store: store.mkdir(exist_ok=True,parents=True)
        path=(store or self.dir)/label
        export(path,x,title or label)
        print(label,round(len(x)/SR,2),round(level(x),2),round(20*np.log10(abs(x).max()),2),flush=True)
        return x

def murmur(y,time,ms,low,high,pan,g):
    z=blank(len(y)/SR)
    put(z,band(y[:,::-1],low,high),ms/1000+time,g,pan)
    return z
