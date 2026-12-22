"""Short tones for the space between fingers and breath."""
import json
from functools import lru_cache
import numpy as np
import soxr
from scipy.interpolate import PchipInterpolator
from soundings import ASSETS, SR
from soundings.dsp import band,db,room,put,trim,spread,auto
from tools.tide.model import fx,comp,bell,shelf
from .desk import read,blank,norm,note,shift,ease

@lru_cache(maxsize=52)
def source(path):return read(ASSETS/path)

@lru_cache(maxsize=2)
def tuning(kind):return json.loads((ASSETS/kind/'tuning.json').read_text())

def pick(p,d,rng,hush=0):
    k=min(range(48,79,3),key=lambda n:abs(p-n))
    key=f'{k}_{rng.integers(1,3)}'
    ratio=2**((p-k-.01*tuning('electric')[key])/12)
    a=soxr.resample(source(f'electric/{key}.flac'),SR*ratio,SR)[:round(SR*d)]
    return trim(band(a,117,6450-2330*hush),.006+(.064*hush),min(d*.49,.27))
def bend(pitches,times,rng,attack=.36,tail=.57):
    k=min(range(60,79,3),key=lambda n:abs(np.median(pitches)-n))
    key=f'{k}_{rng.integers(1,3)}'
    a=source(f'space/swell_{key}.flac')
    t=np.arange(round(times[-1]*SR))/SR
    curve=PchipInterpolator(times,pitches)(t)
    curve+=.032*np.sin(7*t)+.094*ease(t,.16,1.06)*np.sin(2*np.pi*(4.76*t+.074*np.sin(4.1*t))+rng.uniform(-3,3))
    pts=np.cumsum(440*np.exp2((curve-69)/12)/tuning('space')[key])
    x=np.interp(pts,np.arange(len(a)),a,right=0)
    x=np.tanh(x/(x.std()*4))*(1+.042*np.sin(t*7.3))
    return trim(x,min(attack,.48*t[-1]),min(tail,.47*t[-1]))
def bows(p,d,rng,kind=None):
    kind=kind or ('vn' if p>=64 else 'vc')
    high=kind=='vn'
    base=min([62,66,69,72,76,79] if high else [43,47,50,53,57,60,64,67],key=lambda n:abs(n-p))
    x=source(f'bows/{kind}{base}.flac')
    j=round(rng.uniform(.213,.69)*SR)
    x=soxr.resample(x[j:j+round(d*SR*1.36)],SR*2**((p-base)/12),SR)[:round(d*SR)]
    return trim(band(x,191 if high else 95,5280 if high else 3800),min(.46,.37*d),min(.55,.35*d))

def body(p,d,rng,touch=1,open_=.8):
    """Two coupled modes on each string, struck with the pad of a thumb."""
    t=np.arange(round(d*SR))/SR
    f=440*2**((p-69)/12)
    x=np.zeros(len(t))
    phase=2*np.pi*f*(t+.000133*np.sin(2*np.pi*.97*t)+.000205*(1-np.exp(-t/.019)))
    z=rng.uniform(-1.7,1.7)
    for j,a in enumerate([1,.463,.183,.102,.046,.053,.018,.015,.011,.009,.008,.008,.004],1):
        angle=phase*j*np.sqrt(1+.000047*(j*j-1))
        rate=(2.05+.86*(j-1)**1.29)*(.92+.69*(f/680)**1.23)*touch
        x+=a*(open_**(.61*(j-1)))*(np.sin(angle+j*z+.07)*np.exp(-rate*t)+.35*np.sin(angle*1.00194+j*z+.28)*np.exp(-rate*.51*t))
    y=trim(np.tanh(x*1.14),.0048+rng.uniform(0,.0053),min(.44,d*.35))
    # the bloom slips away from the fingertip
    for freq,life in [(183,41),(327,73),(589,105),(1221,87),(1446,173)]:
        y+=.041*trim(np.sin(2*np.pi*t*freq+rng.uniform(-1,1))*np.exp(-life*t),.001,.03)
    return y

def scatter(x,routes,rt=2.6,side=1.09,mix=.77):
    y=np.zeros_like(x)
    for delay,amp,pan in routes:
        put(y,x[:,::-1],delay,amp,pan)
    y=band(y,331,4180)
    return x+y+mix*spread(room(band(x+y,221,6710),rt,side,5140),1.22)
