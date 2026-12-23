"""How a real player's notes move, kept as movement and never as sound: python -m banks.tools.bowhand FOLDER, where FOLDER has *_normal_1.wav and *_exaggerated_1.wav of "Expressive Solo Violin"
(https://doi.org/10.5281/zenodo.5765676, CC BY 4.0); 09_normal_1.wav was left out. Writes soundings/instruments/bowhand.npz: for each of some 750 notes how long it was, where it came from and went to, its place in its line, and over 64 points
its slow bend and its shake (cents), its loudness and its brightness (tenths of a dB)."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr
from numba import njit
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d

from soundings import ROOT

SR=16000; HOP=80  # 5 ms
def load(p,a=0,d=90):
    sr=sf.info(p).samplerate; x,_=sf.read(p,start=int(a*sr),frames=int(d*sr),always_2d=True)
    return soxr.resample(x.mean(1),sr,SR).astype('f4')
@njit(cache=True)
def yin(x,lo,hi,w,hop):
    n=(len(x)-w-hi)//hop; f=np.zeros(n); q=np.ones(n)
    d=np.zeros(hi+2)
    for i in range(n):
        o=i*hop; s=0.; best=0
        for t in range(1,hi+2):
            v=0.
            for j in range(0,w,2):
                e=x[o+j]-x[o+j+t]; v+=e*e
            s+=v; d[t]=v*t/s if s>0 else 1.
        for t in range(lo,hi):
            if d[t]<.15 and d[t]<=d[t+1]: best=t;break
        if best==0: best=lo+int(np.argmin(d[lo:hi]))
        q[i]=d[best]
        a,b,c=d[best-1],d[best],d[best+1]; den=a-2*b+c
        f[i]=best+(.5*(a-c)/den if den!=0 else 0)
    return f,q
def track(x,lo=60,hi=1400):
    f,q=yin(x.astype('f8'),int(SR/hi),int(SR/lo),int(SR/lo*1.5),HOP)
    e=np.array([np.mean(x[i*HOP:i*HOP+320]**2) for i in range(len(f))])
    return 69+12*np.log2(SR/f/440),q,10*np.log10(e+1e-10)
def notes(m,q,e,least=.09):
    ok=(q<.25)&(e>np.percentile(e,95)-35); s=median_filter(m,41)  # through the vibrato
    out=[];i=0;n=len(m)
    while i<n:
        if not ok[i]: i+=1;continue
        j=i;ref=s[i];L=[s[i]]
        while j+1<n and ok[j+1] and abs(s[j+1]-np.median(L[-60:]))<.6: j+=1;L.append(s[j])
        if (j-i)*.005>=least: out.append((i,j,float(np.median(m[i:j+1]))))
        i=j+1
    return out

H=.005; P=64
def one(p):
    x=load(p,0,90); m,q,e=track(x,lo=180,hi=1500)
    n=len(m); X=np.lib.stride_tricks.sliding_window_view(np.pad(x,(256,512)),512)[::80][:n]*np.hanning(512)
    S=np.abs(np.fft.rfft(X,axis=1))**2; f=np.fft.rfftfreq(512,1/16000)
    bright=10*np.log10(S[:,f>1800].sum(1)+1e-9)-10*np.log10(S[:,(f>180)&(f<=1800)].sum(1)+1e-9)
    N=[a for a in notes(m,q,e) if a[1]-a[0]>=14]
    # pieces broken by a wobble are one note again
    J=[]
    for a in N:
        if J and a[0]-J[-1][1]<8 and abs(a[2]-J[-1][2])<.45: J[-1]=(J[-1][0],a[1],(J[-1][2]+a[2])/2)
        else: J.append(a)
    es=gaussian_filter1d(e,2); ref=np.percentile(e,80); out=[]
    line=[]; lines=[]
    for a in J:
        if line and (a[0]-line[-1][1])*H>.22: lines.append(line); line=[]
        line.append(a)
    lines.append(line)
    for L in lines:
        for i,(a,b,k) in enumerate(L):
            nxt=L[i+1][0] if i+1<len(L) else b+6
            if nxt-b>20: nxt=b+8
            long=(nxt-a)*H
            t=np.linspace(a,nxt-1,P); idx=np.arange(n)
            good=q<.35; pm=np.interp(idx,idx[good],m[good])
            c=np.clip((np.interp(t,idx,pm)-k)*100,-250,250); lv=np.interp(t,idx,es)-ref; br=np.interp(t,idx,gaussian_filter1d(bright,3))
            before=es[max(0,a-10):a+4].min()-ref
            # the shake apart from the slower movement
            slow=np.interp(t,idx,uniform_filter1d(pm,37)); slow=np.clip((slow-k)*100,-150,150)
            out.append((long,k-L[i-1][2] if i else 0,(L[i+1][2]-k) if i+1<len(L) else 0,i,len(L)-1-i,before,k)+tuple(c)+tuple(slow)+tuple(lv)+tuple(br))
    return np.array(out)

def main(folder):
    paths = sorted(str(p) for p in Path(folder).glob("*_1.wav") if "deadpan" not in p.name)
    with ProcessPoolExecutor(5) as ex:
        r = np.concatenate([np.c_[np.full(len(a), j), np.arange(len(a)), a] for j, a in enumerate(ex.map(one, paths))])
    h, c, slow, loud, bright = r[:, :9], *(r[:, 9 + P * k: 9 + P * (k + 1)] for k in range(4))
    top = np.percentile(loud, 92, axis=1)
    ok = (h[:, 2] > .1) & (h[:, 2] < 4) & (top > -22) & (np.ptp(slow[:, 10:54], 1) < 120)
    np.savez_compressed(ROOT / "soundings/instruments/bowhand.npz", who=h[ok][:, :2].astype("i2"), long=h[ok][:, 2].astype("f4"), steps=np.clip(np.round(h[ok][:, 3:5]), -12, 12).astype("i1"),
                        place=np.clip(h[ok][:, 5:7], 0, 20).astype("i1"), slow=np.round(slow[ok]).astype("i2"), shake=np.round(c[ok] - slow[ok]).clip(-120, 120).astype("i2"),
                        loud=np.round(10 * (loud[ok] - top[ok][:, None])).clip(-400, 30).astype("i2"), bright=np.round(10 * (bright[ok] - np.median(bright[ok], 1)[:, None])).clip(-200, 200).astype("i2"),
                        strong=top[ok].astype("f4"))
    print(ok.sum(), "notes")


if __name__ == "__main__":
    main(sys.argv[1])
